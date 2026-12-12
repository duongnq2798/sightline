"""Site letters and place words from the published callout table (SELF_REVIEW issue 10).

Synthetic inputs only: hand-made callouts and a tiny synthetic store. The committed table is checked for shape,
not for content."""
import pytest

from sightline.analysis import findings, maps, stats
from sightline.catalog import abilities as cat
from sightline.catalog import callouts
from tests.synthstore import synth_store  # noqa: F401  (fixture)

MAP = "testmap"


def _call(sup, reg, x, y):
    return {"super_region": sup, "region": reg, "x": x, "y": y}


def _site(sid, x, y):
    return {"id": sid, "x": x, "y": y}


SITE_CALLS = [_call("A", "Site", 0.0, 0.0), _call("B", "Site", 10000.0, 0.0), _call("A", "Lobby", 0.0, 3000.0)]


def test_each_cluster_takes_the_letter_of_the_nearest_site_callout():
    found = [_site("S1", 9000.0, 500.0), _site("S2", 600.0, -800.0)]
    assert maps.site_letters(found, SITE_CALLS) == {"S1": "B", "S2": "A"}


def test_no_letter_beyond_25_m():
    found = [_site("S1", 0.0, 2400.0), _site("S2", 10000.0, 2600.0)]  # 24 m from A, 26 m from B
    assert maps.site_letters(found, SITE_CALLS) == {"S1": "A"}


def test_a_clash_keeps_both_numbers():
    found = [_site("S1", -500.0, 0.0), _site("S2", 500.0, 0.0), _site("S3", 10000.0, 0.0)]
    assert maps.site_letters(found, SITE_CALLS) == {"S3": "B"}


def test_non_site_callouts_never_name_a_site():
    assert maps.site_letters([_site("S1", 0.0, 3000.0)], [_call("A", "Lobby", 0.0, 3000.0)]) == {}


@pytest.mark.parametrize("sup,reg,expected", [
    ("A", "Lobby", "A Lobby"), ("Mid", "Courtyard", "Mid Courtyard"), ("B", "Site", "B site"),
    ("Attacker Side", "Spawn", "attacker spawn"), ("Defender Side", "Spawn", "defender spawn"),
    ("Defender Side", "Water", "Water (defender side)"),
])
def test_callout_display_names(sup, reg, expected):
    assert callouts.name(_call(sup, reg, 0, 0)) == expected


def _plant_store(s, calls, monkeypatch):
    """Two plant clusters: S1 (12 plants) at x = 0, S2 (10 plants) at x = 10,000. One game, so the 3-game
    ranking rule (tested in test_analysis_store.py) is lowered here."""
    monkeypatch.setattr(callouts, "for_map", lambda m: calls if m == MAP else [])
    monkeypatch.setattr(stats, "MIN_GAMES", 1)
    s.game("G1", MAP, "T1", "OPP")
    for r in range(1, 23):
        x = 0.0 if r <= 12 else 10000.0
        s.round("G1", r, "T1", "OPP", "T1", plant=(x + r, 0.0, 40.0))


PLACE_CALLS = SITE_CALLS + [_call("Attacker Side", "Spawn", 5000.0, -8000.0)]


def test_place_words(synth_store, monkeypatch):
    _plant_store(synth_store, PLACE_CALLS, monkeypatch)
    synth_store.finish()
    assert [s["label"] for s in maps.sites(MAP)] == ["A", "B"]
    assert maps.place(MAP, 300.0, 3500.0) == "at A Lobby"  # 6 m from the Lobby point
    assert maps.place(MAP, 9500.0, 300.0) == "on B site"
    assert maps.place(MAP, 5400.0, -7500.0) == "at attacker spawn"
    assert maps.place(MAP, 0.0, -4200.0) == "42 m from A site"  # no callout within 10 m
    assert maps.place(MAP, 0.0, -600.0) == "on A site"  # Site callout within 10 m and the cluster agrees


def test_place_words_without_letters_keep_the_number(synth_store, monkeypatch):
    _plant_store(synth_store, [], monkeypatch)
    synth_store.finish()
    assert [s["label"] for s in maps.sites(MAP)] == ["S1", "S2"]
    assert maps.place(MAP, 0.0, 4200.0) == "42 m from site S1"
    assert maps.place(MAP, 10000.0, 500.0) == "on site S2"


