"""
Tests for the API version registry and the deprecation policy.
"""
import warnings

import pytest
from pytest_httpx import HTTPXMock

from hostfully import AsyncClient, Client, HostfullyDeprecationWarning, Settings, UnsupportedAPIVersionError
from hostfully import versions
from hostfully.versions import APIVersion, VersionStatus, get_api_version, normalize_version


@pytest.mark.parametrize("raw, expected", [
    ("v3.1", "v3.1"), ("3.1", "v3.1"), ("V3.2", "v3.2"), (" v3.2 ", "v3.2"), ("v3", "v3.0"), ("3.0", "v3.0"),
])
def test_normalize_version(raw, expected):
    assert normalize_version(raw) == expected


def test_settings_accept_unprefixed_version():
    assert Settings(api_key="k", api_version="3.1").api_version == "v3.1"


def test_settings_reject_unknown_version():
    with pytest.raises(UnsupportedAPIVersionError, match="Unsupported Hostfully API version 'v9.9'"):
        Settings(api_key="k", api_version="v9.9")


def test_v30_is_deprecated():
    assert versions.VERSIONS["v3.0"].status is VersionStatus.DEPRECATED


def test_supported_version_does_not_warn():
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        Client(settings=Settings(api_key="k", api_version="v3.1"))


def test_deprecated_version_warns_at_the_callers_line():
    with pytest.warns(HostfullyDeprecationWarning, match="deprecated API v3.0") as record:
        Client(settings=Settings(api_key="k", api_version="v3.0"))
    assert record[0].filename == __file__


@pytest.mark.asyncio
async def test_async_client_warns_for_deprecated_version():
    with pytest.warns(HostfullyDeprecationWarning):
        async with AsyncClient(settings=Settings(api_key="k", api_version="v3.0")):
            pass


def test_deprecation_warning_is_shown_by_default():
    """A FutureWarning subclass is not filtered out by Python's default filters."""
    assert issubclass(HostfullyDeprecationWarning, FutureWarning)


def test_removed_version_raises(monkeypatch):
    removed = APIVersion("v3.0", "api/v3", VersionStatus.REMOVED, note="Upgrade to v3.1.")
    monkeypatch.setitem(versions.VERSIONS, "v3.0", removed)

    with pytest.raises(UnsupportedAPIVersionError, match="no longer supported.*Upgrade to v3.1"):
        get_api_version("v3.0")
    with pytest.raises(UnsupportedAPIVersionError):
        Settings(api_key="k", api_version="v3.0")
    assert "v3.0" not in versions.supported_versions()


def test_v30_requests_use_the_api_v3_prefix(httpx_mock: HTTPXMock):
    """v3.0 is served under /api/v3/, not /api/v3.0/."""
    settings = Settings(api_key="k", api_version="v3.0", sandbox_mode=False, max_retries=0)
    httpx_mock.add_response(url="https://api.hostfully.com/api/v3/agencies", json={"agencies": []})

    with pytest.warns(HostfullyDeprecationWarning):
        client = Client(settings=settings)
    client.agencies.list()


@pytest.mark.parametrize("client_class", [Client, AsyncClient])
def test_clients_raise_the_documented_error_for_unknown_versions(client_class, monkeypatch):
    monkeypatch.setenv("HOSTFULLY_API_VERSION", "v4.7")
    with pytest.raises(UnsupportedAPIVersionError):
        client_class(api_key="k")
