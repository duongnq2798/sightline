"""The API routes outside the analyses (SELF_REVIEW issue 30): meta, team overview, map, round replay, catalog.

FastAPI's TestClient runs against a tiny synthetic store (``tests/synthstore.py``) with the result cache redirected
to pytest's temporary directory. Every ID, name and coordinate is invented; no GRID data is read or embedded."""
import base64

import pytest
from fastapi.testclient import TestClient

from sightline import config
from sightline.analysis import store
from sightline.api import cache
from sightline.api.app import app
from tests.synthstore import synth_store  # noqa: F401  (fixture)

MAP, OTHER = "testmap", "othermap"


@pytest.fixture
def client(synth_store, tmp_path, monkeypatch):
    monkeypatch.setattr(config, "CACHE_DIR", tmp_path / "cache")
    cache.clear()
    s = synth_store
    # The synthetic store makes team1 the winner of every game. T1 on MAP: won G1 and G2, lost G3 (T2 is team1).
    s.game("G1", MAP, "T1", "T2", started_at="2025-01-01T00:00:00Z")
    s.game("G2", MAP, "T1", "T3", started_at="2025-01-02T00:00:00Z")
    s.game("G3", MAP, "T2", "T1", started_at="2025-01-03T00:00:00Z")
    s.game("G4", OTHER, "T1", "T2", started_at="2025-01-04T00:00:00Z")
    s.game("G5", MAP, "T1", "T2", started_at="2025-01-05T00:00:00Z", valid=0)  # rolled back: never counted
    s.round("G1", 1, "T1", "T2", "T1", plant=(1000.0, 1000.0, 45.0))
    s.player("G1", 1, "a1", "T1", "attacker", agent="killjoy", spawn=(0.0, 4000.0))
    s.player("G1", 1, "d1", "T2", "defender", agent="cypher", spawn=(0.0, -1000.0))
    s.cast("G1", 1, "d1", "T2", "defender", "trapwire", -10.0, 500.0, 500.0, agent="cypher")
    s.cast("G1", 1, "a1", "T1", "attacker", "turret", 5.0, 2000.0, 2000.0, agent="killjoy")
    s.kill("G1", 1, 20.0, "a1", "T1", "d1", "T2", opening=1)
    # a1 also plays G2 on a second agent, and G5 (rolled back, never counted) on the first (issue 35).
    s.round("G2", 1, "T1", "T3", "T1")
    s.player("G2", 1, "a1", "T1", "attacker", agent="cypher")
    s.round("G5", 1, "T1", "T2", "T1")
    s.player("G5", 1, "a1", "T1", "attacker", agent="killjoy")
    for i in range(50):  # enough event positions to draw MAP's floor plan
        for j in range(50):
            s.sample("G1", 1, "a1", "T1", "attacker", 1.0, 100.0 * i, 100.0 * j)
    s.finish()
    yield TestClient(app)
    cache.clear()


def test_meta_counts_valid_games_per_map_and_lists_the_teams(client):
    m = client.get("/api/meta").json()
    assert m["maps"] == [{"map": MAP, "games": 3}, {"map": OTHER, "games": 1}]
    assert {t["team_id"]: t["games"] for t in m["teams"]} == {"T1": 4, "T2": 3, "T3": 1}
    # Issue 37: the analysed counts leave out the rolled-back G5 (its series, game and round); the built totals keep it.
    assert m["analysed"] == {"series": 4, "games": 4, "rounds": 2, "casts": 2, "kills": 1}
    assert m["built_totals"] == {"games": 5, "rounds": 3, "casts": 2, "kills": 1}
    assert "totals" not in m
    assert m["date_range"] == {"first": "2025-01-01T00:00:00Z", "last": "2025-01-04T00:00:00Z"}  # valid games only
    assert m["build"]["source"] == "starter" and "placeable" in m["utility_classes"]
    assert m["analysis_version"] == cache.ANALYSIS_VERSION  # issue 42: pins record it to know when to refresh


def test_team_overview_counts_games_and_wins_per_map(client):
    t = client.get("/api/teams/T1").json()
    assert t["team"]["name"] == "T1 name" and t["games"] == 4
    assert t["maps"] == [{"map": MAP, "games": 3, "wins": 2, "last": "2025-01-03T00:00:00Z"},
                         {"map": OTHER, "games": 1, "wins": 1, "last": "2025-01-04T00:00:00Z"}]
    assert [(g["game_id"], g["opponent"], g["won"]) for g in t["recent"]] == [
        ("G4", "T2 name", True), ("G3", "T2 name", False), ("G2", "T3 name", True), ("G1", "T2 name", True)]
    assert all(set(g) == {"game_id", "date", "map", "event", "opponent", "won"} for g in t["recent"])  # no score
    (a1,) = t["players"]
    # Distinct valid games for the team (2), not the largest per-agent count (1); the rolled-back G5 is left out.
    assert (a1["player_id"], a1["name"], a1["games"]) == ("a1", "a1 name", 2)
    assert sorted((a["agent"], a["games"]) for a in a1["agents"]) == [("cypher", 1), ("killjoy", 1)]


