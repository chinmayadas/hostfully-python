"""
Unit tests for the Channels endpoint resource.
"""
import pytest
from pytest_httpx import HTTPXMock

from hostfully import Client, AsyncClient
from hostfully.config import Settings
from hostfully.models.property_channel_link import PropertyChannelLink
from hostfully.models.api_wrapper import APIListResponse

# A sample property channel link object returned from the API
SAMPLE_CHANNEL_JSON = {
    "propertyUid": "prop-456",
    "hostfullyPropertyUid": "prop-456",
    "channelPropertyUid": "airbnb-prop-789",
    "channelCode": "AIRBNB",
    "isActive": True
}

def test_list_channels(httpx_mock: HTTPXMock):
    """
    Tests the synchronous `list` method for the channels endpoint.
    """
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    property_uid = "prop-456"
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/property-channel-links?propertyUid={property_uid}",
        json=[SAMPLE_CHANNEL_JSON]
    )

    # Make the API call
    response = client.channels.list(property_uid=property_uid)

    # Assertions
    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    assert isinstance(response.data[0], PropertyChannelLink)
    assert response.data[0].channel_code == "AIRBNB"

@pytest.mark.asyncio
async def test_alist_channels(httpx_mock: HTTPXMock):
    """
    Tests the asynchronous `alist` method for the channels endpoint.
    """
    settings = Settings(api_key="test-key")
    async_client = AsyncClient(settings=settings)
    property_uid = "prop-456"
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/property-channel-links?propertyUid={property_uid}",
        json=[SAMPLE_CHANNEL_JSON]
    )

    # Make the API call
    response = await async_client.channels.alist(property_uid=property_uid)

    # Assertions
    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    assert isinstance(response.data[0], PropertyChannelLink)
    assert response.data[0].is_active is True
    
    await async_client.aclose()
