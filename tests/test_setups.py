"""The setup circle rule (SELF_REVIEW issue 2). Synthetic positions only: no GRID data is needed or embedded."""
import numpy as np

from sightline.analysis.setups import in_circle, rounds_in_circle


def test_edge_of_the_circle_counts_and_just_outside_does_not():
    xy = np.array([[100.0, 0.0], [100.01, 0.0], [0.0, -100.0]])
    assert in_circle(xy, 0.0, 0.0, 100.0).tolist() == [True, False, True]


def test_a_round_counts_once_however_many_casts_land_inside():
    xy = np.array([[0, 0], [10, 10], [-5, 3], [900, 900]], dtype=float)
    keys = [("G1", 1), ("G1", 1), ("G2", 4), ("G3", 7)]
    assert rounds_in_circle(xy, keys, 0, 0, 50) == {("G1", 1), ("G2", 4)}


def test_cast_outside_the_cluster_but_inside_the_circle_is_counted():
    # Before the fix the team's rate counted only DBSCAN cluster members, while the league baseline
    # counted every cast inside the circle. One rule now counts both: a lone cast at 140 cm from the
    # centre (radius 150 cm) is a round with the setup, whether it was clustered or not.
    xy = np.array([[0, 0], [5, 0], [0, 5], [140, 0]], dtype=float)
    keys = ["r1", "r2", "r3", "r4"]
    assert rounds_in_circle(xy, keys, 0, 0, 150) == {"r1", "r2", "r3", "r4"}


def test_no_casts_means_no_rounds():
    assert rounds_in_circle(np.zeros((0, 2)), [], 0, 0, 150) == set()
