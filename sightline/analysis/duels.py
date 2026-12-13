"""Opening duels: where a team's first fight of the round happens, by callout area, against the league.

Each round has at most one opening duel (the round's first kill, ``kills.opening``). For a team's round on one side,
the duel position is its own player's: the killer if the team took the opening kill, the victim if it gave it. The
positions are the GRID kill event's own. Each position is named by its callout area (``maps.place``: "at A Top",
"on B site"); positions with no callout within reach (the "N m from B site" fallback) are left out of every area.

Opening duels are spread out: the busiest area holds about a tenth of a side's rounds, so a duel spot is never a
habit in the setups' sense (a lower bound of 25%). What can be shown is a *rare spot*: an area where the team's
first duel happens much more often than other teams' does. For each area with at least ``MIN_ROUNDS`` rounds from
at least ``stats.MIN_GAMES`` games, the team's share of side rounds is compared with other teams' share of their
side rounds on the same map and side (every valid game) by Newcombe's difference interval, Bonferroni-corrected
over every area the team had an opening duel in on that map and side. A spot is reported only when the corrected lower bound is
above zero. Nothing here says why a duel happened there or was won; the won share is a count."""
from __future__ import annotations

import functools
import re
from collections import Counter, defaultdict

import numpy as np

from sightline.analysis import maps, stats, store
from sightline.analysis.scope import Scope, round_ref, team_games
from sightline.analysis.setups import MAX_EVIDENCE, _player_names

MIN_ROUNDS = 6  # rounds with the team's opening duel in the area
_FALLBACK = re.compile(r"^\d+ m from |^in an unlabelled area$")


def area(map_name: str, x: float, y: float) -> str | None:
    """The callout area words for a position ("at A Top", "on B site"), or None for the distance fallback."""
    words = maps.place(map_name, x, y)
    return None if _FALLBACK.search(words) else words


def _duel(k: dict, team_id: str) -> tuple[float, float, bool, str] | None:
    """(x, y, won, player) for ``team_id``'s player in an opening kill, or None when the team was not in it."""
    if k["killer_team"] == team_id and k["killer_x"] is not None:
        return k["killer_x"], k["killer_y"], True, k["killer_id"]
    if k["victim_team"] == team_id and k["victim_x"] is not None:
        return k["victim_x"], k["victim_y"], False, k["victim_id"]
    return None


@functools.lru_cache(maxsize=64)
def league_duels(map_name: str, side: str) -> tuple[dict[str, Counter], dict[str, int], tuple[tuple, ...]]:
    """Every team's opening duels on this map and side in valid games.

    Returns (area -> Counter of team -> rounds, team -> side rounds, every duel as (team, area))."""
    team_col = "att_team" if side == "attacker" else "def_team"
    rounds = store.rows(f"""SELECT r.{team_col} team, COUNT(*) n FROM rounds r JOIN games g ON g.game_id = r.game_id
                            WHERE g.map = ? AND g.valid = 1 GROUP BY 1""", (map_name,))
    ks = store.rows(f"""
        SELECT r.{team_col} team, k.killer_team, k.victim_team, k.killer_id, k.victim_id, k.killer_x, k.killer_y, k.victim_x, k.victim_y
        FROM kills k JOIN rounds r ON r.game_id = k.game_id AND r.round_no = k.round_no JOIN games g ON g.game_id = k.game_id
        WHERE g.map = ? AND g.valid = 1 AND k.opening = 1""", (map_name,))
    by_area: dict[str, Counter] = defaultdict(Counter)
    every = []
    for k in ks:
        d = _duel(k, k["team"])
        if d:
            a = area(map_name, d[0], d[1])
            every.append((k["team"], a))
            if a:
                by_area[a][k["team"]] += 1
    return dict(by_area), {r["team"]: r["n"] for r in rounds}, tuple(every)


def league_share(map_name: str, side: str, team_id: str, area_words: str) -> dict:
    """Other teams' side rounds on this map with their opening duel in the area, over all their side rounds."""
    by_area, per_team, _ = league_duels(map_name, side)
    denom = sum(n for t, n in per_team.items() if t != team_id)
    k = sum(c for t, c in by_area.get(area_words, Counter()).items() if t != team_id)
    return stats.rate(k, denom).as_dict()


