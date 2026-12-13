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
