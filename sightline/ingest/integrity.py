"""Invariants the built store must satisfy. Run by ``python -m sightline check`` and by the build tests.

Each check counts violations; zero means the check holds. They catch parser mistakes that synthetic
fixtures can miss, such as a replayed round counted twice or a benched player counted as playing.
"""
from __future__ import annotations

import sqlite3

CHECKS: list[tuple[str, str]] = [
    ("one row per player per round",
     "SELECT count(*) FROM (SELECT 1 FROM round_players GROUP BY game_id, round_no, player_id HAVING count(*) > 1)"),
    ("at most ten players per round",
     "SELECT count(*) FROM (SELECT 1 FROM round_players GROUP BY game_id, round_no HAVING count(*) > 10)"),
    ("at most five players per team per round",
     "SELECT count(*) FROM (SELECT 1 FROM round_players GROUP BY game_id, round_no, team_id HAVING count(*) > 5)"),
    ("every round has its players",
     "SELECT count(*) FROM rounds r WHERE NOT EXISTS "
     "(SELECT 1 FROM round_players p WHERE p.game_id = r.game_id AND p.round_no = r.round_no)"),
    ("no ability cast stored twice",
     "SELECT count(*) FROM (SELECT 1 FROM casts GROUP BY event_id HAVING count(*) > 1)"),
    ("at most one opening kill per round",
     "SELECT count(*) FROM (SELECT 1 FROM kills WHERE opening = 1 GROUP BY game_id, round_no HAVING count(*) > 1)"),
    ("every kill belongs to a stored round",
     "SELECT count(*) FROM kills k WHERE NOT EXISTS "
     "(SELECT 1 FROM rounds r WHERE r.game_id = k.game_id AND r.round_no = k.round_no)"),
    ("attacker and defender are different teams",
     "SELECT count(*) FROM rounds WHERE att_team = def_team"),
    ("the winner played the round",
     "SELECT count(*) FROM rounds WHERE winner NOT IN (att_team, def_team)"),
]


def check_store(db: sqlite3.Connection) -> list[tuple[str, int]]:
    """Return (check name, number of violations) for every invariant."""
    return [(name, db.execute(sql).fetchone()[0]) for name, sql in CHECKS]
