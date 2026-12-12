"""Result cache: in-memory plus on-disk JSON under .cache/results (git-ignored).

Keys include the store's build timestamp and ANALYSIS_VERSION, so a rebuild or a change to the analysis code
invalidates every cached result. Bump ANALYSIS_VERSION whenever an analysis changes its output."""
from __future__ import annotations

import hashlib
import threading
from typing import Any, Callable

import orjson

from sightline import config
from sightline.analysis import store

ANALYSIS_VERSION = 18

_mem: dict[str, Any] = {}
_lock = threading.Lock()
_inflight: dict[str, threading.Event] = {}


def _build_stamp() -> str:
    try:
        return str(store.scalar("SELECT value FROM build_info WHERE key = 'built_at'"))
    except Exception:
        return "unknown"


def cached(name: str, params: dict, fn: Callable[[], Any]) -> Any:
    raw = orjson.dumps({"n": name, "p": params, "b": _build_stamp(), "v": ANALYSIS_VERSION}, option=orjson.OPT_SORT_KEYS)
    key = hashlib.sha1(raw).hexdigest()
    if key in _mem:
        return _mem[key]
    path = config.CACHE_DIR / "results" / f"{name}-{key}.json"
    if path.exists():
        val = orjson.loads(path.read_bytes())
        _mem[key] = val
        return val
    # Coalesce concurrent identical requests (e.g. the UI asking twice while the first is computing).
    with _lock:
        ev = _inflight.get(key)
        owner = ev is None
        if owner:
            ev = _inflight[key] = threading.Event()
    if not owner:
        ev.wait(timeout=120)
        if key in _mem:
            return _mem[key]
    try:
        val = orjson.loads(orjson.dumps(fn(), option=orjson.OPT_SERIALIZE_NUMPY | orjson.OPT_NON_STR_KEYS))
        _mem[key] = val
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(orjson.dumps(val))
        return val
    finally:
        if owner:
            with _lock:
                _inflight.pop(key, None)
            ev.set()


def clear() -> None:
    _mem.clear()
