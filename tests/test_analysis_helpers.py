"""Unit tests for analysis helpers. Synthetic inputs only: no GRID data is needed or embedded."""
import numpy as np

from sightline.analysis.findings import _clock, _distinctiveness
from sightline.analysis.maps import _main_area


def test_clock_phrases_carry_their_preposition():
    assert _clock(None) == "at an unknown time"
    assert _clock(-12) == "during the buy phase"
    assert _clock(0.5) == "as the barriers drop"
    assert _clock(65) == "around 1:05 into the round"


def test_map_standard_habits_rank_below_team_specific_ones():
    base = {"n": 400}
    assert _distinctiveness(1.1, base) < _distinctiveness(1.6, base) < _distinctiveness(2.5, base)
    assert _distinctiveness(None, base) == 0.7
    assert _distinctiveness(5.0, {"n": 5}) == 0.7  # baseline too small to trust


def test_main_area_drops_small_disconnected_regions():
    rng = np.random.default_rng(0)
    floor = rng.uniform(0, 10_000, size=(50_000, 2))            # the playable map
    stray = rng.normal((60_000, 60_000), 200, size=(300, 2))     # a far-away cluster (<2% of points)
    pts = np.vstack([floor, stray])
    kept = _main_area(pts)
    assert kept[:, 0].max() < 11_000 and kept[:, 1].max() < 11_000
    assert len(kept) > 0.95 * len(floor)


def test_main_area_keeps_everything_when_connected():
    rng = np.random.default_rng(1)
    pts = rng.uniform(0, 8_000, size=(20_000, 2))
    assert len(_main_area(pts)) >= 0.99 * len(pts)
