"""
Shared fixtures for the live sandbox tests, and the operation coverage report.

Every response the live client receives is mapped to the documented operation
it belongs to. At the end of the run, a report lists, for the configured API
version, which operations succeeded, which the API rejected, and which were
not exercised (with the reason, when it is deliberate).
"""
import os
import re
from collections import OrderedDict
from typing import Dict, List, Tuple

import httpx
import pytest

from hostfully import Client, Settings

from .. import spec_samples as ss
from .guard import SANDBOX_ORIGINS, sandbox_refusal

# Operations the live suites never call, and why (paths without the /api/v3.x prefix).
NOT_EXERCISED = {
    ("PUT", "/api/version/{newApiVersion}"):
        "migrates the account to another API version; Hostfully says this cannot be undone",
    ("GET", "/api/version"):
        "needs client credentials; set HOSTFULLY_LIVE_CLIENT_CREDENTIALS=clientId:clientSecret to include it",
    ("DELETE", "/owners/{ownerUid}"):
        "there is no endpoint to create an owner, so it could only delete a real one",
}


def short_path(path: str) -> str:
    """'/api/v3.3/leads/{leadUid}' -> '/leads/{leadUid}'."""
    return re.sub(r"^/api/v3(\.\d+)?(?=/)", "", path)

# Reasons recorded at run time by the tests, keyed like NOT_EXERCISED, e.g. an
# operation the API rejects by design or one this API key may not use.
REASONS: Dict[Tuple[str, str], str] = {}


def explain(method: str, path: str, reason: str) -> None:
    """Records why an operation was rejected or not called; shown in the coverage report."""
    REASONS[(method, path)] = reason


# (method, spec path) -> list of HTTP status codes received
CALLS: "OrderedDict[Tuple[str, str], List[int]]" = OrderedDict()
_ROUTES: List[Tuple[str, "re.Pattern", str]] = []
_VERSION: Dict[str, str] = {}


def _load_routes(version: str) -> None:
    _VERSION["name"] = version
    _ROUTES.clear()
    # Longest literal paths first, so /leads/group-booking wins over /leads/{leadUid}.
    ops = sorted(ss.operations(version), key=lambda o: (-o[1].count("/"), "{" in o[1].rsplit("/", 1)[-1]))
    for method, path, _ in ops:
        pattern = "^" + re.sub(r"\\\{[^}]+\\\}", "[^/]+", re.escape(path)) + "$"
        _ROUTES.append((method, re.compile(pattern), path))


def record(response: httpx.Response) -> None:
    request = response.request
    for method, pattern, path in _ROUTES:
        if request.method == method and pattern.match(request.url.path):
            CALLS.setdefault((method, path), []).append(response.status_code)
            return


@pytest.fixture(scope="session")
def live_settings() -> Settings:
    if os.getenv("HOSTFULLY_LIVE") != "1":
        pytest.skip("set HOSTFULLY_LIVE=1 to run live sandbox tests")
    try:
        # The live checks look at Hostfully's own error messages, so keep raw details (sandbox data only).
        settings = Settings(_env_file=".env", raw_error_details=True)
    except Exception as e:  # missing credentials
        pytest.skip(f"sandbox credentials not configured: {e}")
    refusal = sandbox_refusal(settings)
    if refusal:
        pytest.skip(refusal)
    _load_routes(settings.api_version)
    return settings


@pytest.fixture(scope="session")
def live_client(live_settings):
    with Client(settings=live_settings) as client:
        # Checked again on the client actually used, not only on the settings.
        assert str(client._client.base_url).rstrip("/") in SANDBOX_ORIGINS, client._client.base_url
        client._client.event_hooks["response"].append(record)
        yield client


def pytest_terminal_summary(terminalreporter):
    if not _VERSION:
        return
    version = _VERSION["name"]
    documented = [(m, p) for m, p, _ in ss.operations(version)]
    ok = [k for k in documented if any(200 <= s < 300 for s in CALLS.get(k, []))]
    rejected = [k for k in documented if k in CALLS and k not in ok]
    missing = [k for k in documented if k not in CALLS]
    write = terminalreporter.write_line
    terminalreporter.section(f"Hostfully API {version} live coverage")
    write(f"{len(ok)} of {len(documented)} operations succeeded against the sandbox, "
          f"{len(rejected)} were rejected, {len(missing)} were not called.")
    if rejected:
        write("\nRejected by the API (status codes received):")
        for method, path in rejected:
            reason = REASONS.get((method, short_path(path)), "")
            write(f"  {method:6} {path}  {sorted(set(CALLS[(method, path)]))}" + (f"  ({reason})" if reason else ""))
    if missing:
        write("\nNot called:")
        for method, path in missing:
            key = (method, short_path(path))
            reason = NOT_EXERCISED.get(key) or REASONS.get(key, "")
            write(f"  {method:6} {path}" + (f"  ({reason})" if reason else ""))
