"""Maps are drawn in the game minimap's orientation (SELF_REVIEW issue 16).

The minimap puts world +y to the right and world +x up. A synthetic L of positions (a long arm along +x, a short
arm along +y, meeting at the origin) must come out as an L standing upright: long arm up the left edge, short arm
along the bottom. Before the fix the plan was drawn with +x to the right, i.e. reflected across the diagonal.
Synthetic positions only."""
import base64

import pytest

from sightline.analysis import maps
from tests.synthstore import synth_store  # noqa: F401  (fixture)


@pytest.fixture
def geom(synth_store):
    s = synth_store
    s.game("G0", "testmap", "T1", "OPP")
    s.round("G0", 1, "T1", "OPP", "T1")
    for rep in range(4):  # dense enough that neither arm is dropped as a stray region
        for i in range(400):  # long arm: x = 0 … 10,000 cm along y = 0
            s.sample("G0", 1, "p", "T1", "attacker", float(i), 25.0 * i, 0.0)
        for i in range(200):  # short arm: y = 0 … 5,000 cm along x = 0
            s.sample("G0", 1, "p", "T1", "attacker", float(i), 0.0, 25.0 * i)
    s.finish()
    return maps.raster("testmap")


def _cell(g, x, y):
    col, row = maps.to_cell(g, x, y)
    return int(col), int(row)


def _value(g, col, row):
    return base64.b64decode(g["cells_b64"])[row * g["width"] + col]


def test_the_frame_is_taller_than_wide_because_world_x_runs_up_the_screen(geom):
    assert geom["orientation"] == "minimap"
    assert geom["height"] > 1.5 * geom["width"]


def test_long_arm_runs_up_the_left_edge_and_short_arm_along_the_bottom(geom):
    corner, top, right = _cell(geom, 0, 0), _cell(geom, 10000, 0), _cell(geom, 0, 5000)
    w, h = geom["width"], geom["height"]
    assert corner[0] < 0.1 * w and corner[1] > 0.9 * h  # the corner is bottom-left
    assert top[0] == corner[0] and top[1] < 0.1 * h  # +x is straight up
    assert right[1] == corner[1] and right[0] > 0.9 * w  # +y is straight right
    for c in (corner, top, right, _cell(geom, 5000, 0), _cell(geom, 0, 2500)):
        assert _value(geom, *c) > 0, c
    assert _value(geom, *_cell(geom, 9000, 4500)) == 0  # top-right is empty floor


def test_the_frame_matches_the_minimap_formula_up_to_scale_and_shift():
    # u = y * xMultiplier + xScalarToAdd, v = x * yMultiplier + yScalarToAdd, with xMultiplier > 0 > yMultiplier.
    g = {"origin": {"x": 8000.0, "y": -3000.0}, "cell_cm": 50.0}
    xm, ym = 7.5e-05, -7.5e-05
    pts = [(0.0, 0.0), (8000.0, -3000.0), (-2000.0, 4000.0)]
    cells = [maps.to_cell(g, x, y) for x, y in pts]
    uv = [(y * xm, x * ym) for x, y in pts]
    k = g["cell_cm"] * xm  # one cell in minimap units
    for (c0, r0), (u0, v0) in zip(cells, uv):
        for (c1, r1), (u1, v1) in zip(cells, uv):
            assert (c1 - c0) * k == pytest.approx(u1 - u0) and (r1 - r0) * k == pytest.approx(v1 - v0)
