"""
Runs every script in examples/ against a mocked Hostfully API.

The mock answers each request with the documented success response of the
matching v3.3 operation (sample data built from the spec), and fails on any
request that does not match a documented operation. Each test checks the
sequence of API calls the example makes.
"""
import asyncio
import datetime
import importlib
import json
import os
import re
import subprocess
import sys
from typing import Dict, List, Optional, Tuple

import httpx
import pytest
from pytest_httpx import HTTPXMock

from hostfully import AsyncClient, Client, Settings

from . import spec_samples as ss

VERSION = "v3.3"
EXAMPLES_DIR = ss.ROOT / "examples"
EXAMPLES = sorted(p.stem for p in EXAMPLES_DIR.glob("*.py") if not p.stem.startswith("_"))


class SpecRouter:
    """Answers requests with documented sample responses; records every call."""

    def __init__(self, version: str = VERSION):
        self.version = version
        self.calls: List[Tuple[str, str]] = []
        self.overrides: Dict[Tuple[str, str], List[dict]] = {}
        self.routes = []
        for method, path, op in ss.operations(version):
            pattern = "^" + re.sub(r"\\\{[^}]+\\\}", "[^/]+", re.escape(path)) + "$"
            self.routes.append((method, re.compile(pattern), path, op))

    def queue(self, method: str, path: str, *bodies: dict) -> None:
        """Answer the next calls to `method path` (spec path template) with these bodies."""
        self.overrides.setdefault((method, path), []).extend(bodies)

    def __call__(self, request: httpx.Request) -> httpx.Response:
        for method, pattern, path, op in self.routes:
            if request.method == method and pattern.match(request.url.path):
                self.calls.append((method, path))
                queued = self.overrides.get((method, path))
                if queued:
                    return httpx.Response(200, json=queued.pop(0))
                status, schema = ss.success_response(op)
                if schema is None:
                    return httpx.Response(204)
                body = ss.sample(self.version, schema) if "$ref" in schema else {}
                if isinstance(body, dict) and "_paging" in body:
                    body["_paging"] = {"_limit": 50}  # a single page unless queued otherwise
                return httpx.Response(status, json=body)
        raise AssertionError(f"Example called an undocumented endpoint: {request.method} {request.url.path}")


@pytest.fixture
def router(httpx_mock: HTTPXMock) -> SpecRouter:
    spec_router = SpecRouter()
    httpx_mock.add_callback(spec_router, is_reusable=True, is_optional=True)
    return spec_router


@pytest.fixture
def client() -> Client:
    return Client(settings=Settings(api_key="k", api_version=VERSION, base_url="https://api.test", allow_custom_base_url=True,
                                    max_retries=0))


@pytest.fixture
def env(monkeypatch):
    values = {
        "HOSTFULLY_API_KEY": "k", "HOSTFULLY_SANDBOX_MODE": "true", "AGENCY_UID": "agency-1",
        "PROPERTY_UID": "prop-1", "LEAD_UID": "lead-1", "CALLBACK_URL": "https://example.com/hook",
        "PROPERTY_UIDS": "prop-1,prop-2",
    }
    for key, value in values.items():
        monkeypatch.setenv(key, value)
    return values


def example(name: str):
    return importlib.import_module(f"examples.{name}")


def p(path: str) -> str:
    return f"/api/{VERSION}{path}"


# --- one test per example -------------------------------------------------------

def test_list_properties(router, client):
    page = ss.sample(VERSION, {"$ref": "#/components/schemas/PropertiesApiV3ResponseWrapper"})
    router.queue("GET", p("/properties"),
                 {**page, "_paging": {"_nextCursor": "c2"}}, {**page, "_paging": {}},
                 {**page, "_paging": {"_nextCursor": "c2"}}, {**page, "_paging": {}})

    properties = example("list_properties").run(client, "agency-1")

    assert router.calls == [("GET", p("/properties"))] * 4
    assert len(properties) == 2


