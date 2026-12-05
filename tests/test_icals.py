"""
Unit tests for the iCal endpoint resource.
"""
import pytest
from pytest_httpx import HTTPXMock

from hostfully import Client, AsyncClient
from hostfully.config import Settings
from hostfully.models.ical import ICal, ICalCreate
from hostfully.models.api_wrapper import APIListResponse

# A sample iCal object returned from the API
SAMPLE_ICAL_JSON = {
    "uid": "ical-123",
    "propertyUid": "prop-456",
    "url": "https://example.com/calendar.ics",
    "status": "IMPORTED",
    "notes": "External calendar"
}

def test_list_icals(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `list` method for the iCal endpoint.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    property_uid = "prop-456"
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/icals?propertyUid={property_uid}",
        json=[SAMPLE_ICAL_JSON]
    )

    response = client.icals.list(property_uid=property_uid)

    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    assert isinstance(response.data[0], ICal)
    assert response.data[0].status == "IMPORTED"

@pytest.mark.asyncio
async def test_alist_icals(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the asynchronous `alist` method for the iCal endpoint.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    async_client = AsyncClient(settings=settings)
    property_uid = "prop-456"
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/icals?propertyUid={property_uid}",
        json=[SAMPLE_ICAL_JSON]
    )

    response = await async_client.icals.alist(property_uid=property_uid)

    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    
    await async_client.aclose()

def test_create_ical(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `create` method for an iCal feed.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    create_payload = ICalCreate(
        property_uid="prop-789",
        url="https://new-calendar.com/feed.ics"
    )
    
    mock_response = {
        "uid": "ical-456",
        **create_payload.model_dump(by_alias=True)
    }

    httpx_mock.add_response(
        method="POST",
        url=f"{settings.effective_base_url}/api/{settings.api_version}/icals",
        json=mock_response,
        match_json=create_payload.model_dump(by_alias=True, exclude_none=True)
    )

    new_ical = client.icals.create(payload=create_payload)

    assert isinstance(new_ical, ICal)
    assert new_ical.uid == "ical-456"
    assert new_ical.url == "https://new-calendar.com/feed.ics"

def test_delete_ical(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `delete` method for an iCal feed.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    ical_uid = "ical-123"

    httpx_mock.add_response(
        method="DELETE",
        url=f"{settings.effective_base_url}/api/{settings.api_version}/icals/{ical_uid}",
        status_code=204
    )

    response = client.icals.delete(uid=ical_uid)
    assert response is None
