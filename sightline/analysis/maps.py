"""Data-derived map geometry.

No Riot artwork is used. A map's floor plan is reconstructed from where players were recorded standing
across every professional game on that map (event positions, kills, casts and round-start snapshots).
Spawns and bomb sites are derived in the same way:

* spawns: median round-start position of attackers and of defenders
* bomb sites: DBSCAN clusters of plant locations, ordered by how often each site is planted

Names come from outside the match data: each plant cluster takes the letter of the nearest published "Site"
callout, and positions are described by the nearest callout (``sightline/catalog/callouts.py``).
"""
from __future__ import annotations

import base64
import functools
import math

import numpy as np
from sklearn.cluster import DBSCAN

from sightline.analysis import store
from sightline.catalog import callouts

GRID_MAX = 320  # cells along the longer axis


def _points(map_name: str) -> np.ndarray:
    """Every recorded position on the map: event positions, casts, and each player's round-start position.

    Few events happen in a spawn room, so without the round-start positions the spawn rooms (where the
    spawn markers sit) are not drawn as floor."""
    sql = """
      SELECT x, y FROM samples WHERE map = ?
      UNION ALL
      SELECT x, y FROM casts WHERE map = ?
      UNION ALL
      SELECT spawn_x, spawn_y FROM round_players WHERE map = ? AND spawn_x IS NOT NULL AND spawn_y IS NOT NULL
    """
    cur = store.connect().execute(sql, (map_name, map_name, map_name))
    arr = np.array(cur.fetchall(), dtype=np.float64)
    return arr.reshape(-1, 2)


def _blur(a: np.ndarray, passes: int = 2) -> np.ndarray:
    out = a
    for _ in range(passes):
        p = np.pad(out, 1, mode="edge")
        out = (p[:-2, :-2] + p[:-2, 1:-1] + p[:-2, 2:] + p[1:-1, :-2] + p[1:-1, 1:-1] + p[1:-1, 2:]
               + p[2:, :-2] + p[2:, 1:-1] + p[2:, 2:]) / 9.0
    return out


def _main_area(pts: np.ndarray, bins: int = 96, keep_share: float = 0.02) -> np.ndarray:
    """Drop positions in small disconnected regions (spectator or out-of-map positions) so they cannot stretch the frame."""
    from scipy import ndimage

    lo, hi = np.percentile(pts, 0.05, axis=0), np.percentile(pts, 99.95, axis=0)
    pts = pts[np.all((pts >= lo) & (pts <= hi), axis=1)]
    span = np.maximum(hi - lo, 1.0)
    ix = np.minimum(((pts - lo) / span * bins).astype(int), bins - 1)
    hist = np.zeros((bins, bins), dtype=np.int64)
    np.add.at(hist, (ix[:, 0], ix[:, 1]), 1)
    occ = ndimage.binary_dilation(hist >= max(3, 1e-4 * len(pts)), iterations=1)
    labels, n = ndimage.label(occ)
    if n <= 1:
        return pts
    counts = ndimage.sum(hist, labels, index=np.arange(1, n + 1))
    keep = np.zeros(n + 1, dtype=bool)
    keep[1:] = counts >= keep_share * len(pts)
    mask = keep[labels[ix[:, 0], ix[:, 1]]]
    return pts[mask] if mask.sum() > 0.5 * len(pts) else pts


def to_cell(geom: dict, x: float, y: float) -> tuple[float, float]:
    """World position (cm) -> (column, row) in ``raster``'s grid, in the game minimap's orientation.

    The minimap puts world +y to the right and world +x up (valorant-api.com /v1/maps: u = y * xMultiplier + …,
    v = x * yMultiplier + …, with xMultiplier > 0 and yMultiplier < 0 on every map). So the column grows with y
    and the row grows as x falls. ``web/src/components/MapView.tsx`` ``makeProject`` is the same formula."""
    return (y - geom["origin"]["y"]) / geom["cell_cm"], (geom["origin"]["x"] - x) / geom["cell_cm"]


ANCHOR_MARGIN_CM = 800  # room around a spawn or site circle for its marker and label


def _anchors(map_name: str) -> list[tuple[np.ndarray, float]]:
    """(world position, half-extent to keep in frame) for both median spawns and every plant site."""
    out = [(np.array([s["x"], s["y"]]), ANCHOR_MARGIN_CM) for s in spawns(map_name).values()]
    out += [(np.array([s["x"], s["y"]]), s["radius"] + ANCHOR_MARGIN_CM) for s in sites(map_name)]
    return out


