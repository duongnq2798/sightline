"""Template sentences say only what was counted (SELF_REVIEW issue 20): the flank rule, the self-scout
alternative and the outcome association. Synthetic inputs only."""
import pytest

from sightline.analysis import findings, maps, setups, stats
from sightline.catalog import abilities as cat
from tests.synthstore import synth_store  # noqa: F401  (fixture)

MAP = "testmap"
ABILITY = "test-placed"


@pytest.fixture
def placed(monkeypatch):
    """A made-up placeable whose (made-up) description says it reveals enemies: flank wording applies (issue 53)."""
    monkeypatch.setattr(cat, "ABILITIES", {**cat.ABILITIES, ABILITY: ("testagent", "Test Placed", "placeable")})
    monkeypatch.setattr(cat, "DETECTS_ENEMIES", {**cat.DETECTS_ENEMIES, ABILITY: "reveals enemies who cross it"})


@pytest.fixture
def placed_neutral(monkeypatch):
    """A made-up placeable with no confirmed reveal or alarm: neutral wording only (issue 53)."""
    monkeypatch.setattr(cat, "ABILITIES", {**cat.ABILITIES, ABILITY: ("testagent", "Test Placed", "placeable")})
    monkeypatch.setattr(cat, "DETECTS_ENEMIES", {k: v for k, v in cat.DETECTS_ENEMIES.items() if k != ABILITY})


def _geometry(s):
    """Attacker spawn at (0, -8000), defender spawn at (0, 8000); plant sites S1 at x = 0 and S2 at x = 10,000."""
    s.game("G0", MAP, "T1", "OPP")
    for r in range(1, 23):
        s.round("G0", r, "T1", "OPP", "T1", plant=(0.0 + r if r <= 12 else 10000.0 + r, 0.0, 40.0))
        s.player("G0", r, f"a{r}", "T1", "attacker", spawn=(0.0, -8000.0))
        s.player("G0", r, f"d{r}", "OPP", "defender", spawn=(0.0, 8000.0))


def _setup(x, y, side="attacker", outcome=None, **kw):
    r = stats.rate(8, 10).as_dict()
    return {"id": "x", "ability": ABILITY, "ability_name": "Test Placed", "class": "placeable", "position_is_device": True,
            "agent": "testagent", "side": side, "x": x, "y": y, "radius": 150.0, "rate_side": r, "rate_agent": r,
            "timing": {"median": -10.0}, "aim": {"x": 1.0, "y": 0.0, "consistency": 0.9},
            "players": [{"name": "TestPlayer", "casts": 8}], "near_site": None, "site_distance_cm": None,
            "place": kw.get("place", "at Somewhere"), "points": [], "evidence": [], "evidence_total": 8, "lift": None,
            "baseline": None, "outcome": outcome}


def _finding(monkeypatch, s, team="T1", self_scout=False):
    monkeypatch.setattr(setups, "detect_setups", lambda scope, classes=None, **_: {"sides": {s["side"]: {"setups": [s]}}})
    (f,) = findings._setup_findings(team, MAP, cat.DEVICE_CLASSES, None, self_scout)
    return f


# --- flank -------------------------------------------------------------------------------------------------

def test_flank_rule_is_nearer_own_spawn_than_any_site(synth_store):
    _geometry(synth_store)
    synth_store.finish()
    assert findings.is_flank_watch(MAP, "attacker", 0.0, -6000.0)  # 20 m from spawn, 60 m from S1
    assert not findings.is_flank_watch(MAP, "attacker", 9000.0, 0.0)  # at S2
    assert not findings.is_flank_watch(MAP, "attacker", 0.0, -3000.0)  # 50 m from spawn, 30 m from S1
    assert not findings.is_flank_watch(MAP, "defender", 0.0, -6000.0)  # never on defense


def test_attack_placeable_wording_follows_the_rule(synth_store, monkeypatch, placed):
    _geometry(synth_store)
    synth_store.finish()
    flank = _finding(monkeypatch, _setup(0.0, -6000.0))
    assert "covers the flank with Test Placed at Somewhere, nearer their spawn than any site, in 8/10" in flank["statement"]
    assert flank["counter"].startswith("Their attack flank is watched by Test Placed")
    assert "will be detected" in flank["counter"] and "spotted" not in flank["counter"]
    assert flank["rate_label"] == "attack rounds on Testagent with this setup"
    assert flank["rate_label_short"] == "rounds on Testagent"
    at_site = _finding(monkeypatch, _setup(9000.0, 0.0))
    assert "places Test Placed at Somewhere in 8/10" in at_site["statement"] and "flank" not in at_site["statement"]
    assert "flank" not in at_site["counter"]


