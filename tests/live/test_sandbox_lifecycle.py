"""
Step-by-step live tests of the whole Hostfully API against the sandbox.

The steps run in order and build on each other: they discover the account's
existing data (read-only), create a test property and exercise every endpoint
that hangs off it, run bookings through each lead workflow, create agency-level
objects (webhooks, promo codes, service providers, jobs, ...), try multi-unit
properties and group bookings, and finally delete everything they created.
Everything created is named "hostfully-python live test ..." and is deleted at
the end, also when a step fails.

Opt in with both flags (and sandbox credentials in .env, see test_sandbox.py):

    HOSTFULLY_LIVE=1 HOSTFULLY_LIVE_WRITE=1 pytest tests/live -v -rA

Optional extras:
    HOSTFULLY_LIVE_MODIFY_EXISTING=1   no-op updates of existing employees, owners
                                       and rate multipliers (values are sent back unchanged)
    HOSTFULLY_LIVE_CLIENT_CREDENTIALS  "clientId:clientSecret", to read the API version

Never called: the API version migration, which cannot be undone, and deleting
an owner (owners cannot be created through the API). See conftest.py for the
coverage report printed at the end of the run.
"""
import datetime
import os
import time
from typing import Any, Callable, Dict, List, Tuple

import pytest

from hostfully import InvalidRequestError, PermissionDeniedError
from hostfully.models import PropertiesSavingApi3Dto

from .conftest import explain

pytestmark = [
    pytest.mark.live,
    pytest.mark.skipif(os.getenv("HOSTFULLY_LIVE_WRITE") != "1",
                       reason="set HOSTFULLY_LIVE_WRITE=1 to run the step-by-step tests that create sandbox data"),
]

RUN_ID = time.strftime("%Y%m%d-%H%M%S")
NAME = f"hostfully-python live test {RUN_ID}"
TODAY = datetime.date.today()
GUEST_EMAIL = "hostfully-python-live-test@example.com"
IMAGE_URL = "https://www.python.org/static/img/python-logo.png"


def day(offset: int) -> str:
    return (TODAY + datetime.timedelta(days=offset)).isoformat()


def stay(start: int, nights: int = 2) -> Dict[str, str]:
    return {"checkInLocalDate": day(start), "checkOutLocalDate": day(start + nights)}


def show(label: str, value: Any = None) -> None:
    detail = ""
    if value is not None:
        uid = getattr(value, "uid", None)
        if uid:
            detail = f" -> {uid}"
        elif hasattr(value, "data"):
            detail = f" -> {len(value.data)} item(s)"
    print(f"  ok  {label}{detail}")


class Context(dict):
    """IDs shared between steps. A step whose input is missing is skipped."""

    def need(self, *keys: str):
        missing = [k for k in keys if not self.get(k)]
        if missing:
            pytest.skip(f"needs {', '.join(missing)} from an earlier step")
        return self[keys[0]] if len(keys) == 1 else tuple(self[k] for k in keys)


class Cleanup:
    """Deletes what the steps created, newest first, even when steps fail."""

    def __init__(self) -> None:
        self._actions: "Dict[str, Tuple[str, Callable[[], Any]]]" = {}

    def add(self, key: str, label: str, action: Callable[[], Any]) -> None:
        self._actions[key] = (label, action)

    def done(self, key: str) -> None:
        self._actions.pop(key, None)

    def run(self) -> List[str]:
        problems = []
        for key in reversed(list(self._actions)):
            label, action = self._actions.pop(key)
            try:
                action()
                print(f"  cleanup: {label}")
            except Exception as e:  # keep going: one failure must not skip the remaining clean-ups
                problems.append(f"{label}: {type(e).__name__}: {e}")
        return problems


def delete_each(list_records: Callable[[], Any], delete: Callable[[str], Any], label: str) -> None:
    """Deletes every listed record one by one, carrying on past failures; raises at the end if any failed."""
    failures = []
    for record in list_records():
        try:
            delete(record.uid)
        except Exception as e:
            failures.append(f"{record.uid}: {type(e).__name__}: {e}")
    if failures:
        raise RuntimeError(f"{label} could not delete: " + "; ".join(failures))


@pytest.fixture(scope="module")
def ctx() -> Context:
    return Context()


@pytest.fixture(scope="module")
def cleanup(live_client):
    registry = Cleanup()
    yield registry
    problems = registry.run()
    if problems:
        pytest.fail("Clean-up failed; remove these sandbox records by hand:\n  " + "\n  ".join(problems))


@pytest.fixture(scope="module")
def c(live_client):
    return live_client


# =====================================================================================
# 1. Discover the account (read-only)
# =====================================================================================

def test_01_agency(c, ctx):
    agencies = c.agencies.list()
    show("agencies.list", agencies)
    ctx["agency"] = os.getenv("HOSTFULLY_LIVE_AGENCY_UID") or agencies.data[0].uid
    show("agencies.get", c.agencies.get(ctx["agency"]))
    show("dbs.get_agency_settings", c.dbs.get_agency_settings(ctx["agency"]))


def test_02_people(c, ctx):
    agency = ctx.need("agency")
    employees = c.employees.list(agency_uid=agency)
    show("employees.list", employees)
    if employees.data:
        show("employees.get", c.employees.get(employees.data[0].uid))
        # A full update (PUT) requires non-blank names, so use an employee that has both.
        named = [e for e in employees.data if (e.first_name or "").strip() and (e.last_name or "").strip()]
        if named:
            ctx["employee"] = named[0].uid
    owners = c.owners.list(agency_uid=agency)
    show("owners.list", owners)
    if owners.data:
        ctx["owners"] = [o.uid for o in owners.data]
        show("owners.get", c.owners.get(owners.data[0].uid))
    show("guests.list", c.guests.list(agency))
    show("sub_units.list", c.sub_units.list(agency))


