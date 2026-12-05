"""
Unit tests for the synchronous Hostfully Client.
"""
import pytest
from pydantic import ValidationError
from pytest_httpx import HTTPXMock

from hostfully import Client
from hostfully.config import Settings
from hostfully.exceptions import APIConfigurationError

# A list of all expected resource attributes on the client instance
EXPECTED_RESOURCES = [
    "agencies", "amenities", "available_amenities", "available_property_rules",
    "calendar", "channels", "custom_amenities", "custom_data",
    "custom_data_fields", "dbs", "employees", "extra_guests", "fees",
    "guests", "icals", "jobs", "leads", "messages", "multi_units",
    "orders", "owner_adjustments", "owners", "photos", "pin_codes",
    "pricing_periods", "pricing_periods_bulk", "properties",
    "property_calendar", "property_channel_links", "property_descriptions",
    "property_ownership", "property_pricing_rules", "property_rules", "quotes",
    "rate_multipliers", "reviews", "reviews_bulk", "rooms", "rooms_bulk",
    "rules", "service_providers", "services", "sub_units", "tags", "threads",
    "transactions", "unit_types", "units", "version", "webhooks",
]

def test_client_initialization_success():
    """
    Tests that the synchronous client initializes correctly and attaches all
    expected endpoint resources as attributes.
    """
    client = Client(settings=Settings(api_key="test-key"))
    
    for resource_name in EXPECTED_RESOURCES:
        assert hasattr(client, resource_name), f"Client should have a '{resource_name}' attribute"
        assert getattr(client, resource_name) is not None

def test_client_initialization_with_invalid_version():
    """
    Tests that creating Settings raises a ValidationError from Pydantic if an
    unsupported API version is provided.
    """
    # FIX: The validation happens in the Settings model, which raises a Pydantic error.
    with pytest.raises(ValidationError) as exc_info:
        Settings(api_key="test-key", api_version="v-invalid")
    
    assert "Unsupported Hostfully API version 'v-invalid'" in str(exc_info.value)

def test_client_uses_correct_base_url_production(monkeypatch):
    """
    Tests that the client directs requests to the production URL by default.
    """
    # FIX: Use monkeypatch to ensure a clean environment for the test.
    monkeypatch.delenv("HOSTFULLY_SANDBOX_MODE", raising=False)
    
    settings = Settings(api_key="test-key", sandbox_mode=False)
    client = Client(settings=settings)
    assert str(client._client.base_url) == "https://api.hostfully.com"

def test_client_uses_correct_base_url_sandbox(monkeypatch):
    """
    Tests that the client directs requests to the sandbox URL when sandbox_mode is True.
    """
    # FIX: Use monkeypatch to ensure sandbox mode is respected regardless of env.
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")

    settings = Settings(api_key="test-key") # sandbox_mode will be loaded from env
    client = Client(settings=settings)
    assert str(client._client.base_url) == "https://sandbox-api.hostfully.com"

def test_client_sends_api_key_header(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests that the client correctly adds the X-HOSTFULLY-APIKEY header to
    every outgoing request.
    """
    # FIX: Use monkeypatch to ensure a clean environment for the test.
    monkeypatch.delenv("HOSTFULLY_SANDBOX_MODE", raising=False)

    api_key = "test-secret-key"
    settings = Settings(api_key=api_key, sandbox_mode=False)
    client = Client(settings=settings)

    # FIX: The mock URL must match the client's configured base URL.
    mock_url = f"{settings.effective_base_url}/api/v3.2/version"
    httpx_mock.add_response(
        method="GET",
        url=mock_url,
        json={"version": "V3.2"},
        status_code=200
    )

    # Make a request
    client.version.get()

    # Assert that the request had the correct header
    sent_requests = httpx_mock.get_requests()
    assert len(sent_requests) == 1
    assert "X-HOSTFULLY-APIKEY" in sent_requests[0].headers
    assert sent_requests[0].headers["X-HOSTFULLY-APIKEY"] == api_key


def test_explicit_api_key_keeps_production_defaults(monkeypatch):
    """Passing api_key must not switch to the sandbox or change other settings."""
    monkeypatch.delenv("HOSTFULLY_SANDBOX_MODE", raising=False)
    monkeypatch.delenv("HOSTFULLY_REQUEST_TIMEOUT", raising=False)
    client = Client(api_key="prod-key")
    assert str(client._client.base_url) == "https://api.hostfully.com"
    assert client.settings.request_timeout == 30.0
    assert client.settings.api_key.get_secret_value() == "prod-key"
    assert not hasattr(client, "api_key")


def test_explicit_api_key_overrides_settings_key_only():
    """api_key replaces only the key; the rest of the Settings object is kept."""
    settings = Settings(api_key="old", sandbox_mode=True, api_version="v3.1")
    client = Client(api_key="new", settings=settings)
    assert client.settings.api_key.get_secret_value() == "new"
    assert client.settings.sandbox_mode is True
    assert client.settings.api_version == "v3.1"


def test_client_context_manager_closes():
    with Client(settings=Settings(api_key="k")) as client:
        assert not client._client.is_closed
    assert client._client.is_closed


def test_resource_unavailable_in_older_version():
    """Resources added in later API versions are not attached to older clients."""
    from hostfully import HostfullyDeprecationWarning
    with pytest.warns(HostfullyDeprecationWarning):
        client = Client(settings=Settings(api_key="k", api_version="v3.0"))
    assert not hasattr(client, "dbs")
    with pytest.raises(AttributeError, match="not available in Hostfully API version v3.0"):
        client.dbs
    assert hasattr(client, "properties")
