import json
import math
from pathlib import Path

import pytest

from sightline.analysis import stats


def test_wilson_matches_reference_values():
    # Reference: Wilson interval for 8/10 at 95% is approximately [0.490, 0.943]
    lo, hi = stats.wilson(8, 10)
    assert lo == pytest.approx(0.4902, abs=1e-3)
    assert hi == pytest.approx(0.9433, abs=1e-3)


def test_wilson_edges():
    assert stats.wilson(0, 0) == (0.0, 1.0)
    lo, hi = stats.wilson(0, 20)
    assert lo == 0.0 and 0.1 < hi < 0.2
    lo, hi = stats.wilson(20, 20)
    assert hi == 1.0 and 0.8 < lo < 0.9


def test_confidence_labels_are_conservative_for_small_samples():
    assert stats.confidence_label(5, 5) == "insufficient"  # 100% of 5 rounds is not a tendency
    assert stats.confidence_label(9, 10) == "high"
    assert stats.confidence_label(6, 10) == "medium"
    assert stats.confidence_label(2, 20) == "low"


def test_predictability():
    assert stats.predictability([10, 0, 0]) == 1.0
    assert stats.predictability([5, 5]) == pytest.approx(0.0)
    assert 0 < stats.predictability([8, 2]) < 1


def test_mean_direction_concentration():
    nx, ny, r = stats.mean_direction([(1, 0), (1, 0.01), (2, 0)])
    assert r > 0.99 and nx == pytest.approx(1, abs=1e-3)
    _, _, r2 = stats.mean_direction([(1, 0), (-1, 0)])
    assert r2 == pytest.approx(0, abs=1e-9)


def test_two_proportion_diff_matches_newcombe():
    # Newcombe (1998), Statistics in Medicine 17:873-890, example (a): 56/70 - 48/80, method 10
    # (hybrid score interval from two Wilson intervals) gives 0.0524 to 0.3339.
    d = stats.two_proportion_diff(56, 70, 48, 80)
    assert d["diff"] == pytest.approx(0.2)
    assert d["lo"] == pytest.approx(0.0524, abs=1e-4)
    assert d["hi"] == pytest.approx(0.3339, abs=1e-4)
    assert d["reportable"] is True


def test_two_proportion_diff_hidden_below_ten_rounds():
    d = stats.two_proportion_diff(5, 5, 20, 40)
    assert d["diff"] is None and d["lo"] is None and d["hi"] is None
    assert d["reportable"] is False
    assert d["win_with"] == 1.0 and d["win_without"] == 0.5  # the raw rates are still shown
    assert stats.two_proportion_diff(1, 0, 1, 2)["diff"] is None


def test_two_proportion_diff_stays_in_range_at_the_extremes():
    d = stats.two_proportion_diff(10, 10, 0, 10)
    assert not math.isnan(d["lo"])
    assert -1.0 <= d["lo"] < d["diff"] <= d["hi"] <= 1.0
    d = stats.two_proportion_diff(0, 12, 0, 15)
    assert d["diff"] == 0.0 and d["lo"] < 0.0 < d["hi"]



def test_small_rates_never_read_as_zero_percent():
    from sightline.analysis.findings import _pct
    assert _pct(6 / 1458) == "0.4%"
    assert _pct(0.0) == "0%"
    assert _pct(0.0096) == "1%"
    assert _pct(0.613) == "61%"
    assert _pct(None) == "–"


# --- issue 32: exact interval ends, and one percent printer -----------------------------------------------------

def test_wilson_ends_are_exact_for_every_n():
    # True of the formula; floating point alone gave 0.9999999999999999 for 943 n and ~5.6e-17 for 544.
    for n in range(1, 3001):
        assert stats.wilson(0, n)[0] == 0.0, n
        assert stats.wilson(n, n)[1] == 1.0, n


def test_wilson_bounds_never_fall_on_the_wrong_side_of_the_rate():
    for n in range(1, 301):
        for k in range(n + 1):
            lo, hi = stats.wilson(k, n)
            assert 0.0 <= lo <= k / n <= hi <= 1.0, (k, n)