def test_findings_use_the_place_words_and_keep_the_stable_ids(synth_store, monkeypatch):
    monkeypatch.setattr(cat, "ABILITIES", {**cat.ABILITIES, "test-placed": ("testagent", "Test Placed", "placeable")})
    _plant_store(synth_store, PLACE_CALLS, monkeypatch)
    s = synth_store
    for r in range(1, 8):
        s.player("G1", r, "p1", "OPP", "defender", agent="testagent")
        s.cast("G1", r, "p1", "OPP", "defender", "test-placed", -10.0, 100.0 + r, 3200.0)
    s.finish()
    (f,) = [f for f in findings.findings("OPP", MAP) if f["kind"] == "utility_setup"]
    assert f["title"] == "Test Placed at A Lobby" and "places Test Placed at A Lobby in 7/7 defense rounds on Testagent across 1 game" in f["statement"]


def test_attack_findings_name_the_site_but_keep_the_id():
    b = {"planted": 20, "rounds": 20, "no_plant": 0, "chance": 0.5, "leans": ["S2"], "predictability": 0.5,
         "sites": {"S2": {"p": 0.9, "k": 18, "n": 20, "lo": 0.7}}, "league": {"S2": {"p": 0.5, "k": 50, "n": 100}},
         "plant_timing": {}, "evidence": {"S2": []}, "evidence_total": {"S2": 18}}
    (f,) = findings.attack_site_findings({"full": b}, False, {"S2": "B site"})
    assert f["title"] == "Full-buy attacks lean to B site" and f["id"] == "attack:full:S2"
    assert f["layer"] == {"type": "plants", "site": "S2"} and "plants are on B site (18/20)" in f["statement"]


def test_committed_table_holds_names_and_coordinates_only():
    doc = callouts._doc()
    assert "valorant-api.com" in doc["source"] and "unofficial" in doc["source"].lower()
    assert len(doc["maps"]) == 13
    for rows in doc["maps"].values():
        assert rows and all(set(r) == {"super_region", "region", "x", "y"} for r in rows)


DETAIL_CALLS = PLACE_CALLS + [_call("B", "Back", 10000.0, 1500.0)]  # 15 m from the B plant cluster


@pytest.mark.parametrize("x,y,short,full", [
    # Named after a non-site callout with a site 17 m away: the statement adds the distance.
    (10000.0, 1700.0, "at B Back", "at B Back (17 m from B site)"),
    # Named after a callout with no site within 25 m (A site is 35 m away): unchanged.
    (300.0, 3500.0, "at A Lobby", "at A Lobby"),
    # On a site, and far from every callout: unchanged.
    (9500.0, 300.0, "on B site", "on B site"),
    (0.0, -4200.0, "42 m from A site", "42 m from A site"),
])
def test_detail_adds_the_site_distance_only_when_the_callout_name_could_mislead(synth_store, monkeypatch, x, y, short, full):
    _plant_store(synth_store, DETAIL_CALLS, monkeypatch)
    synth_store.finish()
    assert maps.place(MAP, x, y) == short
    assert maps.place(MAP, x, y, detail=True) == full


def test_title_keeps_the_callout_and_the_statement_adds_the_site(synth_store, monkeypatch):
    monkeypatch.setattr(cat, "ABILITIES", {**cat.ABILITIES, "test-placed": ("testagent", "Test Placed", "placeable")})
    _plant_store(synth_store, DETAIL_CALLS, monkeypatch)
    s = synth_store
    for r in range(1, 8):
        s.player("G1", r, "p1", "OPP", "defender", agent="testagent")
        s.cast("G1", r, "p1", "OPP", "defender", "test-placed", -10.0, 10000.0 + r, 1700.0)
    s.finish()
    (f,) = [f for f in findings.findings("OPP", MAP) if f["kind"] == "utility_setup"]
    assert f["title"] == "Test Placed at B Back"
    assert "places Test Placed at B Back (17 m from B site) in 7/7 defense rounds on Testagent across 1 game" in f["statement"]
    assert "at B Back (17 m from B site)" in f["counter"]
    assert f["rate"]["k"] == 7 and f["rate"]["n"] == 7
