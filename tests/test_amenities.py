"""
Unit tests for the Amenities endpoint resource.
"""
import pytest
from pytest_httpx import HTTPXMock

from hostfully import Client, AsyncClient
from hostfully.config import Settings
from hostfully.models.amenity import Amenity, AmenityCreate, AmenityUpdate
from hostfully.models.api_wrapper import APIListResponse

# A sample amenity object returned from the API, consistent with the new model
SAMPLE_AMENITY_JSON = {
    "uid": "amenity-123",
    "propertyUid": "prop-456",
    "amenity": "HAS_TV",
    "category": "INDOOR",
    "description": "A 55-inch Smart TV.",
    "createdDate": "2024-01-01T12:00:00Z",
    "updatedDate": "2024-01-01T12:00:00Z"
}

def test_list_amenities(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `list` method for the amenities endpoint.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    property_uid = "prop-456"
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/amenities?propertyUid={property_uid}",
        json=[SAMPLE_AMENITY_JSON]
    )

    response = client.amenities.list(property_uid=property_uid)

    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    assert isinstance(response.data[0], Amenity)
    assert response.data[0].amenity == "HAS_TV"

@pytest.mark.asyncio
async def test_alist_amenities(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the asynchronous `alist` method for the amenities endpoint.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    async_client = AsyncClient(settings=settings)
    property_uid = "prop-456"
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/amenities?propertyUid={property_uid}",
        json=[SAMPLE_AMENITY_JSON]
    )

    response = await async_client.amenities.alist(property_uid=property_uid)

    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    
    await async_client.aclose()

def test_create_amenity(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `create` method for an amenity.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    create_payload = AmenityCreate(
        propertyUid="prop-789",
        amenity="HAS_INTERNET_WIFI",
        description="High-speed fiber optic internet."
    )
    
    mock_response = {
        "uid": "amenity-456",
        **create_payload.model_dump(exclude_none=True)
    }

    httpx_mock.add_response(
        method="POST",
        url=f"{settings.effective_base_url}/api/{settings.api_version}/amenities",
        json=mock_response,
        match_json=create_payload.model_dump(exclude_none=True)
    )

    new_amenity = client.amenities.create(payload=create_payload)

    assert isinstance(new_amenity, Amenity)
    assert new_amenity.uid == "amenity-456"
    assert new_amenity.amenity == "HAS_INTERNET_WIFI"

def test_update_amenity(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `update` method for an amenity.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    amenity_uid = "amenity-123"
    update_payload = AmenityUpdate(description="Upgraded to a 65-inch 4K Smart TV.")

    httpx_mock.add_response(
        method="PUT",
        url=f"{settings.effective_base_url}/api/{settings.api_version}/amenities/{amenity_uid}",
        json={**SAMPLE_AMENITY_JSON, "description": "Upgraded to a 65-inch 4K Smart TV."},
        match_json=update_payload.model_dump(exclude_none=True)
    )

    updated_amenity = client.amenities.update(uid=amenity_uid, payload=update_payload)
    assert updated_amenity.description == "Upgraded to a 65-inch 4K Smart TV."

def test_delete_amenity(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `delete` method for an amenity.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    amenity_uid = "amenity-123"

    httpx_mock.add_response(
        method="DELETE",
        url=f"{settings.effective_base_url}/api/{settings.api_version}/amenities/{amenity_uid}",
        status_code=204
    )

    response = client.amenities.delete(uid=amenity_uid)
    assert response is None