def test_newcombe_interval_stays_inside_minus_one_to_one():
    # Before the exact ends, 208 of these intervals ended a few 1e-16 outside [-1, 1].
    for n1 in range(10, 41, 3):
        for n2 in range(10, 41, 3):
            for k1 in range(n1 + 1):
                for k2 in range(n2 + 1):
                    d = stats.two_proportion_diff(k1, n1, k2, n2)
                    assert -1.0 <= d["lo"] <= d["diff"] <= d["hi"] <= 1.0, (k1, n1, k2, n2)


PCT_CASES = json.loads((Path(__file__).parents[1] / "web" / "src" / "pct_cases.json").read_text(encoding="utf-8"))["cases"]


@pytest.mark.parametrize("p,printed", PCT_CASES)
def test_python_pct_follows_the_web_rule(p, printed):
    from sightline.analysis.findings import _pct
    assert _pct(p) == printed


# --- issue 39: Newcombe's difference interval with a Bonferroni correction -------------------------------------

@pytest.mark.parametrize("k1,n1,k2,n2", [(56, 70, 48, 80), (11, 134, 300, 12500), (0, 20, 5, 40), (20, 20, 3, 30)])
def test_the_uncorrected_interval_is_two_proportion_diff(k1, n1, k2, n2):
    c = stats.two_proportion_diff_corrected(k1, n1, k2, n2, tests=1)
    assert c["z"] == stats.Z95
    assert {k: v for k, v in c.items() if k not in ("tests", "z")} == stats.two_proportion_diff(k1, n1, k2, n2)


def test_bonferroni_z_comes_from_the_corrected_level():
    from statistics import NormalDist
    assert stats.bonferroni_z(1) == stats.Z95
    assert stats.bonferroni_z(10) == pytest.approx(NormalDist().inv_cdf(1 - 0.05 / 20))  # 2.807
    assert stats.bonferroni_z(10) == pytest.approx(2.8070, abs=1e-4)


def test_a_correction_widens_the_interval_around_the_same_difference():
    one = stats.two_proportion_diff_corrected(11, 134, 300, 12500, tests=1)
    six = stats.two_proportion_diff_corrected(11, 134, 300, 12500, tests=6)
    assert one["diff"] == six["diff"]
    assert six["lo"] < one["lo"] < one["diff"] < one["hi"] < six["hi"]
    assert six["tests"] == 6 and six["z"] == pytest.approx(stats.bonferroni_z(6))


# --- issue 41: intervals that allow for rounds of one game being alike ---------------------------------------

def test_equal_rates_in_every_game_give_exactly_the_plain_wilson_interval():
    g = stats.game_rate([(3, 4), (6, 8), (9, 12), (3, 4)])
    assert (g["k"], g["n"], g["deff"]) == (21, 28, 1.0)
    assert (g["lo"], g["hi"]) == stats.wilson(21, 28)
    assert g["confidence"] == stats.confidence_label(21, 28)


def test_all_or_nothing_games_give_a_much_wider_interval():
    g = stats.game_rate([(10, 10), (10, 10), (0, 10), (10, 10)])  # 30 of 40, every round of three games
    lo, hi = stats.wilson(30, 40)
    assert g["deff"] > 5
    assert g["lo"] < lo - 0.15 and g["hi"] >= hi
    assert (g["hi"] - g["lo"]) > 1.5 * (hi - lo)
    assert g["n_eff"] == pytest.approx(40 / g["deff"])


def test_one_game_falls_back_to_plain_wilson():
    g = stats.game_rate([(7, 12)])
    assert g["deff"] == 1.0 and (g["lo"], g["hi"]) == stats.wilson(7, 12)


@pytest.mark.parametrize("pairs", [[(0, 5), (0, 9), (0, 7)], [(5, 5), (9, 9), (7, 7)]])
def test_none_and_all_stay_valid_and_exact(pairs):
    g = stats.game_rate(pairs)
    assert g["deff"] == 1.0 and (g["lo"], g["hi"]) == stats.wilson(g["k"], g["n"])
    assert 0.0 <= g["lo"] <= g["p"] <= g["hi"] <= 1.0
    assert (g["lo"] == 0.0) if g["k"] == 0 else (g["hi"] == 1.0)


