"""Operator Tendency & Sniper Profiler.

Possession: a player holds the Operator in a round if it is in their inventory when the buy phase ends, or if
they pick one up during the round (a possession shift, e.g. after the original holder dies).

Positions: GRID does not ship continuous movement tracks, so a holder's position is sampled whenever an event
records it (damage dealt or taken, kills, deaths, ability casts and plant snapshots). These are *engagement
positions*: where the Operator player actually fought from. This is the most tactically relevant subset, but
it is not a full positional trace, and the product says so.

Forwardness: each position is projected on the axis from the holder's own spawn (0) to the enemy spawn (1).
The scouted player's median is compared with every other Operator holder on the same map and side, giving a
league percentile ("plays more forward than 84% of Operator players on Lotus defense").
"""
from __future__ import annotations

from collections import Counter, defaultdict

import numpy as np
from sklearn.cluster import DBSCAN

from sightline.analysis import maps, stats, store
from sightline.analysis.scope import Scope, ScopeData, round_ref, team_games

TIME_BUCKETS = [(0, 20, "0–20s"), (20, 40, "20–40s"), (40, 200, "40s+")]
OP = "operator"


def economy_bucket(round_no: int, team_loadout: int | None) -> str:
    """Heuristic buy classification from team loadout value at the end of the buy phase.

    Pistol rounds are rounds 1 and 13 (MR12). Thresholds: eco < 6,000; force/half buy < 18,000; full buy otherwise.
    """
    if round_no in (1, 13):
        return "pistol"
    lv = team_loadout or 0
    if lv < 6000:
        return "eco"
    if lv < 18000:
        return "half"
    return "full"


EARLY_SPLIT_S = 20.0


def spot_presence(samples, op_keys, cx: float, cy: float, radius: float, split: float = EARLY_SPLIT_S) -> dict:
    """Of the Operator rounds ``op_keys``, how many have an engagement position within ``radius`` of (cx, cy)
    before ``split`` seconds, and how many after it. Both rates share one denominator (the Operator rounds),
    so "before" and "after" compare like with like. ``samples`` are holder engagement positions with
    ``game_id``, ``round_no``, ``t``, ``x`` and ``y``."""
    keys = set(op_keys)
    before, after = set(), set()
    r2 = radius * radius
    for s in samples:
        k = (s["game_id"], s["round_no"])
        if k not in keys or (s["x"] - cx) ** 2 + (s["y"] - cy) ** 2 > r2:
            continue
        (before if s["t"] < split else after).add(k)
    return {"split": split, "op_rounds": len(keys),
            "before": stats.rate(len(before), len(keys)).as_dict(), "after": stats.rate(len(after), len(keys)).as_dict(),
            "before_rounds": sorted(before), "after_rounds": sorted(after)}


def _names() -> dict[str, str]:
    return {r["player_id"]: r["name"] for r in store.rows("SELECT player_id, name FROM players")}


def _op_rounds(sd: ScopeData) -> dict[tuple[str, int], dict]:
    """(game, round) -> {holder, agent, start: bool, pickups: [...], death_t} for this team."""
    if not sd.game_ids:
        return {}
    q = ",".join("?" * len(sd.game_ids))
    rp = store.rows(f"""SELECT * FROM round_players WHERE team_id = ? AND game_id IN ({q})
                        AND (weapon = ? OR op_pickup_t IS NOT NULL)""", [sd.scope.team_id, *sd.game_ids, OP])
    out: dict[tuple[str, int], dict] = {}
    for p in rp:
        k = (p["game_id"], p["round_no"])
        if k not in sd.round_keys:
            continue
        e = out.setdefault(k, {"holders": [], "start_holder": None, "pickups": []})
        if p["weapon"] == OP:
            e["start_holder"] = p["player_id"]
        if p["op_pickup_t"] is not None and p["weapon"] != OP:
            e["pickups"].append({"player_id": p["player_id"], "t": p["op_pickup_t"]})
        e["holders"].append({"player_id": p["player_id"], "agent": p["agent"], "death_t": p["death_t"],
                             "from_t": 0.0 if p["weapon"] == OP else p["op_pickup_t"]})
    return out


