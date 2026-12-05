"""
Unit tests for the Available Amenities endpoint resource.
"""
import pytest
from pytest_httpx import HTTPXMock

from hostfully import Client, AsyncClient
from hostfully.config import Settings
from hostfully.models.available_amenity import AvailableAmenity
from hostfully.models.api_wrapper import APIListResponse

# A sample available amenity object returned from the API
SAMPLE_AVAILABLE_AMENITY_JSON = {
    "amenity": "HAS_AIR_CONDITIONING",
    "category": "Climate Control",
    "channels": {"AIRBNB": True},
}

def test_list_available_amenities(httpx_mock: HTTPXMock):
    """
    Tests the synchronous `list` method for the available amenities endpoint.
    """
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    
    # Mock the API response
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/available-amenities",
        json=[SAMPLE_AVAILABLE_AMENITY_JSON]
    )

    # Make the API call
    response = client.available_amenities.list()

    # Assertions
    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    assert isinstance(response.data[0], AvailableAmenity)
    assert response.data[0].amenity == "HAS_AIR_CONDITIONING"
    assert response.data[0].category == "Climate Control"

@pytest.mark.asyncio
async def test_alist_available_amenities(httpx_mock: HTTPXMock):
    """
    Tests the asynchronous `alist` method for the available amenities endpoint.
    """
    settings = Settings(api_key="test-key")
    async_client = AsyncClient(settings=settings)
    
    # Mock the API response
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/available-amenities",
        json=[SAMPLE_AVAILABLE_AMENITY_JSON]
    )

    # Make the API call
    response = await async_client.available_amenities.alist()

    # Assertions
    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    assert isinstance(response.data[0], AvailableAmenity)
    assert response.data[0].amenity == "HAS_AIR_CONDITIONING"
    
    await async_client.aclose()
