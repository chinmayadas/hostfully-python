"""
Tests for retry behaviour, request serialization and list responses.
"""
import datetime

import httpx
import pytest
from pytest_httpx import HTTPXMock

from hostfully import AsyncClient, Client, HostfullyException, ServerError
from hostfully.config import Settings
from hostfully.models.v3_2 import PricingPeriodModificationApi3Dto, PricingPeriodSavingApi3Dto

SETTINGS = Settings(api_key="test-key", sandbox_mode=True, max_retries=2, api_version="v3.2")
BASE = f"{SETTINGS.effective_base_url}/api/v3.2"
WEBHOOK = {"agencyUid": "a1", "callbackUrl": "https://example.com/hook", "eventType": "NEW_BOOKING",
           "objectUid": "a1", "webhookType": "POST_JSON"}


@pytest.fixture(autouse=True)
def no_backoff_sleep(monkeypatch):
    """Skip the real backoff delay so retry tests run instantly."""
    async def _no_async_sleep(_):
        return None

    monkeypatch.setattr("hostfully.transport.time.sleep", lambda _: None)
    monkeypatch.setattr("hostfully.transport.asyncio.sleep", _no_async_sleep)


def test_get_retries_on_5xx_then_succeeds(httpx_mock: HTTPXMock):
    httpx_mock.add_response(url=f"{BASE}/agencies", status_code=503)
    httpx_mock.add_response(url=f"{BASE}/agencies", status_code=502)
    httpx_mock.add_response(url=f"{BASE}/agencies", json={"agencies": [{"uid": "a1"}]})

    with Client(settings=SETTINGS) as client:
        page = client.agencies.list()

    assert page.data[0].uid == "a1"
    assert len(httpx_mock.get_requests()) == 3


def test_get_gives_up_after_max_retries(httpx_mock: HTTPXMock):
    for _ in range(3):  # 1 attempt + 2 retries
        httpx_mock.add_response(url=f"{BASE}/agencies", status_code=500)

    with Client(settings=SETTINGS) as client:
        with pytest.raises(ServerError):
            client.agencies.list()

    assert len(httpx_mock.get_requests()) == 3


def test_post_is_not_retried_on_5xx(httpx_mock: HTTPXMock):
    httpx_mock.add_response(method="POST", url=f"{BASE}/webhooks", status_code=500)

    with Client(settings=SETTINGS) as client:
        with pytest.raises(ServerError):
            client.webhooks.create(WEBHOOK)

    assert len(httpx_mock.get_requests()) == 1


def test_connect_error_is_retried_for_post(httpx_mock: HTTPXMock):
    httpx_mock.add_exception(httpx.ConnectError("refused"), method="POST", url=f"{BASE}/webhooks")
    httpx_mock.add_response(method="POST", url=f"{BASE}/webhooks", json={"webhook": {**WEBHOOK, "uid": "w1"}})

    with Client(settings=SETTINGS) as client:
        webhook = client.webhooks.create(WEBHOOK)

    assert webhook.uid == "w1"
    assert len(httpx_mock.get_requests()) == 2


def test_max_retries_zero_disables_retries(httpx_mock: HTTPXMock):
    httpx_mock.add_response(url=f"{BASE}/agencies", status_code=500)
    settings = SETTINGS.model_copy(update={"max_retries": 0})

    with Client(settings=settings) as client:
        with pytest.raises(ServerError):
            client.agencies.list()

    assert len(httpx_mock.get_requests()) == 1


@pytest.mark.asyncio
async def test_async_get_retries_on_5xx(httpx_mock: HTTPXMock):
    httpx_mock.add_response(url=f"{BASE}/agencies", status_code=500)
    httpx_mock.add_response(url=f"{BASE}/agencies", json={"agencies": []})

    async with AsyncClient(settings=SETTINGS) as client:
        await client.agencies.alist()

    assert len(httpx_mock.get_requests()) == 2


def test_payload_is_sent_with_camelcase_keys_and_iso_dates(httpx_mock: HTTPXMock):
    """Models are serialized with their API (camelCase) names, JSON types and only the fields that were set."""
    httpx_mock.add_response(
        method="POST",
        url=f"{BASE}/pricing-periods",
        match_json={
            "operation": "SET",
            "pricingPeriod": {"propertyUid": "p1", "date": "2025-01-01", "price": 120.0, "minimumStay": 2},
        },
        content=b"",
    )
    payload = PricingPeriodModificationApi3Dto(
        operation="SET",
        pricing_period=PricingPeriodSavingApi3Dto(
            property_uid="p1", date=datetime.date(2025, 1, 1), price=120, minimum_stay=2
        ),
    )

    with Client(settings=SETTINGS) as client:
        client.pricing_periods.create(payload)


def test_list_response_data_supports_len_and_bool(httpx_mock: HTTPXMock):
    httpx_mock.add_response(url=f"{BASE}/agencies", json={"agencies": [{"uid": "1"}]})
    httpx_mock.add_response(url=f"{BASE}/agencies", json={"agencies": []})

    with Client(settings=SETTINGS) as client:
        first = client.agencies.list()
        second = client.agencies.list()

    assert len(first.data) == 1 and first.data
    assert len(second.data) == 0 and not second.data



# --- irreversible operations --------------------------------------------------------

def test_version_migration_requires_confirmation(httpx_mock: HTTPXMock):
    with Client(settings=SETTINGS) as client:
        with pytest.raises(ValueError, match="cannot be undone: pass confirm=True"):
            client.version.update("V3_3", authorization="id:secret")
    assert httpx_mock.get_requests() == []


@pytest.mark.parametrize("failure", ["503", "read-error"])
def test_version_migration_is_never_retried(httpx_mock: HTTPXMock, failure):
    if failure == "503":
        httpx_mock.add_response(method="PUT", status_code=503)
        expected = ServerError
    else:
        httpx_mock.add_exception(httpx.ReadError("connection reset"), method="PUT")
        expected = HostfullyException
    with Client(settings=SETTINGS) as client:
        with pytest.raises(expected):
            client.version.update("V3_3", authorization="id:secret", confirm=True)
    assert len(httpx_mock.get_requests()) == 1


@pytest.mark.asyncio
async def test_async_version_migration_is_never_retried(httpx_mock: HTTPXMock):
    httpx_mock.add_response(method="PUT", status_code=503)
    async with AsyncClient(settings=SETTINGS) as client:
        with pytest.raises(ServerError):
            await client.version.aupdate("V3_3", authorization="id:secret", confirm=True)
    assert len(httpx_mock.get_requests()) == 1


def test_other_puts_are_still_retried(httpx_mock: HTTPXMock):
    httpx_mock.add_response(method="PUT", status_code=503)
    httpx_mock.add_response(method="PUT", json={"amenity": {"uid": "am1"}})
    with Client(settings=SETTINGS) as client:
        client.amenities.update("am1", {"description": "x"})
    assert len(httpx_mock.get_requests()) == 2
