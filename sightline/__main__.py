"""Command line entry point.

    python -m sightline build    # build the local analysis store from the official GRID data repo
    python -m sightline build --feeds <folder>   # ...or from your own GRID series files
    python -m sightline serve    # start the app at http://127.0.0.1:8765
    python -m sightline warm     # precompute map floor plans and Cloud9-relevant findings (optional, makes the first clicks instant)
    python -m sightline check    # verify setup (data repo found, store built and consistent, no data staged in git)
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from sightline import config


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(prog="sightline")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="build the analysis store")
    b.add_argument("--limit", type=int)
    b.add_argument("--workers", type=int)
    b.add_argument("--feeds", type=Path, help="a folder of your own GRID series files (.jsonl, .jsonl.zst, .jsonl.gz, .zip)")
    s = sub.add_parser("serve", help="run the web app")
    s.add_argument("--host", default="127.0.0.1")
    s.add_argument("--port", type=int, default=8765)
    w = sub.add_parser("warm", help="precompute floor plans and findings for Cloud9 and its opponents")
    w.add_argument("--opponents", type=int, default=8, help="how many of Cloud9's most-played opponents to warm")
    sub.add_parser("check", help="check the setup")
    a = ap.parse_args(argv)

    if a.cmd == "build":
        from sightline.ingest.build import build
        build(limit=a.limit, workers=a.workers, feeds=a.feeds)
    elif a.cmd == "serve":
        import uvicorn
        uvicorn.run("sightline.api.app:app", host=a.host, port=a.port, log_level="info")
    elif a.cmd == "warm":
        warm(a.opponents)
    elif a.cmd == "check":
        ok = True
        print(f"data dir : {config.DATA_DIR} {'OK' if (config.DATA_DIR / 'val' / 'series.csv').exists() else 'MISSING'}")
        print(f"store    : {config.DB_PATH} {'OK' if config.DB_PATH.exists() else 'not built (run: python -m sightline build)'}")
        if config.DB_PATH.exists():
            import sqlite3

            from sightline.ingest.integrity import check_store

            db = sqlite3.connect(f"file:{config.DB_PATH}?mode=ro", uri=True)
            for name, bad in check_store(db):
                print(f"  {'OK  ' if bad == 0 else 'FAIL'} {name}{'' if bad == 0 else f' ({bad} violations)'}")
                ok = ok and bad == 0
            db.close()
        try:
            staged = subprocess.run(["git", "ls-files"], capture_output=True, text=True, cwd=config.PROJECT_ROOT).stdout.splitlines()
            bad = licensed_paths(staged)
            print(f"git      : {'OK, no licensed data tracked' if not bad else 'DATA FILES TRACKED: ' + ', '.join(bad)}")
            ok = ok and not bad
        except FileNotFoundError:
            print("git      : not available")
        sys.exit(0 if ok else 1)


# Tracked paths that would redistribute the licensed data or something derived from it (AGENTS.md).
DATA_SUFFIXES = (".zst", ".jsonl", ".sqlite", ".parquet", ".duckdb")
DATA_DIRS = (
    ".cache/",                   # the analysis store and the result cache
    ".idea/httpRequests/",       # PyCharm HTTP Client response logs: API output
    "video/public/captures/",    # app captures showing counted rounds
    "video/public/audio/",
    "video/out/",
)
DATA_REPO = "stl-hackathon-2026-grid-starter"


def licensed_paths(files: list[str]) -> list[str]:
    """The git-tracked paths in ``files`` that hold licensed data or output derived from it."""
    bad = []
    for f in files:
        p = f.replace("\\", "/")
        if p.endswith(DATA_SUFFIXES) or p.startswith(DATA_DIRS) or DATA_REPO in p:
            bad.append(f)
    return bad


def warm(n_opponents: int) -> None:
    import time

    from sightline.api import app as api

    t0 = time.time()
    m = api.meta()
    for row in m["maps"]:
        api.map_geometry(row["map"])
        print(f"  floor plan  {row['map']:<10} {time.time() - t0:6.1f}s", flush=True)
    teams = [(c["team_id"], True) for c in m["cloud9"]]
    seen = {t for t, _ in teams}
    for o in m["cloud9_opponents"]:
        if o["team_id"] not in seen and len(teams) < len(m["cloud9"]) + n_opponents:
            teams.append((o["team_id"], False))
            seen.add(o["team_id"])
    for team_id, self_scout in teams:
        ov = api.team_overview(team_id)
        for mp in ov["maps"][:3]:
            api.get_findings(team=team_id, map=mp["map"], self_scout=self_scout)
            print(f"  findings    {ov['team']['name'][:18]:<18} {mp['map']:<10} {time.time() - t0:6.1f}s", flush=True)
    print(f"warm: done in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