def test_03_agency_catalog(c, ctx):
    agency = ctx.need("agency")
    ctx["rate_multipliers"] = c.rate_multipliers.list(agency_uid=agency)
    show("rate_multipliers.list", ctx["rate_multipliers"])
    show("custom_data_fields.list", c.custom_data_fields.list(agency_uid=agency))
    show("service_providers.list", c.service_providers.list(agency_uid=agency))
    show("services.list", c.services.list(agency_uid=agency))
    show("promo_codes.list", c.promo_codes.list(limit=5))
    show("webhooks.list", c.webhooks.list(agency_uid=agency))


def test_04_existing_multi_unit_properties(c, ctx):
    hotels = c.multi_unit_properties.list(agency_uid=ctx.need("agency"), limit=5)
    show("multi_unit_properties.list", hotels)
    if not hotels.data:
        pytest.skip("the account has no multi-unit properties")
    show("multi_unit_properties.get", c.multi_unit_properties.get(hotels.data[0].uid))
    unit_types = c.unit_types.list(hotel_uid=hotels.data[0].uid, limit=5)
    show("unit_types.list", unit_types)
    if unit_types.data:
        show("unit_types.get", c.unit_types.get(unit_types.data[0].uid))
        units = c.units.list(unit_type_uid=unit_types.data[0].uid)
        show("units.list", units)
        if units.data:
            show("units.get", c.units.get(units.data[0].uid))


def test_05_existing_messaging(c, ctx):
    agency = ctx.need("agency")
    threads = c.threads.list(agency_uid=agency, limit=5)
    show("threads.list", threads)
    if threads.data:
        show("threads.get", c.threads.get(threads.data[0].uid))
    show("messages.list", c.messages.list(agency_uid=agency, limit=5))


def test_06_client_credentials_version(c):
    credentials = os.getenv("HOSTFULLY_LIVE_CLIENT_CREDENTIALS")
    if not credentials:
        pytest.skip("set HOSTFULLY_LIVE_CLIENT_CREDENTIALS=clientId:clientSecret to read the API version")
    version = c.version.get(authorization=credentials)
    print(f"  ok  version.get -> {version.to_api()}")


# =====================================================================================
# 2. A test property and everything attached to it
# =====================================================================================

def test_10_create_property(c, ctx, cleanup):
    prop = c.properties.create({
        "name": NAME,
        "agencyUid": ctx.need("agency"),
        "propertyType": "HOUSE",
        "listingType": "ENTIREHOME",
        "businessType": "STANDALONE_PROPERTY",
        "isActive": True,  # leads can only be created for active properties
        "bedrooms": 2,
        "beds": 2,
        "bathrooms": "1",
        "address": {"address": "1 Test Street", "city": "Austin", "state": "TX", "zipCode": "78701",
                    "countryCode": "US"},
        # bookingWindow must be one of -1, 30, 90, 180, 270, 365, 547, 730; the default is rejected on update.
        "availability": {"baseGuests": 2, "maxGuests": 4, "minimumStay": 1, "bookingWindow": 365},
        "pricing": {"dailyRate": 150, "currency": "USD"},
    })
    ctx["property"] = prop.uid
    cleanup.add("property", f"properties.delete {prop.uid}", lambda: c.properties.delete(prop.uid))
    show("properties.create", prop)


def test_11_read_property(c, ctx):
    prop_uid, agency = ctx.need("property", "agency")
    prop = c.properties.get(prop_uid)
    assert prop.name == NAME
    show("properties.get", prop)
    show("properties.list", c.properties.list(agency_uid=agency, limit="5"))
    show("dbs.get_property_settings", c.dbs.get_property_settings(prop_uid))
    show("available_amenities.list", c.available_amenities.list(property_uid=prop_uid))
    show("available_property_rules.list", c.available_property_rules.list(property_uid=prop_uid))
    show("icals.list", c.icals.list(property_uid=prop_uid))
    show("property_calendar.get", c.property_calendar.get(prop_uid, from_date=TODAY,
                                                          to_date=TODAY + datetime.timedelta(days=30)))
    show("property_calendar.list", c.property_calendar.list(properties_uids=prop_uid, from_date=TODAY,
                                                            to_date=TODAY + datetime.timedelta(days=30)))


def test_12_update_property(c, ctx):
    prop_uid = ctx.need("property")
    patched = c.properties.patch(prop_uid, {"bookingNotes": "patched by hostfully-python"})
    show("properties.patch", patched)
    current = c.properties.get(prop_uid).to_api()
    saving_fields = {f.alias or n for n, f in PropertiesSavingApi3Dto.model_fields.items()}
    payload = {k: v for k, v in current.items() if k in saving_fields}
    payload["extraNotes"] = "updated by hostfully-python"
    show("properties.update", c.properties.update(prop_uid, payload))
    assert c.properties.get(prop_uid).extra_notes == "updated by hostfully-python"


