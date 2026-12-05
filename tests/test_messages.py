"""
Unit tests for the Messages endpoint resource, aligned with the comprehensive Message model.
"""
import pytest
from pytest_httpx import HTTPXMock
import json
from datetime import datetime

from hostfully import Client, AsyncClient
from hostfully.config import Settings
from hostfully.models.message import Message, MessageCreate
from hostfully.models.api_wrapper import APIListResponse

# A complete and valid sample message object returned from the API
SAMPLE_MESSAGE_JSON = {
    "uid": "msg-123",
    "threadUid": "thread-abc",
    "status": "SENT",
    "type": "HOSTFULLY_PMP",
    "senderType": "GUEST",
    "createdUtcDateTime": "2024-08-01T10:00:00Z",
    "content": {
        "text": "Hello, when can we check in?"
    },
    "attachments": []
}

def test_list_messages(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `list` method for the messages endpoint.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    thread_uid = "thread-abc"
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/messages?threadUid={thread_uid}",
        json=[SAMPLE_MESSAGE_JSON]
    )

    response = client.messages.list(thread_uid=thread_uid)

    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    assert isinstance(response.data[0], Message)
    assert response.data[0].content.text == "Hello, when can we check in?"

@pytest.mark.asyncio
async def test_alist_messages(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the asynchronous `alist` method for the messages endpoint.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    async_client = AsyncClient(settings=settings)
    thread_uid = "thread-abc"
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/messages?threadUid={thread_uid}",
        json=[SAMPLE_MESSAGE_JSON]
    )

    response = await async_client.messages.alist(thread_uid=thread_uid)

    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    
    await async_client.aclose()

def test_get_message(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `get` method for a single message.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    message_uid = "msg-123"
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/messages/{message_uid}",
        json=SAMPLE_MESSAGE_JSON
    )

    message = client.messages.get(message_uid=message_uid)

    assert isinstance(message, Message)
    assert message.uid == message_uid
    # FIX: Access the attribute using its Python snake_case name
    assert message.sender_type == "GUEST"

@pytest.mark.asyncio
async def test_aget_message(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the asynchronous `aget` method for a single message.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    async_client = AsyncClient(settings=settings)
    message_uid = "msg-123"
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/messages/{message_uid}",
        json=SAMPLE_MESSAGE_JSON
    )

    message = await async_client.messages.aget(message_uid=message_uid)

    assert isinstance(message, Message)
    assert message.uid == message_uid
    
    await async_client.aclose()

def test_create_message(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `create` method for a message.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    
    create_payload = MessageCreate(
        thread_uid="thread-abc",
        text="You can check in anytime after 3 PM."
    )
    
    # FIX: The match_json must be built with the same logic as the endpoint's payload
    match_payload = json.loads(create_payload.model_dump_json(by_alias=True, exclude_none=True))
    
    mock_response = {
        "uid": "msg-456",
        "threadUid": "thread-abc",
        "status": "SENT",
        "type": "HOSTFULLY_PMP",
        "senderType": "HOST",
        "createdUtcDateTime": "2024-08-01T10:05:00Z",
        "content": {"text": "You can check in anytime after 3 PM."},
        "attachments": []
    }

    httpx_mock.add_response(
        method="POST",
        url=f"{settings.effective_base_url}/api/{settings.api_version}/messages",
        json=mock_response,
        match_json=match_payload
    )

    new_message = client.messages.create(payload=create_payload)

    assert isinstance(new_message, Message)
    assert new_message.uid == "msg-456"
    assert new_message.content.text == "You can check in anytime after 3 PM."

@pytest.mark.asyncio
async def test_acreate_message(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the asynchronous `acreate` method for a message.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    async_client = AsyncClient(settings=settings)
    
    create_payload = MessageCreate(
        thread_uid="thread-abc",
        text="Thank you!"
    )
    
    # FIX: The match_json must be built with the same logic as the endpoint's payload
    match_payload = json.loads(create_payload.model_dump_json(by_alias=True, exclude_none=True))

    mock_response = {
        "uid": "msg-789",
        "threadUid": "thread-abc",
        "status": "SENT",
        "type": "HOSTFULLY_PMP",
        "senderType": "HOST",
        "createdUtcDateTime": "2024-08-01T10:10:00Z",
        "content": {"text": "Thank you!"},
        "attachments": []
    }

    httpx_mock.add_response(
        method="POST",
        url=f"{settings.effective_base_url}/api/{settings.api_version}/messages",
        json=mock_response,
        match_json=match_payload
    )

    new_message = await async_client.messages.acreate(payload=create_payload)

    assert isinstance(new_message, Message)
    assert new_message.uid == "msg-789"
    
    await async_client.aclose()

