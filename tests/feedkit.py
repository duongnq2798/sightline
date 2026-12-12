"""Build small synthetic GRID VALORANT feeds for tests.

The shapes follow the official GRID series-event format (envelopes with ``occurredAt`` and a list of
``events``; ``actor``/``target`` with ``state``; full ``seriesState`` on freeze-end and plant events),
trimmed to the fields Sightline reads. Every ID, name and coordinate here is invented: no licensed
GRID data is copied into the repository.
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

try:
    from compression import zstd as _zstd  # Python 3.14+
except ImportError:  # pragma: no cover
    import zstandard as _zstd  # type: ignore[no-redef]

BASE = datetime(2025, 3, 1, 12, 0, 0, tzinfo=timezone.utc)


def iso(seconds: float) -> str:
    return (BASE + timedelta(seconds=seconds)).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def write_jsonl_zst(path: Path, rows: list[dict]) -> Path:
    with _zstd.open(path, "wt", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    return path


def player(pid: str, agent: str | None, *, x: float, y: float, loadout: int = 3900,
           items: tuple[str, ...] = ("melee", "classic", "vandal"), alive: bool = True) -> dict:
    p: dict[str, Any] = {
        "id": pid,
        "loadoutValue": loadout,
        "inventory": {"items": [{"id": i} for i in items]},
        "position": {"x": x, "y": y},
        "alive": alive,
    }
    if agent:
        p["character"] = {"id": agent, "name": agent}
    return p


def team(tid: str, side: str, players: list[dict]) -> dict:
    return {"id": tid, "side": side, "players": players}


def series_state(game_id: str, teams: list[dict]) -> dict:
    return {"id": "S", "games": [{"id": game_id, "teams": teams}]}


def _actor_player(pid: str, tid: str, side: str, pos: tuple[float, float] | None) -> dict:
    game: dict[str, Any] = {"id": pid}
    if pos is not None:
        game["position"] = {"x": pos[0], "y": pos[1]}
    return {"type": "player", "id": pid, "state": {"id": pid, "teamId": tid, "side": side, "game": game}}


class Feed:
    """Collects envelopes; ``at(t)`` sets the wall clock in seconds from an arbitrary base."""

    def __init__(self, series_id: str = "S") -> None:
        self.series_id = series_id
        self.envelopes: list[dict] = []
        self.now = 0.0
        self._n = 0

    def at(self, seconds: float) -> "Feed":
        self.now = seconds
        return self

    def emit(self, *events: dict) -> "Feed":
        self._n += 1
        self.envelopes.append({
            "id": f"env-{self._n}", "occurredAt": iso(self.now), "seriesId": self.series_id, "sequenceNumber": self._n,
            "events": [{"id": e.pop("_id", f"ev-{self._n}-{i}"), **e} for i, e in enumerate(events)],
        })
        return self

    def write(self, path: Path) -> Path:
        return write_jsonl_zst(path, self.envelopes)

    # --- event constructors -------------------------------------------------------------------
    @staticmethod
    def started_feed() -> dict:
        return {"type": "grid-started-feed", "actor": {"type": "grid", "id": "GRID"}, "target": {"type": "feed", "id": "f"}}

    @staticmethod
    def started_game(game_id: str) -> dict:
        return {"type": "series-started-game", "actor": {"type": "series", "id": "S"}, "target": {"type": "game", "id": game_id}}

    @staticmethod
    def ended_game(game_id: str) -> dict:
        return {"type": "series-ended-game", "actor": {"type": "series", "id": "S"}, "target": {"type": "game", "id": game_id}}

    @staticmethod
    def started_round(no: int, *, with_sequence: bool = True, game_id: str | None = None,
                      teams: list[dict] | None = None) -> dict:
        """Round start. With ``teams`` it carries the full state, whose positions are the spawn points."""
        state = {"id": f"round-{no}", "sequenceNumber": no} if with_sequence else {"id": f"round-{no}"}
        e: dict[str, Any] = {"type": "game-started-round", "actor": {"type": "game", "id": "g"},
                             "target": {"type": "round", "id": f"round-{no}", "state": state}}
        if teams is not None:
            e["includesFullState"] = True
            e["seriesState"] = series_state(game_id or "G1", teams)
        return e

    @staticmethod
    def freeze_end(game_id: str, teams: list[dict], *, full_state: bool = True) -> dict:
        e: dict[str, Any] = {"type": "round-ended-freezetime", "includesFullState": full_state,
                             "actor": {"type": "round", "id": "round"}, "target": {"type": "freezetime", "id": "ft"}}
        if full_state:
            e["seriesState"] = series_state(game_id, teams)
        return e

    @staticmethod
    def ability(event_id: str, pid: str, tid: str, side: str, ability: str,
                pos: tuple[float, float] | None) -> dict:
        return {"_id": event_id, "type": "player-used-ability", "actor": _actor_player(pid, tid, side, pos),
                "target": {"type": "ability", "id": ability}}

    @staticmethod
    def kill(killer: tuple[str, str, str], kpos: tuple[float, float] | None,
             victim: tuple[str, str, str], vpos: tuple[float, float] | None, weapon: str | None) -> dict:
        actor = _actor_player(*killer, kpos)
        if weapon:
            actor["stateDelta"] = {"id": killer[0], "game": {"id": killer[0], "weaponKills": {weapon: 1}}}
        return {"type": "player-killed-player", "actor": actor, "target": _actor_player(*victim, vpos)}

    @staticmethod
    def damage(attacker: tuple[str, str, str], apos, victim: tuple[str, str, str], vpos) -> dict:
        return {"type": "player-damaged-player", "actor": _actor_player(*attacker, apos),
                "target": _actor_player(*victim, vpos)}

    @staticmethod
    def pickup(who: tuple[str, str, str], pos, item: str) -> dict:
        return {"type": "player-pickedUp-item", "actor": _actor_player(*who, pos), "target": {"type": "item", "id": item}}

    @staticmethod
    def plant(who: tuple[str, str, str], pos, game_id: str | None = None, teams: list[dict] | None = None) -> dict:
        e: dict[str, Any] = {"type": "player-completed-plantBomb", "actor": _actor_player(*who, pos),
                             "target": {"type": "bomb", "id": "spike"}, "includesFullState": teams is not None}
        if teams is not None:
            e["seriesState"] = series_state(game_id or "", teams)
        return e

    @staticmethod
    def team_won(tid: str) -> dict:
        return {"type": "team-won-round", "actor": {"type": "team", "id": tid}, "target": {"type": "round", "id": "r"}}

    @staticmethod
    def ended_round(no: int, results: dict[str, tuple[bool, str]]) -> dict:
        """results: team_id -> (won, winType)."""
        teams = [{"id": tid, "won": won, "winType": wt} for tid, (won, wt) in results.items()]
        return {"type": "game-ended-round", "actor": {"type": "game", "id": "g"},
                "target": {"type": "round", "id": f"round-{no}", "state": {"id": f"round-{no}", "teams": teams}}}


def supplement_row(event_id: str, *, quality: str = "interpolated", before_ms: int | None = -100,
                   after_ms: int | None = 100, in_grid: bool = True, interpolated: bool = True,
                   pos=(100.0, 200.0, 50.0), view=(1.0, 0.0, 0.0), slot: str = "ABILITY_1") -> dict:
    def frame(offset, dx):
        return {"offset_ms": offset, "position": {"x": pos[0] + dx, "y": pos[1], "z": pos[2]},
                "view": {"x": view[0], "y": view[1], "z": view[2]}}

    r: dict[str, Any] = {"grid_event_id": event_id, "in_grid": in_grid, "quality": quality, "slot": slot,
                         "frame_before": frame(before_ms, -10.0) if before_ms is not None else None,
                         "frame_after": frame(after_ms, +10.0) if after_ms is not None else None}
    if interpolated:
        r["interpolated"] = {"position": {"x": pos[0], "y": pos[1], "z": pos[2]},
                             "view": {"x": view[0], "y": view[1], "z": view[2]}}
    return r


def game_state(game_id: str, number: int, map_name: str, winner: str, *, teams=(("T1", "Team One"), ("T2", "Team Two")),
               score=(13, 9), players=(("a1", "a2"), ("d1", "d2")), patch: str = "10.04") -> dict:
    """A game as it appears in a full seriesState at the end of the series."""
    sides = ("attacker", "defender")
    return {
        "id": game_id, "sequenceNumber": number, "map": {"name": map_name}, "titleVersion": {"name": patch},
        "startedAt": iso(number * 3600), "finished": True,
        "teams": [{"id": tid, "name": name, "side": sides[i], "score": score[0] if tid == winner else score[1],
                   "won": tid == winner, "players": [{"id": p, "name": p.upper()} for p in players[i]]}
                  for i, (tid, name) in enumerate(teams)],
    }


def final_state(games: list[dict], *, valid: bool = True, title: str = "val",
                teams=(("T1", "Team One"), ("T2", "Team Two"))) -> dict:
    """series-ended-game carrying the full state that lists the games actually played."""
    return {"type": "series-ended-game", "includesFullState": True,
            "actor": {"type": "series", "id": "S"}, "target": {"type": "game", "id": games[-1]["id"] if games else ""},
            "seriesState": {"id": "S", "title": {"nameShortened": title}, "valid": valid,
                            "startedAt": iso(0), "teams": [{"id": t, "name": n} for t, n in teams], "games": games}}


def tournament(name: str) -> dict:
    return {"type": "tournament-started-series", "actor": {"type": "tournament", "id": "TR", "state": {"id": "TR", "name": name}},
            "target": {"type": "series", "id": "S"}}


def rolled_back_game(game_id: str) -> dict:
    return {"type": "series-!started-game", "actor": {"type": "series", "id": "S"}, "target": {"type": "game", "id": game_id}}
