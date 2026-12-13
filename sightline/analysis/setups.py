"""Utility Setup Detection.

A *setup* is a spot where a team repeatedly uses the same ability. It is found by density clustering
(DBSCAN) the precise cast positions of one ability for one team, map and side. The cluster fixes a circle:
its median position and the 80th-percentile distance of its casts, but never tighter than the clustering
distance (eps) of the ability's class. A round counts as
using the setup when a cast of the ability lands inside that circle, for the scouted team and for the
league baseline alike, so the two rates are counted by one rule. For each setup we report:

* how often it appears: rounds with the setup / rounds the team played on that side (and, more usefully,
  / rounds the team fielded the agent that owns the ability), with a Wilson 95% interval
* when: median, interquartile range and share of casts placed during the buy phase
* aim: mean direction and its consistency R, which separates a fixed lineup from a loose habit
* who: casting players and agents
* the league baseline: how often *other* teams use the same ability within the same radius on that map
  and side, and again within the area circle (at least ``AREA_RADIUS_CM`` around the same centre). A high
  lift in both means a team-specific habit worth preparing for; a high lift only in the team's own circle
  means the exact spot is rare but the area is not; a low lift means a map-standard setup that everyone uses
* the outcome association: the team's round win rate with and without the setup (correlation only)
"""
from __future__ import annotations

import functools
import math
from collections import Counter, defaultdict

import numpy as np
from sklearn.cluster import DBSCAN

from sightline.analysis import maps, stats, store
from sightline.analysis.scope import Scope, ScopeData, round_ref, team_games
from sightline.catalog import abilities as cat

# Placeables sit at the caster, so their spots scatter a little more; thrown devices cluster by throw spot,
# like other thrown utility, and use the default.
EPS_CM = {"placeable": 320.0}
DEFAULT_EPS_CM = 260.0
# The area circle (SELF_REVIEW issue 43). The league baseline is counted inside the team's own circle, so a team that
# casts very precisely gets a small circle, a small league share and a large lift. A second baseline is counted in a
# circle of at least 8 m around the same centre, about three times the smoke clustering distance (2.6 m): far enough
# to take in other teams doing the same job a few steps away, near enough to stay one area of the map. A setup is
# called team-specific only when it is rare among other teams in both circles.
AREA_RADIUS_CM = 800.0


def count_label_short(agent: str | None, per_agent: bool) -> str:
    """What a setup rate's n counts, as the compact card and the Utility list print it (SELF_REVIEW issue 46): the
    side tag shows the side and the title names the setup, so only the rounds remain: "rounds on Vyse" or "rounds"."""
    return f"rounds on {agent.title()}" if per_agent and agent else "rounds"
MAX_EVIDENCE = 60


def _player_names() -> dict[str, str]:
    return {r["player_id"]: r["name"] for r in store.rows("SELECT player_id, name FROM players")}


def _agent_rounds(sd: ScopeData, side: str) -> dict[str, set[tuple[str, int]]]:
    """agent -> rounds (in scope, on this side) where the scouted team fielded that agent."""
    if not sd.game_ids:
        return {}
    q = ",".join("?" * len(sd.game_ids))
    rs = store.rows(f"""SELECT game_id, round_no, agent FROM round_players
                        WHERE team_id = ? AND side = ? AND game_id IN ({q})""",
                    [sd.scope.team_id, side, *sd.game_ids])
    out: dict[str, set] = defaultdict(set)
    for r in rs:
        if (r["game_id"], r["round_no"]) in sd.round_keys and r["agent"]:
            out[r["agent"]].add((r["game_id"], r["round_no"]))
    return out


@functools.lru_cache(maxsize=64)
def _agent_round_counts(map_name: str, side: str, agent: str) -> dict[str, int]:
    """team_id -> number of valid rounds the team fielded ``agent`` on this map and side."""
    rs = store.rows("""
        SELECT team_id, COUNT(*) n FROM (SELECT DISTINCT game_id, round_no, team_id FROM round_players
        WHERE map = ? AND side = ? AND agent = ? AND game_id IN (SELECT game_id FROM games WHERE valid = 1))
        GROUP BY team_id""", (map_name, side, agent))
    return {r["team_id"]: r["n"] for r in rs}


