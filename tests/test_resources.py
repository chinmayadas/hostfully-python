"""
Behaviour of the generated resources beyond what the spec compliance tests
cover: encoding, errors, forward compatibility and per-version differences.
"""
import datetime
import json
import warnings

import httpx
import pytest
from pytest_httpx import HTTPXMock

from hostfully import (
    APITimeoutError,
    AuthenticationError,
    Client,
    HostfullyException,
    InvalidRequestError,
    PermissionDeniedError,
    RateLimitError,
    ServerError,
    Settings,
)
from hostfully import models
from hostfully.models import v3_3

BASE = "https://api.test"


def client(version: str = "v3.3") -> Client:
    return Client(settings=Settings(api_key="k", api_version=version, base_url=BASE, allow_custom_base_url=True,
                                    max_retries=0))


# --- request encoding -------------------------------------------------------------

def test_path_parameters_are_url_encoded(httpx_mock: HTTPXMock):
    httpx_mock.add_response(json={"lead": {"uid": "a/b c"}})
    client().leads.get("a/b c")
    assert httpx_mock.get_request().url.raw_path == b"/api/v3.3/leads/a%2Fb%20c"


def test_list_query_parameters_are_repeated(httpx_mock: HTTPXMock):
    httpx_mock.add_response(json={"leads": []})
    client().leads.list(lead_uids=["l1", "l2"], check_in_from=datetime.date(2025, 3, 1))
    params = httpx_mock.get_request().url.params
    assert params.get_list("leadUids") == ["l1", "l2"]
    assert params["checkInFrom"] == "2025-03-01"


def test_unset_query_parameters_are_not_sent(httpx_mock: HTTPXMock):
    httpx_mock.add_response(json={"properties": []})
    client().properties.list(agency_uid="ag-1")
    assert dict(httpx_mock.get_request().url.params) == {"agencyUid": "ag-1"}


def test_extra_query_parameters_are_passed_through(httpx_mock: HTTPXMock):
    httpx_mock.add_response(json={"properties": []})
    client().properties.list(agency_uid="ag-1", extra_query={"newFilter": "x", "flag": True})
    assert dict(httpx_mock.get_request().url.params) == {"agencyUid": "ag-1", "newFilter": "x", "flag": "true"}


def test_model_and_dict_payloads_send_the_same_json(httpx_mock: HTTPXMock):
    httpx_mock.add_response(json={"lead": {"uid": "l1"}}, is_reusable=True)
    as_model = v3_3.LeadApiV3_1CreationDto(
        agency_uid="ag-1", property_uid="p-1", type="BOOKING", status="BOOKED",
        check_in_local_date=datetime.date(2025, 3, 1), check_out_local_date=datetime.date(2025, 3, 5),
    )
    as_dict = {"agencyUid": "ag-1", "propertyUid": "p-1", "type": "BOOKING", "status": "BOOKED",
               "checkInLocalDate": "2025-03-01", "checkOutLocalDate": "2025-03-05"}

    c = client()
    c.leads.create(as_model)
    c.leads.create(as_dict)
    first, second = httpx_mock.get_requests()
    assert json.loads(first.content) == json.loads(second.content) == as_dict
    assert as_model.to_api() == as_dict


def test_api_key_header_is_sent(httpx_mock: HTTPXMock):
    httpx_mock.add_response(json={"agencies": []})
    client().agencies.list()
    assert httpx_mock.get_request().headers["X-HOSTFULLY-APIKEY"] == "k"


# --- responses ----------------------------------------------------------------------

def test_unknown_fields_and_enum_values_are_kept(httpx_mock: HTTPXMock):
    httpx_mock.add_response(json={"lead": {"uid": "l1", "status": "SOME_NEW_STATUS", "brandNewField": {"x": 1}}})
    lead = client().leads.get("l1")
    assert lead.status == "SOME_NEW_STATUS"
    assert lead.model_extra == {"brandNewField": {"x": 1}}


def test_guest_preferred_locale_is_a_string(httpx_mock: HTTPXMock):
    """
    The spec documents preferredLocale as a java.util.Locale object; the sandbox
    returns a string such as "en_us". Found by the live sandbox tests.
    """
    httpx_mock.add_response(json={"leads": [{"uid": "l1", "guestInformation": {"preferredLocale": "en_us"}}]})
    lead = client().leads.list(agency_uid="a1").data[0]
    assert lead.guest_information.preferred_locale == "en_us"


def test_missing_wrapper_key_returns_none(httpx_mock: HTTPXMock):
    httpx_mock.add_response(json={})
    assert client().leads.get("l1") is None


def test_malformed_response_raises_hostfully_exception(httpx_mock: HTTPXMock):
    httpx_mock.add_response(content=b"<html>not json</html>")
    with pytest.raises(HostfullyException, match="Failed to parse API response"):
        client().leads.get("l1")


def test_models_package_exports_the_latest_version():
    assert models.LeadApiV3GroupBookingDto is v3_3.LeadApiV3GroupBookingDto
    assert "APIListResponse" in models.__all__


# --- errors ---------------------------------------------------------------------

