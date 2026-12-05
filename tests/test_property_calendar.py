"""
Unit tests for the Property Calendar endpoint resource.
"""
import pytest
from pytest_httpx import HTTPXMock
from datetime import date

from hostfully import Client, AsyncClient
from hostfully.config import Settings
from hostfully.models.property_calendar import PropertyCalendar
from hostfully.models.api_wrapper import APIListResponse

# A sample calendar object returned from the API
SAMPLE_CALENDAR_JSON = {
    "propertyUid": "prop-123",
    "entries": [
        {"date": "2025-12-24", "availability": {"unavailable": False}},
        {
            "date": "2025-12-25",
            "availability": {"unavailable": True, "unavailabilityReason": "BOOKED"},
        },
    ],
}

def test_get_property_calendar(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `get` method for a single property calendar.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    property_uid = "prop-123"
    from_date = date(2025, 12, 24)
    to_date = date(2025, 12, 25)
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/property-calendar/{property_uid}?from={from_date.isoformat()}&to={to_date.isoformat()}",
        json=SAMPLE_CALENDAR_JSON
    )

    calendar = client.property_calendar.get(
        property_uid=property_uid,
        from_date=from_date,
        to_date=to_date
    )

    assert isinstance(calendar, PropertyCalendar)
    assert len(calendar.entries) == 2
    assert calendar.entries[1].availability.unavailable is True
    assert calendar.entries[1].availability.unavailability_reason == "BOOKED"

@pytest.mark.asyncio
async def test_aget_property_calendar(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the asynchronous `aget` method for a single property calendar.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    async_client = AsyncClient(settings=settings)
    property_uid = "prop-123"
    from_date = date(2025, 12, 24)
    to_date = date(2025, 12, 25)
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/property-calendar/{property_uid}?from={from_date.isoformat()}&to={to_date.isoformat()}",
        json=SAMPLE_CALENDAR_JSON
    )

    calendar = await async_client.property_calendar.aget(
        property_uid=property_uid,
        from_date=from_date,
        to_date=to_date
    )

    assert isinstance(calendar, PropertyCalendar)
    assert calendar.property_uid == property_uid
    
    await async_client.aclose()

def test_list_property_calendars(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `list` method for multiple property calendars.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    property_uids = ["prop-123", "prop-456"]
    from_date = date(2025, 12, 24)
    to_date = date(2025, 12, 25)
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/property-calendar?propertiesUids=prop-123,prop-456&from={from_date.isoformat()}&to={to_date.isoformat()}",
        json=[SAMPLE_CALENDAR_JSON] # API returns a raw list
    )

    response = client.property_calendar.list(
        properties_uids=property_uids,
        from_date=from_date,
        to_date=to_date
    )

    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    assert isinstance(response.data[0], PropertyCalendar)
    assert response.data[0].property_uid == "prop-123"