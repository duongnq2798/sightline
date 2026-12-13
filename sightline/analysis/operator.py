"""Operator Tendency & Sniper Profiler.

Possession: a player holds the Operator in a round if it is in their inventory when the buy phase ends, or if
they pick one up during the round (a possession shift, e.g. after the original holder dies).

Positions: GRID does not ship continuous movement tracks, so a holder's position is sampled whenever an event
records it (damage dealt or taken, kills, deaths, ability casts and plant snapshots). These are *engagement
positions*: where the Operator player actually fought from. This is the most tactically relevant subset, but
it is not a full positional trace, and the product says so.

Forwardness: each position is projected on the axis from the holder's own spawn (0) to the enemy spawn (1).
The scouted team's median is ranked against the medians of every other team on the same map and side, each
computed from the same sample sources and the same holding rules (``is_held``). A percentile is reported only
when at least MIN_LEAGUE_TEAMS other teams have MIN_TEAM_SAMPLES positions or more, and it states how many
teams it is over ("further forward than 84% of 23 teams' Operator players on Lotus defense").
"""
from __future__ import annotations

import functools
from collections import Counter, defaultdict

import numpy as np
from sklearn.cluster import DBSCAN

from sightline.analysis import maps, stats, store
from sightline.analysis.scope import Scope, ScopeData, round_ref, team_games

MAX_EVIDENCE = 40
TIME_BUCKETS = [(0, 20, "0–20s"), (20, 40, "20–40s"), (40, 200, "40s+")]
OP = "operator"
# Event sources that record a holder's position. One list for the scouted team and the league.
SAMPLE_SOURCES = ("damage_dealt", "damage_taken", "kill", "death", "ability", "plant_snapshot")
MIN_TEAM_SAMPLES = 20
MIN_LEAGUE_TEAMS = 10


def holding_window(weapon: str | None, op_pickup_t: float | None, death_t: float | None) -> dict | None:
    """When a player held the Operator in a round: from the buy phase (bought) or the pickup, until death."""
    if weapon != OP and op_pickup_t is None:
        return None
    return {"from_t": 0.0 if weapon == OP else op_pickup_t, "death_t": death_t}


def is_held(s: dict, h: dict) -> bool:
    """The holding rule for an engagement position ``s`` of a holder with window ``h``."""
    if s["t"] is None or s["t"] < 0 or s["src"] not in SAMPLE_SOURCES:
        return False
    if h["from_t"] is not None and s["t"] < h["from_t"]:
        return False
    return h["death_t"] is None or s["t"] <= h["death_t"] + 0.01


def rank_forwardness(team_values: list[float], league_medians: dict[str, tuple[float, int]]) -> dict | None:
    """Rank the team's median forwardness against other teams' medians (team id -> (median, samples)).

    Only league teams with MIN_TEAM_SAMPLES positions count. No percentile is given when the team itself has
    fewer than MIN_TEAM_SAMPLES positions or fewer than MIN_LEAGUE_TEAMS league teams qualify."""
    if not team_values:
        return None
    med = float(np.median(team_values))
    eligible = sorted(m for m, n in league_medians.values() if n >= MIN_TEAM_SAMPLES)
    enough = len(team_values) >= MIN_TEAM_SAMPLES and len(eligible) >= MIN_LEAGUE_TEAMS
    return {
        "median": med, "samples": len(team_values),
        "league_teams": len(eligible),
        "league_median": float(np.median(eligible)) if eligible else None,
        # Share of league teams whose median is behind (percentile) or ahead of (forward_of_team) the team's.
        "percentile": float(sum(1 for m in eligible if m < med) / len(eligible) * 100) if enough else None,
        "forward_of_team": float(sum(1 for m in eligible if m > med) / len(eligible) * 100) if enough else None,
        "min_team_samples": MIN_TEAM_SAMPLES, "min_league_teams": MIN_LEAGUE_TEAMS,
    }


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


def rounds_near(samples, keys, cx: float, cy: float, radius: float, lo: float = 0.0, hi: float = float("inf")) -> set:
    """The rounds in ``keys`` with an engagement position within ``radius`` of (cx, cy) at lo <= t < hi."""
    keys, r2 = set(keys), radius * radius
    return {(s["game_id"], s["round_no"]) for s in samples
            if (s["game_id"], s["round_no"]) in keys and lo <= s["t"] < hi
            and (s["x"] - cx) ** 2 + (s["y"] - cy) ** 2 <= r2}


