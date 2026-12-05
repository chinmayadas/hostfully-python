"""
Unit tests for the Agencies endpoint resource.
"""
import pytest
from pytest_httpx import HTTPXMock

from hostfully import Client, AsyncClient
from hostfully.config import Settings
from hostfully.models.agency import Agency, AgencyUpdate
from hostfully.models.api_wrapper import APIListResponse

# A sample agency object returned from the API
SAMPLE_AGENCY_JSON = {
    "uid": "agency-123",
    "name": "Test Agency",
    "agencyEmailAddress": "test@agency.com",
    "phoneNumber": "123-456-7890",
    "website": "https://agency.com",
    "address1": "123 Main St",
    "city": "Testville",
    "state": "TS",
    "zipCode": "12345",
    "countryCode": "US",
    "defaultCheckInTime": "15:00",
    "defaultCheckOutTime": "11:00",
    "currencyCode": "USD"
}

# A sample list response for agencies
SAMPLE_AGENCY_LIST_JSON = {
    "data": [SAMPLE_AGENCY_JSON],
    "pagination": {
        "hasNextPage": False,
        "endCursor": None
    }
}

def test_list_agencies(httpx_mock: HTTPXMock):
    """
    Tests the synchronous `list` method for the agencies endpoint.
    """
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    
    # Mock the API response
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/agencies",
        json=[SAMPLE_AGENCY_JSON] # The API returns a raw list for this endpoint
    )

    # Make the API call
    response = client.agencies.list()

    # Assertions
    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    assert isinstance(response.data[0], Agency)
    assert response.data[0].uid == "agency-123"
    assert response.data[0].name == "Test Agency"

@pytest.mark.asyncio
async def test_alist_agencies(httpx_mock: HTTPXMock):
    """
    Tests the asynchronous `alist` method for the agencies endpoint.
    """
    settings = Settings(api_key="test-key")
    async_client = AsyncClient(settings=settings)
    
    # Mock the API response
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/agencies",
        json=[SAMPLE_AGENCY_JSON]
    )

    # Make the API call
    response = await async_client.agencies.alist()

    # Assertions
    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    assert isinstance(response.data[0], Agency)
    assert response.data[0].name == "Test Agency"
    
    await async_client.aclose()

def test_get_agency(httpx_mock: HTTPXMock):
    """
    Tests the synchronous `get` method for a single agency.
    """
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    agency_uid = "agency-123"
    
    # Mock the API response
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/agencies/{agency_uid}",
        json=SAMPLE_AGENCY_JSON
    )

    # Make the API call
    agency = client.agencies.get(uid=agency_uid)

    # Assertions
    assert isinstance(agency, Agency)
    assert agency.uid == agency_uid
    assert agency.name == "Test Agency"

@pytest.mark.asyncio
async def test_aget_agency(httpx_mock: HTTPXMock):
    """
    Tests the asynchronous `aget` method for a single agency.
    """
    settings = Settings(api_key="test-key")
    async_client = AsyncClient(settings=settings)
    agency_uid = "agency-123"
    
    # Mock the API response
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/agencies/{agency_uid}",
        json=SAMPLE_AGENCY_JSON
    )

    # Make the API call
    agency = await async_client.agencies.aget(uid=agency_uid)

    # Assertions
    assert isinstance(agency, Agency)
    assert agency.uid == agency_uid
    
    await async_client.aclose()

def test_update_agency(httpx_mock: HTTPXMock):
    """
    Tests the synchronous `update` method for an agency.
    """
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    agency_uid = "agency-123"
    update_payload = AgencyUpdate(name="Updated Test Agency")
    
    # Mock the API response
    httpx_mock.add_response(
        method="PUT",
        url=f"{settings.effective_base_url}/api/{settings.api_version}/agencies/{agency_uid}",
        json={**SAMPLE_AGENCY_JSON, "name": "Updated Test Agency"},
        match_json={"name": "Updated Test Agency"}
    )

    # Make the API call
    updated_agency = client.agencies.update(uid=agency_uid, payload=update_payload)

    # Assertions
    assert isinstance(updated_agency, Agency)
    assert updated_agency.name == "Updated Test Agency"

@pytest.mark.asyncio
async def test_aupdate_agency(httpx_mock: HTTPXMock):
    """
    Tests the asynchronous `aupdate` method for an agency.
    """
    settings = Settings(api_key="test-key")
    async_client = AsyncClient(settings=settings)
    agency_uid = "agency-123"
    update_payload = AgencyUpdate(name="Updated Test Agency Async")
    
    # Mock the API response
    httpx_mock.add_response(
        method="PUT",
        url=f"{settings.effective_base_url}/api/{settings.api_version}/agencies/{agency_uid}",
        json={**SAMPLE_AGENCY_JSON, "name": "Updated Test Agency Async"},
        match_json={"name": "Updated Test Agency Async"}
    )

    # Make the API call
    updated_agency = await async_client.agencies.aupdate(uid=agency_uid, payload=update_payload)

    # Assertions
    assert isinstance(updated_agency, Agency)
    assert updated_agency.name == "Updated Test Agency Async"
    
    await async_client.aclose()
