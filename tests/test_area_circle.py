"""The two-circle rule for "Team-specific" (SELF_REVIEW issue 43). A setup's league baseline is counted in the team's
own circle and again in an area circle of at least 8 m around the same centre; a setup is team-specific only when its
lift is 2 or more in both. Synthetic casts only: no GRID data is needed or embedded."""
import pytest

from sightline.analysis import findings, setups, stats
from sightline.analysis.scope import Scope
from sightline.catalog import abilities as cat
from tests.synthstore import synth_store  # noqa: F401  (fixture)

MAP = "testmap"
AB = "test-smoke"


@pytest.fixture
def smoke(monkeypatch):
    monkeypatch.setattr(cat, "ABILITIES", {**cat.ABILITIES, AB: ("testagent", "Test Smoke", "smoke")})


def _store(s, league_at):
    """T1 casts the smoke within 20 cm of (0, 0) in all 12 of its defense rounds over 3 games. Another team, L, plays
    20 defense rounds on the same agent, with one cast inside T1's circle and one cast at each distance in
    ``league_at`` (cm, along x) in the following rounds."""
    for g in range(1, 4):
        s.game(f"G{g}", MAP, "T1", "OPP", started_at=f"2025-01-0{g}T00:00:00Z")
        for r in range(1, 5):
            s.round(f"G{g}", r, "OPP", "T1", "T1")
            s.player(f"G{g}", r, "p1", "T1", "defender")
            s.cast(f"G{g}", r, "p1", "T1", "defender", AB, -10.0, 5.0 * r, 0.0)
    s.game("H1", MAP, "OPP", "L")
    for r in range(1, 21):
        s.round("H1", r, "OPP", "L", "L")
        s.player("H1", r, "q1", "L", "defender")
    s.cast("H1", 1, "q1", "L", "defender", AB, -10.0, 50.0, 0.0)
    for r, x in enumerate(league_at, 2):
        s.cast("H1", r, "q1", "L", "defender", AB, -10.0, x, 0.0)
    s.finish()


def _setup():
    (st,) = setups.detect_setups(Scope(team_id="T1", map=MAP, side="defender"), classes=("smoke",))["sides"]["defender"]["setups"]
    return st


def test_a_tight_team_inside_a_ring_of_other_teams_casts_is_not_team_specific(synth_store, smoke):
    _store(synth_store, [400.0] * 10)  # ten other-team rounds 4 m out: outside T1's 2.6 m circle, inside 8 m
    st = _setup()
    assert st["radius"] == pytest.approx(setups.DEFAULT_EPS_CM)
    assert (st["baseline"]["k"], st["baseline"]["n"]) == (1, 20)
    assert st["lift"] == pytest.approx(20.0)  # 12/12 against 1/20 in the team's own circle
    assert st["area_baseline"]["radius"] == setups.AREA_RADIUS_CM
    assert (st["area_baseline"]["k"], st["area_baseline"]["n"]) == (11, 20)
    assert st["area_lift"] == pytest.approx(1 / 0.55)
    assert findings.setup_label(st) == "spot_only"
    ctx = findings.setup_context(st)
    assert ctx.startswith("Twice the league at this spot, not in the area:")
    assert ctx == ("Twice the league at this spot, not in the area: at least twice as often as other teams within 2.6 m "
                   "of this spot, but under twice as often within 8 m: this team 100% (12/12); other teams 5% (1/20) within "
                   "2.6 m of this spot and 55% (11/20) within 8 m.")
    assert "Team-specific" not in ctx


def test_a_spot_no_other_team_uses_within_8_m_stays_team_specific(synth_store, smoke):
    _store(synth_store, [1200.0] * 10)  # the other team's casts are 12 m away
    st = _setup()
    assert (st["area_baseline"]["k"], st["area_baseline"]["n"]) == (1, 20)
    assert st["area_lift"] == pytest.approx(20.0)
    assert findings.setup_label(st) == "team_specific"
    assert findings.setup_context(st) == ("Team-specific: at least twice as often as other teams in comparable rounds, at this spot and in "
                                          "the area around it: this team 100% (12/12); other teams 5% (1/20) within 2.6 m of this "
                                          "spot and 5% (1/20) within 8 m.")


def test_a_wide_circle_is_its_own_area_circle():
    base = {**stats.rate(10, 100).as_dict()}
    s = {"radius": 1350.0, "lift": 3.0, "baseline": base, "area_baseline": {**base, "radius": 1350.0}, "area_lift": 3.0}
    assert findings.smaller_lift(s) == (3.0, base, False)
    assert findings.setup_label(s) == "team_specific"
    assert findings.setup_context(s) == "Team-specific: at least twice as often as other teams in comparable rounds: other teams 10% (10/100)."


def test_map_standard_is_decided_by_the_smaller_lift():
    """Issue 56: one rule for the label, the chip, the score and the self-scout kind (was the team's circle alone)."""
    base, area = stats.rate(80, 100).as_dict(), stats.rate(90, 100).as_dict()
    s = {"radius": 260.0, "lift": 1.1, "baseline": base, "area_baseline": {**area, "radius": 800.0}, "area_lift": 0.98}
    assert findings.setup_label(s) == "map_standard"
    base = stats.rate(50, 100).as_dict()
    s = {"radius": 260.0, "lift": 1.6, "baseline": base, "area_baseline": {**area, "radius": 800.0}, "area_lift": 0.9}
    assert findings.setup_label(s) == "map_standard"  # was "between": the area lift 0.9 is the smaller
    assert findings.setup_label({**s, "area_lift": 1.4}) == "between"
    assert findings.setup_label({**s, "baseline": stats.rate(1, 10).as_dict()}) is None  # under 20 league rounds