def test_13_descriptions(c, ctx, cleanup):
    prop_uid = ctx.need("property")
    cleanup.add("description_fr", "property_descriptions.delete (fr_FR)",
                lambda: c.property_descriptions.delete(prop_uid, locale="fr_FR"))
    for locale in ("en_US", "fr_FR"):
        show(f"property_descriptions.update ({locale})", c.property_descriptions.update(prop_uid, {
            "locale": locale, "name": NAME, "summary": "A property created by the live tests.",
        }))
    show("property_descriptions.list", c.property_descriptions.list(property_uid=prop_uid))
    c.property_descriptions.delete(prop_uid, locale="fr_FR")
    cleanup.done("description_fr")
    show("property_descriptions.delete (fr_FR)")


def test_14_amenities(c, ctx, cleanup):
    prop_uid = ctx.need("property")
    amenity = c.amenities.create({"propertyUid": prop_uid, "amenity": "HAS_TV"})
    cleanup.add("amenity", f"amenities.delete {amenity.uid}", lambda: c.amenities.delete(amenity.uid))
    show("amenities.create", amenity)
    show("amenities.get", c.amenities.get(amenity.uid))
    show("amenities.list", c.amenities.list(property_uid=prop_uid))
    show("amenities.update", c.amenities.update(amenity.uid, {"description": "Large TV"}))
    c.amenities.delete(amenity.uid)
    cleanup.done("amenity")
    show("amenities.delete")

    custom = c.custom_amenities.create({"name": "Test telescope", "objectType": "PROPERTY", "objectUid": prop_uid})
    cleanup.add("custom_amenity", f"custom_amenities.delete {custom.uid}", lambda: c.custom_amenities.delete(custom.uid))
    show("custom_amenities.create", custom)
    show("custom_amenities.list", c.custom_amenities.list(object_uid=prop_uid, object_type="PROPERTY"))
    c.custom_amenities.delete(custom.uid)
    cleanup.done("custom_amenity")
    show("custom_amenities.delete")


def test_15_property_rules(c, ctx, cleanup):
    prop_uid = ctx.need("property")
    rule = c.property_rules.create({"propertyUid": prop_uid, "rule": "ALLOWS_PETS", "description": "Small dogs"})
    cleanup.add("rule", f"property_rules.delete {rule.uid}", lambda: c.property_rules.delete(rule.uid))
    show("property_rules.create", rule)
    show("property_rules.get", c.property_rules.get(rule.uid))
    show("property_rules.list", c.property_rules.list(property_uid=prop_uid))
    show("property_rules.update", c.property_rules.update(rule.uid, {
        "propertyUid": prop_uid, "rule": "ALLOWS_PETS", "description": "Dogs and cats"}))
    show("property_rules.patch", c.property_rules.patch(rule.uid, {"description": "Dogs only"}))
    c.property_rules.delete(rule.uid)
    cleanup.done("rule")
    show("property_rules.delete")


def test_16_rooms(c, ctx, cleanup):
    prop_uid = ctx.need("property")
    cleanup.add("rooms", "rooms.delete (each room of the test property)",
                lambda: delete_each(lambda: c.rooms.list(property_uid=prop_uid).data, c.rooms.delete, "rooms"))
    room = c.rooms.create({"propertyUid": prop_uid, "roomNumber": 1, "roomType": "BEDROOM",
                           "hasPrivateBathroom": True, "bedCounts": {"doubleBed": 1}})
    show("rooms.create", room)
    show("rooms.get", c.rooms.get(room.uid))
    show("rooms.list", c.rooms.list(property_uid=prop_uid))
    show("rooms.update", c.rooms.update(room.uid, {"roomType": "BEDROOM", "hasPrivateBathroom": False,
                                                    "bedCounts": {"doubleBed": 1, "singleBed": 1}}))
    show("rooms.update_bulk", c.rooms.update_bulk({"propertyUid": prop_uid, "rooms": [
        {"roomNumber": 1, "roomType": "BEDROOM", "hasPrivateBathroom": True, "bedCounts": {"queenBed": 1}},
        {"roomNumber": 2, "roomType": "BEDROOM", "hasPrivateBathroom": False, "bedCounts": {"singleBed": 2}},
    ]}))
    for r in c.rooms.list(property_uid=prop_uid).data:
        c.rooms.delete(r.uid)
    cleanup.done("rooms")
    show("rooms.delete")


def test_17_photos(c, ctx, cleanup):
    prop_uid = ctx.need("property")
    photo = c.photos.create({"propertyUid": prop_uid, "url": IMAGE_URL, "description": "Logo", "displayOrder": 1})
    cleanup.add("photo", f"photos.delete {photo.uid}", lambda: c.photos.delete(photo.uid))
    show("photos.create", photo)
    show("photos.list", c.photos.list(property_uid=prop_uid))
    show("photos.update", c.photos.update(photo.uid, {"description": "Logo (updated)", "displayOrder": 1}))
    show("photos.patch", c.photos.patch(photo.uid, {"description": "Logo (patched)"}))
    c.photos.delete(photo.uid)
    cleanup.done("photo")
    show("photos.delete")
    second = c.photos.create({"propertyUid": prop_uid, "url": IMAGE_URL, "description": "Logo 2", "displayOrder": 2})
    cleanup.add("photo2", f"photos.delete {second.uid}", lambda: c.photos.delete(second.uid))
    c.photos.delete_all(photo_uids=[second.uid])
    cleanup.done("photo2")
    show("photos.delete_all")


