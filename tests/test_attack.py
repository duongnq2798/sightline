"""Attack site preference and plant timing (SELF_REVIEW issue 4). Synthetic rounds only: no GRID data.

Rounds carry their plant site directly (``site``), so no map geometry or store is needed."""
from sightline.analysis import attack, findings, stats

SITES = ["S1", "S2"]
FULL, ECO, PISTOL = 20000, 1000, 800  # loadouts: full buy, eco; pistol is decided by round number


def _site(r):
    return r["site"]


def _rounds(spec, loadout=FULL, start=2, won=True, team="T1"):
    """spec: list of (site, plant_t). Round numbers start at ``start`` and skip the pistol rounds 1 and 13."""
    out, n = [], start
    for site, t in spec:
        while n in (1, 13):
            n += 1
        out.append({"round_no": n, "att_loadout": loadout, "plant_t": t, "won": won, "site": site,
                    "att_team": team, "game_id": f"G{len(out) % 3}"})  # spread over 3 games
        n += 1
    return out


def _league(full_s1, full_s2):
    rs = _rounds([("S1", 50)] * full_s1 + [("S2", 50)] * full_s2, team="OTHER")
    return attack.league_shares(rs, "T1", SITES, _site)


def test_lean_needs_the_lower_bound_above_chance_and_league():
    r = stats.rate(18, 20).as_dict()  # lower bound ~0.70
    league = stats.rate(30, 60).as_dict()
    assert attack.lean(r, 2, league)["lean"] is True
    # Above chance (0.5) but not above a league that plants this site 80% of the time.
    assert attack.lean(r, 2, stats.rate(80, 100).as_dict())["lean"] is False
    # Not above chance with 2 sites: 12/20 has a lower bound under 0.5 even though p = 0.6.
    assert attack.lean(stats.rate(12, 20).as_dict(), 2, stats.rate(10, 100).as_dict())["lean"] is False


def test_no_lean_on_a_handful_of_plants():
    # 2 of 2 has a Wilson lower bound of ~0.34, just above chance with 3 sites.
    r = stats.rate(2, 2).as_dict()
    assert r["lo"] > 1 / 3
    assert attack.lean(r, 3, stats.rate(30, 129).as_dict())["lean"] is False


def test_no_lean_without_a_league_reference():
    r = stats.rate(19, 20).as_dict()
    assert attack.lean(r, 2, None)["lean"] is False
    thin = stats.rate(1, attack.MIN_LEAGUE_PLANTS - 1).as_dict()
    res = attack.lean(r, 2, thin)
    assert res["lean"] is False and res["league"] is None


def test_chance_is_one_over_the_number_of_sites():
    r = stats.rate(10, 20).as_dict()
    assert attack.lean(r, 2, None)["chance"] == 0.5
    assert abs(attack.lean(r, 3, None)["chance"] - 1 / 3) < 1e-12
    assert attack.lean(r, 0, None)["chance"] is None


def test_buckets_are_per_economy_and_there_is_no_all_bucket():
    rs = _rounds([("S1", 40)] * 5, loadout=FULL) + _rounds([("S2", 80)] * 3, loadout=ECO, start=20)
    out = attack.summarise(rs, SITES, _site, {})
    assert set(out) == {"full", "eco"}
    assert "all" not in out
    assert out["full"]["sites"]["S1"]["k"] == 5 and out["eco"]["sites"]["S2"]["k"] == 3


def test_plant_timing_is_computed_per_economy_not_pooled():
    rs = _rounds([("S1", 30), ("S1", 32), ("S1", 34)], loadout=FULL) + _rounds([("S1", 90), ("S1", 92), ("S1", 94)], loadout=ECO, start=20)
    out = attack.summarise(rs, SITES, _site, {})
    assert out["full"]["plant_timing"]["S1"]["median"] == 32
    assert out["eco"]["plant_timing"]["S1"]["median"] == 92
    assert out["full"]["plant_timing"]["S1"]["n"] == 3