# --- the score and the self-scout opening use the smaller lift -------------------------------------------------

def _fake(lift, area_p, area_lift):
    r = stats.rate(8, 10).as_dict()
    base = stats.rate(8, 100).as_dict()
    s = {"id": "x", "ability": AB, "ability_name": "Test Smoke", "class": "smoke", "position_is_device": False,
         "agent": "testagent", "side": "defender", "x": 0.0, "y": 0.0, "radius": 260.0, "rate_side": r, "rate_agent": r,
         "timing": {"median": -10.0}, "aim": {"x": 1.0, "y": 0.0, "consistency": 0.95},
         "players": [{"name": "TestPlayer", "casts": 8}], "near_site": None, "site_distance_cm": None,
         "place": "at Somewhere", "points": [], "evidence": [], "evidence_total": 8, "lift": lift, "baseline": base,
         "outcome": None}
    if area_p is not None:
        s["area_baseline"] = {**stats.rate(round(area_p * 100), 100).as_dict(), "radius": 800.0}
        s["area_lift"] = area_lift
    return s


def _finding(monkeypatch, s, self_scout):
    monkeypatch.setattr(setups, "detect_setups", lambda scope, classes=None, **_: {"sides": {s["side"]: {"setups": [s]}}})
    monkeypatch.setattr(setups, "alternative_spot", lambda *a, **k: None)
    (f,) = findings._setup_findings("T1", MAP, ("smoke",), None, self_scout)
    return f


def test_score_and_self_scout_opening_use_the_smaller_lift(synth_store, monkeypatch, smoke):
    synth_store.game("G0", MAP, "T1", "OPP")
    synth_store.finish()
    spot_only = _finding(monkeypatch, _fake(10.0, 0.70, 0.8 / 0.70), self_scout=True)
    alone = _finding(monkeypatch, _fake(10.0, None, None), self_scout=True)
    r = spot_only["rate"]
    area = spot_only["area_baseline"]
    assert spot_only["score"] == pytest.approx(r["lo"] * findings._distinctiveness(0.8 / 0.70, area))
    assert spot_only["score"] < alone["score"] == pytest.approx(r["lo"] * findings._distinctiveness(10.0, alone["baseline"]))
    # Area lift 1.14 is under 1.25: map-standard by the one rule (issue 56), as its score and kind already were.
    assert spot_only["label"] == "map_standard" and alone["label"] == "team_specific"
    assert spot_only["self_scout_note"].startswith("An opponent scouting you would see")
    assert "other teams do the same in 70% of comparable rounds (70/100) within 8 m" in spot_only["self_scout_note"]
    assert alone["self_scout_note"].startswith("An opponent scouting you would see")
    assert spot_only["self_scout_kind"] == "map_standard" and alone["self_scout_kind"] == "tell"  # no alternative (issue 48)
    assert _finding(monkeypatch, _fake(10.0, None, None), self_scout=False)["self_scout_kind"] is None
    assert spot_only["lift"] == 10.0 and spot_only["area_lift"] == pytest.approx(0.8 / 0.70)  # both carried


# --- issue 47: no league share is called rare or "only"; a lift under the bar never prints as reaching it ----------

def _two_circle(team_k, team_n, bk, ak, n=3619, radius=260.0):
    base, area = stats.rate(bk, n).as_dict(), stats.rate(ak, n).as_dict()
    team = stats.rate(team_k, team_n).as_dict()
    return {"radius": radius, "rate_agent": team, "rate_side": team, "baseline": base,
            "lift": team["p"] / base["p"], "area_baseline": {**area, "radius": 800.0}, "area_lift": team["p"] / area["p"]}


def test_a_common_habit_is_not_called_rare():
    """Sentinels-like numbers: the team 114/118, other teams 1635/3619 within 2.6 m and 1767/3619 within 8 m."""
    s = _two_circle(114, 118, 1635, 1767)
    assert findings.setup_label(s) == "spot_only"
    ctx = findings.setup_context(s)
    assert "this team 97% (114/118); other teams 45% (1635/3619) within 2.6 m of this spot and 49% (1767/3619) within 8 m." in ctx
    t = _two_circle(103, 118, 1158, 1270)  # 87% against 32% and 35%: team-specific
    assert findings.setup_label(t) == "team_specific"
    for c in (ctx, findings.setup_context(t)):
        low = c.lower()
        assert "rare" not in low and "only" not in low and "rarely" not in low


@pytest.mark.parametrize("lift,text", [(1.979, "1.97"), (1.953, "1.95"), (1.999999, "1.99"), (1.94, "1.9"), (2.0, "2.0"),
                                       (2.04, "2.0"), (3.386, "3.4"), (0.96, "1.0")])
def test_a_lift_under_the_bar_never_prints_as_2_0(lift, text):
    assert findings.lift_text(lift) == text


def test_map_standard_sentence_carries_counts():
    s = _two_circle(40, 100, 293, 600, n=1000)  # 40% against 29.3%: lift 1.37 → between; make it map-standard below
    s = {**s, "lift": 1.1}
    assert findings.setup_label(s) == "map_standard"
    assert "other teams 29% (293/1000) within 2.6 m of this spot and 60% (600/1000) within 8 m." in findings.setup_context(s)
