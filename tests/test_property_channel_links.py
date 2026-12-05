"""
Unit tests for the Property Channel Links endpoint resource.
"""
import pytest
from pytest_httpx import HTTPXMock

from hostfully import Client, AsyncClient
from hostfully.config import Settings
from hostfully.models.property_channel_link import PropertyChannelLink
from hostfully.models.api_wrapper import APIListResponse

# A sample property channel link object returned from the API
SAMPLE_LINK_JSON = {
    "propertyUid": "prop-123",
    "hostfullyPropertyUid": "prop-123",
    "channelPropertyUid": "airbnb-prop-456",
    "channelCode": "AIRBNB",
    "isActive": True
}

def test_list_property_channel_links(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `list` method for the property channel links endpoint.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    agency_uid = "agency-abc"
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/property-channel-links?agencyUid={agency_uid}",
        json=[SAMPLE_LINK_JSON]
    )

    response = client.property_channel_links.list(agency_uid=agency_uid)

    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    assert isinstance(response.data[0], PropertyChannelLink)
    assert response.data[0].channel_code == "AIRBNB"

@pytest.mark.asyncio
async def test_alist_property_channel_links(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the asynchronous `alist` method for the property channel links endpoint.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    async_client = AsyncClient(settings=settings)
    agency_uid = "agency-abc"
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/property-channel-links?agencyUid={agency_uid}",
        json=[SAMPLE_LINK_JSON]
    )

    response = await async_client.property_channel_links.alist(agency_uid=agency_uid)

    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    
    await async_client.aclose()
