"""
Tests for retry behaviour, request serialization and list responses.
"""
import datetime

import httpx
import pytest
from pytest_httpx import HTTPXMock

from hostfully import AsyncClient, Client, ServerError
from hostfully.config import Settings
from hostfully.models.pricing_period import PricingPeriodCreate

SETTINGS = Settings(api_key="test-key", sandbox_mode=True, max_retries=2)
BASE = f"{SETTINGS.effective_base_url}/api/{SETTINGS.api_version}"


@pytest.fixture(autouse=True)
def no_backoff_sleep(monkeypatch):
    """Skip the real backoff delay so retry tests run instantly."""
    async def _no_async_sleep(_):
        return None

    monkeypatch.setattr("hostfully.transport.time.sleep", lambda _: None)
    monkeypatch.setattr("hostfully.transport.asyncio.sleep", _no_async_sleep)


def test_get_retries_on_5xx_then_succeeds(httpx_mock: HTTPXMock):
    httpx_mock.add_response(url=f"{BASE}/version", status_code=503)
    httpx_mock.add_response(url=f"{BASE}/version", status_code=502)
    httpx_mock.add_response(url=f"{BASE}/version", json={"version": "V3.2"})

    with Client(settings=SETTINGS) as client:
        client.version.get()

    assert len(httpx_mock.get_requests()) == 3


def test_get_gives_up_after_max_retries(httpx_mock: HTTPXMock):
    for _ in range(3):  # 1 attempt + 2 retries
        httpx_mock.add_response(url=f"{BASE}/version", status_code=500)

    with Client(settings=SETTINGS) as client:
        with pytest.raises(ServerError):
            client.version.get()

    assert len(httpx_mock.get_requests()) == 3


def test_post_is_not_retried_on_5xx(httpx_mock: HTTPXMock):
    httpx_mock.add_response(method="POST", url=f"{BASE}/tags", status_code=500)

    with Client(settings=SETTINGS) as client:
        from hostfully.models.tag import TagCreate
        with pytest.raises(ServerError):
            client.tags.create(TagCreate(name="vip"))

    assert len(httpx_mock.get_requests()) == 1


def test_connect_error_is_retried_for_post(httpx_mock: HTTPXMock):
    httpx_mock.add_exception(httpx.ConnectError("refused"), method="POST", url=f"{BASE}/tags")
    httpx_mock.add_response(method="POST", url=f"{BASE}/tags", json={"name": "vip", "uid": "t1"})

    with Client(settings=SETTINGS) as client:
        from hostfully.models.tag import TagCreate
        tag = client.tags.create(TagCreate(name="vip"))

    assert tag.uid == "t1"
    assert len(httpx_mock.get_requests()) == 2


def test_max_retries_zero_disables_retries(httpx_mock: HTTPXMock):
    httpx_mock.add_response(url=f"{BASE}/version", status_code=500)
    settings = Settings(api_key="k", sandbox_mode=True, max_retries=0)

    with Client(settings=settings) as client:
        with pytest.raises(ServerError):
            client.version.get()

    assert len(httpx_mock.get_requests()) == 1


@pytest.mark.asyncio
async def test_async_get_retries_on_5xx(httpx_mock: HTTPXMock):
    httpx_mock.add_response(url=f"{BASE}/version", status_code=500)
    httpx_mock.add_response(url=f"{BASE}/version", json={"version": "V3.2"})

    async with AsyncClient(settings=SETTINGS) as client:
        await client.version.aget()

    assert len(httpx_mock.get_requests()) == 2


def test_payload_is_sent_with_camelcase_keys_and_iso_dates(httpx_mock: HTTPXMock):
    """Snake_case models must be serialized with their camelCase aliases."""
    httpx_mock.add_response(
        method="POST",
        url=f"{BASE}/pricing-periods",
        match_json={
            "propertyUid": "prop-1",
            "date": "2025-01-01",
            "price": 120.0,
            "minimumStay": None,
            "availableForCheckIn": True,
            "availableForCheckOut": True,
            "name": None,
        },
        json={"propertyUid": "prop-1", "date": "2025-01-01", "price": 120.0, "uid": "pp-1"},
    )
    payload = PricingPeriodCreate(property_uid="prop-1", date=datetime.date(2025, 1, 1), price=120)

    with Client(settings=SETTINGS) as client:
        client.pricing_periods.create(payload)


def test_list_response_data_supports_len_and_bool(httpx_mock: HTTPXMock):
    httpx_mock.add_response(url=f"{BASE}/tags", json={"tags": [{"name": "a", "uid": "1"}]})
    httpx_mock.add_response(url=f"{BASE}/tags", json={"tags": []})

    with Client(settings=SETTINGS) as client:
        first = client.tags.list()
        second = client.tags.list()

    assert len(first.data) == 1 and first.data
    assert len(second.data) == 0 and not second.data
