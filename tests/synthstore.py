"""A tiny analysis store built row by row for tests.

It uses the real schema (``sightline.ingest.build.SCHEMA``) and the real post-build ``enrich`` step, written to
pytest's temporary directory. Every ID, name and coordinate is invented: no GRID data is read or embedded, and
the real store under ``.cache/`` is never opened.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

from sightline import config
from sightline.analysis import attack, duels, maps, operator, setups, store
from sightline.ingest.build import INDEXES, SCHEMA
from sightline.ingest.enrich import enrich


def _clear_caches() -> None:
    maps.clear_caches()
    setups._ability_casts.cache_clear()
    setups._agent_round_counts.cache_clear()
    setups.league_spots.cache_clear()
    attack._league_rounds.cache_clear()
    operator.league_team_medians.cache_clear()
    operator.league_op_counts.cache_clear()
    duels.clear_caches()


class SynthStore:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.db = sqlite3.connect(path)
        self.db.executescript(SCHEMA + INDEXES)

    def _ins(self, table: str, **row) -> None:
        cols = ",".join(row)
        self.db.execute(f"INSERT INTO {table} ({cols}) VALUES ({','.join('?' * len(row))})", list(row.values()))

    def game(self, game_id: str, map_name: str, team1: str, team2: str, started_at: str = "2025-01-01T00:00:00Z",
             valid: int = 1, low_rate: int = 0) -> None:
        sid = f"series-{game_id}"
        self._ins("series", series_id=sid, event="Test Cup", stage="Groups", scheduled_start=started_at, teams=f"{team1},{team2}")
        self._ins("games", series_id=sid, game_id=game_id, game_number=1, map=map_name, patch="0", started_at=started_at,
                  winner_team_id=team1, team1_id=team1, team1_name=f"{team1} name", team2_id=team2, team2_name=f"{team2} name",
                  session=1, valid=valid, low_rate=low_rate)
        for t in (team1, team2):
            self.db.execute("INSERT OR IGNORE INTO teams (team_id, name) VALUES (?, ?)", (t, f"{t} name"))

    def round(self, game_id: str, round_no: int, att: str, dfn: str, winner: str, *, att_loadout: int = 20000,
              def_loadout: int = 20000, plant: tuple[float, float, float] | None = None) -> None:
        px, py, pt = plant if plant else (None, None, None)
        self._ins("rounds", series_id=f"series-{game_id}", game_id=game_id, round_no=round_no, att_team=att, def_team=dfn,
                  winner=winner, win_type="elimination", att_loadout=att_loadout, def_loadout=def_loadout,
                  plant_x=px, plant_y=py, plant_t=pt)

    def player(self, game_id: str, round_no: int, player_id: str, team_id: str, side: str, *, agent: str = "testagent",
               weapon: str = "vandal", spawn: tuple[float, float] | None = None, death_t: float | None = None,
               op_pickup_t: float | None = None) -> None:
        self.db.execute("INSERT OR IGNORE INTO players (player_id, name) VALUES (?, ?)", (player_id, f"{player_id} name"))
        sx, sy = spawn if spawn else (None, None)
        self._ins("round_players", series_id=f"series-{game_id}", game_id=game_id, round_no=round_no, player_id=player_id,
                  team_id=team_id, side=side, agent=agent, weapon=weapon, loadout=4000, spawn_x=sx, spawn_y=sy,
                  death_t=death_t, op_pickup_t=op_pickup_t)

    def sample(self, game_id: str, round_no: int, player_id: str, team_id: str, side: str, t: float, x: float, y: float,
               src: str = "damage_dealt") -> None:
        self._ins("samples", series_id=f"series-{game_id}", game_id=game_id, round_no=round_no, player_id=player_id,
                  team_id=team_id, side=side, t=t, x=x, y=y, src=src)

    def cast(self, game_id: str, round_no: int, player_id: str, team_id: str, side: str, ability: str, t: float,
             x: float, y: float, *, view: tuple[float, float] = (1.0, 0.0), agent: str = "testagent") -> None:
        self._ins("casts", event_id=f"c-{game_id}-{round_no}-{player_id}-{t}", series_id=f"series-{game_id}", game_id=game_id,
                  round_no=round_no, player_id=player_id, team_id=team_id, side=side, agent=agent, ability=ability,
                  slot="ABILITY_1", t=t, x=x, y=y, z=0.0, view_x=view[0], view_y=view[1], view_z=0.0,
                  quality="precise", sample_dt_ms=0, precise=1)

    def kill(self, game_id: str, round_no: int, t: float, killer: str, killer_team: str, victim: str, victim_team: str,
             *, weapon: str = "vandal", killer_xy=(0.0, 0.0), victim_xy=(100.0, 0.0), opening: int = 0) -> None:
        self._ins("kills", series_id=f"series-{game_id}", game_id=game_id, round_no=round_no, t=t, killer_id=killer,
                  killer_team=killer_team, victim_id=victim, victim_team=victim_team, weapon=weapon,
                  killer_x=killer_xy[0], killer_y=killer_xy[1], victim_x=victim_xy[0], victim_y=victim_xy[1], opening=opening)

    def finish(self) -> None:
        self.db.commit()
        self.db.close()
        enrich(self.path)


@pytest.fixture
def synth_store(tmp_path, monkeypatch):
    """Point the analysis store at a fresh synthetic database; call ``.finish()`` before analysing."""
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "synthetic.sqlite")
    store.reset()
    _clear_caches()
    s = SynthStore(config.DB_PATH)
    yield s
    store.reset()
    _clear_caches()