@functools.lru_cache(maxsize=32)
def raster(map_name: str) -> dict:
    pts = _points(map_name)
    if len(pts) < 500:
        raise LookupError(f"Not enough position data to draw {map_name!r} ({len(pts)} points)")
    pts = _main_area(pts)
    lo = np.percentile(pts, 0.05, axis=0)
    hi = np.percentile(pts, 99.95, axis=0)
    # The percentile trim drops stray positions, but it can also cut off a spawn room (few positions are
    # recorded there): on Ascent both median spawns fell outside the frame. The frame always contains both
    # median spawns and every plant site's circle, each with a margin, so their markers are never clipped.
    for c, extra in _anchors(map_name):
        lo = np.minimum(lo, c - extra)
        hi = np.maximum(hi, c + extra)
    span = hi - lo
    lo, hi = lo - span * 0.04, hi + span * 0.04
    span = hi - lo
    cell = float(max(span) / GRID_MAX)
    # Minimap orientation (see ``to_cell``): columns run along world y, rows along world x, row 0 = max x.
    w, h = int(math.ceil(span[1] / cell)), int(math.ceil(span[0] / cell))
    hist, _, _ = np.histogram2d(pts[:, 0], pts[:, 1], bins=[h, w], range=[[lo[0], lo[0] + h * cell], [lo[1], lo[1] + w * cell]])
    hist = hist[::-1, :]
    occ = _blur((hist > 0).astype(np.float64), passes=2)
    dens = np.log1p(_blur(hist, passes=1))
    dens = dens / (np.percentile(dens[dens > 0], 99) if np.any(dens > 0) else 1.0)
    # Walkable floor = cells that are occupied or surrounded by occupied cells.
    floor = np.clip(occ * 1.6, 0, 1)
    img = np.clip(0.55 * floor + 0.45 * np.clip(dens, 0, 1) * (floor > 0.2), 0, 1)
    u8 = (img * 255).astype(np.uint8)
    return {
        "map": map_name,
        "width": w,
        "height": h,
        "cell_cm": cell,
        "orientation": "minimap",  # screen-right = +world y, screen-down = -world x
        "origin": {"x": float(lo[0] + h * cell), "y": float(lo[1])},  # world coords of the top-left corner
        "points": int(len(pts)),
        "cells_b64": base64.b64encode(u8.tobytes()).decode("ascii"),
    }


@functools.lru_cache(maxsize=32)
def spawns(map_name: str) -> dict:
    out = {}
    for side in ("attacker", "defender"):
        r = store.rows("""
            SELECT spawn_x x, spawn_y y FROM round_players
            WHERE map = ? AND side = ? AND spawn_x IS NOT NULL""", (map_name, side))
        if r:
            a = np.array([[q["x"], q["y"]] for q in r])
            med = np.median(a, axis=0)
            out[side] = {"x": float(med[0]), "y": float(med[1]), "n": len(r)}
    return out


