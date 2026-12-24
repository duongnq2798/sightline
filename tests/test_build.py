"""End-to-end build on a synthetic data folder laid out like the official GRID starter repository."""
from __future__ import annotations

import csv
import sqlite3
from pathlib import Path

import pytest

from sightline import config
from sightline.ingest import build as build_mod
from sightline.ingest.integrity import check_store

from tests.feedkit import supplement_row, write_jsonl_zst
from tests.test_feed_parser import one_game_feed

GAME_COLS = ["title", "series_id", "game_id", "game_number", "map", "patch", "started_at", "finished",
             "winner_team_id", "team1_id", "team1_name", "team1_side", "team1_score", "team2_id", "team2_name",
             "team2_side", "team2_score", "session", "session_valid"]


def _csv(path: Path, cols: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in cols})


@pytest.fixture
def data_repo(tmp_path, monkeypatch):
    data = tmp_path / "grid"
    (data / "val").mkdir(parents=True)
    (data / "val-ability-supplements").mkdir()
    one_game_feed(rounds=2).write(data / "val" / "events_1_grid.jsonl.zst")
    write_jsonl_zst(data / "val-ability-supplements" / "1.jsonl.zst", [supplement_row("precise-1")])
    (data / "val" / "events_3_grid.jsonl.zst").write_bytes(b"not a zstd stream")

    _csv(data / "val" / "series.csv", ["series_id", "event", "stage", "scheduled_start", "teams", "file", "ability_supplement"], [
        {"series_id": "1", "event": "VCT Americas - Stage 1 2025", "teams": "Team One vs Team Two",
         "file": "val/events_1_grid.jsonl.zst", "ability_supplement": "val-ability-supplements/1.jsonl.zst"},
        {"series_id": "2", "event": "Invalidated", "teams": "x vs y", "file": "val/missing.jsonl.zst"},
        {"series_id": "3", "event": "Masters Test", "teams": "a vs b", "file": "val/events_3_grid.jsonl.zst"},
    ])
    game = {"title": "val", "map": "ascent", "patch": "10.00", "winner_team_id": "T1", "team1_id": "T1",
            "team1_name": "Team One", "team2_id": "T2", "team2_name": "Team Two"}
    _csv(data / "meta" / "games.csv", GAME_COLS, [
        {**game, "series_id": "1", "game_id": "G1", "game_number": "1", "session": "1", "session_valid": "True"},
        {**game, "series_id": "3", "game_id": "G3", "game_number": "1", "session": "1", "session_valid": "True"},
        {**game, "title": "lol", "series_id": "9", "game_id": "L1", "game_number": "1", "session": "1", "session_valid": "True"},
    ])
    _csv(data / "meta" / "teams.csv", ["title", "team_id", "name", "other_names", "series_count", "events"], [
        {"title": "val", "team_id": "T1", "name": "Team One", "series_count": "1"},
        {"title": "val", "team_id": "T2", "name": "Team Two", "series_count": ""},
    ])
    _csv(data / "meta" / "players.csv", ["title", "player_id", "name", "latest_team_id", "latest_team_name"], [
        {"title": "val", "player_id": p, "name": p.upper(), "latest_team_id": "T1"} for p in ("a1", "a2", "d1", "d2")
    ])

    cache = tmp_path / "cache"
    monkeypatch.setattr(config, "DATA_DIR", data)
    monkeypatch.setattr(config, "CACHE_DIR", cache)
    monkeypatch.setattr(config, "DB_PATH", cache / "sightline.sqlite")
    return data


def test_a_build_that_fails_in_its_last_step_leaves_the_old_store_in_use(data_repo, monkeypatch):
    """Issue 59: the map column and the indexes are added before the new file takes the old one's place."""
    config.CACHE_DIR.mkdir(parents=True)
    config.DB_PATH.write_bytes(b"the old store")

    def fail(path=None):
        raise RuntimeError("stopped while adding indexes")

    monkeypatch.setattr(build_mod, "enrich", fail)
    with pytest.raises(RuntimeError):
        build_mod.build(workers=1)
    assert config.DB_PATH.read_bytes() == b"the old store"


def test_build_writes_a_complete_store_and_survives_a_broken_feed(data_repo):
    db_path = build_mod.build(workers=1)
    db = sqlite3.connect(db_path)
    one = lambda sql: db.execute(sql).fetchone()[0]  # noqa: E731

    assert one("SELECT count(*) FROM series") == 3
    assert one("SELECT count(*) FROM games") == 2  # the League of Legends row is filtered out
    assert one("SELECT low_rate FROM games WHERE game_id = 'G1'") == 1  # VCT Americas 2025: 1 Hz movement
    assert one("SELECT low_rate FROM games WHERE game_id = 'G3'") == 0
    assert one("SELECT series_count FROM teams WHERE team_id = 'T2'") == 0

    assert one("SELECT count(*) FROM rounds") == 2
    assert one("SELECT count(*) FROM round_players") == 8
    assert one("SELECT count(*) FROM kills") == 4
    assert one("SELECT count(*) FROM casts WHERE precise = 1") == 1
    # enrich() denormalises the map onto every large table
    for table in ("rounds", "round_players", "casts", "kills", "samples"):
        assert one(f"SELECT count(*) FROM {table} WHERE map IS NULL OR map != 'ascent'") == 0

    assert [name for name, bad in check_store(db) if bad] == []

    info = dict(db.execute("SELECT key, value FROM build_info").fetchall())
    assert info["series_processed"] == "1"
    assert info["errors"].startswith("3: ")  # the broken feed is reported, not fatal
    assert info["round_warnings"] == "0" and info["rounds_replayed"] == "0"
    db.close()
    assert not db_path.with_suffix(".building.sqlite").exists()


def test_build_refuses_to_run_without_the_data_folder(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DATA_DIR", tmp_path / "nowhere")
    with pytest.raises(SystemExit, match="GRID data not found"):
        build_mod.build(workers=1)


def test_integrity_checks_flag_a_round_counted_twice():
    db = sqlite3.connect(":memory:")
    db.executescript(build_mod.SCHEMA)
    db.execute("INSERT INTO rounds (game_id, round_no, att_team, def_team, winner) VALUES ('G', 1, 'A', 'B', 'A')")
    rows = [("S", "G", 1, f"p{i}", "A" if i < 5 else "B") for i in range(10)]
    db.executemany("INSERT INTO round_players (series_id, game_id, round_no, player_id, team_id) VALUES (?,?,?,?,?)", rows * 2)
    failed = {name for name, bad in check_store(db) if bad}
    assert failed == {"one row per player per round", "at most ten players per round",
                      "at most five players per team per round"}
