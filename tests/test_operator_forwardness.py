"""Operator forwardness ranked against other teams' medians (SELF_REVIEW issue 7).

Synthetic inputs only: hand-built values and a tiny synthetic store (``tests/synthstore.py``)."""
import pytest

from sightline.analysis import findings, operator, stats
from sightline.analysis.scope import Scope
from tests.synthstore import synth_store  # noqa: F401  (fixture)

N = operator.MIN_TEAM_SAMPLES


def _league(medians, n=N):
    return {f"L{i}": (m, n) for i, m in enumerate(medians)}


def test_rank_is_against_team_medians_and_states_how_many_teams():
    league = _league([0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0])
    r = operator.rank_forwardness([0.65] * N, league)
    assert r["league_teams"] == 10
    assert r["percentile"] == 60.0  # ahead of 0.1 … 0.6
    assert r["forward_of_team"] == 40.0
    assert r["league_median"] == pytest.approx(0.55)


def test_no_percentile_with_fewer_than_ten_qualifying_teams():
    league = _league([0.1 * i for i in range(9)])
    r = operator.rank_forwardness([0.5] * N, league)
    assert r["league_teams"] == 9 and r["percentile"] is None and r["forward_of_team"] is None


def test_teams_with_too_few_samples_do_not_count():
    league = {**_league([0.1 * i for i in range(9)]), "THIN": (0.9, N - 1)}
    assert operator.rank_forwardness([0.5] * N, league)["league_teams"] == 9


def test_no_percentile_when_the_team_itself_has_too_few_samples():
    r = operator.rank_forwardness([0.5] * (N - 1), _league([0.1 * i for i in range(12)]))
    assert r["percentile"] is None and r["samples"] == N - 1


def test_one_team_with_many_samples_weighs_as_one_team():
    # Before: individual samples were pooled, so a team with 1,000 samples outweighed nine teams.
    league = {**_league([0.9] * 9), "BIG": (0.1, 1000)}
    assert operator.rank_forwardness([0.5] * N, league)["percentile"] == 10.0


def test_holding_rules_are_the_same_for_everyone():
    bought = operator.holding_window("operator", None, 40.0)
    picked = operator.holding_window("vandal", 25.0, None)
    assert operator.holding_window("vandal", None, None) is None
    s = lambda t, src="kill": {"t": t, "src": src}  # noqa: E731
    assert operator.is_held(s(10), bought) and not operator.is_held(s(41), bought)
    assert not operator.is_held(s(20), picked) and operator.is_held(s(30), picked)
    assert not operator.is_held(s(-1), bought)
    assert not operator.is_held(s(10, "footstep"), bought)
    assert "plant_snapshot" in operator.SAMPLE_SOURCES


def _aggr_side(pct, fwd, teams=12):
    pr = {"split": 20.0, "op_rounds": 20, "before": stats.rate(14, 20).as_dict(), "after": stats.rate(2, 20).as_dict()}
    cluster = {"x": 0.0, "y": 0.0, "radius": 300.0, "near_site": "S1", "site_distance_cm": 400.0,
               "players": [{"name": "TestPlayer", "samples": 30}], "presence": pr}
    aggr = {"percentile": pct, "forward_of_team": fwd, "league_teams": teams}
    return {"time_buckets": [{"samples": 40, "rounds": 15, "clusters": [cluster]}], "aggression": aggr}


def test_finding_names_the_number_of_teams():
    f = findings.early_operator_finding("defender", _aggr_side(80.0, 15.0), self_scout=False)
    assert "further forward than 80% of 12 other teams' Operator players" in f["statement"]
    f = findings.early_operator_finding("defender", _aggr_side(10.0, 85.0), self_scout=False)
    assert "further back than 85% of 12 other teams'" in f["statement"]


def test_finding_says_nothing_about_forwardness_without_a_percentile():
    f = findings.early_operator_finding("defender", _aggr_side(None, None, teams=4), self_scout=False)
    assert "forward" not in f["statement"] and "further back" not in f["statement"]