def test_18_channel_links(c, ctx, cleanup):
    prop_uid = ctx.need("property")
    link = c.property_channel_links.create({"propertyUid": prop_uid, "channel": "AIRBNB",
                                            "url": "https://www.airbnb.com/rooms/1"})
    cleanup.add("link", f"property_channel_links.delete {link.uid}", lambda: c.property_channel_links.delete(link.uid))
    show("property_channel_links.create", link)
    show("property_channel_links.get", c.property_channel_links.get(link.uid))
    show("property_channel_links.list", c.property_channel_links.list(property_uid=prop_uid))
    show("property_channel_links.update", c.property_channel_links.update(link.uid,
                                                                          {"url": "https://www.airbnb.com/rooms/2"}))
    c.property_channel_links.delete(link.uid)
    cleanup.done("link")
    show("property_channel_links.delete")


def test_19_tags_on_property(c, ctx, cleanup):
    prop_uid = ctx.need("property")
    cleanup.add("property_tag", "tags.remove (test property)", lambda: c.tags.remove(
        tag="hostfully-python-test", object_uid=prop_uid, object_type="PROPERTY"))
    show("tags.set", c.tags.set({"objectType": "PROPERTY", "objectUid": prop_uid, "tags": ["hostfully-python-test"]}))
    tags = c.tags.list(object_uid=prop_uid, object_type="PROPERTY")
    show("tags.list", tags)
    c.tags.remove(tag="hostfully-python-test", object_uid=prop_uid, object_type="PROPERTY")
    cleanup.done("property_tag")
    show("tags.remove")


def test_20_fees(c, ctx, cleanup):
    prop_uid = ctx.need("property")
    fee = c.fees.create({"propertyUid": prop_uid, "name": "Test fee", "amount": 25, "amountType": "AMOUNT",
                         "taxationRate": 0})
    cleanup.add("fee", f"fees.delete {fee.uid}", lambda: c.fees.delete(fee.uid))
    show("fees.create", fee)
    show("fees.get", c.fees.get(fee.uid))
    show("fees.list", c.fees.list(property_uid=prop_uid))
    show("fees.update", c.fees.update(fee.uid, {"propertyUid": prop_uid, "name": "Test fee", "amount": 30,
                                                "amountType": "AMOUNT", "taxationRate": 0}))
    c.fees.delete(fee.uid)
    cleanup.done("fee")
    show("fees.delete")


def test_21_pricing(c, ctx):
    prop_uid = ctx.need("property")
    date = day(200)
    show("pricing_periods.create (SET)", c.pricing_periods.create({
        "operation": "SET", "pricingPeriod": {"propertyUid": prop_uid, "date": date, "price": 175}}))
    show("pricing_periods.list", c.pricing_periods.list(property_uid=prop_uid, from_date=day(199), to_date=day(201)))
    show("pricing_periods.create (REMOVE)", c.pricing_periods.create({
        "operation": "REMOVE", "pricingPeriod": {"propertyUid": prop_uid, "date": date}}))
    task = c.pricing_periods.create_bulk({"pricingPeriods": [
        {"propertyUid": prop_uid, "from": day(210), "to": day(212), "price": 180}]})
    show("pricing_periods.create_bulk", task)
    show("pricing_periods.get_bulk_status", c.pricing_periods.get_bulk_status(task.async_task_uid))

    # Hostfully support confirmed the sort values: NAME and TYPE, always with sortDirection.
    show("property_pricing_rules.get", c.property_pricing_rules.get(prop_uid, sort="TYPE", sort_direction="ASC"))
    show("property_pricing_rules.get (NAME)", c.property_pricing_rules.get(prop_uid, sort="NAME", sort_direction="DESC"))


def test_21b_pricing_rules_update(c, ctx):
    prop_uid = ctx.need("property")
    try:
        # "name" isn't in the spec; Hostfully support suggested it. Sent so the test passes once the bug is fixed.
        show("property_pricing_rules.update", c.property_pricing_rules.update(prop_uid, {"pricingRules": [
            {"name": "SDK live test", "ruleType": "LAST_MINUTE_DISCOUNT", "priceChangeType": "PERCENT",
             "priceChange": -0.1, "threshold": 3}]}))
    except InvalidRequestError as e:
        if "Pricing rule name is required" not in e.message:
            raise
        # Hostfully support confirmed this as a bug (escalated to their development team): no payload works,
        # with or without name/ruleName/pricingRuleName/type.
        explain("PUT", "/property-pricing-rules/{propertyUid}",
                "Hostfully bug: 'Pricing rule name is required' for every payload (confirmed by Hostfully support)")
        pytest.xfail(f"Known Hostfully bug, escalated by their support: {e}")
    c.property_pricing_rules.update(prop_uid, {"pricingRules": []})


def test_22_ownership_and_owner_adjustments(c, ctx, cleanup):
    prop_uid = ctx.need("property")
    show("property_ownership.get", c.property_ownership.get(prop_uid))
    # The first owner may be the agency itself, which the API refuses ("No need to set the owner as yourself").
    for owner_uid in ctx.get("owners", []):
        try:
            show("property_ownership.patch", c.property_ownership.patch(prop_uid, {"owner": {"uid": owner_uid}}))
            ctx["owner"] = owner_uid
            break
        except InvalidRequestError as e:
            if "yourself" not in e.message:
                raise
    if not ctx.get("owner"):
        explain("PATCH", "/property-ownership/{propertyUid}",
                "every owner in this account is the agency itself, which the API refuses as an owner")
        explain("DELETE", "/property-ownership/{propertyUid}", "no owner could be assigned to delete")
    adjustment = c.owner_adjustments.create({
        "propertyUid": prop_uid, "name": "Test adjustment", "amount": 10, "currency": "USD",
        "dateAccountedFor": day(0), "taxationRate": 0, "type": "OTHER"})
    cleanup.add("owner_adjustment", f"owner_adjustments.delete {adjustment.uid}",
                lambda: c.owner_adjustments.delete(adjustment.uid))
    show("owner_adjustments.create", adjustment)
    show("owner_adjustments.get", c.owner_adjustments.get(adjustment.uid))
    show("owner_adjustments.list", c.owner_adjustments.list(property_uid=prop_uid))
    show("owner_adjustments.update", c.owner_adjustments.update(adjustment.uid, {
        "propertyUid": prop_uid, "name": "Test adjustment", "amount": 12, "currency": "USD",
        "dateAccountedFor": day(0), "taxationRate": 0, "type": "OTHER"}))
    c.owner_adjustments.delete(adjustment.uid)
    cleanup.done("owner_adjustment")
    show("owner_adjustments.delete")
    if ctx.get("owner"):
        c.property_ownership.delete(prop_uid)
        show("property_ownership.delete")


