"""Attack patterns: where and how fast a team executes, per economy state.

A round's executed site is where the spike was planted (data-derived site clusters). Rounds without a plant
are counted separately rather than guessed. Everything is reported per economy bucket (pistol, eco, half,
full); there is no pooled bucket, because pooling mixes buys that play out differently.

A site *lean* is judged against two references, not against 0:

* chance: 1 / k, with k the number of sites on the map
* the league: the share of other teams' plants on that site in the same economy bucket

A bucket leans to a site only when the lower bound of the team's share is above both, and the team planted at
least MIN_PLANTS times in that bucket from at least ``stats.MIN_GAMES`` games. The bound is Bonferroni-corrected
over every economy-site cell tested for the team, map and side (each economy bucket with a plant, times the
sites), so that looking at up to 4 x 3 cells does not let a chance lean through; and, like every team rate, it
allows for rounds of one game being alike (``stats.game_rate``).
"""
from __future__ import annotations

import functools
from collections import Counter, defaultdict
from typing import Callable, Iterable

from sightline.analysis import maps, stats, store
from sightline.analysis.operator import economy_bucket
from sightline.analysis.scope import Scope, round_ref, team_games

ECONOMIES = ("pistol", "eco", "half", "full")
MIN_LEAGUE_PLANTS = 20
MIN_PLANTS = 6  # below this a Wilson bound can clear 1/3 on 2 of 2 plants; too few to call a lean
MAX_EVIDENCE = 40


def plant_site(map_name: str, r: dict) -> str:
    if r["plant_x"] is None:
        return "no_plant"
    site, _ = maps.nearest_site(map_name, r["plant_x"], r["plant_y"])
    return site or "unknown"


