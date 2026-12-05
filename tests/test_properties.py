"""
Unit tests for the Properties endpoint resource, aligned with the comprehensive Property model.
"""
import pytest
from pytest_httpx import HTTPXMock
import json
from datetime import date

from hostfully import Client, AsyncClient
from hostfully.config import Settings
from hostfully.models.property import (
    Property, PropertyCreate, PropertyUpdate,
    Address, Availability, Pricing, Area, ListingType
)
from hostfully.models.api_wrapper import APIListResponse

# A complete and valid sample property object returned from the API
SAMPLE_PROPERTY_JSON = {
    "uid": "prop-123",
    "agencyUid": "agency-abc",
    "name": "Beachside Villa",
    "propertyType": "VILLA",
    "listingType": "ENTIREHOME",
    "isActive": True,
    "bedrooms": 4,
    "beds": 5,
    "bathrooms": "3",
    "address": {
        "address": "123 Ocean Drive",
        "city": "Beach City",
        "state": "FL",
        "zipCode": "33139",
        "countryCode": "US"
    },
    "availability": {
        "baseGuests": 2,
        "maxGuests": 8,
        "minimumStay": 2
    },
    "pricing": {
        "currency": "USD",
        "dailyRate": 350.0
    }
}

def test_list_properties(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `list` method for the properties endpoint.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/properties",
        json={"properties": [SAMPLE_PROPERTY_JSON]}
    )

    response = client.properties.list()
    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    assert isinstance(response.data[0], Property)
    assert response.data[0].name == "Beachside Villa"

@pytest.mark.asyncio
async def test_alist_properties(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the asynchronous `alist` method for the properties endpoint.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    async_client = AsyncClient(settings=settings)
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/properties",
        json={"properties": [SAMPLE_PROPERTY_JSON]}
    )

    response = await async_client.properties.alist()
    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    await async_client.aclose()

def test_get_property(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `get` method for a single property.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    property_uid = "prop-123"
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/properties/{property_uid}",
        json={"property": SAMPLE_PROPERTY_JSON}
    )

    prop = client.properties.get(uid=property_uid)
    assert isinstance(prop, Property)
    assert prop.uid == property_uid
    assert prop.address.city == "Beach City"

def test_create_property(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `create` method for a property.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)

    create_payload = PropertyCreate(
        name="New Beach House",
        agencyUid="agency-abc",
        propertyType="HOUSE",
        listingType="ENTIREHOME", # FIX: Added required field
        isActive=True,
        bedrooms=3,
        beds=4,
        bathrooms="2.5",
        address=Address(
            address="123 Ocean Drive",
            city="Beach City",
            state="FL",
            zipCode="33139",
            countryCode="US"
        ),
        availability=Availability(
            baseGuests=2,
            maxGuests=6,
            minimumStay=3
        ),
        pricing=Pricing(
            currency="USD",
            dailyRate=250.0
        )
    )

    match_payload = json.loads(create_payload.model_dump_json(exclude_none=True))
    mock_response = {"property": {"uid": "prop-789", **match_payload}}

    httpx_mock.add_response(
        method="POST",
        url=f"{settings.effective_base_url}/api/{settings.api_version}/properties",
        json=mock_response,
        match_json=match_payload
    )

    new_property = client.properties.create(payload=create_payload)
    assert isinstance(new_property, Property)
    assert new_property.uid == "prop-789"
    assert new_property.name == "New Beach House"

def test_update_property(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `update` method for a property.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    property_uid = "prop-123"
    update_payload = PropertyUpdate(isActive=False)

    match_payload = update_payload.model_dump(exclude_none=True)
    # The response should still be a complete property object
    mock_response = {"property": {**SAMPLE_PROPERTY_JSON, "isActive": False}}

    httpx_mock.add_response(
        method="PUT",
        url=f"{settings.effective_base_url}/api/{settings.api_version}/properties/{property_uid}",
        json=mock_response,
        match_json=match_payload
    )

    updated_property = client.properties.update(uid=property_uid, payload=update_payload)
    assert isinstance(updated_property, Property)
    assert updated_property.isActive is False

@pytest.mark.asyncio
async def test_adelete_property(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the asynchronous `adelete` method for a property.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    async_client = AsyncClient(settings=settings)
    property_uid = "prop-to-delete"
    
    httpx_mock.add_response(
        method="DELETE",
        url=f"{settings.effective_base_url}/api/{settings.api_version}/properties/{property_uid}",
        status_code=204
    )

    response = await async_client.properties.adelete(uid=property_uid)
    assert response is None
    await async_client.aclose()