def test_23_pin_codes(c, ctx, cleanup):
    prop_uid = ctx.need("property")
    # Despite the UTC in the names, the API rejects a trailing "Z" (spec example: 2026-04-20T11:52:36).
    window = {"startDateTimeUTC": f"{day(300)}T15:00:00", "endDateTimeUTC": f"{day(302)}T11:00:00"}
    pin = c.pin_codes.create({"propertyUid": prop_uid, "pinCode": "1234", "lockType": "OTHER", **window})
    cleanup.add("pin", f"pin_codes.delete {pin.uid}", lambda: c.pin_codes.delete(pin.uid))
    show("pin_codes.create", pin)
    show("pin_codes.list", c.pin_codes.list(property_uid=prop_uid))
    show("pin_codes.update", c.pin_codes.update(pin.uid, {"propertyUid": prop_uid, "pinCode": "4321",
                                                         "lockType": "OTHER", **window}))
    c.pin_codes.delete(pin.uid)
    cleanup.done("pin")
    show("pin_codes.delete")


def test_24_reviews(c, ctx, cleanup):
    prop_uid = ctx.need("property")
    review = {"propertyUid": prop_uid, "author": "Live Test", "title": "Lovely", "content": "Great stay.",
              "date": day(-1), "rating": 5}
    cleanup.add("reviews", "reviews.delete (each review of the test property)",
                lambda: delete_each(lambda: c.reviews.list(property_uid=prop_uid).data, c.reviews.delete, "reviews"))
    created = c.reviews.create(review)
    show("reviews.create", created)
    show("reviews.get", c.reviews.get(created.uid))
    show("reviews.list", c.reviews.list(property_uid=prop_uid))
    show("reviews.statistics", c.reviews.statistics(property_uid=prop_uid))
    show("reviews.update", c.reviews.update(created.uid, {"date": day(-1), "title": "Lovely place"}))
    c.reviews.delete(created.uid)
    show("reviews.delete")
    show("reviews.create_bulk", c.reviews.create_bulk({"reviews": [{**review, "title": "Bulk review"}]}))
    for r in c.reviews.list(property_uid=prop_uid).data:
        c.reviews.delete(r.uid)
    cleanup.done("reviews")


def test_25_custom_data(c, ctx, cleanup):
    prop_uid, agency = ctx.need("property", "agency")
    field = c.custom_data_fields.create({"agencyUid": agency, "name": f"live_test_{RUN_ID}", "type": "TEXT"})
    ctx["custom_field"] = field.uid
    cleanup.add("custom_field", f"custom_data_fields.delete {field.uid}", lambda: c.custom_data_fields.delete(field.uid))
    show("custom_data_fields.create", field)
    show("custom_data_fields.get", c.custom_data_fields.get(field.uid))
    cleanup.add("custom_data", "custom_data.delete (test property)", lambda: c.custom_data.delete(
        custom_data_field_uid=field.uid, property_uid=prop_uid))
    show("custom_data.create", c.custom_data.create({"customDataFieldUid": field.uid, "propertyUid": prop_uid,
                                                     "text": "hello"}))
    show("custom_data.list", c.custom_data.list(property_uid=prop_uid))
    c.custom_data.delete(custom_data_field_uid=field.uid, property_uid=prop_uid)
    cleanup.done("custom_data")
    show("custom_data.delete")


# =====================================================================================
# 3. Bookings
# =====================================================================================

def create_lead(c, ctx, cleanup, key: str, status: str, start: int, **extra):
    prop_uid, agency = ctx.need("property", "agency")
    lead = c.leads.create({
        "agencyUid": agency, "propertyUid": prop_uid, "status": status, **stay(start),
        "guestInformation": {"firstName": "Live", "lastName": "Test", "email": GUEST_EMAIL, "adultCount": 2},
        "notes": NAME, **extra,
    })
    ctx[key] = lead.uid
    cleanup.add(key, f"leads.cancel/close {lead.uid}", lambda: end_lead(c, lead.uid))
    show(f"leads.create ({status})", lead)
    return lead


def end_lead(c, lead_uid: str) -> None:
    """Cancels a booking, or closes a lead that is not a booking."""
    try:
        c.leads.cancel(lead_uid)
    except InvalidRequestError:
        c.leads.close(lead_uid)


def test_30_quote(c, ctx):
    prop_uid, agency = ctx.need("property", "agency")
    quote = c.quotes.create({"agencyUid": agency, "propertyUid": prop_uid, "checkInDate": day(120),
                             "checkOutDate": day(122), "guests": 2})
    show("quotes.create", quote)


def test_31_booking(c, ctx, cleanup):
    create_lead(c, ctx, cleanup, "booking", "BOOKED", 120)


