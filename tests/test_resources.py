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
    APIConfigurationError,
    AsyncClient,
    UnexpectedResponseError,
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


def test_missing_wrapper_key_is_an_unexpected_response(httpx_mock: HTTPXMock):
    httpx_mock.add_response(json={})
    with pytest.raises(UnexpectedResponseError, match="no 'lead' field"):
        client().leads.get("l1")


def test_empty_body_or_null_value_returns_none(httpx_mock: HTTPXMock):
    httpx_mock.add_response(content=b"")
    httpx_mock.add_response(json={"lead": None})
    assert client().leads.get("l1") is None
    assert client().leads.get("l1") is None


def test_malformed_response_raises_hostfully_exception(httpx_mock: HTTPXMock):
    httpx_mock.add_response(content=b"<html>not json</html>")
    with pytest.raises(UnexpectedResponseError, match="not valid JSON"):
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
    httpx_mock.add_response(status_code=status, json={"uid": "err-1", "apiErrorMessage": "Nope",
                                                      "apiErrorCode": "SOME_CODE"})
    with pytest.raises(exc) as info:
        client().leads.get("l1")
    error = info.value
    assert error.status_code == status
    assert error.message.startswith(f"HTTP {status} ") and error.message.endswith("(SOME_CODE)")
    assert (error.error_code, error.error_uid) == ("SOME_CODE", "err-1")
    assert error.api_message is None and "Nope" not in str(error)
    assert error.url == f"{BASE}/api/v3.3/leads/l1"


def test_upstream_error_text_is_not_repeated_by_default(httpx_mock: HTTPXMock):
    """Hostfully's free text may echo request data, e.g. guest details."""
    httpx_mock.add_response(status_code=400, json={"uid": "u1", "apiErrorMessage": "Guest jane@example.com is invalid",
                                                   "apiErrorCode": "'jane@example.com' is not allowed"})
    with pytest.raises(InvalidRequestError) as info:
        client().leads.get("l1")
    error = info.value
    assert str(error).startswith("[400] HTTP 400 Bad Request")
    assert "jane@example.com" not in str(error) and "jane@example.com" not in repr(vars(error))
    assert error.error_code is None      # free text in apiErrorCode is not treated as a code


def test_upstream_error_text_with_raw_details(httpx_mock: HTTPXMock):
    httpx_mock.add_response(status_code=400, json={"uid": "u1", "apiErrorMessage": "Field X is required"})
    settings = Settings(api_key="k", base_url=BASE, allow_custom_base_url=True, max_retries=0,
                        raw_error_details=True)
    with pytest.raises(InvalidRequestError) as info:
        Client(settings=settings).leads.get("l1")
    assert info.value.message == info.value.api_message == "Field X is required"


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
    c.version.update("V3_3", authorization="client-id:client-secret", confirm=True)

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


def test_api_errors_keep_only_safe_fields_by_default(httpx_mock: HTTPXMock):
    httpx_mock.add_response(status_code=404, json={"uid": "e1", "apiErrorMessage": "Not found",
                                                   "guest": "jane@example.com"})
    with pytest.raises(InvalidRequestError) as info:
        client().leads.list(agency_uid="a1", lead_uids=["guest-lead"])
    error = info.value
    assert (error.status_code, error.message, error.error_uid) == (404, "HTTP 404 Not Found", "e1")
    assert error.response is None and error.body is None
    assert error.url == f"{BASE}/api/v3.3/leads"          # no query string
    assert "jane@example.com" not in repr(vars(error)) and "guest-lead" not in str(error)


def test_raw_error_details_are_opt_in_and_still_redacted(httpx_mock: HTTPXMock):
    httpx_mock.add_response(status_code=404, json={"apiErrorMessage": "Not found"})
    settings = Settings(api_key="k", base_url=BASE, allow_custom_base_url=True, max_retries=0,
                        raw_error_details=True)
    with pytest.raises(InvalidRequestError) as info:
        Client(settings=settings).leads.list(agency_uid="a1")
    assert info.value.body == {"apiErrorMessage": "Not found"}
    assert info.value.url.endswith("/api/v3.3/leads?agencyUid=a1")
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


# --- response integrity ---------------------------------------------------------------

def test_validation_errors_do_not_repeat_response_data(httpx_mock: HTTPXMock):
    httpx_mock.add_response(json={"lead": {"uid": "l1", "checkInZonedDateTime": "jane@example.com"}})
    with pytest.raises(UnexpectedResponseError) as info:
        client().leads.get("l1")
    error = info.value
    assert "checkInZonedDateTime" in str(error)
    assert "jane@example.com" not in str(error) and "jane@example.com" not in repr(error.validation_errors)
    assert error.__cause__ is None and error.__context__ is None


@pytest.mark.parametrize("body", [{"leads": "nope"}, {"leads": [], "_paging": "oops"},
                                  {"leads": [], "_metadata": [1]}, ["not", "an", "object"]])
def test_wrong_list_shapes_are_unexpected_responses(httpx_mock: HTTPXMock, body):
    httpx_mock.add_response(json=body)
    with pytest.raises(UnexpectedResponseError):
        client().leads.list(agency_uid="a1")


