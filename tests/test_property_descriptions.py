"""
Unit tests for the Property Descriptions endpoint resource.
"""
import pytest
from pytest_httpx import HTTPXMock

from hostfully import Client, AsyncClient
from hostfully.config import Settings
from hostfully.models.property_description import PropertyDescription, PropertyDescriptionCreate
from hostfully.models.api_wrapper import APIListResponse

# A sample property description object returned from the API
SAMPLE_DESCRIPTION_JSON = {
    "uid": "desc-123",
    "propertyUid": "prop-456",
    "locale": "en-US",
    "description": "A beautiful beachside villa.",
    "isActive": True,
    "isDefault": True
}

def test_list_property_descriptions(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `list` method for the property descriptions endpoint.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    property_uid = "prop-456"
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/property-descriptions?propertyUid={property_uid}",
        json=[SAMPLE_DESCRIPTION_JSON]
    )

    response = client.property_descriptions.list(property_uid=property_uid)

    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    assert isinstance(response.data[0], PropertyDescription)
    assert response.data[0].locale == "en-US"

@pytest.mark.asyncio
async def test_alist_property_descriptions(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the asynchronous `alist` method for the property descriptions endpoint.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    async_client = AsyncClient(settings=settings)
    property_uid = "prop-456"
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/property-descriptions?propertyUid={property_uid}",
        json=[SAMPLE_DESCRIPTION_JSON]
    )

    response = await async_client.property_descriptions.alist(property_uid=property_uid)

    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    
    await async_client.aclose()

def test_create_property_description(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `create` method for a property description.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    create_payload = PropertyDescriptionCreate(
        property_uid="prop-789",
        locale="fr-FR",
        description="Une belle villa en bord de mer."
    )
    
    mock_response = {
        "uid": "desc-456",
        "isActive": True,
        "isDefault": False,
        **create_payload.model_dump(by_alias=True)
    }

    httpx_mock.add_response(
        method="POST",
        url=f"{settings.effective_base_url}/api/{settings.api_version}/property-descriptions",
        json=mock_response,
        match_json=create_payload.model_dump(by_alias=True, exclude_none=True)
    )

    new_desc = client.property_descriptions.create(payload=create_payload)

    assert isinstance(new_desc, PropertyDescription)
    assert new_desc.uid == "desc-456"
    assert new_desc.locale == "fr-FR"