def rare_spots(by_area: dict[str, list[dict]], n_rounds: int, league: dict[str, dict],
               side_keys=None) -> tuple[list[dict], int]:
    """Apply the rule to one team, map and side. ``by_area``: area -> the team's duels there (each with ``key``);
    ``league``: area -> other teams' rate; ``side_keys``: the team's side round keys, which when given make the
    team's side of the difference allow for rounds of one game being alike (``stats.game_rate``). Other teams'
    side is pooled over many teams and games and keeps its plain Wilson interval. Returns (one entry per area that meets the minimums, with its corrected
    difference and whether it passes; the number of areas tested).

    Every area with at least one of the team's duels is tested, so the correction counts all of them, not only the
    areas that meet the minimums: choosing areas by their own counts first and correcting for fewer would let
    chance spots through (measured: 13% of team-map-sides fire on random league duels that way, 4.7% this way)."""
    m = len(by_area)
    tested = {a: ds for a, ds in by_area.items()
              if len(ds) >= MIN_ROUNDS and stats.game_count({d["key"] for d in ds}) >= stats.MIN_GAMES}
    out = []
    for a, ds in tested.items():
        lg = league[a]
        games = stats.per_game_counts({d["key"] for d in ds}, side_keys) if side_keys is not None else None
        diff = stats.two_proportion_diff_corrected(len(ds), n_rounds, lg["k"], lg["n"], tests=m, games1=games)
        out.append({"area": a, "duels": ds, "league": lg, "diff": diff,
                    "passes": bool(diff["reportable"] and diff["lo"] > 0)})
    return out, m


def opening_duels(scope: Scope) -> dict:
    """Opening duels per side for one team and map: every area tested, and the rare spots among them."""
    sd = team_games(scope)
    names = _player_names()
    sides = [scope.side] if scope.side else ["attacker", "defender"]
    out = {"games": len(sd.games), "sides": {}}
    if not sd.game_ids:
        return out
    q = ",".join("?" * len(sd.game_ids))
    kills = store.rows(f"SELECT * FROM kills WHERE opening = 1 AND game_id IN ({q})", sd.game_ids)
    by_round = {(k["game_id"], k["round_no"]): k for k in kills}
    for side in sides:
        side_rounds = {(r["game_id"], r["round_no"]): r for r in sd.rounds if r["side"] == side}
        by_area: dict[str, list[dict]] = defaultdict(list)
        n_duels = 0
        for key in side_rounds:
            k = by_round.get(key)
            d = _duel(k, scope.team_id) if k else None
            if not d:
                continue
            n_duels += 1
            a = area(scope.map, d[0], d[1])
            if a:
                by_area[a].append({"key": key, "x": d[0], "y": d[1], "won": d[2], "player": d[3], "t": k["t"]})
        league = {a: league_share(scope.map, side, scope.team_id, a) for a in by_area}
        tested, m = rare_spots(by_area, len(side_rounds), league, side_keys=side_rounds)
        spots = []
        for t in tested:
            ds, keys = t["duels"], {d["key"] for d in t["duels"]}
            won = {d["key"] for d in ds if d["won"]}
            ts = sorted(d["t"] for d in ds if d["t"] is not None)
            pts = np.array([(d["x"], d["y"]) for d in ds])
            cx, cy = (float(v) for v in np.median(pts, axis=0))
            rate = stats.with_games(stats.rate(len(keys), len(side_rounds)).as_dict(), keys, side_rounds)
            newest = sorted(keys, key=lambda k: (sd.game_by_id[k[0]]["started_at"] or "", k[1]), reverse=True)
            spots.append({
                "id": f"{side[:3]}-duel-{re.sub(r'[^a-z0-9]+', '-', t['area'].lower()).strip('-')}", "side": side,
                "area": t["area"], "x": cx, "y": cy,
                "radius": float(max(200.0, np.percentile(np.hypot(pts[:, 0] - cx, pts[:, 1] - cy), 80))),  # drawing only
                "rate": rate, "won": stats.with_games(stats.rate(len(won), len(keys)).as_dict(), won, keys),
                "baseline": t["league"], "lift": (rate["p"] / t["league"]["p"]) if t["league"]["p"] > 0 else None,
                "diff": t["diff"], "areas_tested": m, "passes": t["passes"],
                "median_t": ts[len(ts) // 2] if ts else None,
                "players": [{"name": names.get(p, p), "duels": c} for p, c in Counter(d["player"] for d in ds).most_common()],
                "points": [{"x": d["x"], "y": d["y"], "won": d["won"], "t": d["t"]} for d in ds],
                "evidence": [round_ref(sd, g, r) for g, r in newest[:MAX_EVIDENCE]],
                "evidence_total": len(keys),
            })
        spots.sort(key=lambda s: s["diff"]["lo"] if s["diff"]["lo"] is not None else -1, reverse=True)
        out["sides"][side] = {"rounds": len(side_rounds), "duels": n_duels, "areas_tested": m, "spots": spots}
    return out


def clear_caches() -> None:
    league_duels.cache_clear()