def test_pistol_rounds_go_to_the_pistol_bucket():
    rs = [{"round_no": 1, "att_loadout": PISTOL, "plant_t": 50, "won": True, "site": "S1"},
          {"round_no": 13, "att_loadout": FULL, "plant_t": 50, "won": False, "site": "no_plant"}]
    out = attack.summarise(rs, SITES, _site, {})
    assert set(out) == {"pistol"}
    assert out["pistol"]["planted"] == 1 and out["pistol"]["no_plant"] == 1


def test_league_excludes_the_scouted_team_and_no_plant_rounds():
    rs = _rounds([("S1", 50)] * 10, team="T1") + _rounds([("S2", 50)] * 4 + [("no_plant", None)] * 3, team="T2")
    lg = attack.league_shares(rs, "T1", SITES, _site)
    assert lg["full"]["S2"]["k"] == 4 and lg["full"]["S2"]["n"] == 4
    assert lg["full"]["S1"]["k"] == 0


def test_summary_marks_the_lean_and_carries_both_references():
    team = _rounds([("S2", 45)] * 18 + [("S1", 60)] * 2)
    out = attack.summarise(team, SITES, _site, _league(30, 30))
    full = out["full"]
    assert full["leans"] == ["S2"]
    assert full["chance"] == 0.5
    assert full["league"]["S2"]["p"] == 0.5


def test_no_lean_when_the_league_does_the_same():
    team = _rounds([("S2", 45)] * 18 + [("S1", 60)] * 2)
    out = attack.summarise(team, SITES, _site, _league(5, 95))
    assert out["full"]["leans"] == []
    assert findings.attack_site_findings(out, self_scout=False) == []


def test_finding_text_states_chance_and_league():
    team = _rounds([("S2", 45)] * 18 + [("S1", 60)] * 2)
    out = attack.summarise(team, SITES, _site, _league(30, 30))
    (f,) = findings.attack_site_findings(out, self_scout=False)
    assert f["id"] == "attack:full:S2"
    assert "90% of their full-buy plants are on S2 (18/20 across 3 games)" in f["statement"]
    assert "chance is 50%" in f["statement"]
    assert "the league plants S2 in 50% of full-buy plants (30/60)" in f["statement"]
    assert "Median full-buy plant on S2 around 0:45 into the round (18 plants)" in f["statement"]
    assert f["baseline"]["n"] == 60
    assert f["rate_label"] == "full-buy plants on S2"  # what 18/20 counts (issue 29)
    assert f["rate_label_short"] == "full-buy plants"  # the title names the site (issue 46)


def test_findings_never_use_an_all_bucket():
    team = _rounds([("S2", 45)] * 18 + [("S1", 60)] * 2)
    out = attack.summarise(team, SITES, _site, _league(30, 30))
    out["all"] = out["full"]
    assert all(not f["id"].startswith("attack:all") for f in findings.attack_site_findings(out, self_scout=False))


def test_no_lean_from_fewer_than_three_games():
    r = stats.with_games(stats.rate(19, 20).as_dict(), [("G1", i) for i in range(19)],
                         [("G1", i) for i in range(20)])
    assert r["games_k"] == 1
    assert attack.lean(r, 2, stats.rate(30, 60).as_dict())["lean"] is False
    three = {**r, "games_k": 3}
    assert attack.lean(three, 2, stats.rate(30, 60).as_dict())["lean"] is True


def test_summary_counts_the_games_behind_each_share():
    out = attack.summarise(_rounds([("S2", 40)] * 9 + [("S1", 40)]), SITES, _site, {})
    assert (out["full"]["sites"]["S2"]["games_k"], out["full"]["sites"]["S2"]["games_n"]) == (3, 3)
    assert out["full"]["sites"]["S1"]["games_k"] == 1


# --- issue 41: the lean test is corrected for the economy-site cells tested -----------------------------------

S3 = ["S1", "S2", "S3"]


def _league3():
    """Other teams' full-buy plants: 28 of 60 on S1 (46.7%), the rest on S2 and S3."""
    return attack.league_shares(_rounds([("S1", 50)] * 28 + [("S2", 50)] * 16 + [("S3", 50)] * 16, team="OTHER"),
                                "T1", S3, _site)


