"""
Unit tests for the Custom Data Fields endpoint resource.
"""
import pytest
from pytest_httpx import HTTPXMock

from hostfully import Client, AsyncClient
from hostfully.config import Settings
from hostfully.models.custom_data_field import CustomDataField, CustomDataFieldCreate
from hostfully.models.api_wrapper import APIListResponse

# A sample custom data field object returned from the API
SAMPLE_CUSTOM_FIELD_JSON = {
    "uid": "field-123",
    "name": "Internal ID",
    "type": "Text",
    "for": "Property",
    "active": True,
    "required": False,
    "options": None
}

def test_list_custom_data_fields(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `list` method for the custom data fields endpoint.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/customdatafields",
        json=[SAMPLE_CUSTOM_FIELD_JSON]
    )

    response = client.custom_data_fields.list()

    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    assert isinstance(response.data[0], CustomDataField)
    assert response.data[0].name == "Internal ID"

@pytest.mark.asyncio
async def test_alist_custom_data_fields(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the asynchronous `alist` method for the custom data fields endpoint.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    async_client = AsyncClient(settings=settings)
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/customdatafields",
        json=[SAMPLE_CUSTOM_FIELD_JSON]
    )

    response = await async_client.custom_data_fields.alist()

    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    assert isinstance(response.data[0], CustomDataField)
    
    await async_client.aclose()

def test_create_custom_data_field(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `create` method for a custom data field.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    create_payload = CustomDataFieldCreate(
        name="Pet Policy", 
        type="Dropdown", 
        for_="Property", 
        required=True,
        options=["Allowed", "Not Allowed"]
    )
    
    # The mock response must include all fields the final model expects
    mock_response = {
        "uid": "field-456",
        "name": "Pet Policy",
        "type": "Dropdown",
        "for": "Property",
        "active": True,
        "required": True,
        "options": ["Allowed", "Not Allowed"]
    }
    
    httpx_mock.add_response(
        method="POST",
        url=f"{settings.effective_base_url}/api/{settings.api_version}/customdatafields",
        json=mock_response,
        match_json=create_payload.model_dump(by_alias=True)
    )

    new_field = client.custom_data_fields.create(payload=create_payload)

    assert isinstance(new_field, CustomDataField)
    assert new_field.uid == "field-456"
    assert new_field.name == "Pet Policy"

def test_delete_custom_data_field(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `delete` method for a custom data field.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    field_uid = "field-123"
    
    httpx_mock.add_response(
        method="DELETE",
        url=f"{settings.effective_base_url}/api/{settings.api_version}/customdatafields/{field_uid}",
        status_code=204
    )

    response = client.custom_data_fields.delete(uid=field_uid)
    assert response is None
