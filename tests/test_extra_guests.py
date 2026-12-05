"""
Unit tests for the Extra Guests endpoint resource.
"""
import pytest
from pytest_httpx import HTTPXMock

from hostfully import Client, AsyncClient
from hostfully.config import Settings
from hostfully.models.extra_guest import ExtraGuest, ExtraGuestCreate
from hostfully.models.api_wrapper import APIListResponse

# A sample extra guest object returned from the API
SAMPLE_EXTRA_GUEST_JSON = {
    "uid": "guest-789",
    "bookingUid": "booking-123",
    "firstName": "Sam",
    "lastName": "Jones",
    "age": 10
}

def test_list_extra_guests(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `list` method for the extra guests endpoint.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    booking_uid = "booking-123"
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/extra-guests/{booking_uid}",
        json=[SAMPLE_EXTRA_GUEST_JSON]
    )

    response = client.extra_guests.list(lead_uid=booking_uid)

    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    assert isinstance(response.data[0], ExtraGuest)
    assert response.data[0].first_name == "Sam"

@pytest.mark.asyncio
async def test_alist_extra_guests(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the asynchronous `alist` method for the extra guests endpoint.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    async_client = AsyncClient(settings=settings)
    booking_uid = "booking-123"
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/extra-guests/{booking_uid}",
        json=[SAMPLE_EXTRA_GUEST_JSON]
    )

    response = await async_client.extra_guests.alist(lead_uid=booking_uid)

    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    
    await async_client.aclose()

def test_create_extra_guest(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `create` method for an extra guest.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    create_payload = ExtraGuestCreate(
        booking_uid="booking-123",
        first_name="Alex",
        last_name="Smith"
    )
    
    # FIX: The match_json payload must also exclude None values to match the client's behavior.
    match_payload = create_payload.model_dump(by_alias=True, exclude_none=True)
    
    # The mock response should include all fields the final model expects
    mock_response = {
        "uid": "guest-abc",
        "bookingUid": "booking-123",
        "firstName": "Alex",
        "lastName": "Smith",
        "age": None
    }

    httpx_mock.add_response(
        method="POST",
        url=f"{settings.effective_base_url}/api/{settings.api_version}/extra-guests",
        json=mock_response,
        match_json=match_payload
    )

    new_guest = client.extra_guests.create(payload=create_payload)

    assert isinstance(new_guest, ExtraGuest)
    assert new_guest.uid == "guest-abc"
    assert new_guest.first_name == "Alex"
