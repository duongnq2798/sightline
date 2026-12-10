"""Paths and settings. The licensed GRID data is never stored inside the project repository."""
from __future__ import annotations

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# The official data repository is cloned next to the project, never inside it (Data License §3a).
DATA_DIR = Path(os.environ.get("STL_DATA_DIR", PROJECT_ROOT.parent / "stl-hackathon-2026-grid-starter")).resolve()

# Derived caches. Git-ignored, because they contain derived data that must not be redistributed.
CACHE_DIR = Path(os.environ.get("SIGHTLINE_CACHE_DIR", PROJECT_ROOT / ".cache")).resolve()
DB_PATH = CACHE_DIR / "sightline.sqlite"

# Cloud9 team IDs in the GRID data (meta/teams.csv, title=val).
CLOUD9_TEAMS = {"79": "Cloud9", "3429": "Cloud9 GC"}


def require_data_dir() -> Path:
    if not (DATA_DIR / "val" / "series.csv").exists():
        raise SystemExit(
            f"GRID data not found at {DATA_DIR}.\n"
            "Clone https://github.com/cloud9esports/stl-hackathon-2026-grid-starter next to this project, "
            "or set STL_DATA_DIR to its path."
        )
    return DATA_DIR
