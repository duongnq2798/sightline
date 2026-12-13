"""Recency scope (SELF_REVIEW issue 9): last_n reaches every analysis and every cache key.

FastAPI's TestClient runs against a tiny synthetic store (``tests/synthstore.py``); the result cache is
redirected to pytest's temporary directory. No GRID data is read or embedded."""
import pytest
from fastapi.testclient import TestClient

from sightline import config
from sightline.analysis import attack, findings, operator, setups
from sightline.api import cache
from sightline.api.app import app
from tests.synthstore import synth_store  # noqa: F401  (fixture)

MAP = "testmap"
GAMES = 25


@pytest.fixture
def client(synth_store, tmp_path, monkeypatch):
    monkeypatch.setattr(config, "CACHE_DIR", tmp_path / "cache")
    cache.clear()
    s = synth_store
    # T1 plays 25 games on the map, one per day; one attack round each, planting at x = 0 or 6000.
    for i in range(GAMES):
        g = f"G{i:02d}"
        s.game(g, MAP, "T1", f"OPP{i % 3}", started_at=f"2025-01-{i + 1:02d}T00:00:00Z")
        x = 6000.0 if i >= GAMES - 10 else 0.0  # the last 10 games all plant at x = 6000
        s.round(g, 2, "T1", f"OPP{i % 3}", "T1", plant=(x + i, 0.0, 40.0))
    s.finish()
    yield TestClient(app)
    cache.clear()


def test_scope_endpoint_reports_games_and_dates(client):
    all_games = client.get("/api/scope", params={"team": "T1", "map": MAP}).json()
    assert all_games == {"games": GAMES, "games_all": GAMES, "first": "2025-01-01", "last": "2025-01-25", "last_n": None}
    last10 = client.get("/api/scope", params={"team": "T1", "map": MAP, "last_n": 10}).json()
    assert (last10["games"], last10["games_all"], last10["first"], last10["last"]) == (10, GAMES, "2025-01-16", "2025-01-25")


def test_attack_endpoint_follows_last_n(client):
    full = client.get("/api/attack", params={"team": "T1", "map": MAP}).json()
    last10 = client.get("/api/attack", params={"team": "T1", "map": MAP, "last_n": 10}).json()
    assert full["rounds"] == GAMES and last10["rounds"] == 10
    shares = last10["by_economy"]["full"]["sites"]
    assert sorted(r["k"] for r in shares.values()) == [0, 10]


def test_findings_endpoint_threads_last_n_and_keys_the_cache_on_it(client, monkeypatch):
    seen = []
    monkeypatch.setattr(findings, "findings", lambda team, map, since=None, self_scout=False, last_n=None:
                        seen.append(last_n) or [{"id": f"n={last_n}", "score": 0}])
    a = client.get("/api/findings", params={"team": "T1", "map": MAP}).json()
    b = client.get("/api/findings", params={"team": "T1", "map": MAP, "last_n": 10}).json()
    c = client.get("/api/findings", params={"team": "T1", "map": MAP, "last_n": 10}).json()
    assert seen == [None, 10]  # the third call is served from the cache
    assert a["findings"][0]["id"] == "n=None" and b == c and b["findings"][0]["id"] == "n=10"


@pytest.mark.parametrize("path,name", [("/api/setups", "setups"), ("/api/operator", "operator"),
                                       ("/api/attack", "attack"), ("/api/scope", "scope")])
def test_every_scoped_endpoint_keys_the_cache_on_last_n(client, path, name):
    assert client.get(path, params={"team": "T1", "map": MAP}).status_code == 200
    assert client.get(path, params={"team": "T1", "map": MAP, "last_n": 10}).status_code == 200
    files = list((config.CACHE_DIR / "results").glob(f"{name}-*.json"))
    assert len(files) == 2  # one cached result per scope, not one shared by both


def test_last_n_must_be_positive(client):
    assert client.get("/api/findings", params={"team": "T1", "map": MAP, "last_n": 0}).status_code == 422
    assert client.get("/api/scope", params={"team": "T1", "map": MAP, "last_n": 0}).status_code == 422


def test_findings_passes_last_n_to_every_analysis(monkeypatch):
    scopes = []
    monkeypatch.setattr(setups, "detect_setups", lambda scope, classes=None, **_: scopes.append(scope) or {"sides": {}})
    monkeypatch.setattr(operator, "profile", lambda scope: scopes.append(scope) or {"sides": {}})
    monkeypatch.setattr(attack, "attack_patterns", lambda scope: scopes.append(scope) or {"by_economy": {}})
    findings.findings("T1", MAP, last_n=20)
    assert len(scopes) == 4 and all(s.last_n_games == 20 for s in scopes)


# --- issue 49: the same input checks on every route --------------------------------------------------------------

SCOPED = ["/api/findings", "/api/scope", "/api/setups", "/api/operator", "/api/attack"]


@pytest.mark.parametrize("path", SCOPED)
@pytest.mark.parametrize("last_n", ["-3", "0", "201", "ten"])
def test_every_route_rejects_a_bad_last_n(client, path, last_n):
    r = client.get(path, params={"team": "T1", "map": MAP, "last_n": last_n})
    assert r.status_code == 422, (path, last_n, r.status_code)


@pytest.mark.parametrize("path", SCOPED)
@pytest.mark.parametrize("since", ["garbage", "2025-02-30", "2025-1-5", "2025-01-01T00:00:00Z", ""])
def test_every_route_rejects_a_since_that_is_not_a_date(client, path, since):
    r = client.get(path, params={"team": "T1", "map": MAP, "since": since})
    assert r.status_code == 422, (path, since, r.status_code)


@pytest.mark.parametrize("path", SCOPED)
def test_every_route_accepts_a_valid_since_and_last_n(client, path):
    assert client.get(path, params={"team": "T1", "map": MAP, "since": "2025-01-10", "last_n": 10}).status_code == 200


def test_a_since_narrows_the_games(client):
    r = client.get("/api/scope", params={"team": "T1", "map": MAP, "since": "2025-01-21"}).json()
    assert (r["games"], r["first"]) == (5, "2025-01-21")
