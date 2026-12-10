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

# The "home" teams: Sightline self-scouts these and lists their most frequent opponents first.
# Default: Cloud9's team IDs in the GRID data (meta/teams.csv, title=val). Another team sets
#   SIGHTLINE_HOME_TEAMS="<team id>=<name>,<team id>=<name>"   and optionally   SIGHTLINE_HOME_LABEL="<short name>"
DEFAULT_HOME_TEAMS = {"79": "Cloud9", "3429": "Cloud9 GC"}


def parse_home_teams(raw: str | None) -> dict[str, str]:
    if not raw or not raw.strip():
        return dict(DEFAULT_HOME_TEAMS)
    out: dict[str, str] = {}
    for part in raw.split(","):
        tid, _, name = part.partition("=")
        if tid.strip():
            out[tid.strip()] = name.strip() or tid.strip()
    return out or dict(DEFAULT_HOME_TEAMS)


HOME_TEAMS = parse_home_teams(os.environ.get("SIGHTLINE_HOME_TEAMS"))
HOME_LABEL = os.environ.get("SIGHTLINE_HOME_LABEL") or (
    "Cloud9" if HOME_TEAMS == DEFAULT_HOME_TEAMS else next(iter(HOME_TEAMS.values())))
CLOUD9_TEAMS = HOME_TEAMS  # older name, kept for the API fields is_cloud9 / cloud9 / cloud9_opponents


def require_data_dir() -> Path:
    if not (DATA_DIR / "val" / "series.csv").exists():
        raise SystemExit(
            f"GRID data not found at {DATA_DIR}.\n"
            "Clone https://github.com/cloud9esports/stl-hackathon-2026-grid-starter next to this project, "
            "or set STL_DATA_DIR to its path."
        )
    return DATA_DIR