def test_32_read_booking(c, ctx):
    lead_uid, prop_uid = ctx.need("booking", "property")
    show("leads.get", c.leads.get(lead_uid))
    show("leads.list", c.leads.list(property_uid=prop_uid))
    show("extra_guests.list", c.extra_guests.list(lead_uid))
    orders = c.orders.list(lead_uid=lead_uid)
    show("orders.list", orders)
    if orders.data:
        ctx["order"] = orders.data[0].uid


def test_33_update_booking(c, ctx):
    lead_uid = ctx.need("booking")
    show("leads.patch", c.leads.patch(lead_uid, {"notes": NAME + " (patched)",
                                                 "guestInformation": {"phoneNumber": "+15125550100"}}))
    show("leads.set_rental_conditions", c.leads.set_rental_conditions(lead_uid, {
        "rentalConditionsUrl": "https://example.com/rental-conditions"}))
    show("leads.mark_paf_completed", c.leads.mark_paf_completed(lead_uid))
    show("leads.change_dates", c.leads.change_dates(lead_uid, {**stay(121), "adultCount": 2}))
    show("tags.set (lead)", c.tags.set({"objectType": "LEAD", "objectUid": lead_uid, "tags": ["hostfully-python-test"]}))


def test_34_order_adjustments_and_transactions(c, ctx, cleanup):
    order_uid = ctx.need("order")
    adjustment = c.order_adjustments.create(order_uid, {"adjustmentType": "FEE", "amount": 5,
                                                        "transactionType": "CHARGE", "note": "live test"})
    cleanup.add("order_adjustment", f"order_adjustments.delete {adjustment.uid}",
                lambda: c.order_adjustments.delete(order_uid, adjustment.uid))
    show("order_adjustments.create", adjustment)
    show("order_adjustments.list", c.order_adjustments.list(order_uid))
    c.order_adjustments.delete(order_uid, adjustment.uid)
    cleanup.done("order_adjustment")
    show("order_adjustments.delete")
    transaction = c.transactions.create({"orderUid": order_uid, "status": "SUCCESS", "type": "SALE",
                                         "amount": 1, "manual": True, "notes": "live test"})
    show("transactions.create", transaction)
    show("transactions.list", c.transactions.list(order_uid=order_uid))
    if getattr(transaction, "uid", None):
        show("transactions.get", c.transactions.get(transaction.uid))


def test_35_messaging(c, ctx):
    lead_uid = ctx.need("booking")
    message = c.messages.create({"leadUid": lead_uid, "type": "EMAIL",
                                 "content": {"subject": "Live test", "text": "Sent by the hostfully-python live tests."}})
    show("messages.create", message)
    show("messages.get", c.messages.get(message.uid))
    with pytest.raises(InvalidRequestError, match="ONLY_FAILED_MESSAGE_RESEND_ALLOWED"):
        c.messages.resend(message.uid)
    explain("POST", "/messages/{messageUid}/resend", "expected: the API only resends messages that failed")
    show("messages.resend (refused for a delivered message, as documented by the API)")
    threads = c.threads.list(lead_uid=lead_uid)
    show("threads.list (lead)", threads)
    if threads.data:
        show("threads.get", c.threads.get(threads.data[0].uid))


def test_36_cancel_and_rebook(c, ctx, cleanup):
    lead_uid = ctx.need("booking")
    show("leads.cancel", c.leads.cancel(lead_uid))
    cleanup.done("booking")
    show("leads.rebook", c.leads.rebook(lead_uid))
    cleanup.add("booking", f"leads.cancel {lead_uid}", lambda: c.leads.cancel(lead_uid))
    show("leads.cancel (again)", c.leads.cancel(lead_uid))
    cleanup.done("booking")


def test_37_inquiry_hold_and_book(c, ctx, cleanup):
    lead = create_lead(c, ctx, cleanup, "inquiry", "NEW", 130)
    show("leads.put_on_hold", c.leads.put_on_hold(lead.uid))
    show("leads.extend_hold", c.leads.extend_hold(lead.uid))
    show("leads.mark_as_booked", c.leads.mark_as_booked(lead.uid))
    c.leads.cancel(lead.uid)
    cleanup.done("inquiry")


def test_38_inquiry_close_reopen_ignore(c, ctx, cleanup):
    lead = create_lead(c, ctx, cleanup, "ignored", "NEW", 140)
    show("leads.close", c.leads.close(lead.uid))
    show("leads.reopen", c.leads.reopen(lead.uid))  # only closed leads can be reopened
    show("leads.ignore", c.leads.ignore(lead.uid))
    cleanup.done("ignored")


def test_39_booking_request_accept(c, ctx, cleanup):
    lead = create_lead(c, ctx, cleanup, "request_accept", "PENDING", 150)
    accepted = c.leads.accept_booking_request(lead.uid)
    show(f"leads.accept_booking_request (now {accepted.status})", accepted)


def test_40_booking_request_decline(c, ctx, cleanup):
    lead = create_lead(c, ctx, cleanup, "request_decline", "PENDING", 160)
    show("leads.decline_booking_request", c.leads.decline_booking_request(lead.uid))
    cleanup.done("request_decline")


def test_41_block_and_delete(c, ctx, cleanup):
    lead = create_lead(c, ctx, cleanup, "block", "BLOCKED", 170)
    c.leads.delete(lead.uid)
    cleanup.done("block")
    show("leads.delete")


# =====================================================================================
# 4. Service providers, services and jobs
# =====================================================================================

