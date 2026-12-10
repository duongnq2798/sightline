"""Build the local analysis store from the official GRID data repository.

    python -m sightline.ingest.build            # all VALORANT series
    python -m sightline.ingest.build --limit 20 # quick partial build

Output: ``.cache/sightline.sqlite`` (git-ignored: it is derived from licensed data).
"""
from __future__ import annotations

import argparse
import csv
import sqlite3
import sys
import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from sightline import config
from sightline.ingest.enrich import enrich
from sightline.ingest.feed import parse_series

SCHEMA = """
CREATE TABLE series (series_id TEXT PRIMARY KEY, event TEXT, stage TEXT, scheduled_start TEXT, teams TEXT);
CREATE TABLE games (
  series_id TEXT, game_id TEXT PRIMARY KEY, game_number INT, map TEXT, patch TEXT, started_at TEXT,
  winner_team_id TEXT, team1_id TEXT, team1_name TEXT, team2_id TEXT, team2_name TEXT,
  session INT, valid INT, low_rate INT
);
CREATE TABLE teams (team_id TEXT PRIMARY KEY, name TEXT, other_names TEXT, series_count INT, events TEXT);
CREATE TABLE players (player_id TEXT PRIMARY KEY, name TEXT, latest_team_id TEXT, latest_team_name TEXT);
CREATE TABLE rounds (
  series_id TEXT, game_id TEXT, round_no INT, att_team TEXT, def_team TEXT, winner TEXT, win_type TEXT,
  att_loadout INT, def_loadout INT, plant_x REAL, plant_y REAL, plant_t REAL, planter TEXT,
  PRIMARY KEY (game_id, round_no)
);
CREATE TABLE round_players (
  series_id TEXT, game_id TEXT, round_no INT, player_id TEXT, team_id TEXT, side TEXT, agent TEXT,
  weapon TEXT, loadout INT, spawn_x REAL, spawn_y REAL, death_t REAL, op_pickup_t REAL
);
CREATE TABLE casts (
  event_id TEXT, series_id TEXT, game_id TEXT, round_no INT, player_id TEXT, team_id TEXT, side TEXT,
  agent TEXT, ability TEXT, slot TEXT, t REAL, x REAL, y REAL, z REAL, view_x REAL, view_y REAL, view_z REAL,
  quality TEXT, sample_dt_ms INT, precise INT
);
CREATE TABLE kills (
  series_id TEXT, game_id TEXT, round_no INT, t REAL, killer_id TEXT, killer_team TEXT, victim_id TEXT,
  victim_team TEXT, weapon TEXT, killer_x REAL, killer_y REAL, victim_x REAL, victim_y REAL, opening INT
);
CREATE TABLE samples (
  series_id TEXT, game_id TEXT, round_no INT, player_id TEXT, team_id TEXT, side TEXT, t REAL,
  x REAL, y REAL, src TEXT
);
CREATE TABLE build_info (key TEXT PRIMARY KEY, value TEXT);
"""

INDEXES = """
CREATE INDEX ix_games_map ON games(map);
CREATE INDEX ix_rounds_game ON rounds(game_id);
CREATE INDEX ix_rp_game ON round_players(game_id, round_no);
CREATE INDEX ix_rp_team ON round_players(team_id);
CREATE INDEX ix_casts_game ON casts(game_id);
CREATE INDEX ix_casts_team ON casts(team_id, ability);
CREATE INDEX ix_kills_game ON kills(game_id);
CREATE INDEX ix_samples_game ON samples(game_id);
CREATE INDEX ix_samples_player ON samples(player_id);
"""


