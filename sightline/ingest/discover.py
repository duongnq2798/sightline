"""Read any folder of GRID VALORANT series files, without the hackathon's ``meta/*.csv`` tables.

A team with its own GRID access downloads one events file per series from GRID's File Download API
(``events_<seriesId>_grid.jsonl.zip``). This module finds those files, whatever they are called, and
rebuilds from the feed itself what ``meta/games.csv`` lists: the games actually played, their map,
patch, teams, winner and GRID's ``valid`` flag. The rule is the one the starter repository documents:
the games of a feed session are the games in that session's **last full** ``seriesState``, so a map
that was started, abandoned and rolled back never counts.

Accepted files: ``.jsonl``, ``.jsonl.zst``, ``.jsonl.gz`` and ``.zip`` holding one ``.jsonl``. Ability
supplements (``grid_event_id`` rows) are optional and are matched to their series by content.
"""
from __future__ import annotations

import gzip
import io
import re
import zipfile
from collections import defaultdict
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path
from typing import IO, Any, Iterator

try:
    import orjson as _json

    _loads = _json.loads
except ImportError:  # pragma: no cover
    import json as _json

    _loads = _json.loads

try:
    from compression import zstd as _zstd  # Python 3.14+
except ImportError:  # pragma: no cover
    import zstandard as _zstd  # type: ignore[no-redef]

SUFFIXES = (".jsonl", ".jsonl.zst", ".jsonl.gz", ".zip")


@contextmanager
def open_text(path: Path) -> Iterator[IO[str]]:
    name = path.name.lower()
    if name.endswith(".zst"):
        f: IO[str] = _zstd.open(path, "rt", encoding="utf-8")
    elif name.endswith(".gz"):
        f = gzip.open(path, "rt", encoding="utf-8")
    elif name.endswith(".zip"):
        zf = zipfile.ZipFile(path)
        members = [m for m in zf.namelist() if m.lower().endswith((".jsonl", ".json"))]
        if len(members) != 1:
            zf.close()
            raise ValueError(f"{path.name}: expected one .jsonl file inside the zip, found {len(members)}")
        f = io.TextIOWrapper(zf.open(members[0]), encoding="utf-8")
        try:
            yield f
        finally:
            f.close()
            zf.close()
        return
    else:
        f = open(path, encoding="utf-8")
    try:
        yield f
    finally:
        f.close()


def iter_jsonl(path: Path) -> Iterator[dict[str, Any]]:
    with open_text(path) as f:
        for line in f:
            if line.strip():
                yield _loads(line)


def _first_record(path: Path) -> dict | None:
    try:
        return next(iter_jsonl(path), None)
    except Exception:  # unreadable or not JSON lines: not ours
        return None


@dataclass
class FeedFolder:
    feeds: dict[str, Path] = field(default_factory=dict)  # series_id -> events file
    supplements: dict[str, Path] = field(default_factory=dict)  # series_id -> ability supplement
    skipped: list[str] = field(default_factory=list)  # files that were not used, with the reason


def scan_folder(folder: Path) -> FeedFolder:
    """Classify every candidate file by its first record, not by its name."""
    out = FeedFolder()
    for path in sorted(p for p in folder.rglob("*") if p.is_file() and p.name.lower().endswith(SUFFIXES)):
        rec = _first_record(path)
        if rec is None:
            out.skipped.append(f"{path.name}: not a JSON-lines file")
        elif "events" in rec and rec.get("seriesId"):
            sid = str(rec["seriesId"])
            if sid in out.feeds:
                out.skipped.append(f"{path.name}: second file for series {sid} (kept {out.feeds[sid].name})")
            else:
                out.feeds[sid] = path
        elif "grid_event_id" in rec and rec.get("series_id"):
            out.supplements.setdefault(str(rec["series_id"]), path)
        else:
            out.skipped.append(f"{path.name}: not a GRID series events file")
    return out


_TOURNAMENT = re.compile(r"^(?P<event>.*?)\s*\((?P<stage>[^:)]*)(?::[^)]*)?\)\s*$")


