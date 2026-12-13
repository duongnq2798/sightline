"""The board's per-map league summary (SELF_REVIEW issue 50): a stated rule per kind, ranked by the board's score, at
most three lines, every share with its count, and one line when nothing qualifies. Synthetic findings only."""
import re

from sightline.analysis import findings, stats


def _r(k, n):
    return stats.rate(k, n).as_dict()


def _setup(fid, score, label, lift, area_lift, radius=320.0):
    base, area = _r(40, 1000), {**_r(190, 1000), "radius": 800.0}
    return {"id": fid, "kind": "utility_setup", "title": f"Setup {fid}", "score": score, "rate": _r(50, 79), "label": label,
            "baseline": base, "lift": lift, "area_baseline": area, "area_lift": area_lift,
            "layer": {"type": "setup", "setup": {"radius": radius}}}


def _other(fid, kind, score, **kw):
    return {"id": fid, "kind": kind, "title": f"{kind} {fid}", "score": score, "rate": _r(12, 60), "baseline": _r(20, 1000), **kw}


def test_the_rule_per_kind():
    q = findings.summary_qualifies
    assert q(_setup("a", 0.5, "team_specific", 15.4, 3.4))
    for label in ("spot_only", "map_standard", "between", None):
        assert not q(_setup("b", 0.5, label, 2.5, 1.2))
    assert q(_other("d", "opening_duel", 0.3)) and q(_other("s", "attack_site", 0.3))
    assert q(_other("o", "operator_usage", 0.3, league_difference={"direction": "more"}))
    assert q(_other("o", "operator_usage", 0.3, league_difference={"direction": "less"}))
    assert not q(_other("o", "operator_usage", 0.3, league_difference={"direction": "same"}))
    assert not q(_other("o", "operator_usage", 0.3))  # too few rounds to compare
    assert not q(_other("p", "operator_position", 0.9)) and not q(_other("f", "operator_forwardness", 0.9))


def test_ranked_by_score_at_most_three_with_counts():
    fs = [_setup("low", 0.2, "team_specific", 15.4, 3.4), _other("d", "opening_duel", 0.6), _other("s", "attack_site", 0.5),
          _setup("top", 0.9, "team_specific", 15.4, 3.4), _setup("no", 0.95, "spot_only", 2.5, 1.2),
          _other("p", "operator_position", 0.99)]
    s = findings.league_summary(fs)
    assert [l["id"] for l in s["lines"]] == ["top", "d", "s"] and s["empty"] is None
    # A setup is compared with the circle its smaller lift comes from: here the 8 m area.
    assert s["lines"][0]["text"] == "63% (50/79) against other teams' 19% (190/1000) within 8 m"
    assert s["lines"][1]["text"] == "20% (12/60) against other teams' 2% (20/1000)"
    for l in s["lines"]:
        for m in re.finditer(r"\d+(?:\.\d)?%", l["text"]):
            assert re.match(r" \(\d+/\d+\)", l["text"][m.end():]), l["text"]


def test_a_setup_whose_own_circle_lift_is_smaller_is_compared_in_its_own_circle():
    s = findings.league_summary([_setup("x", 0.5, "team_specific", 2.2, 3.4)])
    assert s["lines"][0]["text"] == "63% (50/79) against other teams' 4% (40/1000) within 3.2 m"


def test_one_line_when_nothing_qualifies():
    s = findings.league_summary([_setup("b", 0.5, "map_standard", 1.1, 0.9), _other("p", "operator_position", 0.9)])
    assert s["lines"] == [] and s["empty"] == findings.SUMMARY_EMPTY
    assert findings.league_summary([])["empty"] == findings.SUMMARY_EMPTY
    assert "twice the league" in s["rule"] and "excludes zero" in s["rule"]
