"""Post-build enrichment: denormalize the map name onto the large tables and add the composite indexes
that league-baseline queries need. Idempotent; runs at the end of ``build`` and can also be run alone:

    python -m sightline.ingest.enrich
"""
from __future__ import annotations

import sqlite3
import time

from sightline import config

TABLES = ("casts", "round_players", "samples", "kills", "rounds")

INDEXES = [
    "CREATE INDEX IF NOT EXISTS ix_casts_map_side_ability ON casts(map, side, ability)",
    "CREATE INDEX IF NOT EXISTS ix_casts_team_game ON casts(team_id, game_id)",
    "CREATE INDEX IF NOT EXISTS ix_rp_map_side_agent ON round_players(map, side, agent)",
    "CREATE INDEX IF NOT EXISTS ix_rp_map_side_weapon ON round_players(map, side, weapon)",
    "CREATE INDEX IF NOT EXISTS ix_rp_team_game ON round_players(team_id, game_id)",
    "CREATE INDEX IF NOT EXISTS ix_samples_key ON samples(game_id, round_no, player_id)",
    "CREATE INDEX IF NOT EXISTS ix_samples_team_game ON samples(team_id, game_id)",
    "CREATE INDEX IF NOT EXISTS ix_samples_map ON samples(map)",
    "CREATE INDEX IF NOT EXISTS ix_kills_team ON kills(killer_team, game_id)",
    "CREATE INDEX IF NOT EXISTS ix_kills_victim_team ON kills(victim_team, game_id)",
    "CREATE INDEX IF NOT EXISTS ix_rounds_map ON rounds(map)",
]


def enrich(db_path=None) -> None:
    db = sqlite3.connect(db_path or config.DB_PATH)
    t = time.time()
    for table in TABLES:
        cols = {r[1] for r in db.execute(f"PRAGMA table_info({table})")}
        if "map" not in cols:
            db.execute(f"ALTER TABLE {table} ADD COLUMN map TEXT")
        db.execute(f"UPDATE {table} SET map = (SELECT g.map FROM games g WHERE g.game_id = {table}.game_id) WHERE map IS NULL")
        db.commit()
    for ix in INDEXES:
        db.execute(ix)
    db.execute("ANALYZE")
    db.commit()
    db.close()
    print(f"Enriched {db_path or config.DB_PATH} in {time.time() - t:.0f}s")


if __name__ == "__main__":
    enrich()