@pytest.mark.parametrize("status", [301, 302, 307])
def test_redirects_are_not_treated_as_success(httpx_mock: HTTPXMock, status):
    httpx_mock.add_response(status_code=status, headers={"Location": "https://elsewhere.example/"})
    with pytest.raises(UnexpectedResponseError, match=f"HTTP {status}"):
        client().leads.get("l1")


# --- request integrity ----------------------------------------------------------------

@pytest.mark.parametrize("value", [".", "..", ""])
def test_dot_segments_cannot_change_the_route(value):
    with pytest.raises(ValueError, match="Invalid value for path parameter"):
        client().leads.get(value)


def test_documented_parameters_win_over_extra_query(httpx_mock: HTTPXMock):
    httpx_mock.add_response(json={"leads": []})
    client().leads.list(agency_uid="a1", cursor="real", extra_query={"agencyUid": "other", "_cursor": "fake"})
    params = httpx_mock.get_request().url.params
    assert params["agencyUid"] == "a1" and params["_cursor"] == "real"


def test_list_all_rejects_a_cursor_in_extra_query():
    with pytest.raises(ValueError, match="_cursor is managed by list_all"):
        client().leads.list_all(agency_uid="a1", extra_query={"_cursor": "x"})


def test_list_all_stops_on_a_repeated_cursor(httpx_mock: HTTPXMock):
    httpx_mock.add_response(json={"leads": [{"uid": "1"}], "_paging": {"_nextCursor": "c1"}})
    httpx_mock.add_response(json={"leads": [{"uid": "2"}], "_paging": {"_nextCursor": "c2"}})
    httpx_mock.add_response(json={"leads": [{"uid": "3"}], "_paging": {"_nextCursor": "c1"}})
    with pytest.raises(UnexpectedResponseError, match="cursor it had already returned"):
        client().leads.list_all(agency_uid="a1")
    assert len(httpx_mock.get_requests()) == 3



# --- request origin -------------------------------------------------------------------

@pytest.mark.parametrize("url", ["https://evil.example/steal", "https://api.test:8443/api/v3.3/leads",
                                 "http://api.test/api/v3.3/leads", "https://api.test.evil.example/api"])
def test_requests_outside_the_configured_origin_are_never_sent(httpx_mock: HTTPXMock, url):
    """Credentials are attached to every request, so the final URL must stay on base_url's origin."""
    with pytest.raises(APIConfigurationError, match="outside the configured API origin"):
        client().agencies._request("GET", url)
    assert httpx_mock.get_requests() == []


@pytest.mark.asyncio
async def test_async_requests_outside_the_configured_origin_are_never_sent(httpx_mock: HTTPXMock):
    settings = Settings(api_key="k", base_url=BASE, allow_custom_base_url=True, max_retries=0)
    async with AsyncClient(settings=settings) as async_client:
        with pytest.raises(APIConfigurationError):
            await async_client.agencies._arequest("GET", "https://evil.example/steal")
    assert httpx_mock.get_requests() == []


def test_requests_keep_a_base_url_path_prefix(httpx_mock: HTTPXMock):
    settings = Settings(api_key="k", base_url="https://proxy.test/hostfully", allow_custom_base_url=True,
                        max_retries=0)
    httpx_mock.add_response(json={"agencies": []})
    Client(settings=settings).agencies.list()
    assert httpx_mock.get_request().url.path == "/hostfully/api/v3.3/agencies"



@pytest.mark.parametrize("status", [200, 204])
def test_empty_list_responses_are_empty_pages(httpx_mock: HTTPXMock, status):
    httpx_mock.add_response(status_code=status, content=b"", is_reusable=True)
    c = client()
    page = c.leads.list(agency_uid="a1")
    assert len(page.data) == 0 and not page.pagination.has_next_page
    assert c.leads.list_all(agency_uid="a1") == []


@pytest.mark.asyncio
async def test_async_empty_list_responses_are_empty_pages(httpx_mock: HTTPXMock):
    httpx_mock.add_response(status_code=204, is_reusable=True)
    settings = Settings(api_key="k", base_url=BASE, allow_custom_base_url=True, max_retries=0)
    async with AsyncClient(settings=settings) as async_client:
        assert len((await async_client.leads.alist(agency_uid="a1")).data) == 0
        assert await async_client.leads.alist_all(agency_uid="a1") == []



def test_default_error_message_uses_the_standard_reason_phrase(httpx_mock: HTTPXMock):
    """The server's status-line reason phrase is upstream text and is not repeated."""
    httpx_mock.add_callback(lambda request: httpx.Response(
        404, request=request, extensions={"reason_phrase": b"Guest jane@example.com missing"}))
    httpx_mock.add_response(status_code=499)  # no standard phrase
    with pytest.raises(InvalidRequestError) as info:
        client().leads.get("l1")
    assert info.value.message == "HTTP 404 Not Found"
    assert "jane" not in str(info.value)
    with pytest.raises(InvalidRequestError) as info:
        client().leads.get("l1")
    assert info.value.message == "HTTP 499"
