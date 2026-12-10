"""Attack patterns: where and how fast a team executes, split by economy state.

A round's executed site is where the spike was planted (data-derived site clusters). Rounds without a plant
are counted separately rather than guessed."""
from __future__ import annotations

from collections import Counter, defaultdict

from sightline.analysis import maps, stats
from sightline.analysis.operator import economy_bucket
from sightline.analysis.scope import Scope, round_ref, team_games


def attack_patterns(scope: Scope) -> dict:
    sd = team_games(Scope(**{**scope.__dict__, "side": "attacker"}))
    rounds = [r for r in sd.rounds if r["side"] == "attacker"]
    site_list = maps.sites(scope.map)
    by_econ: dict[str, Counter] = defaultdict(Counter)
    plant_times: dict[str, list[float]] = defaultdict(list)
    ev: dict[str, list] = defaultdict(list)
    wins: dict[str, Counter] = defaultdict(Counter)
    for r in rounds:
        b = economy_bucket(r["round_no"], r["att_loadout"])
        if r["plant_x"] is None:
            site = "no_plant"
        else:
            site, d = maps.nearest_site(scope.map, r["plant_x"], r["plant_y"])
            site = site or "unknown"
            plant_times[site].append(r["plant_t"])
        by_econ[b][site] += 1
        by_econ["all"][site] += 1
        wins[site]["n"] += 1
        wins[site]["w"] += 1 if r["won"] else 0
        ev[site].append(round_ref(sd, r["game_id"], r["round_no"]))
    sites_ids = [s["id"] for s in site_list]
    out = {"rounds": len(rounds), "sites": site_list, "by_economy": {}, "plant_timing": {}, "site_win": {}, "evidence": {}}
    for b, c in by_econ.items():
        planted = sum(v for k, v in c.items() if k != "no_plant")
        out["by_economy"][b] = {
            "rounds": sum(c.values()),
            "planted": planted,
            "sites": {s: stats.rate(c.get(s, 0), planted).as_dict() for s in sites_ids},
            "no_plant": c.get("no_plant", 0),
            "predictability": stats.predictability([c.get(s, 0) for s in sites_ids]) if planted else None,
        }
    for s, ts in plant_times.items():
        ts = sorted(ts)
        out["plant_timing"][s] = {"median": ts[len(ts) // 2], "p25": ts[len(ts) // 4], "p75": ts[(3 * len(ts)) // 4], "n": len(ts)}
    for s, w in wins.items():
        out["site_win"][s] = stats.rate(w["w"], w["n"]).as_dict()
    out["evidence"] = {s: v[:40] for s, v in ev.items()}
    return out
