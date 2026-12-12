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


# --- Issue 18: the circle is never tighter than the clustering distance -------------------------------------
import pytest  # noqa: E402

from sightline.analysis import setups  # noqa: E402
from sightline.analysis.scope import Scope  # noqa: E402
from sightline.catalog import abilities as cat  # noqa: E402
from tests.synthstore import synth_store  # noqa: E402,F401  (fixture)


@pytest.mark.parametrize("cls,eps", [("smoke", setups.DEFAULT_EPS_CM), ("placeable", setups.EPS_CM["placeable"])])
def test_tight_cluster_circle_is_floored_at_eps_and_counts_league_casts_inside_it(synth_store, monkeypatch, cls, eps):
    monkeypatch.setattr(cat, "ABILITIES", {**cat.ABILITIES, "test-ab": ("testagent", "Test Ability", cls)})
    s = synth_store
    s.game("G1", "testmap", "T1", "L")
    for r in range(1, 6):  # T1's casts all within 20 cm: the 80th percentile alone would give a tiny circle
        s.round("G1", r, "L", "T1", "T1")
        s.player("G1", r, "p1", "T1", "defender", agent="testagent")
        s.cast("G1", r, "p1", "T1", "defender", "test-ab", -10.0, 5.0 * r, 0.0)
    s.game("G2", "testmap", "L", "OPP")
    for r, x in enumerate([eps - 50, eps - 50, eps + 50, eps + 50], 1):  # another team, just inside and outside eps
        s.round("G2", r, "OPP", "L", "L")
        s.player("G2", r, "q1", "L", "defender", agent="testagent")
        s.cast("G2", r, "q1", "L", "defender", "test-ab", -10.0, x, 0.0)
    s.finish()
    (st,) = setups.detect_setups(Scope(team_id="T1", map="testmap", side="defender"), classes=(cls,))["sides"]["defender"]["setups"]
    assert st["radius"] == pytest.approx(eps)
    assert (st["baseline"]["k"], st["baseline"]["n"]) == (2, 4)  # before the fix (1.5 m floor): 0 of 4
    assert st["rate_agent"]["k"] == 5  # the team is counted by the same circle
