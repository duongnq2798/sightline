"""Unknown /api/ paths answer 404 JSON, never the app's HTML (SELF_REVIEW issue 57). No store is read: the paths
are unknown before any analysis runs. Known routes keep matching (tests/test_api_routes.py)."""
import pytest
from fastapi.testclient import TestClient

from sightline.api.app import app

client = TestClient(app)


@pytest.mark.parametrize("path", ["/api/teams", "/api/nope", "/api/findings/extra/deeper", "/api/"])
def test_unknown_api_path_is_404_json(path):
    r = client.get(path)
    assert r.status_code == 404
    assert r.headers["content-type"].startswith("application/json")
    assert "detail" in r.json()


def test_other_methods_on_unknown_api_paths_are_404_json():
    r = client.post("/api/teams")
    assert r.status_code == 404 and r.headers["content-type"].startswith("application/json")


def test_the_api_catch_all_is_registered_whether_or_not_the_web_app_is_built():
    """Without web/dist FastAPI already answers 404 JSON; with it, the SPA catch-all must not take /api/ paths."""
    paths = [getattr(r, "path", None) for r in app.routes]
    assert "/api/{path:path}" in paths
    spa = [i for i, p in enumerate(paths) if p == "/{path:path}"]
    assert all(paths.index("/api/{path:path}") < i for i in spa)