def spot_presence(samples, op_keys, cx: float, cy: float, radius: float, split: float = EARLY_SPLIT_S) -> dict:
    """Of the Operator rounds ``op_keys``, how many have an engagement position within ``radius`` of (cx, cy)
    before ``split`` seconds, and how many after it. Both rates share one denominator (the Operator rounds),
    so "before" and "after" compare like with like. ``samples`` are holder engagement positions with
    ``game_id``, ``round_no``, ``t``, ``x`` and ``y``."""
    keys = set(op_keys)
    before = rounds_near(samples, keys, cx, cy, radius, hi=split)
    after = rounds_near(samples, keys, cx, cy, radius, lo=split)
    return {"split": split, "op_rounds": len(keys),
            "before": stats.with_games(stats.rate(len(before), len(keys)).as_dict(), before, keys),
            "after": stats.with_games(stats.rate(len(after), len(keys)).as_dict(), after, keys),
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
        e["holders"].append({"player_id": p["player_id"], "agent": p["agent"],
                             **holding_window(p["weapon"], p["op_pickup_t"], p["death_t"])})
    return out


@functools.lru_cache(maxsize=64)
def league_op_counts(map_name: str, side: str) -> dict[str, tuple[int, int]]:
    """team id -> (rounds with an Operator bought, rounds) on this map and side, over every valid game (low-rate games
    included, as every league baseline since issue 33). Counted by the same rule as a team's own ``op_rate``: a round
    of the ``rounds`` table the team played on this side, counted when one of its players held the Operator in the
    inventory at the end of the buy phase (``round_players.weapon``)."""
    team_col = "att_team" if side == "attacker" else "def_team"
    n = store.rows(f"""SELECT r.{team_col} team_id, COUNT(*) n FROM rounds r JOIN games g ON g.game_id = r.game_id
                       WHERE g.map = ? AND g.valid = 1 GROUP BY 1""", (map_name,))
    k = store.rows(f"""SELECT r.{team_col} team_id, COUNT(DISTINCT r.game_id || ':' || r.round_no) k
                       FROM rounds r JOIN games g ON g.game_id = r.game_id
                       JOIN round_players rp ON rp.game_id = r.game_id AND rp.round_no = r.round_no AND rp.team_id = r.{team_col}
                       WHERE g.map = ? AND g.valid = 1 AND rp.weapon = ? GROUP BY 1""", (map_name, OP))
    ks = {r["team_id"]: r["k"] for r in k}
    return {r["team_id"]: (ks.get(r["team_id"], 0), r["n"]) for r in n if r["team_id"]}


def league_op_rate(map_name: str, side: str, exclude_team: str) -> dict:
    """Other teams' share of rounds with an Operator bought on this map and side (the scouted team excluded), with its
    plain Wilson interval, as the other league baselines."""
    counts = [v for t, v in league_op_counts(map_name, side).items() if t != exclude_team]
    return stats.rate(sum(k for k, _ in counts), sum(n for _, n in counts)).as_dict()


@functools.lru_cache(maxsize=64)
def league_team_medians(map_name: str, side: str) -> dict[str, tuple[float, int]]:
    """team id -> (median forwardness, positions) of its Operator holders on this map and side, over every valid
    game, using the same sources and holding rules as the scouted team's own positions. Low-rate games are
    included: their positions come from the GRID events' own player state, not the 1 Hz ability supplement."""
    q = ",".join("?" * len(SAMPLE_SOURCES))
    rs = store.rows(f"""
        SELECT rp.team_id, rp.weapon, rp.op_pickup_t, rp.death_t, s.t, s.x, s.y, s.src
        FROM round_players rp JOIN games g ON g.game_id = rp.game_id
        JOIN samples s ON s.game_id = rp.game_id AND s.round_no = rp.round_no AND s.player_id = rp.player_id
        WHERE rp.map = ? AND rp.side = ? AND g.valid = 1
          AND (rp.weapon = ? OR rp.op_pickup_t IS NOT NULL) AND s.t >= 0 AND s.src IN ({q})""",
                    (map_name, side, OP, *SAMPLE_SOURCES))
    vals: dict[str, list[float]] = defaultdict(list)
    for r in rs:
        h = holding_window(r["weapon"], r["op_pickup_t"], r["death_t"])
        if h is None or not is_held(r, h):
            continue
        v = maps.forwardness(map_name, side, r["x"], r["y"])
        if v is not None:
            vals[r["team_id"]].append(v)
    return {t: (float(np.median(v)), len(v)) for t, v in vals.items()}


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
        econ_tot: dict[str, list] = defaultdict(list)
        econ_op: dict[str, list] = defaultdict(list)
        for k, r in rk.items():
            lv = r["att_loadout"] if side == "attacker" else r["def_loadout"]
            b = economy_bucket(r["round_no"], lv)
            econ_tot[b].append(k)
            if k in ops and ops[k]["start_holder"]:
                econ_op[b].append(k)
        holders = Counter()
        holder_rounds: dict[str, set] = defaultdict(set)
        holder_agent: dict[str, Counter] = defaultdict(Counter)
        for k in op_keys:
            for h in ops[k]["holders"]:
                holder_rounds[h["player_id"]].add(k)
                holders[h["player_id"]] += 1
                holder_agent[h["player_id"]][h["agent"]] += 1
        shifts = [(k, p) for k in op_keys for p in ops[k]["pickups"]]

        # Engagement positions of holders while holding.
        samples = []
        if op_keys:
            q = ",".join("?" * len(sd.game_ids))
            qs = ",".join("?" * len(SAMPLE_SOURCES))
            srows = store.rows(f"""SELECT * FROM samples WHERE team_id = ? AND game_id IN ({q}) AND t >= 0
                                   AND src IN ({qs})""", [scope.team_id, *sd.game_ids, *SAMPLE_SOURCES])
            hold_idx = {}
            for k in op_keys:
                for h in ops[k]["holders"]:
                    hold_idx[(k[0], k[1], h["player_id"])] = h
            for s in srows:
                h = hold_idx.get((s["game_id"], s["round_no"], s["player_id"]))
                if h and is_held(s, h):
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
                    pts = np.array([[m["x"], m["y"]] for m in mem])
                    c = np.median(pts, axis=0)
                    radius = float(max(200.0, np.percentile(np.hypot(pts[:, 0] - c[0], pts[:, 1] - c[1]), 80)))
                    # The spot's rate is over all of the side's Operator rounds (the "Rounds with an Operator"
                    # count), not over the rounds with a position in this window: a round counts when the holder
                    # fought inside the drawn circle in this window. In 0-20 s this is exactly the early-Operator
                    # finding's "before" count (spot_presence), so the map and the finding agree.
                    mr = rounds_near(bs, op_keys, float(c[0]), float(c[1]), radius, lo, hi)
                    fw = maps.forwardness(scope.map, side, float(c[0]), float(c[1]))
                    site_id, site_d = maps.nearest_site(scope.map, float(c[0]), float(c[1]))
                    clusters.append({
                        "x": float(c[0]), "y": float(c[1]),
                        "radius": radius,
                        "samples": len(mem),
                        "rate": stats.with_games(stats.rate(len(mr), len(op_keys)).as_dict(), mr, op_keys),
                        "forwardness": fw, "near_site": site_id, "site_distance_cm": site_d,
                        "place": maps.place(scope.map, float(c[0]), float(c[1])),
                        "place_detail": maps.place(scope.map, float(c[0]), float(c[1]), detail=True),
                        "players": [{"name": names.get(p, p), "samples": n} for p, n in Counter(m["player_id"] for m in mem).most_common()],
                        "evidence": [round_ref(sd, g, r) for g, r in sorted(mr)][:MAX_EVIDENCE],
                        "evidence_total": len(mr),
                    })
                clusters.sort(key=lambda c: -c["rate"]["k"])
            if lo == 0:
                # Early spots: measure directly how many Operator rounds use the spot before and after the split.
                for c in clusters:
                    pr = spot_presence(samples, op_keys, c["x"], c["y"], c["radius"], split=hi)
                    for part in ("before", "after"):
                        ks = pr.pop(f"{part}_rounds")
                        pr[f"{part}_evidence"] = [round_ref(sd, g, r) for g, r in ks][:MAX_EVIDENCE]
                        pr[f"{part}_evidence_total"] = len(ks)
                    c["presence"] = pr
            # rounds: Operator rounds with any recorded position in this window (the window's coverage);
            # op_rounds: the denominator of every spot rate, all of the side's Operator rounds.
            buckets.append({"label": label, "from": lo, "to": hi, "samples": len(bs), "rounds": len(b_rounds),
                            "op_rounds": len(op_keys), "clusters": clusters})

        # Forwardness: the team's median ranked against other teams' medians.
        fw_team = [maps.forwardness(scope.map, side, s["x"], s["y"]) for s in samples]
        fw_team = [v for v in fw_team if v is not None]
        league = {t: v for t, v in league_team_medians(scope.map, side).items() if t != scope.team_id} if fw_team else {}
        aggr = rank_forwardness(fw_team, league)
        if aggr:
            # One value per Operator round (the median of that round's held positions), so a round with many
            # recorded fights does not count more than a quiet one; the interval for the team's median is
            # distribution-free (order statistics) over those per-round values.
            per_round: dict[tuple[str, int], list[float]] = defaultdict(list)
            for s in samples:
                v = maps.forwardness(scope.map, side, s["x"], s["y"])
                if v is not None:
                    per_round[(s["game_id"], s["round_no"])].append(v)
            rv = [float(np.median(v)) for v in per_round.values()]
            ci = stats.median_ci(rv)
            lm = aggr["league_median"]
            aggr.update({
                "rounds": len(rv), "games": stats.game_count(per_round),
                "round_median": float(np.median(rv)) if rv else None,
                "round_median_ci": list(ci) if ci else None,
                "rounds_forward": sum(1 for v in rv if lm is not None and v > lm),
                "rounds_back": sum(1 for v in rv if lm is not None and v < lm),
                "round_evidence": [round_ref(sd, g, r) for g, r in sorted(per_round)][:MAX_EVIDENCE],
                "round_evidence_total": len(per_round),
            })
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
        op_bought = [k for k in op_keys if ops[k]["start_holder"]]
        non_op = [k for k in rk if k not in ops]
        # Against other teams on the same map and side (issue 50): the team's rate with its game-allowing interval,
        # the league's with the plain Wilson one, Newcombe's interval on the difference (one test per side).
        op_league = league_op_rate(scope.map, side, scope.team_id)
        op_diff = stats.two_proportion_diff(len(op_bought), len(rk), op_league["k"], op_league["n"],
                                            games1=stats.per_game_counts(op_bought, rk))
        out["sides"][side] = {
            "rounds": len(rk),
            "op_rounds": len(op_keys),
            "op_rate": stats.with_games(stats.rate(len(op_bought), len(rk)).as_dict(), op_bought, rk),
            "op_league": op_league,
            "op_diff": op_diff,
            # Every team rate here allows for rounds of one game being alike (stats.with_games), as elsewhere.
            "by_economy": {b: stats.keyed_rate(econ_op[b], econ_tot[b]) for b in ("pistol", "eco", "half", "full")},
            "holders": [{"player_id": p, "name": names.get(p, p), "rounds": n,
                         "share": n / max(1, len(op_keys)), "rate": stats.keyed_rate(holder_rounds[p], op_keys),
                         "agents": dict(holder_agent[p])} for p, n in holders.most_common()],
            "possession_shifts": [{"player": names.get(p["player_id"], p["player_id"]), "t": p["t"], **round_ref(sd, k[0], k[1])} for k, p in shifts][:MAX_EVIDENCE],
            "possession_shifts_total": len(shifts),
            # The rounds counted in op_rate (an Operator in the inventory when the buy phase ended).
            "op_rate_evidence": [round_ref(sd, g, r) for g, r in sorted(op_bought)][:MAX_EVIDENCE],
            "op_rate_evidence_total": len(op_bought),
            "time_buckets": buckets,
            "aggression": aggr,
            "early_forwardness_median": float(np.median(early)) if early else None,
            "engagement_histogram": [{"t": t, "samples": hist[t]} for t in range(0, 100, 5)],
            "kills": len(kills),
            "opening_kills": len(opening_kills),
            # Rounds with an opening Operator kill, over Operator rounds (one opening kill per round at most).
            "opening_kill_rate": stats.keyed_rate({(k["game_id"], k["round_no"]) for k in opening_kills} & set(op_keys), op_keys) if op_keys else None,
            "opening_kill_points": [{"x": k["killer_x"], "y": k["killer_y"], "vx": k["victim_x"], "vy": k["victim_y"], "t": k["t"],
                                     **round_ref(sd, k["game_id"], k["round_no"])} for k in opening_kills if k["killer_x"] is not None],
            "deaths_with_op": [{"x": d["victim_x"], "y": d["victim_y"], "t": d["t"], "opening": bool(d["opening"]),
                                **round_ref(sd, d["game_id"], d["round_no"])} for d in op_deaths if d["victim_x"] is not None],
            "points": [{"x": s["x"], "y": s["y"], "t": s["t"], "player": names.get(s["player_id"], s["player_id"]), "src": s["src"]} for s in samples],
            "round_win": {"with_op": stats.keyed_rate([k for k in op_keys if rk[k]["won"]], op_keys) if op_keys else None,
                          "without_op": stats.keyed_rate([k for k in non_op if rk[k]["won"]], non_op) if non_op else None},
        }
    return out