def test_map_geometry_has_the_raster_spawns_and_sites(client):
    g = client.get(f"/api/map/{MAP}").json()
    assert g["map"] == MAP and g["orientation"] == "minimap" and g["points"] > 2500
    assert len(base64.b64decode(g["cells_b64"])) == g["width"] * g["height"]
    assert g["spawns"]["attacker"] == {"x": 0.0, "y": 4000.0, "n": 1}
    assert g["spawns"]["defender"] == {"x": 0.0, "y": -1000.0, "n": 1}
    assert g["sites"] == []  # one plant: under the ten a site cluster needs


def test_round_replay_names_players_casts_and_kills(client):
    r = client.get("/api/round/G1/1").json()
    assert r["game"]["date"] == "2025-01-01" and r["game"]["event"] == "Test Cup"
    assert (r["round"]["att_name"], r["round"]["def_name"], r["round"]["winner_name"]) == ("T1 name", "T2 name", "T1 name")
    assert sorted((p["name"], p["side"], p["agent"]) for p in r["players"]) == [
        ("a1 name", "attacker", "killjoy"), ("d1 name", "defender", "cypher")]
    assert [(c["player"], c["ability_name"], c["class"], c["t"]) for c in r["casts"]] == [
        ("d1 name", "Trapwire", "placeable", -10.0), ("a1 name", "Turret", "placeable", 5.0)]
    assert [(k["killer"], k["victim"], k["t"], k["opening"]) for k in r["kills"]] == [("a1 name", "d1 name", 20.0, 1)]
    assert len(r["samples"]) == 2500


def test_ability_catalog_classifies_the_abilities_cast(client):
    cat = {a["ability"]: a for a in client.get("/api/catalog/abilities").json()}
    assert cat["turret"] == {"ability": "turret", "name": "Turret", "class": "placeable", "agents": {"killjoy": 1}}
    assert cat["trapwire"]["class"] == "placeable" and cat["trapwire"]["agents"] == {"cypher": 1}


@pytest.mark.parametrize("path", ["/api/teams/NOPE", "/api/map/nowhere", "/api/round/G1/99", "/api/round/NOPE/1"])
def test_unknown_team_map_and_round_are_404(client, path):
    assert client.get(path).status_code == 404


@pytest.mark.parametrize("route", ["findings", "scope", "setups", "operator", "attack"])
def test_an_unknown_team_or_map_is_404_with_a_plain_message(client, route):
    r = client.get(f"/api/{route}?team=99999&map={MAP}")
    assert r.status_code == 404 and r.json()["detail"] == "Unknown team: no team with id '99999' in the store"
    r = client.get(f"/api/{route}?team=T1&map=nomap")
    assert r.status_code == 404 and r.json()["detail"] == "Unknown map: no valid game on 'nomap' in the store"
    assert client.get(f"/api/{route}?team=T3&map={OTHER}").status_code == 200  # known team, map it never played


@pytest.mark.parametrize("path", [f"/api/operator?team=T1&map={MAP}&side=middle",
                                  f"/api/setups?team=T1&map={MAP}&classes=nonsense"])
def test_a_bad_side_or_class_is_400(client, path):
    assert client.get(path).status_code == 400


DATA_ROUTES = ["/api/meta", "/api/teams/T1", f"/api/map/{MAP}", f"/api/findings?team=T1&map={MAP}",
               f"/api/scope?team=T1&map={MAP}", f"/api/setups?team=T1&map={MAP}", f"/api/operator?team=T1&map={MAP}",
               f"/api/attack?team=T1&map={MAP}", "/api/round/G1/1", "/api/catalog/abilities"]


@pytest.fixture
def no_store(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "missing.sqlite")
    monkeypatch.setattr(config, "CACHE_DIR", tmp_path / "cache")
    store.reset()
    cache.clear()
    yield TestClient(app)
    store.reset()
    cache.clear()


@pytest.mark.parametrize("path", DATA_ROUTES)
def test_every_data_route_is_503_without_a_store(no_store, path):
    r = no_store.get(path)
    assert r.status_code == 503 and r.json()["detail"].startswith("Analysis store not built yet")


def test_health_reports_a_missing_store_without_failing(no_store):
    r = no_store.get("/api/health")
    assert r.status_code == 200 and r.json()["ok"] is False
