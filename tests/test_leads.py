"""
Unit tests for the Leads endpoint resource.
"""
import pytest
from pytest_httpx import HTTPXMock
from datetime import datetime
import json
from typing import List, AsyncIterator

from hostfully import Client, AsyncClient
from hostfully.config import Settings
from hostfully.models.lead import Lead, LeadCreate, LeadUpdate, GuestInformation
from hostfully.models.api_wrapper import APIListResponse

# A correct, nested sample object that matches the Pydantic model structure.
# This serves as the single source of truth for lead data in our tests.
SAMPLE_LEAD_JSON = {
    "uid": "lead-123",
    "propertyUid": "prop-456",
    "agencyUid": "agency-abc",
    "status": "NEW",
    "checkInLocalDateTime": "2025-10-01T14:00:00",
    "checkOutLocalDateTime": "2025-10-05T11:00:00",
    "metadata": {
        "createdUtcDateTime": "2025-01-01T12:00:00Z",
        "updatedUtcDateTime": "2025-01-01T12:00:00Z",
        "creationCircumstances": "API"
    },
    "guestInformation": {
        "firstName": "John",
        "lastName": "Appleseed",
        "email": "john.appleseed@example.com",
        "phoneNumber": "555-123-4567",
        "adultCount": 2
    }
}

# --- Fixtures to set up clients, reducing code duplication ---

@pytest.fixture
def settings(monkeypatch) -> Settings:
    """Provides a settings object with sandbox mode enabled."""
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    return Settings(api_key="test-key")

@pytest.fixture
def sync_client(settings) -> Client:
    """Provides a synchronous client instance."""
    return Client(settings=settings)

@pytest.fixture
async def async_client(settings) -> AsyncIterator[AsyncClient]:
    """Provides an asynchronous client instance and handles closing it."""
    client = AsyncClient(settings=settings)
    yield client
    await client.aclose()


# --- Tests for Listing Leads (Single Page) ---

def test_list_page_sync(httpx_mock: HTTPXMock, sync_client: Client):
    """Tests the synchronous `list` method for fetching a single page."""
    url = f"{sync_client.settings.effective_base_url}/api/v3.2/leads?propertyUid=prop-456"
    httpx_mock.add_response(url=url, json={"leads": [SAMPLE_LEAD_JSON]})

    response = sync_client.leads.list(property_uid="prop-456")

    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    assert isinstance(response.data[0], Lead)
    assert response.data[0].guestInformation.firstName == "John"

@pytest.mark.asyncio
async def test_list_page_async(httpx_mock: HTTPXMock, async_client: AsyncClient):
    """Tests the asynchronous `alist` method for fetching a single page."""
    url = f"{async_client.settings.effective_base_url}/api/v3.2/leads?propertyUid=prop-456"
    httpx_mock.add_response(url=url, json={"leads": [SAMPLE_LEAD_JSON]})

    response = await async_client.leads.alist(property_uid="prop-456")

    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    assert response.data[0].uid == "lead-123"


# --- Tests for Auto-Pagination (Iterator & List All) ---

def test_list_iterator(httpx_mock: HTTPXMock, sync_client: Client):
    """Tests the memory-efficient `list_iterator` generator handles pagination."""
    httpx_mock.add_response(
        url=f"{sync_client.settings.effective_base_url}/api/v3.2/leads",
        json={"leads": [SAMPLE_LEAD_JSON], "_paging": {"_nextCursor": "cursor-page-2"}}
    )
    second_lead = {**SAMPLE_LEAD_JSON, "uid": "lead-456"}
    httpx_mock.add_response(
        url=f"{sync_client.settings.effective_base_url}/api/v3.2/leads?_cursor=cursor-page-2",
        json={"leads": [second_lead]}
    )

    all_leads: List[Lead] = list(sync_client.leads.list_iterator())

    assert len(all_leads) == 2
    assert all_leads[0].uid == "lead-123"
    assert all_leads[1].uid == "lead-456"

def test_list_all(httpx_mock: HTTPXMock, sync_client: Client):
    """Tests the convenient `list_all` helper handles pagination."""
    httpx_mock.add_response(
        url=f"{sync_client.settings.effective_base_url}/api/v3.2/leads",
        json={"leads": [SAMPLE_LEAD_JSON], "_paging": {"_nextCursor": "cursor-page-2"}}
    )
    second_lead = {**SAMPLE_LEAD_JSON, "uid": "lead-456"}
    httpx_mock.add_response(
        url=f"{sync_client.settings.effective_base_url}/api/v3.2/leads?_cursor=cursor-page-2",
        json={"leads": [second_lead]}
    )

    all_leads = sync_client.leads.list_all()

    assert len(all_leads) == 2
    assert all_leads[1].uid == "lead-456"

