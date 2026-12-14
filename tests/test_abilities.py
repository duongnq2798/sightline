"""Utility classes and what a cast position means (SELF_REVIEW issue 3).

Ability ids are invented (``test-*``) and patched into the catalog; setup results are built by hand.
No GRID data is needed or embedded."""
import inspect

import pytest

from sightline.analysis import findings, setups, stats
from sightline.catalog import abilities as cat

FAKE = {
    "test-placed": ("testagent", "Test Placed", "placeable"),
    "test-thrown": ("testagent", "Test Thrown", "thrown"),
    "test-smoke": ("testagent", "Test Smoke", "smoke"),
}


@pytest.fixture
def fake_catalog(monkeypatch):
    monkeypatch.setattr(cat, "ABILITIES", {**cat.ABILITIES, **FAKE})


def test_thrown_is_a_known_class_and_a_device_class():
    assert "thrown" in cat.UTILITY_CLASSES
    assert set(cat.DEVICE_CLASSES) == {"placeable", "thrown"}


def test_thrown_device_position_is_the_throw_spot_not_the_device(fake_catalog):
    assert cat.classify("test-thrown") == "thrown"
    assert cat.is_local_placement("test-thrown") is False
    assert cat.is_local_placement("test-placed") is True
    assert cat.is_local_placement("test-smoke") is False


def test_unknown_ids_are_not_devices():
    assert cat.classify("test-unknown") == "other"
    assert cat.classify("test-unknown", "ULTIMATE") == "ultimate"
    assert cat.is_local_placement("test-unknown") is False
    assert cat.is_local_placement(None) is False


def test_catalog_classes_the_thrown_sentinel_traps_as_thrown():
    # The catalog is code (public ability names), not match data.
    for aid in ("nanoswarm", "razorvine", "barrier-mesh"):
        assert cat.classify(aid) == "thrown", aid
        assert not cat.is_local_placement(aid), aid
    # Set at a short-range aim point beside the caster, like Spycam: still placeable.
    for aid in ("shear", "arc-rose", "spycam", "trapwire", "alarmbot", "turret", "sonic-sensor"):
        assert cat.classify(aid) == "placeable", aid
        assert cat.is_local_placement(aid), aid


def test_every_catalog_class_is_a_declared_class():
    assert {c for _, _, c in cat.ABILITIES.values()} <= set(cat.UTILITY_CLASSES)


def test_setup_detection_clusters_thrown_devices_by_default():
    default = inspect.signature(setups.detect_setups).parameters["classes"].default
    assert "thrown" in default and "placeable" in default


def _setup(ability: str, cls: str, side: str = "defender", consistency: float = 0.95) -> dict:
    r = stats.rate(12, 20).as_dict()
    return {
        "id": f"{side[:3]}-{ability}-0-0", "ability": ability, "ability_name": cat.display_name(ability),
        "class": cls, "position_is_device": cat.is_local_placement(ability), "agent": "testagent",
        "side": side, "x": 0.0, "y": 0.0, "radius": 150.0, "rate_side": r, "rate_agent": r,
        "timing": {"median": 10.0}, "aim": {"x": 1.0, "y": 0.0, "consistency": consistency},
        "players": [{"name": "TestPlayer", "casts": 12}], "near_site": "A", "site_distance_cm": 500.0,
        "points": [], "evidence": [],
    }


def _findings_for(monkeypatch, setup: dict, classes=cat.DEVICE_CLASSES) -> list[dict]:
    def fake_detect(scope, classes=cat.DEVICE_CLASSES, **_):
        return {"sides": {setup["side"]: {"rounds": 20, "setups": [setup] if setup["class"] in classes else []}}}
    monkeypatch.setattr(setups, "detect_setups", fake_detect)
    return findings._setup_findings("T1", "testmap", classes, None, False)


def test_thrown_finding_says_thrown_from_here_not_placed(fake_catalog, monkeypatch):
    (f,) = _findings_for(monkeypatch, _setup("test-thrown", "thrown"))
    assert "throws Test Thrown from the same spot" in f["statement"]
    assert "places" not in f["statement"]
    assert "lineup" in f["title"]
    assert "not in the data" in f["counter"]
    assert f["layer"]["setup"]["position_is_device"] is False


def test_thrown_finding_on_attack_is_not_called_a_flank_watch(fake_catalog, monkeypatch):
    (f,) = _findings_for(monkeypatch, _setup("test-thrown", "thrown", side="attacker"))
    assert "flank" not in f["statement"] and "flank" not in f["counter"]


def test_thrown_finding_needs_consistent_aim_like_other_thrown_utility(fake_catalog, monkeypatch):
    assert _findings_for(monkeypatch, _setup("test-thrown", "thrown", consistency=0.5)) == []


def test_placeable_finding_still_says_placed(fake_catalog, monkeypatch):
    (f,) = _findings_for(monkeypatch, _setup("test-placed", "placeable", consistency=0.2))
    assert "places Test Placed" in f["statement"]
    assert f["layer"]["setup"]["position_is_device"] is True


def test_findings_include_thrown_devices(fake_catalog, monkeypatch):
    monkeypatch.setattr(findings, "_operator_findings", lambda *a: [])
    monkeypatch.setattr(findings, "_attack_findings", lambda *a: [])
    seen = []
    monkeypatch.setattr(findings, "_setup_findings", lambda t, m, classes, *a: seen.append(tuple(classes)) or [])
    findings.findings("T1", "testmap")
    assert any("thrown" in c for c in seen)


def test_only_placeables_whose_official_text_says_they_detect_enemies_are_marked():
    """Issue 53: checked against the official agent pages on playvalorant.com (2026-12-14). Trapwire ("revealed"),
    Trademark ("scans for enemies") and Sonic Sensor ("monitors an area for enemies") say so; Shear, Arc Rose and
    Alarmbot do not; Spycam's and Turret's texts were not on the pages, so they are not marked."""
    assert set(cat.DETECTS_ENEMIES) == {"trapwire", "trademark", "sonic-sensor"}
    for aid in cat.DETECTS_ENEMIES:
        assert cat.classify(aid) == "placeable"
    for aid in ("arc-rose", "shear", "alarmbot", "spycam", "turret"):
        assert cat.classify(aid) == "placeable" and not cat.detects_enemies(aid)