@pytest.mark.parametrize("status, exc", [
    (400, InvalidRequestError), (401, AuthenticationError), (403, PermissionDeniedError),
    (404, InvalidRequestError), (409, InvalidRequestError), (429, RateLimitError),
    (500, ServerError), (503, ServerError),
])
def test_http_errors_map_to_exceptions(httpx_mock: HTTPXMock, status, exc):
    httpx_mock.add_response(status_code=status, json={"uid": "err-1", "apiErrorMessage": "Nope"})
    with pytest.raises(exc) as info:
        client().leads.get("l1")
    assert info.value.status_code == status
    assert info.value.message == "Nope"
    assert info.value.error_uid == "err-1"
    assert info.value.url == f"{BASE}/api/v3.3/leads/l1"


def test_permission_denied_is_an_authentication_error(httpx_mock: HTTPXMock):
    """Hostfully answers 403 for resources the caller can't see, including unknown UIDs."""
    httpx_mock.add_response(status_code=403, json={"apiErrorMessage": "Cannot authorize access to specified resources"})
    with pytest.raises(AuthenticationError) as info:
        client().properties.get("00000000-0000-0000-0000-000000000000")
    assert isinstance(info.value, PermissionDeniedError)


def test_timeout_raises_api_timeout_error(httpx_mock: HTTPXMock):
    httpx_mock.add_exception(httpx.ReadTimeout("slow"))
    with pytest.raises(APITimeoutError):
        client().leads.get("l1")


def test_network_error_raises_hostfully_exception(httpx_mock: HTTPXMock):
    httpx_mock.add_exception(httpx.ConnectError("down"))
    with pytest.raises(HostfullyException, match="Network error"):
        client().leads.get("l1")


# --- version endpoints ----------------------------------------------------------

def test_version_endpoints_are_unversioned_and_use_the_authorization_header(httpx_mock: HTTPXMock):
    httpx_mock.add_response(url=f"{BASE}/api/version", json={"apiVersion": "V3_2"})
    httpx_mock.add_response(method="PUT", url=f"{BASE}/api/version/V3_3", json={})

    c = client()
    c.version.get(authorization="client-id:client-secret")
    c.version.update("V3_3", authorization="client-id:client-secret")

    get, put = httpx_mock.get_requests()
    assert get.headers["Authorization"] == "client-id:client-secret"
    assert put.headers["Authorization"] == "client-id:client-secret"


# --- differences between versions ---------------------------------------------------

def test_messages_by_lead_v31_vs_v32(httpx_mock: HTTPXMock):
    """v3.1 lists a lead's messages at /messages/{leadUid}; v3.2 moved it to /messages?leadUid=."""
    httpx_mock.add_response(url=f"{BASE}/api/v3.1/messages/l1", json={"messages": [{"uid": "m1"}]})
    httpx_mock.add_response(url=f"{BASE}/api/v3.2/messages?leadUid=l1", json={"messages": [{"uid": "m1"}]})

    assert client("v3.1").messages.list("l1").data[0].uid == "m1"
    assert client("v3.2").messages.list(lead_uid="l1").data[0].uid == "m1"


@pytest.mark.parametrize("version, available", [
    ("v3.1", {"multi_unit_properties", "units", "unit_types"}),
    ("v3.2", {"threads", "promo_codes", "dbs"}),
    ("v3.3", {"group_bookings", "order_adjustments"}),
])
def test_resources_appear_in_the_version_that_introduced_them(version, available):
    previous = {"v3.1": "v3.0", "v3.2": "v3.1", "v3.3": "v3.2"}[version]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # v3.0 is deprecated
        older = client(previous)
    newer = client(version)
    for name in available:
        assert hasattr(newer, name)
        assert not hasattr(older, name)


def test_api_errors_do_not_keep_the_api_key(httpx_mock: HTTPXMock):
    httpx_mock.add_response(status_code=404, json={"apiErrorMessage": "Not found"})
    with pytest.raises(InvalidRequestError) as info:
        client().leads.get("l1")
    assert info.value.response.request.headers["X-HOSTFULLY-APIKEY"] == "[redacted]"


def test_network_errors_do_not_carry_the_request_or_the_api_key(httpx_mock: HTTPXMock):
    httpx_mock.add_exception(httpx.ConnectError("connection refused"))
    with pytest.raises(HostfullyException) as info:
        client().leads.get("l1")
    error = info.value
    assert error.__cause__ is None and error.__context__ is None
    assert error.error_type == "ConnectError"
    assert "connection refused" in str(error)
    assert "X-HOSTFULLY-APIKEY" not in repr(vars(error)) and "'k'" not in repr(vars(error))


def test_protocol_error_details_are_not_repeated(httpx_mock: HTTPXMock):
    httpx_mock.add_exception(httpx.LocalProtocolError("Illegal header value b'secret\\r\\n'"))
    with pytest.raises(HostfullyException) as info:
        client().leads.get("l1")
    assert "secret" not in str(info.value)
    assert info.value.error_type == "LocalProtocolError"


def test_header_arguments_with_control_characters_are_rejected():
    with pytest.raises(ValueError, match="control characters") as info:
        client().version.get(authorization="id:secret\r\nX-Injected: 1")
    assert "secret" not in str(info.value)
