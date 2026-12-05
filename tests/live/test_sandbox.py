"""
Live smoke tests against the Hostfully sandbox.

These call the real API, so they are skipped unless you opt in. Put your
sandbox credentials in a `.env` file at the repository root (it is gitignored):

    HOSTFULLY_API_KEY=your-sandbox-key
    HOSTFULLY_SANDBOX_MODE=true
    HOSTFULLY_API_VERSION=v3.3        # the version your account is on

Then run:

    HOSTFULLY_LIVE=1 pytest tests/live -v -rP

The tests are read-only, except `test_webhook_create_get_delete`, which also
needs HOSTFULLY_LIVE_WRITE=1 and deletes the webhook it creates. Optionally
pin the data they use with HOSTFULLY_LIVE_AGENCY_UID, HOSTFULLY_LIVE_PROPERTY_UID
and HOSTFULLY_LIVE_LEAD_UID; otherwise the first ones found are used.

Fields returned by the API that are not in the spec are printed ("not in
spec") so drift between the documentation and the API is visible.
"""
import asyncio
import datetime
import os
from typing import Any, Optional, Set

import pytest
from pydantic import BaseModel, SecretStr

from hostfully import (
    AsyncClient,
    AuthenticationError,
    Client,
    HostfullyException,
    InvalidRequestError,
    PermissionDeniedError,
    Settings,
)

pytestmark = [
    pytest.mark.live,
    pytest.mark.skipif(os.getenv("HOSTFULLY_LIVE") != "1", reason="set HOSTFULLY_LIVE=1 to run live sandbox tests"),
]

TODAY = datetime.date.today()


# --- helpers ----------------------------------------------------------------------

def extra_fields(value: Any, path: str = "") -> Set[str]:
    """Paths of fields the API returned that the spec does not document."""
    found: Set[str] = set()
    if isinstance(value, BaseModel):
        name = type(value).__name__
        for key in (value.model_extra or {}):
            found.add(f"{path or name}.{key}")
        for field in type(value).model_fields:
            found |= extra_fields(getattr(value, field), f"{path or name}.{field}")
    elif isinstance(value, (list, tuple)):
        for item in value[:3]:
            found |= extra_fields(item, path + "[]")
    return found


def report(label: str, value: Any) -> None:
    extras = sorted(extra_fields(value))
    print(f"{label}: OK" + (f"  (not in spec: {', '.join(extras)})" if extras else ""))


def first(page, attr: str = "uid") -> Optional[str]:
    return getattr(page.data[0], attr) if page.data else None


def require(value: Optional[str], what: str) -> str:
    if not value:
        pytest.skip(f"no {what} found in the sandbox account")
    return value


# --- fixtures -----------------------------------------------------------------------

@pytest.fixture(scope="module")
def settings() -> Settings:
    try:
        settings = Settings(_env_file=".env")  # tests/conftest.py disables .env for offline tests
    except Exception as e:  # missing credentials
        pytest.skip(f"sandbox credentials not configured: {e}")
    if not settings.sandbox_mode and not settings.base_url:
        pytest.skip("refusing to run live tests against production: set HOSTFULLY_SANDBOX_MODE=true")
    print(f"\nRunning against {settings.effective_base_url}, API {settings.api_version}")
    return settings


@pytest.fixture(scope="module")
def client(settings):
    with Client(settings=settings) as c:
        yield c


@pytest.fixture(scope="module")
def agency_uid(client) -> str:
    return require(os.getenv("HOSTFULLY_LIVE_AGENCY_UID") or first(client.agencies.list()), "agency")


@pytest.fixture(scope="module")
def property_uid(client, agency_uid) -> str:
    return require(os.getenv("HOSTFULLY_LIVE_PROPERTY_UID")
                   or first(client.properties.list(agency_uid=agency_uid, limit="5")), "property")


@pytest.fixture(scope="module")
def lead_uid(client, agency_uid) -> str:
    return require(os.getenv("HOSTFULLY_LIVE_LEAD_UID")
                   or first(client.leads.list(agency_uid=agency_uid, limit=5)), "lead")


def needs(client, resource: str) -> None:
    if not hasattr(client, resource):
        pytest.skip(f"'{resource}' is not available in API {client.api_version.name}")


# --- read-only checks ---------------------------------------------------------------

def test_agencies(client, agency_uid):
    page = client.agencies.list()
    report(f"agencies.list ({len(page.data)})", page.data)
    report("agencies.get", client.agencies.get(agency_uid))