def test_flank_wording_and_spotted_counter_only_for_an_ability_that_detects(synth_store, monkeypatch, placed_neutral):
    """Arc Rose's case: set near the attackers' spawn, but its description claims no reveal, so no flank watch and no
    "spotted"; the statement says only where and when it is set."""
    _geometry(synth_store)
    synth_store.finish()
    f = _finding(monkeypatch, _setup(0.0, -6000.0))
    assert "places Test Placed at Somewhere, nearer their spawn than any site, in 8/10" in f["statement"]
    for text in (f["statement"], f["counter"]):
        for word in ("flank", "spotted", "detect", "reveal", "information", "watch"):
            assert word not in text.lower(), (word, text)
    assert f["counter"].startswith("Expect Test Placed at Somewhere, set ")
    at_site = _finding(monkeypatch, _setup(9000.0, 0.0))
    assert "information" not in at_site["counter"] and "places Test Placed at Somewhere in 8/10" in at_site["statement"]


def test_a_detecting_placeable_at_a_site_keeps_the_information_counter(synth_store, monkeypatch, placed):
    _geometry(synth_store)
    synth_store.finish()
    f = _finding(monkeypatch, _setup(9000.0, 0.0))
    assert "hands them information" in f["counter"]


def test_no_flank_call_without_spawns_or_sites(synth_store, monkeypatch, placed):
    synth_store.game("G0", MAP, "T1", "OPP")
    synth_store.finish()
    assert not findings.is_flank_watch(MAP, "attacker", 0.0, -6000.0)


# --- outcome association ------------------------------------------------------------------------------------

def test_outcome_sentence_is_correlation_with_counts_and_interval():
    o = stats.two_proportion_diff(14, 20, 6, 15)
    text = findings.outcome_sentence(o)
    assert text.startswith("Rounds with this setup were won 70% of the time (14/20), against 40% without it (6/15); "
                           "difference +30 points, 95% CI ")
    lo, hi = round(o["lo"] * 100), round(o["hi"] * 100)
    assert f"95% CI {'+' if lo > 0 else '−'}{abs(lo)} to +{hi}." in text
    assert text.endswith("This is a correlation, not a cause.")


def test_outcome_left_out_when_not_reportable(synth_store, monkeypatch, placed):
    synth_store.finish()
    assert findings.outcome_sentence(stats.two_proportion_diff(5, 6, 1, 4)) is None  # under 10 rounds a side
    assert findings.outcome_sentence(None) is None
    f = _finding(monkeypatch, _setup(0.0, 0.0, side="defender", outcome=stats.two_proportion_diff(5, 6, 1, 4)))
    assert "won" not in f["context"]
    g = _finding(monkeypatch, _setup(0.0, 0.0, side="defender", outcome=stats.two_proportion_diff(14, 20, 6, 15)))
    assert "Rounds with this setup were won 70% of the time (14/20)" in g["context"]


# --- self-scout alternative ---------------------------------------------------------------------------------

