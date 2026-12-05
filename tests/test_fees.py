"""
Unit tests for the Fees endpoint resource.
"""
import pytest
from pytest_httpx import HTTPXMock

from hostfully import Client, AsyncClient
from hostfully.config import Settings
from hostfully.models.fee import Fee, FeeCreate, FeeUpdate
from hostfully.models.api_wrapper import APIListResponse

# A sample fee object returned from the API
SAMPLE_FEE_JSON = {
    "uid": "fee-123",
    "propertyUid": "prop-456",
    "name": "Cleaning Fee",
    "type": "CLEANING_FEE",
    "amount": 75.0,
    "amountType": "AMOUNT",
    "scope": "PER_STAY",
}

def test_list_fees(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `list` method for the fees endpoint.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    property_uid = "prop-456"
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/fees?propertyUid={property_uid}",
        json=[SAMPLE_FEE_JSON]
    )

    response = client.fees.list(property_uid=property_uid)

    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    assert isinstance(response.data[0], Fee)
    assert response.data[0].name == "Cleaning Fee"

@pytest.mark.asyncio
async def test_alist_fees(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the asynchronous `alist` method for the fees endpoint.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    async_client = AsyncClient(settings=settings)
    property_uid = "prop-456"
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/fees?propertyUid={property_uid}",
        json=[SAMPLE_FEE_JSON]
    )

    response = await async_client.fees.alist(property_uid=property_uid)

    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    
    await async_client.aclose()

def test_get_fee(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `get` method for a single fee.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    fee_uid = "fee-123"
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/fees/{fee_uid}",
        json=SAMPLE_FEE_JSON
    )

    fee = client.fees.get(uid=fee_uid)

    assert isinstance(fee, Fee)
    assert fee.uid == fee_uid
    assert fee.amount == 75.0

def test_create_fee(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `create` method for a fee.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    create_payload = FeeCreate(
        property_uid="prop-456",
        name="Pet Fee",
        type="PET_FEE",
        amount=50.0,
        amount_type="AMOUNT",
        scope="PER_PET",
    )
    
    mock_response = {
        "uid": "fee-789",
        **create_payload.model_dump(mode="json", by_alias=True)
    }

    httpx_mock.add_response(
        method="POST",
        url=f"{settings.effective_base_url}/api/{settings.api_version}/fees",
        json=mock_response,
        match_json=create_payload.model_dump(by_alias=True, exclude_none=True)
    )

    new_fee = client.fees.create(payload=create_payload)

    assert isinstance(new_fee, Fee)
    assert new_fee.uid == "fee-789"
    assert new_fee.name == "Pet Fee"

def test_update_fee(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `update` method for a fee.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    fee_uid = "fee-123"
    update_payload = FeeUpdate(amount=85.0)

    httpx_mock.add_response(
        method="PUT",
        url=f"{settings.effective_base_url}/api/{settings.api_version}/fees/{fee_uid}",
        json={**SAMPLE_FEE_JSON, "amount": 85.0},
        match_json=update_payload.model_dump(by_alias=True, exclude_none=True)
    )

    updated_fee = client.fees.update(uid=fee_uid, payload=update_payload)
    assert updated_fee.amount == 85.0

def test_delete_fee(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `delete` method for a fee.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    fee_uid = "fee-123"

    httpx_mock.add_response(
        method="DELETE",
        url=f"{settings.effective_base_url}/api/{settings.api_version}/fees/{fee_uid}",
        status_code=204
    )

    response = client.fees.delete(uid=fee_uid)
    assert response is None
