"""`python -m sightline warm` calls the endpoint functions directly, outside FastAPI.

A `Query(...)` default is a FastAPI marker object, not a value, so a direct call that relies on it passes the
marker on (it once crashed `warm` when the cache key tried to serialise it). Validation goes in `Annotated`
instead, and every default is a plain value."""
import inspect

from fastapi.params import Param
from fastapi.routing import APIRoute

from sightline.api import app as api


def test_endpoint_defaults_are_plain_values():
    for route in api.app.routes:
        if not isinstance(route, APIRoute):
            continue
        for p in inspect.signature(route.endpoint).parameters.values():
            assert not isinstance(p.default, Param), f"{route.path}: {p.name} defaults to a FastAPI marker"