def test_the_correction_counts_every_economy_with_a_plant_times_the_sites():
    team = _rounds([("S1", 40)] * 10 + [("S2", 40)] * 2)
    assert attack.summarise(team, S3, _site, {})["full"]["tests"] == 3
    eco = _rounds([("S2", 40)] * 3, loadout=ECO, start=30)
    no_plant = _rounds([("no_plant", None)] * 4, loadout=PISTOL, start=1)  # a bucket with no plant is not tested
    out = attack.summarise(team + eco + no_plant, S3, _site, {})
    assert out["full"]["tests"] == out["eco"]["tests"] == 6
    assert set(out["full"]["lean_bound"]) == set(S3)


def test_a_lean_that_holds_for_one_bucket_is_dropped_once_more_cells_are_tested():
    team = _rounds([("S1", 40)] * 10 + [("S2", 40)] + [("S3", 40)])  # 10 of 12 full-buy plants on S1, 3 games
    one = attack.summarise(team, S3, _site, _league3())["full"]
    assert one["leans"] == ["S1"] and one["tests"] == 3
    assert one["lean_bound"]["S1"] < one["sites"]["S1"]["lo"]  # corrected for 3 cells: below the 95% bound …
    assert one["lean_bound"]["S1"] > 28 / 60  # … but still above the league
    two = attack.summarise(team + _rounds([("S2", 40)] * 3, loadout=ECO, start=30), S3, _site, _league3())["full"]
    assert two["tests"] == 6 and two["lean_bound"]["S1"] < 28 / 60 < two["sites"]["S1"]["lo"]
    assert two["leans"] == []  # the uncorrected 95% bound would have called it


def test_the_corrected_bound_allows_for_games_and_matches_bonferroni_z():
    k_keys = [("G1", r) for r in range(10)]
    n_keys = k_keys + [("G2", r) for r in range(10)] + [("G3", r) for r in range(10)]  # all in one of 3 games
    z = stats.bonferroni_z(12)
    assert attack.corrected_bound(None, None, 10, 30, 12) == stats.wilson(10, 30, z)[0]
    assert attack.corrected_bound(k_keys, n_keys, 10, 30, 12) == stats.game_rate([(10, 10), (0, 10), (0, 10)], z)["lo"]
    assert attack.corrected_bound(k_keys, n_keys, 10, 30, 12) < stats.wilson(10, 30, z)[0]


def test_lean_uses_the_bound_it_is_given():
    r = stats.rate(18, 20).as_dict()
    assert attack.lean(r, 2, stats.rate(30, 60).as_dict())["lean"] is True
    assert attack.lean(r, 2, stats.rate(30, 60).as_dict(), lo=0.49)["lean"] is False


def test_the_finding_says_the_bound_is_corrected_and_for_how_many_cells():
    team = _rounds([("S1", 40)] * 10 + [("S2", 40)] + [("S3", 40)])
    (f,) = findings.attack_site_findings(attack.summarise(team, S3, _site, _league3()), self_scout=False)
    assert f["context"].startswith("Called a lean because the lower bound (")
    assert "), corrected for the 3 economy-site cells tested, is above both chance and the league share." in f["context"]
    assert f["score"] == f["rate"]["lo"]  # ranked by the 95% bound, as before


def test_site_win_rates_allow_for_rounds_of_one_game_being_alike():
    # Issue 43: the win rate after planting a site is built from round keys like the plant shares.
    rs = _rounds([("S2", 40)] * 9 + [("S1", 40)])
    for i, r in enumerate(rs):
        r["won"] = r["game_id"] != "G0"  # every round of one game lost
    w = attack.summarise(rs, SITES, _site, {})["full"]["site_win"]["S2"]
    assert (w["k"], w["n"], w["games_n"]) == (6, 9, 3)
    assert w["deff"] > 1 and w["lo"] < stats.wilson(6, 9)[0]
