"""
Unit tests for the asynchronous Hostfully AsyncClient.
"""
import pytest
from pydantic import ValidationError
from pytest_httpx import HTTPXMock

from hostfully import AsyncClient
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

async def test_async_client_initialization_success():
    """
    Tests that the asynchronous client initializes correctly and attaches all
    expected endpoint resources as attributes.
    """
    async_client = AsyncClient(settings=Settings(api_key="test-key"))
    
    for resource_name in EXPECTED_RESOURCES:
        assert hasattr(async_client, resource_name), f"Client should have a '{resource_name}' attribute"
        assert getattr(async_client, resource_name) is not None
    
    await async_client.aclose()

async def test_async_client_initialization_with_invalid_version():
    """
    Tests that creating Settings raises a ValidationError from Pydantic if an
    unsupported API version is provided.
    """
    with pytest.raises(ValidationError) as exc_info:
        Settings(api_key="test-key", api_version="v-invalid")
    
    # Check for a more stable part of the Pydantic error message.
    assert "Unsupported Hostfully API version 'v-invalid'" in str(exc_info.value)

async def test_async_client_uses_correct_base_url_production(monkeypatch):
    """
    Tests that the async client directs requests to the production URL by default.
    """
    # Use monkeypatch to ensure a clean environment for the test.
    monkeypatch.delenv("HOSTFULLY_SANDBOX_MODE", raising=False)
    
    settings = Settings(api_key="test-key", sandbox_mode=False)
    async_client = AsyncClient(settings=settings)
    
    # FIX: The httpx client's base_url does NOT include a trailing slash.
    assert str(async_client._client.base_url) == "https://api.hostfully.com"
    await async_client.aclose()

async def test_async_client_uses_correct_base_url_sandbox(monkeypatch):
    """
    Tests that the async client directs requests to the sandbox URL when sandbox_mode is True.
    """
    # Use monkeypatch to ensure sandbox mode is respected regardless of env
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    
    settings = Settings(api_key="test-key") # sandbox_mode will be loaded from env
    async_client = AsyncClient(settings=settings)
    
    # FIX: The httpx client's base_url does NOT include a trailing slash.
    assert str(async_client._client.base_url) == "https://sandbox-api.hostfully.com"
    await async_client.aclose()

async def test_async_client_sends_api_key_header(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests that the async client correctly adds the X-HOSTFULLY-APIKEY header to
    every outgoing request, respecting the sandbox_mode.
    """
    # Use monkeypatch to ensure a clean environment for the test.
    monkeypatch.delenv("HOSTFULLY_SANDBOX_MODE", raising=False)

    api_key = "test-secret-key-async"
    # Test with production mode to ensure the URL is constructed correctly
    settings = Settings(api_key=api_key, sandbox_mode=False)
    async_client = AsyncClient(settings=settings)

    # The mock URL must match the client's configured base URL.
    mock_url = f"{settings.effective_base_url}/api/v3.2/version"
    httpx_mock.add_response(
        method="GET",
        url=mock_url,
        json={"version": "V3.2"},
        status_code=200
    )

    # Make a request
    await async_client.version.aget()

    # Assert that the request had the correct header
    sent_requests = httpx_mock.get_requests()
    assert len(sent_requests) == 1
    assert "X-HOSTFULLY-APIKEY" in sent_requests[0].headers
    assert sent_requests[0].headers["X-HOSTFULLY-APIKEY"] == api_key
    
    await async_client.aclose()
