"""
Unit tests for the Webhooks endpoint resource.
"""
import pytest
from pytest_httpx import HTTPXMock

from hostfully import Client, AsyncClient
from hostfully.config import Settings
from hostfully.models.webhook import Webhook, WebhookCreate
from hostfully.models.api_wrapper import APIListResponse

# A sample webhook object returned from the API
SAMPLE_WEBHOOK_JSON = {
    "uid": "wh-123",
    "agencyUid": "agency-abc",
    "webhookType": "POST_JSON",
    "eventType": "NEW_BOOKING",
    "callbackUrl": "https://example.com/webhook",
    "objectUid": "agency-abc",
    "creatorIdentifier": "agency-abc",
    "active": True
}

def test_list_webhooks(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `list` method for the webhooks endpoint.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    agency_uid = "agency-abc"
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/webhooks?agencyUid={agency_uid}",
        json=[SAMPLE_WEBHOOK_JSON]
    )

    response = client.webhooks.list(agency_uid=agency_uid)

    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    assert isinstance(response.data[0], Webhook)
    assert response.data[0].event_type == "NEW_BOOKING"

@pytest.mark.asyncio
async def test_alist_webhooks(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the asynchronous `alist` method for the webhooks endpoint.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    async_client = AsyncClient(settings=settings)
    agency_uid = "agency-abc"
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/webhooks?agencyUid={agency_uid}",
        json=[SAMPLE_WEBHOOK_JSON]
    )

    response = await async_client.webhooks.alist(agency_uid=agency_uid)

    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    
    await async_client.aclose()

def test_create_webhook(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `create` method for a webhook.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    create_payload = WebhookCreate(
        webhook_type="POST_JSON",
        event_type="NEW_PROPERTY",
        callback_url="https://example.com/new-property",
        agency_uid="agency-abc",
        object_uid="agency-abc"
    )
    
    mock_response = {
        "uid": "wh-456",
        "active": True,
        **create_payload.model_dump(by_alias=True)
    }

    httpx_mock.add_response(
        method="POST",
        url=f"{settings.effective_base_url}/api/{settings.api_version}/webhooks",
        json=mock_response,
        match_json=create_payload.model_dump(by_alias=True, exclude_none=True)
    )

    new_webhook = client.webhooks.create(payload=create_payload)

    assert isinstance(new_webhook, Webhook)
    assert new_webhook.uid == "wh-456"
    assert new_webhook.event_type == "NEW_PROPERTY"

@pytest.mark.asyncio
async def test_acreate_webhook(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the asynchronous `acreate` method for a webhook.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    async_client = AsyncClient(settings=settings)
    create_payload = WebhookCreate(
        webhook_type="POST_JSON",
        event_type="BOOKING_CANCELLED",
        callback_url="https://example.com/booking-cancelled",
        agency_uid="agency-abc",
        object_uid="agency-abc"
    )
    
    mock_response = {
        "uid": "wh-789",
        "active": True,
        **create_payload.model_dump(by_alias=True)
    }

    httpx_mock.add_response(
        method="POST",
        url=f"{settings.effective_base_url}/api/{settings.api_version}/webhooks",
        json=mock_response,
        match_json=create_payload.model_dump(by_alias=True, exclude_none=True)
    )

    new_webhook = await async_client.webhooks.acreate(payload=create_payload)

    assert isinstance(new_webhook, Webhook)
    assert new_webhook.event_type == "BOOKING_CANCELLED"
    
    await async_client.aclose()

def test_delete_webhook(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `delete` method for a webhook.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    webhook_uid = "wh-123"

    httpx_mock.add_response(
        method="DELETE",
        url=f"{settings.effective_base_url}/api/{settings.api_version}/webhooks/{webhook_uid}",
        status_code=204
    )

    response = client.webhooks.delete(uid=webhook_uid)
    assert response is None

@pytest.mark.asyncio
async def test_adelete_webhook(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the asynchronous `adelete` method for a webhook.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    async_client = AsyncClient(settings=settings)
    webhook_uid = "wh-123"

    httpx_mock.add_response(
        method="DELETE",
        url=f"{settings.effective_base_url}/api/{settings.api_version}/webhooks/{webhook_uid}",
        status_code=204
    )

    response = await async_client.webhooks.adelete(uid=webhook_uid)
    assert response is None
    
    await async_client.aclose()
