"""
Tests for the endpoints added in Hostfully API v3.3: group bookings and order adjustments.
"""
import datetime

import pytest
from pytest_httpx import HTTPXMock

from hostfully import AsyncClient, Client, Settings
from hostfully.models.v3_3 import LeadApiV3GroupBookingDto, OrderAdjustmentItemApi3Dto

SETTINGS = Settings(api_key="k", api_version="v3.3", sandbox_mode=True, max_retries=0)
BASE = f"{SETTINGS.effective_base_url}/api/v3.3"

GROUP_BOOKING = {
    "uid": "main-1",
    "groupUid": "group-1",
    "propertyUid": "hotel-1",
    "status": "BOOKED",
    "subLeads": [{"uid": "sub-1", "groupUid": "group-1", "propertyUid": "unit-type-1", "unitUid": "unit-1"}],
}


def test_v33_is_the_default_version():
    assert Settings(api_key="k").api_version == "v3.3"
    assert Client(api_key="k").api_version.name == "v3.3"


def test_v33_resources_are_not_available_in_v32():
    client = Client(settings=SETTINGS.model_copy(update={"api_version": "v3.2"}))
    for name in ("group_bookings", "order_adjustments"):
        with pytest.raises(AttributeError, match="not available in Hostfully API version v3.2"):
            getattr(client, name)


def test_list_group_bookings_with_filters_and_pagination(httpx_mock: HTTPXMock):
    httpx_mock.add_response(
        url=f"{BASE}/leads/group-booking?propertyUid=hotel-1&checkInFrom=2025-02-01&_limit=1",
        json={"leads": [GROUP_BOOKING], "_metadata": {"count": 1, "totalCount": 2},
              "_paging": {"_limit": 1, "_nextCursor": "c2"}},
        is_reusable=True,  # requested by list() and again by list_all()
    )
    httpx_mock.add_response(
        url=f"{BASE}/leads/group-booking?propertyUid=hotel-1&checkInFrom=2025-02-01&_limit=1&_cursor=c2",
        json={"leads": [{**GROUP_BOOKING, "uid": "main-2"}], "_paging": {"_limit": 1}},
    )

    with Client(settings=SETTINGS) as client:
        page = client.group_bookings.list(property_uid="hotel-1", check_in_from=datetime.date(2025, 2, 1), limit=1)
        assert isinstance(page.data[0], LeadApiV3GroupBookingDto)
        assert page.pagination.has_next_page and page.pagination.end_cursor == "c2"
        assert page.metadata.total_count == 2

        everything = client.group_bookings.list_all(
            property_uid="hotel-1", check_in_from=datetime.date(2025, 2, 1), limit=1
        )
    assert [lead.uid for lead in everything] == ["main-1", "main-2"]


def test_get_group_booking_unwraps_lead(httpx_mock: HTTPXMock):
    httpx_mock.add_response(url=f"{BASE}/leads/group-booking/group-1", json={"lead": GROUP_BOOKING})

    with Client(settings=SETTINGS) as client:
        booking = client.group_bookings.get("group-1")

    assert booking.group_uid == "group-1"
    assert booking.sub_leads[0].unit_uid == "unit-1"


def test_create_and_cancel_group_booking(httpx_mock: HTTPXMock):
    payload = {"propertyUid": "hotel-1", "subLeads": [{"propertyUid": "unit-type-1"}]}
    httpx_mock.add_response(method="POST", url=f"{BASE}/leads-test/group-booking", match_json=payload,
                            json=GROUP_BOOKING)
    httpx_mock.add_response(method="POST", url=f"{BASE}/leads-test/group-booking/group-1/cancel", status_code=204)

    with Client(settings=SETTINGS) as client:
        booking = client.group_bookings.create(payload)
        assert client.group_bookings.cancel(booking.group_uid) is None


@pytest.mark.asyncio
async def test_order_adjustments_crud_async(httpx_mock: HTTPXMock):
    item = {"uid": "adj-1", "name": "Late checkout", "amount": 25.0}
    httpx_mock.add_response(method="POST", url=f"{BASE}/orders/order-1/order-adjustments",
                            json={"orderAdjustmentItem": item})
    httpx_mock.add_response(method="GET", url=f"{BASE}/orders/order-1/order-adjustments",
                            json={"orderAdjustmentItems": [item]})
    httpx_mock.add_response(method="DELETE", url=f"{BASE}/orders/order-1/order-adjustments/adj-1", status_code=204)

    async with AsyncClient(settings=SETTINGS) as client:
        created = await client.order_adjustments.acreate("order-1", {"name": "Late checkout", "amount": 25})
        listed = await client.order_adjustments.alist("order-1")
        deleted = await client.order_adjustments.adelete("order-1", "adj-1")

    assert isinstance(created, OrderAdjustmentItemApi3Dto) and created.uid == "adj-1"
    assert [i.uid for i in listed.data] == ["adj-1"]
    assert deleted is None