def _read_csv(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _work(args):
    data_dir, series_id, feed, sup, valid_games = args
    try:
        rec = parse_series(data_dir / feed, (data_dir / sup) if sup else None, series_id, valid_games)
        return series_id, rec, None
    except Exception as exc:  # keep the build going; report at the end
        return series_id, None, f"{type(exc).__name__}: {exc}"


def build(limit: int | None = None, workers: int | None = None, only: set[str] | None = None) -> Path:
    data = config.require_data_dir()
    config.CACHE_DIR.mkdir(parents=True, exist_ok=True)
    tmp = config.DB_PATH.with_suffix(".building.sqlite")
    if tmp.exists():
        tmp.unlink()
    db = sqlite3.connect(tmp)
    db.executescript(SCHEMA)

    series = _read_csv(data / "val" / "series.csv")
    games = [g for g in _read_csv(data / "meta" / "games.csv") if g["title"] == "val"]
    teams = [t for t in _read_csv(data / "meta" / "teams.csv") if t["title"] == "val"]
    players = [p for p in _read_csv(data / "meta" / "players.csv") if p["title"] == "val"]

    db.executemany("INSERT INTO series VALUES (?,?,?,?,?)",
                   [(s["series_id"], s["event"], s["stage"], s["scheduled_start"], s["teams"]) for s in series])
    ev_by_series = {s["series_id"]: s["event"] for s in series}
    db.executemany(
        "INSERT INTO games VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        [(g["series_id"], g["game_id"], int(g["game_number"]), g["map"], g["patch"], g["started_at"],
          g["winner_team_id"] or None, g["team1_id"], g["team1_name"], g["team2_id"], g["team2_name"],
          int(g["session"]), 1 if g["session_valid"] == "True" else 0,
          # VCT Americas 2025 has 1 Hz movement sampling (supplement README, "Low-rate series").
          1 if ev_by_series.get(g["series_id"], "").startswith("VCT Americas") and "2025" in ev_by_series.get(g["series_id"], "") else 0)
         for g in games])
    db.executemany("INSERT INTO teams VALUES (?,?,?,?,?)",
                   [(t["team_id"], t["name"], t["other_names"], int(t["series_count"] or 0), t["events"]) for t in teams])
    db.executemany("INSERT INTO players VALUES (?,?,?,?)",
                   [(p["player_id"], p["name"], p["latest_team_id"], p["latest_team_name"]) for p in players])

    valid_by_series: dict[str, dict] = defaultdict(dict)
    for g in games:
        valid_by_series[g["series_id"]][(int(g["session"]), g["game_id"])] = int(g["game_number"])

    jobs = []
    for s in series:
        sid = s["series_id"]
        if only and sid not in only:
            continue
        if sid not in valid_by_series:
            continue  # e.g. the invalidated 2855902: no played games
        jobs.append((data, sid, s["file"], s["ability_supplement"] or None, valid_by_series[sid]))
    if limit:
        jobs = jobs[:limit]

    started = time.time()
    errors: list[str] = []
    incomplete = 0
    replayed = 0
    done = 0
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futs = [pool.submit(_work, j) for j in jobs]
        for fut in as_completed(futs):
            sid, rec, err = fut.result()
            done += 1
            if err:
                errors.append(f"{sid}: {err}")
                continue
            db.executemany("INSERT OR REPLACE INTO rounds VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)", rec.rounds)
            db.executemany("INSERT INTO round_players VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)", rec.round_players)
            db.executemany("INSERT INTO casts VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", rec.casts)
            db.executemany("INSERT INTO kills VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)", rec.kills)
            db.executemany("INSERT INTO samples VALUES (?,?,?,?,?,?,?,?,?,?)", rec.samples)
            incomplete += sum(": incomplete" in w for w in rec.warnings)
            replayed += sum(": replayed" in w for w in rec.warnings)
            if done % 25 == 0 or done == len(jobs):
                db.commit()
                print(f"  {done}/{len(jobs)} series  ({time.time() - started:.0f}s)", flush=True)

    db.executescript(INDEXES)
    db.executemany("INSERT INTO build_info VALUES (?,?)", [
        ("built_at", time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())),
        ("series_processed", str(done - len(errors))),
        ("errors", "\n".join(errors)),
        ("round_warnings", str(incomplete)),
        ("rounds_replayed", str(replayed)),
        ("data_dir", str(data)),
    ])
    db.commit()
    db.close()
    if config.DB_PATH.exists():
        config.DB_PATH.unlink()
    tmp.rename(config.DB_PATH)
    enrich(config.DB_PATH)
    print(f"Built {config.DB_PATH} from {done - len(errors)} series in {time.time() - started:.0f}s "
          f"({len(errors)} errors, {incomplete} incomplete rounds skipped, "
          f"{replayed} rounds replayed after a restore, earlier attempt dropped)")
    for e in errors[:20]:
        print("  error", e, file=sys.stderr)
    return config.DB_PATH


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--limit", type=int, help="process only the first N series (quick test build)")
    ap.add_argument("--workers", type=int, help="parallel worker processes (default: CPU count)")
    ap.add_argument("--series", nargs="*", help="process only these series IDs")
    a = ap.parse_args(argv)
    build(limit=a.limit, workers=a.workers, only=set(a.series) if a.series else None)


if __name__ == "__main__":
    main()