def split_tournament(name: str | None) -> tuple[str, str]:
    """'VCT Americas - Kickoff 2025 (Knockouts: Knockouts)' -> ('VCT Americas - Kickoff 2025', 'Knockouts')."""
    if not name:
        return "", ""
    m = _TOURNAMENT.match(name)
    return (m["event"], m["stage"].strip()) if m else (name, "")


@dataclass
class SeriesCatalog:
    """What meta/*.csv says about one series, rebuilt from its feed. Rows use the CSV column names."""

    series: dict
    games: list[dict]
    teams: dict[str, str]  # team_id -> name
    players: dict[str, tuple[str, str]]  # player_id -> (name, team_id) as last seen
    title: str | None


def catalog_from_states(series_id: str, final_states: dict[int, dict], tournament: str | None) -> SeriesCatalog:
    """``final_states`` maps feed session -> that session's last full seriesState."""
    event, stage = split_tournament(tournament)
    games: list[dict] = []
    teams: dict[str, str] = {}
    players: dict[str, tuple[str, str]] = {}
    title = None
    started = None
    for session in sorted(final_states):
        st = final_states[session]
        title = (st.get("title") or {}).get("nameShortened") or title
        started = started or st.get("startedAt")
        for t in st.get("teams") or []:
            if t.get("id"):
                teams[t["id"]] = t.get("name") or teams.get(t["id"], "")
        for g in st.get("games") or []:
            gt = (g.get("teams") or []) + [{}, {}]
            t1, t2 = gt[0], gt[1]
            for t in g.get("teams") or []:
                for p in t.get("players") or []:
                    if p.get("id"):
                        players[p["id"]] = (p.get("name") or "", t.get("id") or "")
            games.append({
                "title": title or "", "series_id": series_id, "game_id": g.get("id"),
                "game_number": g.get("sequenceNumber"), "map": (g.get("map") or {}).get("name") or "",
                "patch": (g.get("titleVersion") or {}).get("name") or "", "started_at": g.get("startedAt") or "",
                "finished": g.get("finished") is True,
                "winner_team_id": next((t["id"] for t in g.get("teams") or [] if t.get("won")), ""),
                "team1_id": t1.get("id", ""), "team1_name": t1.get("name", ""), "team1_side": t1.get("side", ""),
                "team1_score": t1.get("score", ""), "team2_id": t2.get("id", ""), "team2_name": t2.get("name", ""),
                "team2_side": t2.get("side", ""), "team2_score": t2.get("score", ""),
                "session": session, "session_valid": st.get("valid") is True,
            })
    series = {
        "series_id": series_id, "event": event, "stage": stage, "scheduled_start": started or "",
        "teams": " vs ".join(teams.values()),
    }
    return SeriesCatalog(series=series, games=games, teams=teams, players=players, title=title)


def merge_catalogs(catalogs: list[SeriesCatalog]) -> tuple[list[dict], list[dict], list[dict]]:
    """Teams and players across series, shaped like meta/teams.csv and meta/players.csv."""
    names: dict[str, list[str]] = defaultdict(list)
    series_count: dict[str, int] = defaultdict(int)
    events: dict[str, list[str]] = defaultdict(list)
    last_player: dict[str, tuple[str, str, str]] = {}  # player -> (started_at, name, team)
    for c in sorted(catalogs, key=lambda c: c.series["scheduled_start"]):
        for tid, name in c.teams.items():
            if name and name not in names[tid]:
                names[tid].append(name)
            series_count[tid] += 1
            if c.series["event"] and c.series["event"] not in events[tid]:
                events[tid].append(c.series["event"])
        for pid, (name, tid) in c.players.items():
            last_player[pid] = (c.series["scheduled_start"], name, tid)
    teams = [{
        "team_id": tid, "name": ns[-1] if ns else tid, "other_names": "; ".join(ns[:-1]),
        "series_count": series_count[tid], "events": "; ".join(events[tid]),
    } for tid, ns in names.items()]
    latest_name = {t["team_id"]: t["name"] for t in teams}
    players = [{
        "player_id": pid, "name": name, "latest_team_id": tid, "latest_team_name": latest_name.get(tid, ""),
    } for pid, (_, name, tid) in last_player.items()]
    return teams, players, [c.series for c in catalogs]
