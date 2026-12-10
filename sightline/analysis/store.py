"""Read-only access to the local analysis store built by ``sightline.ingest.build``."""
from __future__ import annotations

import sqlite3
import threading
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

from sightline import config

_local = threading.local()


def db_path() -> Path:
    return config.DB_PATH


def connect() -> sqlite3.Connection:
    """One read-only connection per thread (FastAPI runs sync endpoints in a thread pool)."""
    conn = getattr(_local, "conn", None)
    if conn is None or getattr(_local, "path", None) != str(db_path()):
        p = db_path()
        if not p.exists():
            raise FileNotFoundError(f"Analysis store not found at {p}. Run: python -m sightline.ingest.build")
        conn = sqlite3.connect(f"file:{p.as_posix()}?mode=ro", uri=True, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        _local.conn, _local.path = conn, str(p)
    return conn


def reset() -> None:
    conn = getattr(_local, "conn", None)
    if conn is not None:
        conn.close()
    _local.conn = None


def rows(sql: str, params: tuple | list = ()) -> list[dict[str, Any]]:
    return [dict(r) for r in connect().execute(sql, params).fetchall()]


def one(sql: str, params: tuple | list = ()) -> dict[str, Any] | None:
    r = connect().execute(sql, params).fetchone()
    return dict(r) if r else None


def scalar(sql: str, params: tuple | list = ()):
    r = connect().execute(sql, params).fetchone()
    return r[0] if r else None


@contextmanager
def cursor() -> Iterator[sqlite3.Cursor]:
    cur = connect().cursor()
    try:
        yield cur
    finally:
        cur.close()