def timing(ts: Iterable[float | None]) -> dict | None:
    ts = sorted(t for t in ts if t is not None)
    if not ts:
        return None
    return {"median": ts[len(ts) // 2], "p25": ts[len(ts) // 4], "p75": ts[(3 * len(ts)) // 4], "n": len(ts)}


def lean(r: dict, n_sites: int, league: dict | None, lo: float | None = None) -> dict:
    """Is the team's share on one site above chance (1/k) and above the league's share for that site?

    ``lo`` is the lower bound the test uses (the corrected one from ``corrected_bound``); by default the rate's own.
    The league reference counts only when it rests on at least MIN_LEAGUE_PLANTS plants; without it no lean
    is called, because one of the two references is missing."""
    lo = r["lo"] if lo is None else lo
    chance = 1.0 / n_sites if n_sites else None
    league_ok = bool(league) and league["n"] >= MIN_LEAGUE_PLANTS
    # Plants from fewer than stats.MIN_GAMES games are shown but never called a lean (rounds of one game
    # share a plan, so they are not independent).
    enough_games = r.get("games_k") is None or r["games_k"] >= stats.MIN_GAMES
    is_lean = (chance is not None and league_ok and r["n"] >= MIN_PLANTS and enough_games
               and lo > chance and lo > league["p"])
    return {"chance": chance, "league": league if league_ok else None, "lean": is_lean}


def corrected_bound(k_keys, n_keys, k: int, n: int, tests: int) -> float:
    """The lower bound of a plant share at the Bonferroni level for ``tests`` cells (``stats.bonferroni_z``),
    allowing for rounds of one game being alike when the round keys are known (else plain Wilson at that z)."""
    z = stats.bonferroni_z(tests)
    if k_keys is None:
        return stats.wilson(k, n, z)[0]
    return stats.game_rate(stats.per_game_counts(k_keys, n_keys), z)["lo"]


def summarise(rounds: list[dict], site_ids: list[str], site_of: Callable[[dict], str],
              league: dict[str, dict[str, dict]], ref: Callable[[dict], dict] | None = None) -> dict:
    """Per-economy plant shares, timing, win rates, leans and evidence for one team's attack rounds.

    ``rounds`` need ``round_no``, ``att_loadout``, ``plant_t`` and ``won`` plus whatever ``site_of`` reads.
    ``league`` is economy -> site -> rate dict of other teams' plants (see ``league_shares``)."""
    groups: dict[str, list[tuple[dict, str]]] = defaultdict(list)
    for r in rounds:
        groups[economy_bucket(r["round_no"], r["att_loadout"])].append((r, site_of(r)))
    out = {}
    # Every economy-site cell looked at: each bucket with at least one plant, times the sites. The correction
    # counts all of them, not only the cells that meet the minimums (as for opening-duel areas).
    tests = len(site_ids) * sum(1 for rs in groups.values() if any(s != "no_plant" for _, s in rs))
    for b in ECONOMIES:
        rs = groups.get(b)
        if not rs:
            continue
        c = Counter(s for _, s in rs)
        planted = sum(v for k, v in c.items() if k != "no_plant")
        shares = {s: stats.rate(c.get(s, 0), planted).as_dict() for s in site_ids}
        keys = None
        if all("game_id" in r for r, _ in rs):  # distinct games behind each share (k) and behind all plants (n)
            planted_keys = [(r["game_id"], r["round_no"]) for r, q in rs if q != "no_plant"]
            keys = {s: [(r["game_id"], r["round_no"]) for r, q in rs if q == s] for s in site_ids}
            shares = {s: stats.with_games(shares[s], keys[s], planted_keys) for s in site_ids}
        bound = {s: corrected_bound(keys[s] if keys else None, planted_keys if keys else None,
                                    shares[s]["k"], planted, tests) for s in site_ids} if planted else {}
        refs = {s: lean(shares[s], len(site_ids), league.get(b, {}).get(s), bound.get(s)) for s in site_ids}
        wins: dict[str, list[int]] = defaultdict(lambda: [0, 0])
        for r, s in rs:
            wins[s][0] += 1 if r["won"] else 0
            wins[s][1] += 1
        site_win = {s: stats.rate(w, n).as_dict() for s, (w, n) in wins.items()}
        if keys is not None:  # rounds won after planting there, over rounds planted there: game-allowing interval
            site_win = {s: stats.keyed_rate([(r["game_id"], r["round_no"]) for r, q in rs if q == s and r["won"]],
                                            [(r["game_id"], r["round_no"]) for r, q in rs if q == s]) for s in wins}
        out[b] = {
            "rounds": len(rs),
            "planted": planted,
            "no_plant": c.get("no_plant", 0),
            "sites": shares,
            "chance": (1.0 / len(site_ids)) if site_ids else None,
            "league": {s: refs[s]["league"] for s in site_ids},
            "leans": [s for s in site_ids if refs[s]["lean"]],
            "tests": tests,  # economy-site cells the lean test is corrected for
            "lean_bound": bound,  # each site's corrected lower bound, the one the lean test uses
            "predictability": stats.predictability([c.get(s, 0) for s in site_ids]) if planted else None,
            "plant_timing": {s: t for s in site_ids if (t := timing(r["plant_t"] for r, q in rs if q == s))},
            "site_win": site_win,
            "evidence": {s: [ref(r) for r, q in rs if q == s][:MAX_EVIDENCE] for s in c} if ref else {},
            "evidence_total": dict(c),
        }
    return out


@functools.lru_cache(maxsize=64)
def _league_rounds(map_name: str) -> tuple[dict, ...]:
    """Every attack round on the map in valid games, with the attacking team: the same games the scouted team's
    own rounds and the setup baselines are counted from. Low-rate games are included: ``low_rate`` describes the
    1 Hz ability supplement, and plant positions come from the GRID plant event itself."""
    return tuple(store.rows("""
        SELECT r.att_team, r.round_no, r.att_loadout, r.plant_x, r.plant_y FROM rounds r JOIN games g ON g.game_id = r.game_id
        WHERE g.map = ? AND g.valid = 1""", (map_name,)))


def league_shares(rounds: Iterable[dict], team_id: str, site_ids: list[str],
                  site_of: Callable[[dict], str]) -> dict[str, dict[str, dict]]:
    """economy -> site -> share of *other* teams' plants on that site, in that economy bucket."""
    c: dict[str, Counter] = defaultdict(Counter)
    for r in rounds:
        if r["att_team"] == team_id:
            continue
        s = site_of(r)
        if s == "no_plant":
            continue
        c[economy_bucket(r["round_no"], r["att_loadout"])][s] += 1
    return {b: {s: stats.rate(cnt.get(s, 0), sum(cnt.values())).as_dict() for s in site_ids} for b, cnt in c.items()}


def attack_patterns(scope: Scope) -> dict:
    sd = team_games(Scope(**{**scope.__dict__, "side": "attacker"}))
    rounds = [r for r in sd.rounds if r["side"] == "attacker"]
    site_list = maps.sites(scope.map)
    site_ids = [s["id"] for s in site_list]
    site_of = functools.partial(plant_site, scope.map)
    league = league_shares(_league_rounds(scope.map), scope.team_id, site_ids, site_of)
    return {
        "rounds": len(rounds),
        "sites": site_list,
        "by_economy": summarise(rounds, site_ids, site_of, league,
                                ref=lambda r: round_ref(sd, r["game_id"], r["round_no"])),
    }