@functools.lru_cache(maxsize=128)
def _ability_casts(map_name: str, side: str, ability: str) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """All valid casts of one ability on a map and side: (xy, team ids, round keys). Loaded once and cached."""
    cur = store.connect().execute("""
        SELECT x, y, team_id, game_id || ':' || round_no FROM casts
        WHERE map = ? AND side = ? AND ability = ? AND game_id IN (SELECT game_id FROM games WHERE valid = 1)""",
                                  (map_name, side, ability))
    rs = cur.fetchall()
    if not rs:
        return np.zeros((0, 2)), np.array([], dtype=object), np.array([], dtype=object)
    xy = np.array([(r[0], r[1]) for r in rs], dtype=np.float64)
    return xy, np.array([r[2] for r in rs], dtype=object), np.array([r[3] for r in rs], dtype=object)


def in_circle(xy: np.ndarray, cx: float, cy: float, radius: float) -> np.ndarray:
    """Which casts land inside the circle (cx, cy, radius), edge included.

    This is the one rule for "this round used the setup". The scouted team's rate and the league
    baseline both count rounds with a cast inside the circle, so the lift between them compares like
    with like."""
    xy = np.asarray(xy, dtype=np.float64).reshape(-1, 2)
    return (xy[:, 0] - cx) ** 2 + (xy[:, 1] - cy) ** 2 <= radius * radius


def rounds_in_circle(xy: np.ndarray, keys, cx: float, cy: float, radius: float) -> set:
    """Distinct round keys (one per cast in ``xy``) with at least one cast inside the circle."""
    return {keys[i] for i in np.flatnonzero(in_circle(xy, cx, cy, radius))}


def _league_baseline(map_name: str, side: str, team_id: str, ability: str, agent: str,
                     cx: float, cy: float, radius: float) -> dict:
    """Share of other teams' rounds (same map and side, agent fielded) with this ability cast within radius."""
    counts = _agent_round_counts(map_name, side, agent)
    denom = sum(n for t, n in counts.items() if t != team_id)
    xy, teams, rkeys = _ability_casts(map_name, side, ability)
    if len(xy) == 0:
        return stats.rate(0, denom).as_dict()
    mask = in_circle(xy, cx, cy, radius) & (teams != team_id)
    hit = {(teams[i], rkeys[i]) for i in np.flatnonzero(mask)}
    return stats.rate(len(hit), denom).as_dict()


ALT_MIN_ROUNDS = 20  # an alternative spot must be used in at least 20 other-team rounds …
ALT_MIN_TEAMS = 3  # … by at least 3 other teams, so it is a league habit and not one team's quirk …
# … and in at least 10% of comparable rounds: below that it is a minority choice, not "what other teams do",
# and an opponent would not expect it there.
ALT_MIN_SHARE = 0.10


@functools.lru_cache(maxsize=128)
def league_spots(map_name: str, side: str, ability: str, exclude_team: str, eps: float) -> tuple[dict, ...]:
    """Where other teams use an ability on this map and side, most-used first.

    Other teams' casts are clustered with the same DBSCAN eps as a team's setups (min_samples 5). A busy
    area can chain into one large cluster, so each spot is then counted by the same circle rule as a
    setup: distinct (team, round) pairs with a cast within ``eps`` of the cluster's median."""
    xy, teams, rkeys = _ability_casts(map_name, side, ability)
    keep = teams != exclude_team
    xy, teams, rkeys = xy[keep], teams[keep], rkeys[keep]
    if len(xy) < 5:
        return ()
    labels = DBSCAN(eps=eps, min_samples=5).fit_predict(xy)
    spots = []
    for lab in set(labels) - {-1}:
        cx, cy = (float(v) for v in np.median(xy[labels == lab], axis=0))
        hit = {(teams[i], rkeys[i]) for i in np.flatnonzero(in_circle(xy, cx, cy, eps))}
        spots.append({"x": cx, "y": cy, "rounds": len(hit), "teams": len({t for t, _ in hit})})
    spots.sort(key=lambda s: -s["rounds"])
    return tuple(spots)


