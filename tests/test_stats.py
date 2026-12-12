import math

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
