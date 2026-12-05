"""
Unit tests for the Custom Amenities endpoint resource.
"""
import pytest
from pytest_httpx import HTTPXMock

from hostfully import Client, AsyncClient
from hostfully.config import Settings
from hostfully.models.custom_amenity import CustomAmenity, CustomAmenityCreate, CustomAmenityUpdate
from hostfully.models.api_wrapper import APIListResponse

# A sample custom amenity object returned from the API
SAMPLE_CUSTOM_AMENITY_JSON = {
    "uid": "custom-amenity-123",
    "name": "Espresso Machine"
}

def test_list_custom_amenities(httpx_mock: HTTPXMock):
    """
    Tests the synchronous `list` method for the custom amenities endpoint.
    """
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/customamenities",
        json=[SAMPLE_CUSTOM_AMENITY_JSON]
    )

    response = client.custom_amenities.list()

    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    assert isinstance(response.data[0], CustomAmenity)
    assert response.data[0].name == "Espresso Machine"

@pytest.mark.asyncio
async def test_alist_custom_amenities(httpx_mock: HTTPXMock):
    """
    Tests the asynchronous `alist` method for the custom amenities endpoint.
    """
    settings = Settings(api_key="test-key")
    async_client = AsyncClient(settings=settings)
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/customamenities",
        json=[SAMPLE_CUSTOM_AMENITY_JSON]
    )

    response = await async_client.custom_amenities.alist()

    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    assert isinstance(response.data[0], CustomAmenity)
    
    await async_client.aclose()

def test_create_custom_amenity(httpx_mock: HTTPXMock):
    """
    Tests the synchronous `create` method for a custom amenity.
    """
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    create_payload = CustomAmenityCreate(name="New Coffee Maker")
    
    httpx_mock.add_response(
        method="POST",
        url=f"{settings.effective_base_url}/api/{settings.api_version}/customamenities",
        json={"uid": "new-amenity-456", "name": "New Coffee Maker"},
        match_json={"name": "New Coffee Maker"}
    )

    new_amenity = client.custom_amenities.create(payload=create_payload)

    assert isinstance(new_amenity, CustomAmenity)
    assert new_amenity.uid == "new-amenity-456"

@pytest.mark.asyncio
async def test_acreate_custom_amenity(httpx_mock: HTTPXMock):
    """
    Tests the asynchronous `acreate` method for a custom amenity.
    """
    settings = Settings(api_key="test-key")
    async_client = AsyncClient(settings=settings)
    create_payload = CustomAmenityCreate(name="New Coffee Maker Async")
    
    httpx_mock.add_response(
        method="POST",
        url=f"{settings.effective_base_url}/api/{settings.api_version}/customamenities",
        json={"uid": "new-amenity-789", "name": "New Coffee Maker Async"},
        match_json={"name": "New Coffee Maker Async"}
    )

    new_amenity = await async_client.custom_amenities.acreate(payload=create_payload)

    assert isinstance(new_amenity, CustomAmenity)
    assert new_amenity.name == "New Coffee Maker Async"
    
    await async_client.aclose()

def test_update_custom_amenity(httpx_mock: HTTPXMock):
    """
    Tests the synchronous `update` method for a custom amenity.
    """
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    amenity_uid = "custom-amenity-123"
    update_payload = CustomAmenityUpdate(name="Updated Espresso Machine")
    
    httpx_mock.add_response(
        method="PUT",
        url=f"{settings.effective_base_url}/api/{settings.api_version}/customamenities/{amenity_uid}",
        json={"uid": amenity_uid, "name": "Updated Espresso Machine"},
        match_json={"name": "Updated Espresso Machine"}
    )

    updated_amenity = client.custom_amenities.update(uid=amenity_uid, payload=update_payload)

    assert isinstance(updated_amenity, CustomAmenity)
    assert updated_amenity.name == "Updated Espresso Machine"

def test_delete_custom_amenity(httpx_mock: HTTPXMock):
    """
    Tests the synchronous `delete` method for a custom amenity.
    """
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    amenity_uid = "custom-amenity-123"
    
    httpx_mock.add_response(
        method="DELETE",
        url=f"{settings.effective_base_url}/api/{settings.api_version}/customamenities/{amenity_uid}",
        status_code=204
    )

    response = client.custom_amenities.delete(uid=amenity_uid)
    assert response is None
