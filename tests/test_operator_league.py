"""Operator usage against the league (SELF_REVIEW issue 50): other teams' rounds on the same map and side, counted by
the same rule as the team's own rate (an Operator in the inventory at the end of the buy phase), the scouted team
excluded; the wording, counter and self-scout kind follow the interval of the difference. Synthetic stores only."""
import re

import pytest

from sightline.analysis import findings, operator, stats
from sightline.analysis.scope import Scope
from tests.synthstore import synth_store  # noqa: F401  (fixture)

MAP = "testmap"


def _store(s, t1_bought, l_bought, rounds=20, games=4):
    """T1 defends ``rounds`` rounds per game in ``games`` games against OPP, buying the Operator in the first
    ``t1_bought`` rounds of each; league team L defends the same against OPP, buying it in ``l_bought``."""
    for g in range(games):
        for team, bought in (("T1", t1_bought), ("L", l_bought)):
            gid = f"{team}{g}"
            s.game(gid, MAP, "OPP", team, started_at=f"2025-01-{g + 1:02d}T00:00:00Z")
            for r in range(1, rounds + 1):
                s.round(gid, r, "OPP", team, team)
                s.player(gid, r, f"{team}-p", team, "defender", weapon="operator" if r <= bought else "vandal")
                # The attackers buy an Operator every round: never counted for the defense side.
                s.player(gid, r, "o1", "OPP", "attacker", weapon="operator")


def test_the_league_uses_the_teams_rule_and_excludes_the_scouted_team(synth_store):
    s = synth_store
    _store(s, t1_bought=10, l_bought=4)
    # Not counted as bought: a pickup during the round (as for the team's own rate) …
    s.game("P1", MAP, "OPP", "M", started_at="2025-02-01T00:00:00Z")
    s.round("P1", 1, "OPP", "M", "M")
    s.player("P1", 1, "M-p", "M", "defender", op_pickup_t=20.0)
    # … and nothing from an invalid game; a low-rate game counts, as in every league baseline (issue 33).
    s.game("X1", MAP, "OPP", "M", started_at="2025-02-02T00:00:00Z", valid=0)
    s.round("X1", 1, "OPP", "M", "M")
    s.player("X1", 1, "M-p", "M", "defender", weapon="operator")
    s.game("LR", MAP, "OPP", "M", started_at="2025-02-03T00:00:00Z", low_rate=1)
    s.round("LR", 1, "OPP", "M", "M")
    s.player("LR", 1, "M-p", "M", "defender", weapon="operator")
    s.finish()
    counts = operator.league_op_counts(MAP, "defender")
    assert counts["T1"] == (40, 80) and counts["L"] == (16, 80) and counts["M"] == (1, 2)
    assert "OPP" not in counts  # OPP never defended
    lg = operator.league_op_rate(MAP, "defender", "T1")
    assert (lg["k"], lg["n"]) == (17, 82)  # L and M only: the scouted team is excluded
    d = operator.profile(Scope(team_id="T1", map=MAP, side="defender"))["sides"]["defender"]
    assert (d["op_rate"]["k"], d["op_rate"]["n"]) == (40, 80)
    assert (d["op_league"]["k"], d["op_league"]["n"]) == (17, 82)
    # The attackers' Operators are a different side: the attack league counts OPP alone.
    # (P1 and LR count as rounds without one; the invalid X1 does not count at all.)
    assert operator.league_op_counts(MAP, "attacker") == {"OPP": (160, 162)}


def _finding(s, t1, lg):
    _store(s, t1_bought=t1, l_bought=lg)
    s.finish()
    (f,) = [f for f in findings._operator_findings("T1", MAP, None, False) if f["kind"] == "operator_usage"]
    (n,) = [f for f in findings._operator_findings("T1", MAP, None, True) if f["kind"] == "operator_usage"]
    return f, n


def test_more_often_when_the_interval_excludes_zero(synth_store):
    f, n = _finding(synth_store, 12, 3)  # 60% against 15%
    assert f["league_difference"]["direction"] == "more" and f["league_difference"]["lo"] > 0
    assert (f["baseline"]["k"], f["baseline"]["n"]) == (12, 80) and f["lift"] == pytest.approx(0.6 / 0.15)
    assert "Other teams field one in 15% of their defense rounds on this map (12/80): they field it more often than other teams" in f["statement"]
    assert f["counter"].startswith("Expect an Operator on their defense more often")
    assert n["counter"] is None and n["self_scout_kind"] == "tell"
    assert n["self_scout_note"] == ("An opponent scouting you would see an Operator in 60% of your defense rounds (48/80), "
                                    "more often than other teams (15%, 12/80).")


def test_less_often_when_the_interval_is_below_zero(synth_store):
    f, n = _finding(synth_store, 2, 12)  # 10% against 60%
    assert f["league_difference"]["direction"] == "less" and f["league_difference"]["hi"] < 0
    assert "they field it less often than other teams" in f["statement"]
    assert f["counter"].startswith("They field an Operator on defense less often than other teams: a dry peek")
    assert n["self_scout_kind"] == "tell" and "less often than other teams (60%, 48/80)" in n["self_scout_note"]


def test_about_as_often_and_no_counter_when_the_interval_includes_zero(synth_store):
    f, n = _finding(synth_store, 5, 5)
    assert f["league_difference"]["direction"] == "same"
    assert f["league_difference"]["lo"] < 0 < f["league_difference"]["hi"]
    assert "about as often, since the interval of the difference includes zero" in f["statement"]
    assert f["counter"] is None
    assert n["self_scout_kind"] == "map_standard" and "about as often as other teams (25%, 20/80)" in n["self_scout_note"]


def test_too_few_rounds_to_compare_says_so():
    r, lg = stats.rate(4, 6).as_dict(), stats.rate(100, 400).as_dict()
    diff = stats.two_proportion_diff(4, 6, 100, 400)  # under 10 team rounds: not reportable
    text, counter, note, kind = findings.operator_league_text("defender", r, lg, diff)
    assert text == " Other teams field one in 25% of their defense rounds on this map (100/400); too few rounds to compare."
    assert counter is None and note is None and kind is None


def test_every_share_in_the_new_text_carries_its_count():
    for k1, k2 in ((48, 12), (8, 48), (20, 20)):
        r, lg = stats.rate(k1, 80).as_dict(), stats.rate(k2, 80).as_dict()
        diff = stats.two_proportion_diff(k1, 80, k2, 80)
        text, counter, note, _ = findings.operator_league_text("defender", r, lg, diff)
        for t in (text, note):
            t = re.sub(r"\(difference [^)]*\)", "", t)  # points with their interval, not shares
            for m in re.finditer(r"\d+(?:\.\d)?%", t):
                assert re.search(r"\d+/\d+", t[m.end():m.end() + 45]), (t, m.group())
