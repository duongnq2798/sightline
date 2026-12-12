"""The floor-plan frame always contains both median spawns and every plant site (SELF_REVIEW issue 17).

The percentile trim keeps stray positions from stretching the frame, but few positions are recorded in a spawn
room, so on Ascent both spawns fell outside the trimmed frame. Synthetic positions only."""
import pytest

from sightline.analysis import maps
from tests.synthstore import synth_store  # noqa: F401  (fixture)

ATT, DEF, PLANT = (2500.0, 9000.0), (2500.0, -4000.0), (7000.0, 2500.0)


@pytest.fixture
def geom(synth_store):
    s = synth_store
    s.game("G0", "testmap", "T1", "OPP")
    for r in range(1, 13):  # 12 plants on one site, outside the position cloud
        s.round("G0", r, "T1", "OPP", "T1", plant=(PLANT[0] + r, PLANT[1], 40.0))
        s.player("G0", r, f"a{r}", "T1", "attacker", spawn=ATT)  # spawns: round-start positions only, no samples
        s.player("G0", r, f"d{r}", "OPP", "defender", spawn=DEF)
    for i in range(50):  # the position cloud: a 5,000 cm square
        for j in range(50):
            s.sample("G0", 1, "p", "T1", "attacker", 1.0, 100.0 * i, 100.0 * j)
    s.sample("G0", 1, "p", "T1", "attacker", 1.0, 60000.0, 60000.0)  # one stray position
    s.finish()
    return maps.raster("testmap")


def _frame_units(g, x, y):
    col, row = maps.to_cell(g, x, y)
    return col / g["width"], row / g["height"]


def test_both_spawns_and_the_site_fall_inside_the_frame_with_a_margin(geom):
    margin_u = maps.ANCHOR_MARGIN_CM / geom["cell_cm"] / geom["width"]
    margin_v = maps.ANCHOR_MARGIN_CM / geom["cell_cm"] / geom["height"]
    (site,) = maps.sites("testmap")
    for x, y in (ATT, DEF, (site["x"], site["y"])):
        u, v = _frame_units(geom, x, y)
        assert margin_u <= u <= 1 - margin_u and margin_v <= v <= 1 - margin_v, (x, y, u, v)


def test_a_stray_position_still_does_not_stretch_the_frame(geom):
    # Spawns span y = -4,000 … 9,000 and the site reaches x ≈ 7,000; the stray point at 60,000 is left out.
    assert geom["cell_cm"] * max(geom["width"], geom["height"]) < 20000


def test_the_orientation_is_unchanged(geom):
    # Attacker spawn at larger y: further right. The site at larger x: higher up than the cloud's centre.
    assert _frame_units(geom, *ATT)[0] > _frame_units(geom, *DEF)[0]
    assert _frame_units(geom, *PLANT)[1] < _frame_units(geom, 2500.0, 2500.0)[1]


# --- issue 28: spawn rooms are drawn from round-start positions ------------------------------------------------

def _cell_value(g, x, y):
    import base64
    col, row = maps.to_cell(g, x, y)
    return base64.b64decode(g["cells_b64"])[int(row) * g["width"] + int(col)]


def test_a_region_with_only_round_start_positions_is_drawn_as_floor(synth_store):
    s = synth_store
    s.game("G0", "testmap", "T1", "OPP")
    for r in range(1, 13):
        s.round("G0", r, "T1", "OPP", "T1")
        for p in range(8):  # round-start positions are the only points in the attacker spawn region
            s.player("G0", r, f"a{r}-{p}", "T1", "attacker", spawn=ATT)
    for i in range(50):
        for j in range(50):
            s.sample("G0", 1, "p", "T1", "attacker", 1.0, 100.0 * i, 100.0 * j)
    s.finish()
    g = maps.raster("testmap")
    assert _cell_value(g, *ATT) > 0  # drawn floor under the spawn marker
    assert _cell_value(g, 2500.0, 2500.0) > 0  # the event-position cloud is still drawn
    assert _cell_value(g, 2500.0, 7000.0) == 0  # nothing invented between them
