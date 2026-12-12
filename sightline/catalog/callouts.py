"""Published map callouts: names and world positions, used only to put place names on counted positions.

``callouts.json`` was built once from valorant-api.com /v1/maps (fetched 2026-12-12; an unofficial community API,
not Riot). It holds each callout's super-region ("A", "B", "Mid", "Attacker Side", …), region ("Lobby", "Site",
"Spawn", …) and its world x/y in centimetres, the same frame as GRID positions. No images, no other fields.
Nothing here is match data, and no count depends on it: only the place words in finding text and on the map."""
from __future__ import annotations

import functools
import json
from pathlib import Path

PATH = Path(__file__).with_name("callouts.json")


@functools.lru_cache(maxsize=1)
def _doc() -> dict:
    return json.loads(PATH.read_text(encoding="utf-8"))


def source() -> str:
    return _doc()["source"]


def for_map(map_name: str) -> list[dict]:
    """Callouts for a map (``[]`` if the table does not cover it)."""
    return _doc()["maps"].get(map_name.lower(), [])


def name(c: dict) -> str:
    """Display name: "A Lobby", "Mid Courtyard", "B site", "attacker spawn", "Bridge (attacker side)"."""
    sup, reg = c["super_region"], c["region"]
    if reg == "Site":
        return f"{sup} site"
    if sup in ("Attacker Side", "Defender Side"):
        side = sup.split()[0].lower()
        return f"{side} spawn" if reg == "Spawn" else f"{reg} ({side} side)"
    return f"{sup} {reg}"