def _league_forwardness(map_name: str, side: str, exclude_team: str) -> np.ndarray:
    rs = store.rows("""
        SELECT s.x, s.y FROM round_players rp
        JOIN samples s ON s.game_id = rp.game_id AND s.round_no = rp.round_no AND s.player_id = rp.player_id
        WHERE rp.map = ? AND rp.side = ? AND rp.weapon = ? AND rp.team_id != ? AND rp.game_id IN (SELECT game_id FROM games WHERE valid = 1)
          AND s.t >= 0 AND (rp.death_t IS NULL OR s.t <= rp.death_t)
          AND s.src IN ('damage_dealt', 'damage_taken', 'kill', 'death', 'ability')""",
                    (map_name, side, OP, exclude_team))
    vals = [maps.forwardness(map_name, side, r["x"], r["y"]) for r in rs]
    return np.array([v for v in vals if v is not None])


def profile(scope: Scope) -> dict:
    sd = team_games(scope)
    names = _names()
    ops = _op_rounds(sd)
    sides = [scope.side] if scope.side else ["attacker", "defender"]
    out = {"scope": scope.__dict__, "games": len(sd.games), "sides": {}}

    for side in sides:
        rounds = [r for r in sd.rounds if r["side"] == side]
        rk = {(r["game_id"], r["round_no"]): r for r in rounds}
        op_keys = [k for k in ops if k in rk]
        # Buy-rate by economy state (team loadout at end of buy phase).
        econ_tot, econ_op = Counter(), Counter()
        for k, r in rk.items():
            lv = r["att_loadout"] if side == "attacker" else r["def_loadout"]
            b = economy_bucket(r["round_no"], lv)
            econ_tot[b] += 1
            if k in ops and ops[k]["start_holder"]:
                econ_op[b] += 1
        holders = Counter()
        holder_agent: dict[str, Counter] = defaultdict(Counter)
        for k in op_keys:
            for h in ops[k]["holders"]:
                holders[h["player_id"]] += 1
                holder_agent[h["player_id"]][h["agent"]] += 1
        shifts = [(k, p) for k in op_keys for p in ops[k]["pickups"]]

        # Engagement positions of holders while holding.
        samples = []
        if op_keys:
            q = ",".join("?" * len(sd.game_ids))
            srows = store.rows(f"""SELECT * FROM samples WHERE team_id = ? AND game_id IN ({q}) AND t >= 0
                                   AND src IN ('damage_dealt','damage_taken','kill','death','ability','plant_snapshot')""",
                               [scope.team_id, *sd.game_ids])
            hold_idx = {}
            for k in op_keys:
                for h in ops[k]["holders"]:
                    hold_idx[(k[0], k[1], h["player_id"])] = h
            for s in srows:
                h = hold_idx.get((s["game_id"], s["round_no"], s["player_id"]))
                if not h:
                    continue
                if h["from_t"] is not None and s["t"] < h["from_t"]:
                    continue
                if h["death_t"] is not None and s["t"] > h["death_t"] + 0.01:
                    continue
                samples.append(s)

        buckets = []
        for lo, hi, label in TIME_BUCKETS:
            bs = [s for s in samples if lo <= s["t"] < hi]
            b_rounds = {(s["game_id"], s["round_no"]) for s in bs}
            clusters = []
            if len(bs) >= 3:
                xy = np.array([[s["x"], s["y"]] for s in bs])
                labels = DBSCAN(eps=450, min_samples=3).fit_predict(xy)
                for lab in set(labels) - {-1}:
                    mem = [bs[i] for i in np.flatnonzero(labels == lab)]
                    mr = {(m["game_id"], m["round_no"]) for m in mem}
                    pts = np.array([[m["x"], m["y"]] for m in mem])
                    c = np.median(pts, axis=0)
                    fw = maps.forwardness(scope.map, side, float(c[0]), float(c[1]))
                    site_id, site_d = maps.nearest_site(scope.map, float(c[0]), float(c[1]))
                    clusters.append({
                        "x": float(c[0]), "y": float(c[1]),
                        "radius": float(max(200.0, np.percentile(np.hypot(pts[:, 0] - c[0], pts[:, 1] - c[1]), 80))),
                        "samples": len(mem),
                        "rate": stats.rate(len(mr), len(b_rounds)).as_dict(),
                        "forwardness": fw, "near_site": site_id, "site_distance_cm": site_d,
                        "players": [{"name": names.get(p, p), "samples": n} for p, n in Counter(m["player_id"] for m in mem).most_common()],
                        "evidence": [round_ref(sd, g, r) for g, r in sorted(mr)][:40],
                    })
                clusters.sort(key=lambda c: -c["rate"]["k"])
            if lo == 0:
                # Early spots: measure directly how many Operator rounds use the spot before and after the split.
                for c in clusters:
                    pr = spot_presence(samples, op_keys, c["x"], c["y"], c["radius"], split=hi)
                    pr["before_evidence"] = [round_ref(sd, g, r) for g, r in pr.pop("before_rounds")][:40]
                    pr["after_evidence"] = [round_ref(sd, g, r) for g, r in pr.pop("after_rounds")][:40]
                    c["presence"] = pr
            buckets.append({"label": label, "from": lo, "to": hi, "samples": len(bs), "rounds": len(b_rounds),
                            "clusters": clusters})

        # Forwardness vs league.
        fw_team = [maps.forwardness(scope.map, side, s["x"], s["y"]) for s in samples]
        fw_team = [v for v in fw_team if v is not None]
        league = _league_forwardness(scope.map, side, scope.team_id) if fw_team else np.array([])
        aggr = None
        if fw_team and len(league) >= 30:
            med = float(np.median(fw_team))
            aggr = {"median": med, "league_median": float(np.median(league)),
                    "percentile": float((league < med).mean() * 100), "samples": len(fw_team), "league_samples": int(len(league))}
        early = [v for s, v in zip(samples, [maps.forwardness(scope.map, side, s["x"], s["y"]) for s in samples]) if v is not None and s["t"] < 20]

        # Operator kills and deaths.
        q = ",".join("?" * len(sd.game_ids)) if sd.game_ids else "''"
        kills = store.rows(f"SELECT * FROM kills WHERE killer_team = ? AND weapon = ? AND game_id IN ({q})",
                           [scope.team_id, OP, *sd.game_ids]) if sd.game_ids else []
        kills = [k for k in kills if (k["game_id"], k["round_no"]) in rk]
        opening_kills = [k for k in kills if k["opening"]]
        holder_ids = {(k[0], k[1], h["player_id"]) for k in op_keys for h in ops[k]["holders"]}
        deaths = store.rows(f"SELECT * FROM kills WHERE victim_team = ? AND game_id IN ({q})",
                            [scope.team_id, *sd.game_ids]) if sd.game_ids else []
        op_deaths = [d for d in deaths if (d["game_id"], d["round_no"], d["victim_id"]) in holder_ids]
        # Engagement timing histogram (5 s bins) for the time-profile chart.
        hist = Counter(int(s["t"] // 5) * 5 for s in samples if s["t"] < 100)
        op_round_wins = sum(1 for k in op_keys if rk[k]["won"])
        non_op = [k for k in rk if k not in ops]
        out["sides"][side] = {
            "rounds": len(rk),
            "op_rounds": len(op_keys),
            "op_rate": stats.rate(sum(1 for k in op_keys if ops[k]["start_holder"]), len(rk)).as_dict(),
            "by_economy": {b: stats.rate(econ_op[b], econ_tot[b]).as_dict() for b in ("pistol", "eco", "half", "full")},
            "holders": [{"player_id": p, "name": names.get(p, p), "rounds": n,
                         "share": n / max(1, len(op_keys)), "agents": dict(holder_agent[p])} for p, n in holders.most_common()],
            "possession_shifts": [{"player": names.get(p["player_id"], p["player_id"]), "t": p["t"], **round_ref(sd, k[0], k[1])} for k, p in shifts][:40],
            "time_buckets": buckets,
            "aggression": aggr,
            "early_forwardness_median": float(np.median(early)) if early else None,
            "engagement_histogram": [{"t": t, "samples": hist[t]} for t in range(0, 100, 5)],
            "kills": len(kills),
            "opening_kills": len(opening_kills),
            "opening_kill_rate": stats.rate(len(opening_kills), len(op_keys)).as_dict() if op_keys else None,
            "opening_kill_points": [{"x": k["killer_x"], "y": k["killer_y"], "vx": k["victim_x"], "vy": k["victim_y"], "t": k["t"],
                                     **round_ref(sd, k["game_id"], k["round_no"])} for k in opening_kills if k["killer_x"] is not None],
            "deaths_with_op": [{"x": d["victim_x"], "y": d["victim_y"], "t": d["t"], "opening": bool(d["opening"]),
                                **round_ref(sd, d["game_id"], d["round_no"])} for d in op_deaths if d["victim_x"] is not None],
            "points": [{"x": s["x"], "y": s["y"], "t": s["t"], "player": names.get(s["player_id"], s["player_id"]), "src": s["src"]} for s in samples],
            "round_win": {"with_op": stats.rate(op_round_wins, len(op_keys)).as_dict() if op_keys else None,
                          "without_op": stats.rate(sum(1 for k in non_op if rk[k]["won"]), len(non_op)).as_dict() if non_op else None},
        }
    return out