def test_50_service_provider_and_service(c, ctx, cleanup):
    agency = ctx.need("agency")
    provider = c.service_providers.create({"agencyUid": agency, "firstName": "Live", "lastName": "Test",
                                           "type": "CLEANER", "email": GUEST_EMAIL})
    ctx["provider"] = provider.uid
    cleanup.add("provider", f"service_providers.delete {provider.uid}",
                lambda: c.service_providers.delete(provider.uid))
    show("service_providers.create", provider)
    show("service_providers.get", c.service_providers.get(provider.uid))
    show("service_providers.update", c.service_providers.update(provider.uid, {"companyName": NAME}))
    service = c.services.create({"serviceProviderUid": provider.uid, "title": NAME, "type": "CLEANING_SERVICE",
                                 "cateredToType": "HOST", "price": 50, "isActive": True})
    ctx["service"] = service.uid
    # Services cannot be deleted through the API; deactivate it at the end instead.
    cleanup.add("service", f"services.update {service.uid} (deactivate)",
                lambda: c.services.update(service.uid, {"isActive": False}))
    show("services.create", service)
    show("services.get", c.services.get(service.uid))
    show("services.update", c.services.update(service.uid, {"description": "Created by the live tests"}))


def test_51_jobs(c, ctx, cleanup):
    prop_uid, service_uid = ctx.need("property", "service")
    window = {"startLocalDateTime": f"{day(180)}T10:00:00", "endLocalDateTime": f"{day(180)}T12:00:00"}
    job = c.jobs.create({"propertyUid": prop_uid, "serviceUid": service_uid, "status": "NEW", **window,
                         "notes": NAME})
    cleanup.add("job", f"jobs.delete {job.uid}", lambda: c.jobs.delete(job.uid))
    show("jobs.create", job)
    show("jobs.get", c.jobs.get(job.uid))
    show("jobs.list", c.jobs.list(properties_uids=[prop_uid], from_date=day(179), to_date=day(181),
                                  modified_since=day(-1)))
    show("jobs.update", c.jobs.update(job.uid, {"notes": NAME + " (updated)", **window}))
    show("jobs.accept", c.jobs.accept(job.uid))
    show("jobs.mark_as_done", c.jobs.mark_as_done(job.uid))
    c.jobs.delete(job.uid)
    cleanup.done("job")
    show("jobs.delete")
    second = c.jobs.create({"propertyUid": prop_uid, "serviceUid": service_uid, "status": "NEW", **window})
    cleanup.add("job2", f"jobs.delete {second.uid}", lambda: c.jobs.delete(second.uid))
    show("jobs.decline", c.jobs.decline(second.uid))
    c.jobs.delete(second.uid)
    cleanup.done("job2")


# =====================================================================================
# 5. Agency-level objects
# =====================================================================================

def test_60_webhooks(c, ctx, cleanup):
    agency = ctx.need("agency")
    webhook = c.webhooks.create({"agencyUid": agency, "objectUid": agency, "eventType": "NEW_BOOKING",
                                 "webhookType": "POST_JSON", "callbackUrl": "https://example.com/hostfully-python"})
    cleanup.add("webhook", f"webhooks.delete {webhook.uid}", lambda: c.webhooks.delete(webhook.uid))
    show("webhooks.create", webhook)
    show("webhooks.get", c.webhooks.get(webhook.uid))
    c.webhooks.delete(webhook.uid)
    cleanup.done("webhook")
    show("webhooks.delete")


def test_61_promo_codes(c, ctx, cleanup):
    prop_uid = ctx.need("property")
    try:
        promo = create_promo_code(c, prop_uid)
    except PermissionDeniedError as e:
        for method, path in (("POST", "/promo-codes"), ("GET", "/promo-codes/{promoCodeUid}"),
                             ("DELETE", "/promo-codes/{promoCodeUid}")):
            explain(method, path, f"this API key may not manage promo codes ({e.message})")
        pytest.skip(f"this API key may not manage promo codes: {e.message}")
    cleanup.add("promo", f"promo_codes.delete {promo.uid}", lambda: c.promo_codes.delete(promo.uid))
    show("promo_codes.create", promo)
    show("promo_codes.get", c.promo_codes.get(promo.uid))
    c.promo_codes.delete(promo.uid)
    cleanup.done("promo")
    show("promo_codes.delete")


def create_promo_code(c, prop_uid):
    return c.promo_codes.create({"name": f"LIVETEST{RUN_ID.replace('-', '')}", "type": "PERCENT", "value": 10,
                                  # Date-times, not dates (spec example: 2026-04-20T11:52:36).
                                  "validFromDate": f"{day(1)}T00:00:00", "validToDate": f"{day(30)}T23:59:59",
                                  "expirationDate": f"{day(30)}T23:59:59",
                                  "propertyUid": prop_uid})


def test_62_graphql(c):
    show("graphql.execute", c.graphql.execute({"query": "{ __typename }"}))


# =====================================================================================
# 6. Multi-unit properties and group bookings
# =====================================================================================

def test_70_multi_unit_property(c, ctx, cleanup):
    hotel = c.multi_unit_properties.create({
        "agencyUid": ctx.need("agency"), "name": NAME + " hotel", "type": "HOTEL", "pricing": {"currency": "USD"},
        "address": {"address": "2 Test Street", "city": "Austin", "state": "TX", "zipCode": "78701",
                    "countryCode": "US"},
    })
    ctx["hotel"] = hotel.uid
    cleanup.add("hotel", f"multi_unit_properties.delete {hotel.uid}",
                lambda: c.multi_unit_properties.delete(hotel.uid))
    show("multi_unit_properties.create", hotel)
    show("multi_unit_properties.get", c.multi_unit_properties.get(hotel.uid))
    show("multi_unit_properties.patch", c.multi_unit_properties.patch(hotel.uid, {"name": NAME + " hotel (patched)"}))
    show("multi_unit_properties.list", c.multi_unit_properties.list(agency_uid=ctx["agency"]))
    show("group_bookings.list", c.group_bookings.list(property_uid=hotel.uid))