@pytest.mark.asyncio
async def test_alist_iterator(httpx_mock: HTTPXMock, async_client: AsyncClient):
    """Tests the async `alist_iterator` generator."""
    httpx_mock.add_response(
        url=f"{async_client.settings.effective_base_url}/api/v3.2/leads",
        json={"leads": [SAMPLE_LEAD_JSON], "_paging": {"_nextCursor": "cursor-page-2"}}
    )
    second_lead = {**SAMPLE_LEAD_JSON, "uid": "lead-456"}
    httpx_mock.add_response(
        url=f"{async_client.settings.effective_base_url}/api/v3.2/leads?_cursor=cursor-page-2",
        json={"leads": [second_lead]}
    )

    iterator_results = [lead async for lead in async_client.leads.alist_iterator()]
    
    assert len(iterator_results) == 2
    assert iterator_results[0].uid == "lead-123"

@pytest.mark.asyncio
async def test_alist_all(httpx_mock: HTTPXMock, async_client: AsyncClient):
    """Tests the async `alist_all` helper."""
    httpx_mock.add_response(
        url=f"{async_client.settings.effective_base_url}/api/v3.2/leads",
        json={"leads": [SAMPLE_LEAD_JSON], "_paging": {"_nextCursor": "cursor-page-2"}}
    )
    second_lead = {**SAMPLE_LEAD_JSON, "uid": "lead-456"}
    httpx_mock.add_response(
        url=f"{async_client.settings.effective_base_url}/api/v3.2/leads?_cursor=cursor-page-2",
        json={"leads": [second_lead]}
    )
    
    all_results = await async_client.leads.alist_all()

    assert len(all_results) == 2
    assert all_results[1].uid == "lead-456"


# --- Tests for Single-Item CRUD Operations ---

def test_get_lead(httpx_mock: HTTPXMock, sync_client: Client):
    """Tests retrieving a single lead."""
    url = f"{sync_client.settings.effective_base_url}/api/v3.2/leads/{SAMPLE_LEAD_JSON['uid']}"
    httpx_mock.add_response(url=url, json={"lead": SAMPLE_LEAD_JSON})

    lead = sync_client.leads.get(uid=SAMPLE_LEAD_JSON['uid'])

    assert isinstance(lead, Lead)
    assert lead.uid == SAMPLE_LEAD_JSON['uid']
    assert lead.checkInLocalDateTime == datetime(2025, 10, 1, 14, 0)

def test_create_lead(httpx_mock: HTTPXMock, sync_client: Client):
    """Tests creating a new lead."""
    url = f"{sync_client.settings.effective_base_url}/api/v3.2/leads"
    create_payload = LeadCreate(
        propertyUid="prop-789",
        guestInformation=GuestInformation(firstName="Jane", lastName="Appleseed")
    )
    match_payload = json.loads(create_payload.model_dump_json(by_alias=True, exclude_none=True))
    
    response_data = {**SAMPLE_LEAD_JSON, "uid": "new-lead-abc", "guestInformation": {"firstName": "Jane"}}
    
    httpx_mock.add_response(method="POST", url=url, json={"lead": response_data}, match_json=match_payload)

    new_lead = sync_client.leads.create(payload=create_payload)

    assert isinstance(new_lead, Lead)
    assert new_lead.uid == "new-lead-abc"
    assert new_lead.guestInformation.firstName == "Jane"

def test_update_lead(httpx_mock: HTTPXMock, sync_client: Client):
    """Tests updating a lead."""
    url = f"{sync_client.settings.effective_base_url}/api/v3.2/leads/{SAMPLE_LEAD_JSON['uid']}"
    update_payload = LeadUpdate(status="CONFIRMED")
    match_payload = json.loads(update_payload.model_dump_json(exclude_unset=True))
    response_data = {**SAMPLE_LEAD_JSON, "status": "CONFIRMED"}

    httpx_mock.add_response(method="PUT", url=url, json={"lead": response_data}, match_json=match_payload)

    updated_lead = sync_client.leads.update(uid=SAMPLE_LEAD_JSON['uid'], payload=update_payload)
    assert updated_lead.status == "CONFIRMED"

def test_delete_lead(httpx_mock: HTTPXMock, sync_client: Client):
    """Tests deleting a lead."""
    url = f"{sync_client.settings.effective_base_url}/api/v3.2/leads/{SAMPLE_LEAD_JSON['uid']}"
    httpx_mock.add_response(method="DELETE", url=url, status_code=204)

    response = sync_client.leads.delete(uid=SAMPLE_LEAD_JSON['uid'])
    assert response is None

def test_cancel_lead(httpx_mock: HTTPXMock, sync_client: Client):
    """Tests cancelling a lead."""
    url = f"{sync_client.settings.effective_base_url}/api/v3.2/leads/{SAMPLE_LEAD_JSON['uid']}/cancel"
    response_data = {**SAMPLE_LEAD_JSON, "status": "CANCELLED"}

    httpx_mock.add_response(method="POST", url=url, json={"lead": response_data})

    cancelled_lead = sync_client.leads.cancel(uid=SAMPLE_LEAD_JSON['uid'])
    assert cancelled_lead.status == "CANCELLED"