def test_the_design_effect_is_the_ratio_variance_over_the_binomial_one():
    pairs = [(8, 10), (9, 11), (2, 12), (0, 6)]  # made-up counts
    k, n, g = 19, 39, 4
    p = k / n
    var = g / (g - 1) * sum((a - p * b) ** 2 for a, b in pairs) / n ** 2
    assert stats.design_effect(pairs) == pytest.approx(var / (p * (1 - p) / n))
    r = stats.game_rate(pairs)
    assert (r["lo"], r["hi"]) == pytest.approx(stats.wilson(k, n, stats.Z95) if r["deff"] == 1 else
                                                stats._wilson_at(p, n / r["deff"], stats.Z95, False, False))
    assert r["lo"] < stats.wilson(k, n)[0]


def test_games_with_no_rounds_are_ignored_and_empty_input_is_valid():
    assert stats.game_rate([(2, 4), (0, 0), (2, 4)])["deff"] == 1.0
    assert stats.game_rate([]) == {"k": 0, "n": 0, "p": 0.0, "lo": 0.0, "hi": 1.0, "confidence": "insufficient",
                                   "deff": 1.0, "n_eff": 0.0}


def test_with_games_rebuilds_the_interval_and_label_and_keeps_the_counts():
    n_keys = [(g, r) for g in ("G1", "G2", "G3", "G4") for r in range(1, 11)]
    k_keys = [(g, r) for g in ("G1", "G2", "G3") for r in range(1, 11)]  # every round of three games, none of one
    plain = stats.rate(30, 40).as_dict()
    r = stats.with_games(plain, k_keys, n_keys)
    assert (r["k"], r["n"], r["p"], r["games_k"], r["games_n"]) == (30, 40, 0.75, 3, 4)
    assert r["lo"] < plain["lo"] and r["deff"] > 1
    assert plain["confidence"] == "high" and r["confidence"] == "medium"
    flat = stats.rate(32, 40).as_dict()
    steady = stats.with_games(flat, [(g, r) for g in ("G1", "G2", "G3", "G4") for r in range(1, 9)], n_keys)
    assert (steady["lo"], steady["hi"], steady["confidence"], steady["deff"]) == (flat["lo"], flat["hi"], "high", 1.0)
    with pytest.raises(ValueError):
        stats.with_games(stats.rate(29, 40).as_dict(), k_keys, n_keys)  # keys and counts must agree


def test_per_game_counts_from_round_keys():
    assert sorted(stats.per_game_counts({("A", 1), ("B", 2)}, [("A", 1), ("A", 2), ("B", 2), ("C", 1)])) == [
        (0, 1), (1, 1), (1, 2)]


def test_newcombe_from_game_allowing_intervals():
    flat = stats.two_proportion_diff(30, 40, 20, 40)
    same = stats.two_proportion_diff(30, 40, 20, 40, games1=[(15, 20), (15, 20)], games2=[(10, 20), (10, 20)])
    assert same == flat  # game-steady rates: exactly the plain difference
    lumpy = stats.two_proportion_diff(30, 40, 20, 40, games1=[(10, 10), (10, 10), (10, 10), (0, 10)],
                                      games2=[(10, 20), (10, 20)])
    assert (lumpy["diff"], lumpy["k_with"], lumpy["n_with"]) == (flat["diff"], 30, 40)
    assert lumpy["lo"] < flat["lo"] and lumpy["hi"] >= flat["hi"]
    with pytest.raises(ValueError):
        stats.two_proportion_diff(30, 40, 20, 40, games1=[(15, 20)])


def test_keyed_rate_counts_distinct_keys_and_needs_k_within_n():
    # Issue 43: the helper behind the Operator and Attack view rates.
    n = [("G1", r) for r in range(1, 6)] + [("G2", r) for r in range(1, 6)]
    k = n[:5] + n[:2]  # duplicates count once
    r = stats.keyed_rate(k, n)
    assert (r["k"], r["n"], r["games_k"], r["games_n"]) == (5, 10, 1, 2)
    assert r == stats.with_games(stats.rate(5, 10).as_dict(), n[:5], n)
    with pytest.raises(ValueError):
        stats.keyed_rate([("G3", 1)], n)