def test_71_unit_types_and_units(c, ctx):
    hotel_uid = ctx.need("hotel")
    unit_types = c.unit_types.list(hotel_uid=hotel_uid)
    show("unit_types.list", unit_types)
    if not unit_types.data:
        # The API documents no endpoint that creates unit types or units (POST /properties ignores hotelUid).
        reason = "needs a multi-unit property with unit types; the API has no endpoint to create unit types or units"
        for method, path in (("GET", "/multi-units/unit-types/{unitTypeUid}"),
                             ("PATCH", "/multi-units/unit-types/{unitTypeUid}"),
                             ("DELETE", "/multi-units/unit-types/{unitTypeUid}"),
                             ("GET", "/multi-units/units"), ("GET", "/multi-units/units/{uid}"),
                             ("POST", "/leads-test/group-booking"),
                             ("POST", "/leads-test/group-booking/{groupUid}/cancel"),
                             ("GET", "/leads/group-booking/{groupUid}")):
            explain(method, path, reason)
        pytest.skip(reason)
    ctx["unit_type"] = unit_types.data[0].uid
    show("unit_types.get", c.unit_types.get(ctx["unit_type"]))
    units = c.units.list(unit_type_uid=ctx["unit_type"])
    show("units.list", units)
    if units.data:
        ctx["unit"] = units.data[0].uid
        show("units.get", c.units.get(ctx["unit"]))


def test_72_group_booking(c, ctx, cleanup):
    hotel_uid, unit_type_uid, agency = ctx.need("hotel", "unit_type", "agency")
    booking = c.group_bookings.create({
        "agencyUid": agency, "propertyUid": hotel_uid, "hotelUid": hotel_uid, "status": "BOOKED", **stay(190),
        "guestInformation": {"firstName": "Live", "lastName": "Test", "email": GUEST_EMAIL},
        "subLeads": [{"propertyUid": unit_type_uid, **({"unitUid": ctx["unit"]} if ctx.get("unit") else {}),
                      **stay(190), "guestInformation": {"email": GUEST_EMAIL, "adultCount": 1}}],
    })
    cleanup.add("group_booking", f"group_bookings.cancel {booking.group_uid}",
                lambda: c.group_bookings.cancel(booking.group_uid))
    show("group_bookings.create", booking)
    show("group_bookings.get", c.group_bookings.get(booking.group_uid))
    show("group_bookings.list", c.group_bookings.list(property_uid=hotel_uid))
    show("group_bookings.cancel", c.group_bookings.cancel(booking.group_uid))
    cleanup.done("group_booking")


def test_73_delete_multi_unit(c, ctx, cleanup):
    hotel_uid = ctx.need("hotel")
    c.multi_unit_properties.delete(hotel_uid)
    cleanup.done("hotel")
    show("multi_unit_properties.delete")


# =====================================================================================
# 7. No-op updates of existing records (extra opt-in)
# =====================================================================================

@pytest.mark.skipif(os.getenv("HOSTFULLY_LIVE_MODIFY_EXISTING") != "1",
                    reason="set HOSTFULLY_LIVE_MODIFY_EXISTING=1 to send no-op updates to existing records")
def test_80_noop_updates_of_existing_records(c, ctx):
    agency = ctx.need("agency")
    if not ctx.get("employee"):
        explain("PUT", "/employees/{employeeUid}",
                "no employee has both a first and last name; the API rejects a full update with a blank name")
    else:
        employee = c.employees.get(ctx["employee"]).to_api()
        # PUT replaces the record, so send back every updatable field unchanged.
        fields = ("colorCode", "firstName", "lastName", "phoneAreaCode", "phoneNumber", "pictureUrl")
        show("employees.update (unchanged)", c.employees.update(ctx["employee"],
                                                                {k: employee[k] for k in fields if k in employee}))
    if ctx.get("owners"):
        owner = c.owners.get(ctx["owners"][0])
        show("owners.patch (unchanged)", c.owners.patch(owner.uid, {"firstName": owner.first_name}))
    current = c.rate_multipliers.list(agency_uid=agency).to_api()
    if current.get("rateMultipliers"):
        show("rate_multipliers.update (unchanged)", c.rate_multipliers.update(
            {"agencyUid": agency, "rateMultipliers": current["rateMultipliers"]}))


# =====================================================================================
# 8. Clean up
# =====================================================================================

def test_99_delete_property(c, ctx, cleanup):
    prop_uid = ctx.need("property")
    custom_field = ctx.get("custom_field")
    if custom_field:
        c.custom_data_fields.delete(custom_field)
        cleanup.done("custom_field")
        show("custom_data_fields.delete")
    if ctx.get("provider"):
        if ctx.get("service"):
            c.services.update(ctx["service"], {"isActive": False})
            cleanup.done("service")
        c.service_providers.delete(ctx["provider"])
        cleanup.done("provider")
        show("service_providers.delete")
    c.properties.delete(prop_uid)
    cleanup.done("property")
    show("properties.delete")
    with pytest.raises((PermissionDeniedError, InvalidRequestError)):
        c.properties.get(prop_uid)
