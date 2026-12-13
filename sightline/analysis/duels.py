"""Opening duels: where a team's first fight of the round happens, and how often it wins it.

Each round has at most one opening duel (the round's first kill, ``kills.opening``). For a team's round on one side,
the duel position is its own player's: the killer if the team took the opening kill, the victim if it gave it. The
positions are the GRID kill event's own. They are clustered with the setups' DBSCAN settings and minimums (eps
2.6 m, at least 3 rounds), and each cluster fixes a circle (median position, 80th-percentile distance, never
under eps). A round counts when its opening duel lies inside the circle, for the team and for the league alike,
so the rate and the league baseline are counted by one rule. Reported per cluster: rounds k of the side's n, the
median time, the players who took the duel, and how many of those duels the team won. Nothing here says why a
duel was won; the won share is a count."""
from __future__ import annotations

import functools
from collections import Counter

import numpy as np
from sklearn.cluster import DBSCAN

from sightline.analysis import maps, stats, store
from sightline.analysis.scope import Scope, round_ref, team_games
from sightline.analysis.setups import DEFAULT_EPS_CM, MAX_EVIDENCE, _player_names, in_circle

EPS_CM = DEFAULT_EPS_CM  # the setups' default clustering distance
MIN_ROUNDS = 3  # the setups' default minimum rounds per cluster


def _duel(k: dict, team_id: str) -> tuple[float, float, bool, str] | None:
    """(x, y, won, player) for ``team_id``'s player in an opening kill, or None when the team was not in it."""
    if k["killer_team"] == team_id and k["killer_x"] is not None:
        return k["killer_x"], k["killer_y"], True, k["killer_id"]
    if k["victim_team"] == team_id and k["victim_x"] is not None:
        return k["victim_x"], k["victim_y"], False, k["victim_id"]
    return None


@functools.lru_cache(maxsize=64)
def league_duels(map_name: str, side: str) -> tuple[np.ndarray, np.ndarray, dict[str, int]]:
    """Every team's opening-duel positions on this map and side in valid games: (xy, team ids, side rounds per team)."""
    team_col = "att_team" if side == "attacker" else "def_team"
    rounds = store.rows(f"""SELECT r.{team_col} team, COUNT(*) n FROM rounds r JOIN games g ON g.game_id = r.game_id
                            WHERE g.map = ? AND g.valid = 1 GROUP BY 1""", (map_name,))
    ks = store.rows(f"""
        SELECT r.{team_col} team, k.killer_team, k.victim_team, k.killer_id, k.victim_id, k.killer_x, k.killer_y, k.victim_x, k.victim_y
        FROM kills k JOIN rounds r ON r.game_id = k.game_id AND r.round_no = k.round_no JOIN games g ON g.game_id = k.game_id
        WHERE g.map = ? AND g.valid = 1 AND k.opening = 1""", (map_name,))
    xy, teams = [], []
    for k in ks:
        d = _duel(k, k["team"])
        if d:
            xy.append((d[0], d[1]))
            teams.append(k["team"])
    return (np.array(xy, dtype=np.float64).reshape(-1, 2), np.array(teams, dtype=object),
            {r["team"]: r["n"] for r in rounds})


def _league_rate(map_name: str, side: str, team_id: str, cx: float, cy: float, radius: float) -> dict:
    """Other teams' side rounds on this map with their opening duel inside the circle, over all their side rounds."""
    xy, teams, per_team = league_duels(map_name, side)
    denom = sum(n for t, n in per_team.items() if t != team_id)
    k = int(np.sum(in_circle(xy, cx, cy, radius) & (teams != team_id))) if len(xy) else 0
    return stats.rate(k, denom).as_dict()


def opening_duels(scope: Scope) -> dict:
    """Opening-duel clusters per side for one team and map (most reliable first)."""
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
        duels = []
        for key in side_rounds:
            k = by_round.get(key)
            d = _duel(k, scope.team_id) if k else None
            if d:
                duels.append({"key": key, "x": d[0], "y": d[1], "won": d[2], "player": d[3], "t": k["t"]})
        clusters = []
        if len(duels) >= MIN_ROUNDS:
            xy = np.array([(d["x"], d["y"]) for d in duels])
            labels = DBSCAN(eps=EPS_CM, min_samples=MIN_ROUNDS).fit_predict(xy)
            for lab in set(labels) - {-1}:
                pts = xy[labels == lab]
                cx, cy = (float(v) for v in np.median(pts, axis=0))
                radius = float(max(EPS_CM, np.percentile(np.hypot(pts[:, 0] - cx, pts[:, 1] - cy), 80)))
                inside = [d for d, hit in zip(duels, in_circle(xy, cx, cy, radius)) if hit]  # one duel per round
                if len(inside) < MIN_ROUNDS:
                    continue
                keys = {d["key"] for d in inside}
                won = {d["key"] for d in inside if d["won"]}
                ts = sorted(d["t"] for d in inside if d["t"] is not None)
                rate = stats.with_games(stats.rate(len(keys), len(side_rounds)).as_dict(), keys, side_rounds)
                base = _league_rate(scope.map, side, scope.team_id, cx, cy, radius)
                site_id, site_d = maps.nearest_site(scope.map, cx, cy)
                newest = sorted(keys, key=lambda k: (sd.game_by_id[k[0]]["started_at"] or "", k[1]), reverse=True)
                clusters.append({
                    "id": f"{side[:3]}-duel-{int(cx)}-{int(cy)}", "side": side, "x": cx, "y": cy, "radius": radius,
                    "rate": rate,
                    "won": stats.with_games(stats.rate(len(won), len(keys)).as_dict(), won, keys),
                    "median_t": ts[len(ts) // 2] if ts else None,
                    "players": [{"name": names.get(p, p), "duels": c} for p, c in Counter(d["player"] for d in inside).most_common()],
                    "baseline": base, "lift": (rate["p"] / base["p"]) if base["p"] > 0 else None,
                    "near_site": site_id, "site_distance_cm": site_d if site_id else None,
                    "place": maps.place(scope.map, cx, cy), "place_detail": maps.place(scope.map, cx, cy, detail=True),
                    "points": [{"x": d["x"], "y": d["y"], "won": d["won"], "t": d["t"]} for d in inside],
                    "evidence": [round_ref(sd, g, r) for g, r in newest[:MAX_EVIDENCE]],
                    "evidence_total": len(keys),
                })
        clusters.sort(key=lambda c: c["rate"]["lo"], reverse=True)
        out["sides"][side] = {"rounds": len(side_rounds), "duels": len(duels), "clusters": clusters}
    return out


def clear_caches() -> None:
    league_duels.cache_clear()