def alternative_spot(map_name: str, side: str, team_id: str, setup: dict) -> dict | None:
    """Other teams' most-used spot for the same ability on this map and side that does the same job, away from
    this setup's circle and under different place words (so a reader can tell the two apart), if it clears the
    evidence bar (``ALT_MIN_ROUNDS`` rounds by ``ALT_MIN_TEAMS`` teams, ``ALT_MIN_SHARE`` of comparable
    rounds); else None.

    Same job: a placeable that watches the flank (``maps.is_flank_watch``) is only replaced by another flank
    device. Every other spot, a placeable that does not watch the flank (on defense, none does) and every other
    class, is only replaced by a spot with the same nearest plant site: a Shear for B by another Shear for B,
    a smoke for B by another smoke for B. Flank status alone would let a B-site device be "replaced" by one on
    another site.

    The rate's denominator is the same as the league baseline's: other teams' rounds with the agent fielded."""
    eps = EPS_CM.get(setup["class"], DEFAULT_EPS_CM)
    counts = _agent_round_counts(map_name, side, setup["agent"]) if setup.get("agent") else {}
    denom = sum(n for t, n in counts.items() if t != team_id)
    def role(x: float, y: float):
        if setup["class"] == "placeable" and maps.is_flank_watch(map_name, side, x, y):
            return "flank"
        return maps.nearest_site(map_name, x, y)[0]

    own_role = role(setup["x"], setup["y"])
    for s in league_spots(map_name, side, setup["ability"], team_id, eps):
        if s["rounds"] < ALT_MIN_ROUNDS or s["rounds"] < ALT_MIN_SHARE * denom:
            return None  # sorted by rounds: nothing further down clears the bar either
        if math.hypot(s["x"] - setup["x"], s["y"] - setup["y"]) <= setup["radius"] + eps:
            continue  # the same spot as the team's own
        if s["teams"] < ALT_MIN_TEAMS or role(s["x"], s["y"]) != own_role:
            continue  # one team's quirk, or a spot that does a different job
        place = maps.place(map_name, s["x"], s["y"])
        if place == setup.get("place"):
            continue  # a different spot in the same named area would read as the same advice
        return {**s, "rate": stats.rate(s["rounds"], max(denom, s["rounds"])).as_dict(), "place": place}
    return None