def _op_round(s, game, rnd, team, opp, side, xs, player=None):
    """One round where ``team`` holds an Operator on ``side`` and fights at the given x positions (y = 0)."""
    p = player or f"{team}-op"
    att, dfn = (team, opp) if side == "attacker" else (opp, team)
    s.round(game, rnd, att, dfn, team)
    s.player(game, rnd, p, team, side, weapon="operator", spawn=(0.0, 0.0) if side == "defender" else (1000.0, 0.0))
    s.player(game, rnd, f"{opp}-x", opp, "attacker" if side == "defender" else "defender",
             spawn=(1000.0, 0.0) if side == "defender" else (0.0, 0.0))
    for i, x in enumerate(xs):
        s.sample(game, rnd, p, team, side, 5.0 + i, x, 0.0)


def test_league_medians_come_from_the_store_with_the_same_rules(synth_store):
    s = synth_store
    # Defender spawn at x = 0, attacker spawn at x = 1000: forwardness = x / 1000 on defense.
    for i, x in enumerate([100, 200, 300]):
        g = f"G{i}"
        s.game(g, "testmap", f"L{i}", "OPP")
        _op_round(s, g, 1, f"L{i}", "OPP", "defender", [x] * 4)
        # A position recorded after the holder died must not count.
        s.player(g, 2, f"L{i}-op", f"L{i}", "defender", weapon="operator", death_t=10.0, spawn=(0.0, 0.0))
        s.round(g, 2, "OPP", f"L{i}", "OPP")
        s.sample(g, 2, f"L{i}-op", f"L{i}", "defender", 30.0, 900.0, 0.0)
    s.finish()
    med = operator.league_team_medians("testmap", "defender")
    assert {t: n for t, (m, n) in med.items() if t.startswith("L")} == {"L0": 4, "L1": 4, "L2": 4}
    assert med["L1"][0] == pytest.approx(0.2)


def test_profile_reports_the_team_count_and_withholds_a_thin_percentile(synth_store):
    s = synth_store
    s.game("G0", "testmap", "T1", "OPP")
    for r in range(1, 6):
        _op_round(s, "G0", r, "T1", "OPP", "defender", [500.0] * 5)
    for i in range(3):
        g = f"H{i}"
        s.game(g, "testmap", f"L{i}", "OPP2")
        for r in range(1, 6):
            _op_round(s, g, r, f"L{i}", "OPP2", "defender", [100.0 * (i + 1)] * 5)
    s.finish()
    ag = operator.profile(Scope(team_id="T1", map="testmap", side="defender"))["sides"]["defender"]["aggression"]
    assert ag["samples"] == 25
    assert ag["median"] == pytest.approx(0.5)
    assert ag["league_teams"] == 3  # T1 itself excluded
    assert ag["percentile"] is None  # fewer than 10 teams


def test_forwardness_is_zero_at_own_spawn_and_one_at_the_enemy_spawn(synth_store):
    from sightline.analysis import maps
    s = synth_store
    s.game("G0", "testmap", "T1", "OPP")
    for r in range(1, 4):
        s.round("G0", r, "T1", "OPP", "T1")
        s.player("G0", r, "a", "T1", "attacker", spawn=(10000.0, 0.0))
        s.player("G0", r, "d", "OPP", "defender", spawn=(0.0, 0.0))
    s.finish()
    assert maps.forwardness("testmap", "defender", 0.0, 0.0) == pytest.approx(0.0)
    assert maps.forwardness("testmap", "defender", 3000.0, 500.0) == pytest.approx(0.3)
    assert maps.forwardness("testmap", "attacker", 3000.0, 0.0) == pytest.approx(0.7)
    assert maps.forwardness("testmap", "attacker", 10000.0, 0.0) == pytest.approx(0.0)