def _league_casts(s, spots):
    """Other teams' casts of the ability: spots = [(x, y, rounds, teams)]; every team fields the agent."""
    g = 0
    for x, y, rounds, teams in spots:
        for t in range(teams):
            g += 1
            gid, team = f"L{g}", f"LT{t}"
            s.game(gid, MAP, team, "OPP")
            for r in range(1, rounds // teams + 1):
                s.round(gid, r, "OPP", team, team)
                s.player(gid, r, f"{team}-p", team, "defender", agent="testagent")
                s.cast(gid, r, f"{team}-p", team, "defender", ABILITY, -10.0, x + r, y)


def test_self_scout_names_the_most_used_other_spot_with_its_count(synth_store, monkeypatch, placed):
    # The team's own spot at (0, 0); the league uses (0, 0) most (skipped: same spot), then (5000, 0).
    # Denominator: other teams' rounds with the agent fielded, 40 + 24 + 6 = 70.
    _league_casts(synth_store, [(0.0, 0.0, 40, 4), (5000.0, 0.0, 24, 3), (9000.0, 0.0, 6, 2)])
    synth_store.finish()
    f = _finding(monkeypatch, _setup(0.0, 0.0, side="defender"), self_scout=True)
    assert "Consider varying" not in f["self_scout_note"]
    alt = setups.alternative_spot(MAP, "defender", "T1", _setup(0.0, 0.0, side="defender"))
    assert (alt["rounds"], alt["teams"]) == (24, 3) and alt["x"] == pytest.approx(5000.0, abs=20)
    assert f"{alt['place']}: 24 of 70 comparable rounds (34%), by 3 teams." in f["self_scout_note"]
    assert f["self_scout_note"].startswith("An opponent scouting you would see")
    assert f["self_scout_kind"] == "tell_alternative"  # the only kind the sheet leads with "Vary it" (issue 48)


def test_self_scout_says_so_when_no_alternative_clears_the_bar(synth_store, monkeypatch, placed):
    _league_casts(synth_store, [(0.0, 0.0, 40, 4), (5000.0, 0.0, 18, 3), (9000.0, 0.0, 24, 2)])  # 18 rounds; 2 teams
    synth_store.finish()
    f = _finding(monkeypatch, _setup(0.0, 0.0, side="defender"), self_scout=True)
    assert ("No other Test Placed spot on this map in defense that does the same job clears the bar (20 other-team rounds "
            "by 3 or more teams, at least 10% of comparable rounds), so there is no counted alternative to name.") in f["self_scout_note"]
    assert f["self_scout_kind"] == "tell"


def test_an_alternative_under_the_same_place_words_is_skipped(synth_store, monkeypatch, placed):
    _league_casts(synth_store, [(5000.0, 0.0, 24, 3)])
    synth_store.finish()
    here = maps.place(MAP, 5000.0, 0.0)
    assert setups.alternative_spot(MAP, "defender", "T1", _setup(0.0, 0.0, side="defender", place=here)) is None
    assert setups.alternative_spot(MAP, "defender", "T1", _setup(0.0, 0.0, side="defender", place="elsewhere")) is not None


# --- issue 25: the alternative must do the same job, and be common enough --------------------------------

def _attack_league(s, spots):
    """Other teams' attack casts: spots = [(x, y, rounds, teams)], on top of ``_geometry``'s spawns and sites."""
    g = 0
    for x, y, rounds, teams in spots:
        for t in range(teams):
            g += 1
            gid, team = f"A{g}", f"AT{t}"
            s.game(gid, MAP, team, "OPP")
            for r in range(1, rounds // teams + 1):
                s.round(gid, r, team, "OPP", team)
                s.player(gid, r, f"{team}-p", team, "attacker", agent="testagent", spawn=(0.0, -8000.0))
                s.cast(gid, r, f"{team}-p", team, "attacker", ABILITY, -10.0, x + r, y)


def test_a_flank_device_is_only_replaced_by_another_flank_device(synth_store, monkeypatch, placed):
    _geometry(synth_store)
    # Most-used other spot is on S2 (a site device); the next is by the attacker spawn (a flank device).
    _attack_league(synth_store, [(9000.0, 0.0, 60, 4), (3000.0, -7000.0, 30, 3)])
    synth_store.finish()
    own = _setup(-3000.0, -7000.0, place="here")  # the team's flank spot
    alt = setups.alternative_spot(MAP, "attacker", "T1", own)
    assert alt is not None and alt["x"] == pytest.approx(3000.0, abs=20) and alt["rounds"] == 30
    site_device = _setup(1000.0, 0.0, place="there")  # on S1: neither the flank spot nor the S2 one does its job
    assert setups.alternative_spot(MAP, "attacker", "T1", site_device) is None


def test_other_classes_need_the_same_nearest_site(synth_store, monkeypatch):
    monkeypatch.setattr(cat, "ABILITIES", {**cat.ABILITIES, ABILITY: ("testagent", "Test Smoke", "smoke")})
    _geometry(synth_store)
    _attack_league(synth_store, [(9000.0, 500.0, 60, 4), (1500.0, 1500.0, 30, 3)])  # near S2, then near S1
    synth_store.finish()
    own = {**_setup(-1500.0, 1500.0, place="here"), "class": "smoke"}  # nearest site S1
    alt = setups.alternative_spot(MAP, "attacker", "T1", own)
    assert alt is not None and alt["x"] == pytest.approx(1500.0, abs=20)


def test_a_spot_under_the_minimum_share_is_not_offered(synth_store, monkeypatch, placed):
    # 24 rounds by 3 teams clears the count bar, but the denominator is 24 + 240 = 264 rounds: 9% < 10%.
    _league_casts(synth_store, [(0.0, 0.0, 240, 4), (5000.0, 0.0, 24, 3)])
    synth_store.finish()
    assert setups.alternative_spot(MAP, "defender", "T1", _setup(0.0, 0.0, side="defender")) is None
    f = _finding(monkeypatch, _setup(0.0, 0.0, side="defender"), self_scout=True)
    assert "no counted alternative to name" in f["self_scout_note"]


def test_a_site_device_is_only_replaced_by_one_for_the_same_site(synth_store, monkeypatch, placed):
    _geometry(synth_store)
    _attack_league(synth_store, [(9000.0, 0.0, 60, 4), (500.0, 1500.0, 30, 3)])  # most-used on S2, then on S1
    synth_store.finish()
    own = _setup(-1000.0, -500.0, place="here")  # on S1, not a flank device
    assert setups.alternative_spot(MAP, "attacker", "T1", own)["x"] == pytest.approx(500.0, abs=20)