def detect_setups(scope: Scope, classes: tuple[str, ...] = cat.DEVICE_CLASSES, min_rounds: int = 3,
                  with_baseline: bool = True) -> dict:
    sd = team_games(scope)
    sides = [scope.side] if scope.side else ["attacker", "defender"]
    names = _player_names()
    result = {"scope": scope.__dict__, "games": len(sd.games), "sides": {}}
    for side in sides:
        side_rounds = {(r["game_id"], r["round_no"]): r for r in sd.rounds if r["side"] == side}
        agent_rounds = _agent_rounds(sd, side)
        result["sides"][side] = {"rounds": len(side_rounds), "setups": []}
        if not side_rounds:
            continue
        q = ",".join("?" * len(sd.game_ids))
        casts = store.rows(f"""SELECT * FROM casts WHERE team_id = ? AND side = ? AND game_id IN ({q})""",
                           [scope.team_id, side, *sd.game_ids])
        by_ability: dict[str, list[dict]] = defaultdict(list)
        for c in casts:
            if (c["game_id"], c["round_no"]) not in side_rounds:
                continue
            if cat.classify(c["ability"], c["slot"]) not in classes:
                continue
            by_ability[c["ability"]].append(c)

        setups = []
        for ability, cs in by_ability.items():
            cls = cat.classify(ability)
            eps = EPS_CM.get(cls, DEFAULT_EPS_CM)
            all_xy = np.array([[c["x"], c["y"]] for c in cs])
            all_keys = [(c["game_id"], c["round_no"]) for c in cs]
            labels = DBSCAN(eps=eps, min_samples=min_rounds).fit_predict(all_xy)
            for lab in set(labels) - {-1}:
                members = [cs[i] for i in np.flatnonzero(labels == lab)]
                if len({(m["game_id"], m["round_no"]) for m in members}) < min_rounds:
                    continue
                pts = np.array([[m["x"], m["y"]] for m in members])
                cx, cy = (float(v) for v in np.median(pts, axis=0))
                d = np.hypot(pts[:, 0] - cx, pts[:, 1] - cy)
                # Floor the circle at eps, the distance that formed the cluster: a cast that close to the centre
                # is one DBSCAN would have linked to this spot, so it does the same job. A tighter floor (it was
                # 1.5 m) let a very tight team cluster shrink the league's circle below that distance and inflate
                # the lift. Team and league are still counted by this one circle.
                radius = float(max(eps, np.percentile(d, 80)))
                # Count the team's rounds by the same circle rule as the league baseline (not by cluster
                # membership), so the two rates and the lift between them are comparable.
                rkeys = rounds_in_circle(all_xy, all_keys, cx, cy, radius)
                if len(rkeys) < min_rounds:
                    continue
                agents = Counter(m["agent"] for m in members if m["agent"])
                agent = agents.most_common(1)[0][0] if agents else None
                n_agent = len(agent_rounds.get(agent, set())) if agent else 0
                ts = sorted(m["t"] for m in members if m["t"] is not None)
                nx, ny, rr = stats.mean_direction([(m["view_x"], m["view_y"]) for m in members if m["view_x"] is not None])
                players = Counter(names.get(m["player_id"], m["player_id"]) for m in members)
                # Outcome association, restricted to rounds where the agent was fielded.
                pool = agent_rounds.get(agent, set(side_rounds)) & set(side_rounds)
                with_k = sum(1 for k in rkeys if side_rounds[k]["won"])
                wo = pool - rkeys
                wo_k = sum(1 for k in wo if side_rounds[k]["won"])
                site_id, site_d = maps.nearest_site(scope.map, cx, cy)
                games_with = {k[0] for k in rkeys}
                # The rate's rounds game by game (newest first): every game behind its n, with that game's k and n,
                # so a reader can see whether the habit is every round of some games or some rounds of every game.
                per_game_n, per_game_k = Counter(k[0] for k in pool), Counter(k[0] for k in rkeys & pool)
                per_game = [{"game_id": g, "date": sd.game_by_id[g].get("date"), "opponent": sd.game_by_id[g].get("opponent"),
                             "k": per_game_k.get(g, 0), "n": per_game_n[g]}
                            for g in sorted(per_game_n, key=lambda g: sd.game_by_id[g]["started_at"] or "", reverse=True)]
                setup = {
                    "id": f"{side[:3]}-{ability}-{int(cx)}-{int(cy)}",
                    "ability": ability,
                    "ability_name": cat.display_name(ability),
                    "class": cls,
                    "position_is_device": cat.is_local_placement(ability),
                    "agent": agent,
                    "side": side,
                    "x": cx, "y": cy, "radius": radius,
                    "casts": len(members),
                    "rounds_in_circle": len(rkeys),
                    "rate_side": stats.with_games(stats.rate(len(rkeys), len(side_rounds)).as_dict(), rkeys, side_rounds),
                    "rate_agent": stats.with_games(stats.rate(len(rkeys & pool), len(pool)).as_dict(), rkeys & pool, pool) if pool else None,
                    "rate_label_short": count_label_short(agent, bool(pool)),
                    "games_with": len(games_with),
                    "games_total": len({k[0] for k in side_rounds}),
                    "per_game": per_game,
                    "timing": {
                        "median": ts[len(ts) // 2] if ts else None,
                        "p25": ts[len(ts) // 4] if ts else None,
                        "p75": ts[(3 * len(ts)) // 4] if ts else None,
                        "buy_phase_share": (sum(1 for t in ts if t < 0) / len(ts)) if ts else None,
                    },
                    "aim": {"x": nx, "y": ny, "consistency": rr},
                    "players": [{"name": n, "casts": c} for n, c in players.most_common()],
                    "near_site": site_id, "site_distance_cm": site_d if site_id else None,
                    "place": maps.place(scope.map, cx, cy),
                    "place_detail": maps.place(scope.map, cx, cy, detail=True),
                    # Both win rates allow for rounds of one game being alike, so the difference does too.
                    "outcome": stats.two_proportion_diff(
                        with_k, len(rkeys), wo_k, len(wo),
                        games1=stats.per_game_counts({k for k in rkeys if side_rounds[k]["won"]}, rkeys),
                        games2=stats.per_game_counts({k for k in wo if side_rounds[k]["won"]}, wo)),
                    "points": [{"x": m["x"], "y": m["y"], "t": m["t"], "vx": m["view_x"], "vy": m["view_y"],
                                "game_id": m["game_id"], "round_no": m["round_no"]} for m in members],
                    "evidence": [round_ref(sd, g, r) for g, r in sorted(rkeys, key=lambda k: (sd.game_by_id[k[0]]["started_at"], k[1]), reverse=True)[:MAX_EVIDENCE]],
                    "evidence_total": len(rkeys),
                }
                if with_baseline and agent:
                    base = _league_baseline(scope.map, side, scope.team_id, ability, agent, cx, cy, radius)
                    setup["baseline"] = base
                    team_p = setup["rate_agent"]["p"] if setup["rate_agent"] else setup["rate_side"]["p"]
                    setup["lift"] = (team_p / base["p"]) if base["p"] > 0 else None
                    area_r = max(radius, AREA_RADIUS_CM)
                    area = base if area_r == radius else _league_baseline(scope.map, side, scope.team_id, ability, agent, cx, cy, area_r)
                    setup["area_baseline"] = {**area, "radius": area_r}
                    setup["area_lift"] = (team_p / area["p"]) if area["p"] > 0 else None
                setups.append(setup)
        def strength(s):
            r = s["rate_agent"] or s["rate_side"]
            return r["lo"]
        setups.sort(key=strength, reverse=True)
        result["sides"][side]["setups"] = setups
    return result
