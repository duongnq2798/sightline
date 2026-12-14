"""One map-standard rule for the label, the chip, the score and the self-scout kind (SELF_REVIEW issue 56): the
smaller of a setup's two lifts under 1.25, with a usable baseline. Synthetic setups only.

Cloud9 Lotus Toxic Screen at A Lobby was labelled "between" (own-circle lift 1.6) but scored with the map-standard
factor and given the map_standard self-scout kind (area lift 1.0)."""
from sightline.analysis import findings, stats


def _rate(k, n):
    return stats.rate(k, n).as_dict()


def _setup(k, n, own_k, area_k, league_n=1000, radius=320.0, area_radius=800.0):
    r, base, area = _rate(k, n), _rate(own_k, league_n), {**_rate(area_k, league_n), "radius": area_radius}
    return {"radius": radius, "rate_agent": r, "rate_side": r, "baseline": base, "lift": r["p"] / base["p"] if base["p"] else None,
            "area_baseline": area, "area_lift": r["p"] / area["p"] if area["p"] else None}


def test_the_lobby_case_is_map_standard_everywhere():
    s = _setup(65, 79, 470, 810)  # 82%: own-circle lift 1.75, area lift 1.02
    eff, base, by_area = findings.smaller_lift(s)
    assert by_area and eff < 1.25
    assert findings.setup_label(s) == "map_standard"
    assert findings.is_setup_map_standard(s)
    assert findings._distinctiveness(eff, base) == 0.35  # the score's map-standard factor
    assert findings.is_map_standard_for_self_scout(eff, base)
    assert findings.setup_context(s).startswith("Map-standard: within 8 m, other teams do the same about as often")


def test_spot_only_whose_area_lift_is_under_1_25_is_map_standard():
    s = _setup(50, 79, 200, 600)  # own lift 3.2, area 1.05
    assert findings.setup_label(s) == "map_standard"


def test_the_other_labels_are_unchanged():
    assert findings.setup_label(_setup(50, 79, 41, 187)) == "team_specific"  # lifts 15.4 and 3.4
    assert findings.setup_label(_setup(50, 79, 148, 400)) == "spot_only"  # 4.3 and 1.58
    assert findings.setup_label(_setup(50, 79, 350, 420)) == "between"  # 1.81 and 1.51


def test_label_score_and_kind_agree_on_a_table_of_setups():
    """For every setup in a small synthetic table, the four uses give the same answer."""
    for own_k in (50, 148, 300, 470, 520, 600, 700):
        for extra in (0, 50, 150, 300):
            s = _setup(55, 79, own_k, min(own_k + extra, 999))
            eff, base, _ = findings.smaller_lift(s)
            ms = findings.setup_label(s) == "map_standard"
            assert ms == findings.is_setup_map_standard(s)
            assert ms == (findings._distinctiveness(eff, base) == 0.35)
            assert ms == findings.is_map_standard_for_self_scout(eff, base)


def test_no_baseline_is_never_map_standard():
    s = _setup(65, 79, 4, 9, league_n=10)
    assert findings.setup_label(s) is None and not findings.is_setup_map_standard(s)
