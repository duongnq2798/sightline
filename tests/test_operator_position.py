"""The Operator position finding (SELF_REVIEW issue 23). Synthetic inputs only."""
import pytest

from sightline.analysis import findings, operator, stats
from sightline.analysis.scope import Scope
from tests.synthstore import synth_store  # noqa: F401  (fixture)


# --- the interval ---------------------------------------------------------------------------------------------

def test_median_interval_from_order_statistics():
    assert stats.median_ci(range(5)) is None  # 2 × 0.5^5 > 5%: no 95% interval exists
    assert stats.median_ci(range(6)) == (0, 5)  # x(1), x(6): coverage 1 - 2/64
    assert stats.median_ci(range(20)) == (5, 14)  # x(6), x(15), the textbook n = 20 interval
    assert stats.median_ci([3.0, 1.0, 2.0, 6.0, 5.0, 4.0]) == (1.0, 6.0)  # sorts first


# --- when the finding appears ---------------------------------------------------------------------------------

def _side(ci, league_median=0.30, games=4, percentile=90.0, forward_of_team=8.0, rounds=20, fwd=17, back=3):
    a = {"percentile": percentile, "forward_of_team": forward_of_team, "league_teams": 40, "league_median": league_median,
         "rounds": rounds, "games": games, "round_median": sum(ci) / 2 if ci else None, "round_median_ci": ci,
         "rounds_forward": fwd, "rounds_back": back, "round_evidence": [], "round_evidence_total": rounds}
    return {"aggression": a, "holders": [{"name": "TestHolder"}]}


def test_forward_when_the_whole_interval_is_ahead_of_the_league_median():
    f = findings.operator_forwardness_finding("defender", _side([0.35, 0.50]), self_scout=False)
    assert f["title"] == "Operator plays further forward on defense"
    assert f["statement"].startswith("Their Operator usually plays further forward than 90% of 40 other teams'")
    # 0.425 rounds half up to 43%, as the web app's spawnAxis prints it (issue 32; Python's round() gave 42%).
    assert "over their 20 defense Operator rounds across 4 games is 43% of the way" in f["statement"]
    assert "(95% interval 35%–50%), against a league median of 30%; in 17 of those 20 rounds" in f["statement"]
    assert f["rate_label"] == "defense Operator rounds further forward than the league median"
    assert f["rate_label_short"] == "Operator rounds further forward"
    assert "bait it" in f["counter"] and (f["rate"]["k"], f["rate"]["n"]) == (17, 20)


def test_back_when_the_whole_interval_is_behind_it():
    f = findings.operator_forwardness_finding("attacker", _side([0.10, 0.25], percentile=5.0, forward_of_team=93.0, fwd=2, back=18),
                                              self_scout=False)
    assert f["title"] == "Operator plays further back on attack"
    assert "further back than 93% of 40" in f["statement"] and "in 18 of those 20 rounds" in f["statement"]
    assert "concedes space" in f["counter"]
    assert f["rate_label"] == "attack Operator rounds further back than the league median"
    assert f["rate_label_short"] == "Operator rounds further back"


@pytest.mark.parametrize("kw", [
    {"ci": [0.25, 0.45]},  # the interval contains the league median
    {"ci": [0.35, 0.50], "games": 2},  # fewer than 3 games
    {"ci": [0.35, 0.50], "percentile": None},  # fewer than 10 qualifying teams: no percentile
    {"ci": None},  # fewer than 6 rounds: no interval
])
def test_no_finding_without_a_clear_and_sufficient_difference(kw):
    assert findings.operator_forwardness_finding("defender", _side(**kw), self_scout=False) is None


def test_self_scout_has_a_note_and_no_counter():
    f = findings.operator_forwardness_finding("defender", _side([0.35, 0.50]), self_scout=True)
    assert f["counter"] is None and f["self_scout_note"].startswith("An opponent scouting you would see")
    # The percentile says how many teams it is taken over (issue 51), as the statement does.
    assert "than 90% of 40 other teams' Operator players (team medians)" in f["self_scout_note"]


def test_score_is_the_rate_bound_weighted_below_a_strong_setup():
    f = findings.operator_forwardness_finding("defender", _side([0.35, 0.50], rounds=40, fwd=40, back=0), self_scout=False)
    assert f["score"] == pytest.approx(stats.rate(40, 40).lo * 0.8)
    assert f["score"] < 0.8  # a strong, team-specific setup scores lo × 1.0–1.2


# --- one value per round, from the store ----------------------------------------------------------------------

def _op_round(s, game, rnd, team, xs):
    s.round(game, rnd, "OPP", team, team)
    s.player(game, rnd, f"{team}-op", team, "defender", weapon="operator", spawn=(0.0, 0.0))
    s.player(game, rnd, "OPP-x", "OPP", "attacker", spawn=(1000.0, 0.0))
    for i, x in enumerate(xs):
        s.sample(game, rnd, f"{team}-op", team, "defender", 5.0 + i, x, 0.0)


def test_profile_takes_one_value_per_round(synth_store):
    s = synth_store
    for g in range(3):
        s.game(f"G{g}", "testmap", "T1", "OPP")
        # Each round: one far-forward fight, then many back ones; the round's median is the back position.
        for r in range(1, 3):
            _op_round(s, f"G{g}", r, "T1", [900.0] + [200.0] * 9)
    s.finish()
    a = operator.profile(Scope(team_id="T1", map="testmap", side="defender"))["sides"]["defender"]["aggression"]
    assert (a["rounds"], a["games"]) == (6, 3)
    assert a["round_median"] == pytest.approx(0.2)
    assert a["round_median_ci"] == [pytest.approx(0.2), pytest.approx(0.2)]


def test_forwardness_carries_its_axis_layer_and_league_position():
    """Issue 52: the map draws what the finding claims, from the finding's own numbers."""
    f = findings.operator_forwardness_finding("defender", _side([0.35, 0.50]), self_scout=False)
    assert f["layer"] == {"type": "operator_axis", "side": "defender", "median": 0.425, "lo": 0.35, "hi": 0.50,
                          "league_median": 0.30, "rounds": 20, "league_teams": 40}
    assert f["league_position"] == {"median": 0.425, "lo": 0.35, "hi": 0.50, "league_median": 0.30, "league_teams": 40,
                                    "rounds": 20, "games": 4, "direction": "forward"}
