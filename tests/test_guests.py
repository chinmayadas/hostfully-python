"""
Unit tests for the Guests endpoint resource.
"""
import pytest
from pytest_httpx import HTTPXMock

from hostfully import Client, AsyncClient
from hostfully.config import Settings
from hostfully.models.guest import Guest, GuestCreate, GuestUpdate
from hostfully.models.api_wrapper import APIListResponse

# A sample guest object returned from the API
SAMPLE_GUEST_JSON = {
    "uid": "guest-123",
    "firstName": "Jane",
    "lastName": "Smith",
    "email": "jane.smith@example.com",
    "phoneNumber": "555-987-6543"
}

def test_list_guests(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `list` method for the guests endpoint.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/guests",
        json=[SAMPLE_GUEST_JSON]
    )

    response = client.guests.list()

    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    assert isinstance(response.data[0], Guest)
    assert response.data[0].first_name == "Jane"

@pytest.mark.asyncio
async def test_alist_guests(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the asynchronous `alist` method for the guests endpoint.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    async_client = AsyncClient(settings=settings)
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/guests",
        json=[SAMPLE_GUEST_JSON]
    )

    response = await async_client.guests.alist()

    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    
    await async_client.aclose()

def test_get_guest(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `get` method for a single guest.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    guest_uid = "guest-123"
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/guests/{guest_uid}",
        json=SAMPLE_GUEST_JSON
    )

    guest = client.guests.get(uid=guest_uid)

    assert isinstance(guest, Guest)
    assert guest.uid == guest_uid
    assert guest.email == "jane.smith@example.com"

def test_create_guest(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `create` method for a guest.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    create_payload = GuestCreate(
        first_name="John",
        last_name="Appleseed",
        email="john.appleseed@example.com"
    )
    
    mock_response = {
        "uid": "guest-456",
        **create_payload.model_dump(by_alias=True)
    }

    httpx_mock.add_response(
        method="POST",
        url=f"{settings.effective_base_url}/api/{settings.api_version}/guests",
        json=mock_response,
        match_json=create_payload.model_dump(by_alias=True, exclude_none=True)
    )

    new_guest = client.guests.create(payload=create_payload)

    assert isinstance(new_guest, Guest)
    assert new_guest.uid == "guest-456"
    assert new_guest.first_name == "John"

def test_update_guest(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `update` method for a guest.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    guest_uid = "guest-123"
    update_payload = GuestUpdate(phone_number="555-555-5555")

    httpx_mock.add_response(
        method="PUT",
        url=f"{settings.effective_base_url}/api/{settings.api_version}/guests/{guest_uid}",
        json={**SAMPLE_GUEST_JSON, "phoneNumber": "555-555-5555"},
        match_json=update_payload.model_dump(by_alias=True, exclude_none=True)
    )

    updated_guest = client.guests.update(uid=guest_uid, payload=update_payload)
    assert updated_guest.phone_number == "555-555-5555"

def test_delete_guest(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `delete` method for a guest.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    guest_uid = "guest-123"

    httpx_mock.add_response(
        method="DELETE",
        url=f"{settings.effective_base_url}/api/{settings.api_version}/guests/{guest_uid}",
        status_code=204
    )

    response = client.guests.delete(uid=guest_uid)
    assert response is None