def test_get_property(router, client):
    result = example("get_property").run(client, "prop-1")
    assert router.calls == [("GET", p("/properties/{propertyUid}")), ("GET", p("/property-descriptions")),
                            ("GET", p("/amenities"))]
    assert result["property"].name == "s"


def test_create_property_cleans_up(router, client):
    uid = example("create_property").run(client, "agency-1")
    assert router.calls == [("POST", p("/properties")), ("POST", p("/amenities")),
                            ("DELETE", p("/amenities/{uid}")), ("DELETE", p("/properties/{propertyUid}"))]
    assert uid == "s"


def test_manage_leads(router, client):
    lead = example("manage_leads").run(client, "agency-1", "prop-1", datetime.date(2030, 1, 1))
    assert router.calls == [("POST", p("/leads")), ("GET", p("/leads/{leadUid}")), ("PATCH", p("/leads/{leadUid}")),
                            ("GET", p("/leads")), ("POST", p("/leads/{leadUid}/cancel"))]
    assert lead.uid == "s"


def test_messaging_read_and_reply(router, client):
    module = example("messaging")
    messages = module.run(client, "lead-1")
    assert router.calls == [("GET", p("/threads")), ("GET", p("/messages"))]
    assert len(messages) == 1

    sent = module.run(client, "lead-1", reply="Thanks!")
    assert router.calls[-1] == ("POST", p("/messages"))
    assert sent.uid == "s"


def test_manage_webhooks(router, client):
    webhooks = example("manage_webhooks").run(client, "agency-1", "https://example.com/hook")
    assert router.calls == [("POST", p("/webhooks")), ("GET", p("/webhooks")),
                            ("DELETE", p("/webhooks/{webhookUid}"))]
    assert webhooks[0].callback_url == "s"


def test_group_bookings(router, client):
    bookings = example("group_bookings").run(client, "hotel-1", datetime.date(2030, 1, 1))
    assert router.calls == [("GET", p("/leads/group-booking")), ("GET", p("/leads/group-booking/{groupUid}"))]
    assert len(bookings) == 1


def test_async_properties(router):
    async def go():
        settings = Settings(api_key="k", api_version=VERSION, base_url="https://api.test", allow_custom_base_url=True,
                                    max_retries=0)
        async with AsyncClient(settings=settings) as client:
            return await example("async_properties").run(client, ["prop-1", "prop-2"])

    properties = asyncio.run(go())
    assert router.calls == [("GET", p("/properties/{propertyUid}"))] * 2
    assert len(properties) == 2


def test_every_example_has_a_test():
    tested = {name.replace("test_", "", 1) for name in globals() if name.startswith("test_")}
    for name in EXAMPLES:
        assert any(t.startswith(name) for t in tested), f"examples/{name}.py has no test in this file"


# --- main(): environment handling and end-to-end runs ---------------------------------

@pytest.mark.parametrize("name", EXAMPLES)
def test_main_runs_against_the_mock(name, router, env, monkeypatch):
    monkeypatch.setattr(sys, "argv", [f"{name}.py"])
    module = example(name)
    if name == "async_properties":
        assert asyncio.run(module.amain()) == 0
    else:
        assert module.main() == 0
    assert router.calls, "the example made no API calls"


@pytest.mark.parametrize("name", EXAMPLES)
def test_script_explains_missing_environment(name):
    clean_env = {k: v for k, v in os.environ.items() if not k.startswith("HOSTFULLY_") and k not in {
        "AGENCY_UID", "PROPERTY_UID", "LEAD_UID", "CALLBACK_URL", "PROPERTY_UIDS"}}
    result = subprocess.run([sys.executable, str(EXAMPLES_DIR / f"{name}.py")], env=clean_env,
                            capture_output=True, text=True, timeout=60)
    assert result.returncode == 2, result.stderr
    assert "Set these environment variables first: HOSTFULLY_API_KEY" in result.stderr