@functools.lru_cache(maxsize=32)
def sites(map_name: str) -> list[dict]:
    r = store.rows("""
        SELECT plant_x x, plant_y y FROM rounds WHERE map = ? AND plant_x IS NOT NULL""", (map_name,))
    if len(r) < 10:
        return []
    a = np.array([[q["x"], q["y"]] for q in r])
    labels = DBSCAN(eps=900, min_samples=max(5, len(a) // 50)).fit_predict(a)
    found = []
    for lab in sorted(set(labels) - {-1}):
        m = a[labels == lab]
        if len(m) < max(5, len(a) * 0.04):
            continue
        c = np.median(m, axis=0)
        radius = float(np.percentile(np.linalg.norm(m - c, axis=1), 90))
        found.append({"x": float(c[0]), "y": float(c[1]), "plants": int(len(m)), "radius": radius})
    found.sort(key=lambda s: -s["plants"])
    # Stable internal IDs (API keys, finding ids, cached evidence) stay S1, S2, … by plant count. The GRID data does
    # not name sites; the display letter comes from the nearest published "Site" callout (``site_letters``).
    for i, s in enumerate(found):
        s["id"] = f"S{i + 1}"
    letters = site_letters(found, callouts.for_map(map_name))
    for s in found:
        s["letter"] = letters.get(s["id"])
        s["label"] = s["letter"] or s["id"]
    return found


SITE_MATCH_CM = 2500  # a plant cluster takes a site letter only if a published "Site" callout is within 25 m


def site_letters(found: list[dict], calls: list[dict], max_cm: float = SITE_MATCH_CM) -> dict[str, str]:
    """Plant-cluster id -> site letter, from the nearest published "Site" callout within ``max_cm``.

    A cluster with no "Site" callout that close keeps its S-number. If two clusters land on the same letter,
    neither takes it: a clash means the match is not trustworthy."""
    site_calls = [c for c in calls if c["region"] == "Site"]
    picked: dict[str, str] = {}
    for s in found:
        best = min(site_calls, key=lambda c: math.hypot(c["x"] - s["x"], c["y"] - s["y"]), default=None)
        if best is not None and math.hypot(best["x"] - s["x"], best["y"] - s["y"]) <= max_cm:
            picked[s["id"]] = best["super_region"]
    counts: dict[str, int] = {}
    for v in picked.values():
        counts[v] = counts.get(v, 0) + 1
    return {k: v for k, v in picked.items() if counts[v] == 1}


def site_label(map_name: str, site_id: str | None) -> str | None:
    """Display label for a site id: its letter ("B") when matched, else the id ("S2")."""
    for s in sites(map_name):
        if s["id"] == site_id:
            return s["label"]
    return site_id


def site_phrase(map_name: str, site_id: str) -> str:
    """"B site" or, without a letter, "site S2"."""
    lab = site_label(map_name, site_id)
    return f"{lab} site" if lab != site_id else f"site {site_id}"


def nearest_site(map_name: str, x: float, y: float) -> tuple[str | None, float]:
    best, bd = None, float("inf")
    for s in sites(map_name):
        d = math.hypot(s["x"] - x, s["y"] - y)
        if d < bd:
            best, bd = s["id"], d
    return best, bd


CALLOUT_RADIUS_CM = 1000  # name a position after a callout only within 10 m of the callout's published point
ON_SITE_CM = 900  # within 9 m of a plant cluster's centre counts as on the site
# A spot named after a non-site callout also states its distance to the nearest site when that site is within
# 25 m: that close, the site's label sits beside the spot on the map, and a callout point (a region centre,
# 11-19 m from its neighbours) can belong to the region next to the site, so the name alone could mislead.
SITE_CONTEXT_CM = 2500


def place(map_name: str, x: float, y: float, detail: bool = False) -> str:
    """Place words for a position, for finding text: "at A Lobby", "on B site", "at attacker spawn",
    falling back to "42 m from B site" (nearest plant cluster) when no callout is within ``CALLOUT_RADIUS_CM``.

    Published callout points are region centres about 11–19 m apart (median nearest neighbour per map), so
    10 m keeps the name to the region a position is most likely in; further out the distance to a site is
    more honest than a guess.

    ``detail=True`` (finding statements; titles stay short) adds the nearest site's distance to a non-site
    callout name when that site is within ``SITE_CONTEXT_CM``: "at A Sewer (14 m from B site)"."""
    calls = callouts.for_map(map_name)
    best = min(calls, key=lambda c: math.hypot(c["x"] - x, c["y"] - y), default=None)
    sid, d = nearest_site(map_name, x, y)
    if best is not None and math.hypot(best["x"] - x, best["y"] - y) <= CALLOUT_RADIUS_CM:
        if best["region"] != "Site":
            words = f"at {callouts.name(best)}"
            if detail and sid is not None and d <= SITE_CONTEXT_CM:
                words += f" ({round(d / 100)} m from {site_phrase(map_name, sid)})"
            return words
        # "on B site" only when the plant cluster there carries the same letter, so text and map agree.
        if sid is not None and site_label(map_name, sid) == best["super_region"]:
            return f"on {callouts.name(best)}"
    if sid is None:
        return "in an unlabelled area"
    if d < ON_SITE_CM:
        return f"on {site_phrase(map_name, sid)}"
    return f"{round(d / 100)} m from {site_phrase(map_name, sid)}"


def is_flank_watch(map_name: str, side: str, x: float, y: float) -> bool:
    """A placeable set on attack counts as watching the flank only if it sits nearer the attackers' own spawn
    (median round-start position) than any plant site: behind the attack, on the route a defender would use
    to come round, rather than at the site being attacked. Without spawns or sites, it is never called one."""
    if side != "attacker":
        return False
    sp = spawns(map_name).get("attacker")
    st = sites(map_name)
    if not sp or not st:
        return False
    return math.hypot(x - sp["x"], y - sp["y"]) < min(math.hypot(x - q["x"], y - q["y"]) for q in st)


def forwardness(map_name: str, side: str, x: float, y: float) -> float | None:
    """0 = at own spawn, 1 = at the enemy spawn, measured along the spawn-to-spawn axis.

    Spawns are the median round-start positions (``spawns``). Values can fall slightly outside 0-1 for
    positions behind a spawn or off the axis."""
    sp = spawns(map_name)
    if "attacker" not in sp or "defender" not in sp:
        return None
    own, enemy = (sp["defender"], sp["attacker"]) if side == "defender" else (sp["attacker"], sp["defender"])
    ax, ay = enemy["x"] - own["x"], enemy["y"] - own["y"]
    L2 = ax * ax + ay * ay
    if L2 == 0:
        return None
    return ((x - own["x"]) * ax + (y - own["y"]) * ay) / L2


def clear_caches() -> None:
    raster.cache_clear()
    spawns.cache_clear()
    sites.cache_clear()
