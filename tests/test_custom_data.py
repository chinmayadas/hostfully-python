"""
Unit tests for the Custom Data endpoint resource.
"""
import pytest
from pytest_httpx import HTTPXMock

from hostfully import Client, AsyncClient
from hostfully.config import Settings
from hostfully.models.custom_data import CustomData, CustomDataUpdate

# A sample custom data object returned from the API
SAMPLE_CUSTOM_DATA_JSON = {
    "propertyUid": "prop-123",
    "leadUid": None,
    "data": {
        "internalId": "PROP-XYZ",
        "isPetFriendly": True
    }
}

def test_get_custom_data(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `get` method for the custom data endpoint.
    """
    # FIX: Isolate the test from environment variables
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    property_uid = "prop-123"
    
    # FIX: Corrected the mock URL to match the client's behavior
    mock_url = f"{settings.effective_base_url}/api/{settings.api_version}/custom-data?propertyUid={property_uid}"
    httpx_mock.add_response(
        method="GET",
        url=mock_url,
        json=SAMPLE_CUSTOM_DATA_JSON
    )

    custom_data = client.custom_data.get(property_uid=property_uid)

    assert isinstance(custom_data, CustomData)
    assert custom_data.property_uid == property_uid
    assert custom_data.data["internalId"] == "PROP-XYZ"

@pytest.mark.asyncio
async def test_aget_custom_data(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the asynchronous `aget` method for the custom data endpoint.
    """
    # FIX: Isolate the test from environment variables
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    async_client = AsyncClient(settings=settings)
    property_uid = "prop-123"
    
    # FIX: Corrected the mock URL
    mock_url = f"{settings.effective_base_url}/api/{settings.api_version}/custom-data?propertyUid={property_uid}"
    httpx_mock.add_response(
        method="GET",
        url=mock_url,
        json=SAMPLE_CUSTOM_DATA_JSON
    )

    custom_data = await async_client.custom_data.aget(property_uid=property_uid)

    assert isinstance(custom_data, CustomData)
    assert custom_data.data["isPetFriendly"] is True
    
    await async_client.aclose()

def test_update_custom_data(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `update` method for the custom data endpoint.
    """
    # FIX: Isolate the test from environment variables
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    property_uid = "prop-123"
    update_payload = CustomDataUpdate(data={"isPetFriendly": False, "notes": "No pets allowed"})
    
    # FIX: Corrected the mock URL
    mock_url = f"{settings.effective_base_url}/api/{settings.api_version}/custom-data?propertyUid={property_uid}"
    httpx_mock.add_response(
        method="PUT",
        url=mock_url,
        json={**SAMPLE_CUSTOM_DATA_JSON, "data": update_payload.data},
        match_json=update_payload.model_dump()
    )

    updated_data = client.custom_data.update(property_uid=property_uid, payload=update_payload)

    assert isinstance(updated_data, CustomData)
    assert updated_data.data["isPetFriendly"] is False
    assert updated_data.data["notes"] == "No pets allowed"