def test_properties_list_and_pagination(client, agency_uid):
    page = client.properties.list(agency_uid=agency_uid, limit="2")
    report(f"properties.list ({len(page.data)}, next page: {page.pagination.has_next_page})", page.data)
    if page.pagination.has_next_page:
        second = client.properties.list(agency_uid=agency_uid, limit="2", cursor=page.pagination.end_cursor)
        assert {p.uid for p in page.data}.isdisjoint({p.uid for p in second.data})
        report(f"properties.list page 2 ({len(second.data)})", second.data)


def test_property_details(client, property_uid):
    prop = client.properties.get(property_uid)
    assert prop.uid == property_uid
    report(f"properties.get ({prop.name})", prop)
    report("property_descriptions.list", client.property_descriptions.list(property_uid=property_uid).data)
    report("amenities.list", client.amenities.list(property_uid=property_uid).data)
    report("available_amenities.list", client.available_amenities.list(property_uid=property_uid).data)
    report("fees.list", client.fees.list(property_uid=property_uid).data)


def test_property_calendar(client, property_uid):
    calendar = client.property_calendar.get(
        property_uid, from_date=TODAY, to_date=TODAY + datetime.timedelta(days=14)
    )
    report("property_calendar.get", calendar)


def test_leads(client, agency_uid, lead_uid):
    page = client.leads.list(agency_uid=agency_uid, limit=5)
    report(f"leads.list ({len(page.data)})", page.data)
    lead = client.leads.get(lead_uid)
    assert lead.uid == lead_uid
    report(f"leads.get ({lead.type}, {lead.status})", lead)


def test_messaging(client, lead_uid):
    needs(client, "threads")
    report("threads.list", client.threads.list(lead_uid=lead_uid).data)
    report("messages.list", client.messages.list(lead_uid=lead_uid, limit=5).data)


def test_orders_and_adjustments(client, lead_uid):
    orders = client.orders.list(lead_uid=lead_uid)
    report(f"orders.list ({len(orders.data)})", orders.data)
    needs(client, "order_adjustments")
    order_uid = require(first(orders), "order for the lead")
    report("order_adjustments.list", client.order_adjustments.list(order_uid).data)


def test_group_bookings(client, property_uid):
    needs(client, "group_bookings")
    page = client.group_bookings.list(limit=5)
    report(f"group_bookings.list ({len(page.data)})", page.data)
    if page.data and page.data[0].group_uid:
        report("group_bookings.get", client.group_bookings.get(page.data[0].group_uid))


def test_webhooks_list(client, agency_uid):
    report("webhooks.list", client.webhooks.list(agency_uid=agency_uid).data)


def test_async_client(settings, property_uid):
    async def go():
        async with AsyncClient(settings=settings) as c:
            return await c.properties.aget(property_uid)

    assert asyncio.run(go()).uid == property_uid
    print("AsyncClient properties.aget: OK")


# --- error handling -------------------------------------------------------------------

def test_unknown_uid_raises_a_clear_error(client):
    """Hostfully answers 403 (not 404) for UIDs the caller can't see, including unknown ones."""
    with pytest.raises((PermissionDeniedError, InvalidRequestError)) as info:
        client.properties.get("00000000-0000-0000-0000-000000000000")
    print(f"unknown property -> {type(info.value).__name__}: {info.value.status_code} {info.value.message!r} "
          f"(error uid {info.value.error_uid})")


def test_invalid_api_key_raises_authentication_error(settings):
    bad = settings.model_copy(update={"api_key": SecretStr("invalid-key"), "access_token": None})
    with Client(settings=bad) as c, pytest.raises(AuthenticationError) as info:
        c.agencies.list()
    print(f"invalid key -> {info.value.status_code} {info.value.message!r}")


# --- write check (opt-in) ----------------------------------------------------------------

@pytest.mark.skipif(os.getenv("HOSTFULLY_LIVE_WRITE") != "1",
                    reason="set HOSTFULLY_LIVE_WRITE=1 to allow creating (and deleting) a webhook")
def test_webhook_create_get_delete(client, agency_uid):
    created = client.webhooks.create({
        "agencyUid": agency_uid,
        "objectUid": agency_uid,
        "eventType": "NEW_BOOKING",
        "webhookType": "POST_JSON",
        "callbackUrl": "https://example.com/hostfully-python-smoke-test",
    })
    try:
        report(f"webhooks.create ({created.uid})", created)
        fetched = client.webhooks.get(created.uid)
        assert fetched.callback_url == "https://example.com/hostfully-python-smoke-test"
    finally:
        client.webhooks.delete(created.uid)
    with pytest.raises(HostfullyException):
        client.webhooks.get(created.uid)
    print("webhooks.delete: OK (no longer retrievable)")
