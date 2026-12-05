# Hostfully Python SDK

> **Unofficial.** This is a community-maintained client. It is not affiliated with, endorsed by, or supported by Hostfully. "Hostfully" is a trademark of its respective owner.

A typed, sync and async Python client for the [Hostfully Property Management Platform API](https://dev.hostfully.com/reference/getting-started), covering every documented endpoint of API **v3.1, v3.2 and v3.3** (and the deprecated v3.0).

The models and endpoints are generated from Hostfully's published OpenAPI definitions and checked against them by more than 1,300 tests, so the SDK sends exactly the requests the documentation describes.

---

## Features

* **Complete and spec-accurate.** Every operation in the Hostfully API reference, with the documented paths, parameters, request bodies and responses. Generated from the vendored specs in [`spec/`](https://github.com/chinmayadas/hostfully-python/tree/main/spec).
* **Version-aware.** Pick the API version your account uses; each version gets its own models and endpoints. A [deprecation policy](#api-versions-and-deprecation) warns you before a version goes away.
* **Sync and async.** Every method has an async twin (`get` / `aget`, `list` / `alist`, ...), powered by [httpx](https://www.python-httpx.org/).
* **Typed.** Pydantic v2 models with IDE completion. Fields use `snake_case` in Python and the API's `camelCase` names on the wire.
* **Forward compatible.** Fields and enum values the API adds later are kept, not rejected.
* **Pagination helpers.** `list_all()` follows cursors for you.
* **Retries and clear errors.** Transient failures are retried safely, and errors carry Hostfully's own message and error UID.

## Installation

Requires **Python 3.10+**.

```bash
pip install hostfully-python
```

For development:

```bash
pip install -e ".[test]"
```

## Quick start

```python
from hostfully import Client

with Client(api_key="YOUR_API_KEY") as client:          # API v3.3, production
    prop = client.properties.get("PROPERTY_UID")
    print(prop.name, prop.address.city)

    for lead in client.leads.list_all(property_uid=prop.uid, check_in_from="2025-06-01"):
        print(lead.uid, lead.status)
```

### Async

```python
import asyncio
from hostfully import AsyncClient

async def main():
    async with AsyncClient(api_key="YOUR_API_KEY") as client:
        props = await asyncio.gather(*(client.properties.aget(uid) for uid in ["UID_1", "UID_2"]))
        print([p.name for p in props])

asyncio.run(main())
```

More complete, runnable scripts are in [`examples/`](https://github.com/chinmayadas/hostfully-python/tree/main/examples).

## Configuration

Settings come from `HOSTFULLY_*` environment variables and can be overridden in code. A `.env` file is never read automatically; see [Using a `.env` file](#using-a-env-file).

| Setting           | Environment variable        | Default    | Description |
| ----------------- | --------------------------- | ---------- | ----------- |
| `api_key`         | `HOSTFULLY_API_KEY`         | *(none)*   | Agency API key (premium customers). |
| `access_token`    | `HOSTFULLY_ACCESS_TOKEN`    | *(none)*   | Partner OAuth access token. Takes precedence over `api_key`. |
| `api_version`     | `HOSTFULLY_API_VERSION`     | `v3.3`     | API version of your account: `v3.0` (deprecated), `v3.1`, `v3.2` or `v3.3`. |
| `sandbox_mode`    | `HOSTFULLY_SANDBOX_MODE`    | `False`    | Use the sandbox (`https://sandbox-api.hostfully.com`). |
| `base_url`        | `HOSTFULLY_BASE_URL`        | *(none)*   | Overrides the API host, e.g. for a proxy. Must use `https://` (plain `http://` only for localhost), without user info, query or fragment. Takes precedence over `sandbox_mode`. |
| `allow_custom_base_url` | `HOSTFULLY_ALLOW_CUSTOM_BASE_URL` | `False` | Required for a `base_url` that isn't a Hostfully host or localhost, since your credentials are sent there. |
| `raw_error_details` | `HOSTFULLY_RAW_ERROR_DETAILS` | `False` | Keep the raw response, body and full URL on errors (they may contain guest data). |
| `request_timeout` | `HOSTFULLY_REQUEST_TIMEOUT` | `30.0`     | Request timeout in seconds. |
| `max_retries`     | `HOSTFULLY_MAX_RETRIES`     | `3`        | Retries on transient failures (see [Retries](#retries-and-rate-limits)). `0` disables. |

```python
from hostfully import Client, Settings

client = Client(settings=Settings(api_key="...", api_version="v3.2", sandbox_mode=True))

# Or pass just the credentials; everything else comes from the environment.
client = Client(api_key="...")
```

### Using a `.env` file

The SDK doesn't read `.env` files on its own: an unexpected `.env` in your application's working directory could otherwise change where your credentials are sent. To use one, load it explicitly:

```python
from hostfully import Client, Settings

client = Client(settings=Settings(_env_file=".env"))
```

or load it into the environment yourself (for example with [python-dotenv](https://pypi.org/project/python-dotenv/)) before creating the client.

### Authentication

Hostfully supports two kinds of credentials:

* **Agency API key** (premium customers): `Client(api_key="...")`, sent in the `X-HOSTFULLY-APIKEY` header.
* **Partner OAuth access token** (partner integrations): `Client(access_token="...")`, sent as-is in the `Authorization` header. If both are configured, the access token is used, except that an `api_key` passed explicitly to `Client(...)` replaces an access token taken from the environment. Obtaining and refreshing the token through Hostfully's [partner OAuth flow](https://dev.hostfully.com/reference/authorizing-integration-as-a-customer) is up to your application. Pass the token in exactly the form Hostfully expects in that header.

## Usage

### Resources and methods

Each group of endpoints is an attribute of the client: `client.properties`, `client.leads`, `client.messages`, `client.group_bookings`, and so on. Method names follow the HTTP operation:

| Operation | Method |
| --- | --- |
| `GET /things` | `list(...)` (and `list_all(...)` when paginated) |
| `GET /things/{uid}` | `get(uid)` |
| `POST /things` | `create(payload)` |
| `PUT /things/{uid}` | `update(uid, payload)` |
| `PATCH /things/{uid}` | `patch(uid, payload)` |
| `DELETE /things/{uid}` | `delete(uid)` |
| `POST /things/{uid}/action` | `action(uid)`, e.g. `client.leads.cancel(uid)`, `client.jobs.mark_as_done(uid)` |

Path parameters are positional; query parameters are keyword arguments in `snake_case` (`agency_uid=`, `updated_since=`, `check_in_from=`). Pass any undocumented query parameter with `extra_query={...}`. Each method's docstring shows the underlying endpoint and operation ID from the Hostfully reference.

### Request bodies

Pass a model or a plain dict with the API's field names. Only the fields you set are sent:

```python
from hostfully.models import LeadApiV3_1CreationDto, LeadGuestInformationForCreationApiV3Dto

lead = client.leads.create(LeadApiV3_1CreationDto(
    agency_uid="AGENCY_UID",
    property_uid="PROPERTY_UID",
    status="BOOKED",
    check_in_local_date="2025-06-01",
    check_out_local_date="2025-06-05",
    guest_information=LeadGuestInformationForCreationApiV3Dto(email="ada@example.com", first_name="Ada"),
))

# Equivalent:
lead = client.leads.create({"agencyUid": "AGENCY_UID", "propertyUid": "PROPERTY_UID", "status": "BOOKED",
                            "checkInLocalDate": "2025-06-01", "checkOutLocalDate": "2025-06-05",
                            "guestInformation": {"email": "ada@example.com", "firstName": "Ada"}})
```

Type hints on the client's resources (`client.leads`, ...) describe the latest API version, v3.3. If your account uses an older version, use the models from `hostfully.models.v3_1` or `v3_2`, and the resource classes in `hostfully.resources.v3_x`, for accurate types.

Model names are the schema names from the Hostfully reference. `hostfully.models` exports the models of the latest version; version-specific models are in `hostfully.models.v3_1`, `v3_2` and `v3_3`.

### Pagination

List endpoints return an `APIListResponse` with `data`, `pagination` and `metadata`. Paginated endpoints also have `list_all`, which fetches every page:

```python
page = client.properties.list(agency_uid="AGENCY_UID", limit=100)
while True:
    for prop in page.data:
        print(prop.name)
    if not page.pagination.has_next_page:
        break
    page = client.properties.list(agency_uid="AGENCY_UID", limit=100, cursor=page.pagination.end_cursor)

# Or simply:
everything = client.properties.list_all(agency_uid="AGENCY_UID")
```

### New in v3.3: group bookings and order adjustments

```python
for group in client.group_bookings.list_all(property_uid="HOTEL_UID"):
    full = client.group_bookings.get(group.group_uid)
    for room in full.sub_leads or []:
        print(room.uid, room.unit_uid)

client.order_adjustments.create("ORDER_UID", {"name": "Late checkout", "amount": 25})
```

Hostfully lists group booking creation and cancellation (`group_bookings.create` / `cancel`) under its *Leads Test Endpoint* section.

### Error handling

All errors inherit from `HostfullyException` and carry the HTTP status (`status_code`), Hostfully's error code (`error_code`, e.g. `PRICING_RULE_NAME_REQUIRED`), its error UID (`error_uid`, quote it when contacting Hostfully support), the method and the URL without its query string. By default the message is written by the SDK, e.g. `HTTP 400 Bad Request (PRICING_RULE_NAME_REQUIRED)`.

Errors keep only these fields by default, because Hostfully's free-text messages and raw responses can echo request data such as guest details. For debugging, `Settings(raw_error_details=True)` also uses Hostfully's own message (`e.message`, `e.api_message`) and keeps the raw response (`e.response`, with credential headers replaced by `[redacted]`), the error body (`e.body`) and the full URL.

| Exception | When |
| --- | --- |
| `InvalidRequestError` | 4xx (bad request, not found, ...) |
| `AuthenticationError` | 401 (missing or invalid credentials) |
| `PermissionDeniedError` | 403: no access to the resource. Hostfully also returns this for UIDs that don't exist. Subclass of `AuthenticationError`. |
| `RateLimitError` | 429 |
| `ServerError` | 5xx |
| `APITimeoutError` | The request timed out |
| `UnexpectedResponseError` | A redirect, or a response that isn't the documented shape (`validation_errors` lists the failing fields, without their values) |
| `UnsupportedAPIVersionError` | Unknown or removed API version |

```python
from hostfully import Client, InvalidRequestError

try:
    client.properties.get("NO_SUCH_UID")
except InvalidRequestError as e:
    print(e.status_code, e.message, e.error_uid)
```

### Retries and rate limits

Transient failures are retried up to `max_retries` times with exponential backoff (0.5s, 1s, 2s, ... capped at 8s):

* **Connection failures** (the request never reached Hostfully) are retried for every HTTP method.
* **Other network errors and 5xx responses** are retried only for idempotent methods (`GET`, `HEAD`, `OPTIONS`, `PUT`, `DELETE`). A `POST` is never re-sent automatically, so a create call can't be duplicated.
* **HTTP 429** is not retried; it raises `RateLimitError`.

Hostfully allows 10,000 calls per hour per client. Watch the `x-ratelimit-remaining` response header if you make many calls.

`request_timeout` applies to each phase of a request (connect, read, write), not to the call as a whole, and retries add to the total. Responses are read fully into memory, and `list_all()` keeps every item; for very large collections, page through `list()` yourself. See [SECURITY.md](https://github.com/chinmayadas/hostfully-python/blob/main/SECURITY.md) for exactly what the SDK guarantees.

## API versions and deprecation

Hostfully accounts are locked to one API version; set `api_version` to match yours. Upgrading an account is a one-way migration ([guide](https://dev.hostfully.com/reference/version-migration-guide-for-api-v3x)), which the SDK exposes as `client.version.update(...)`, authenticated with your client credentials. Because it can't be undone, it only runs with `confirm=True` and is never retried; if it fails with a network error or a 5xx, check `client.version.get(...)` before trying again:

```python
client.version.get(authorization="CLIENT_ID:CLIENT_SECRET")
client.version.update("V3_3", authorization="CLIENT_ID:CLIENT_SECRET", confirm=True)
```

| Version | Status |
| --- | --- |
| v3.3 | Supported (default) |
| v3.2 | Supported |
| v3.1 | Supported |
| v3.0 | **Deprecated** |

The lifecycle of each version is defined in [`hostfully/versions.py`](https://github.com/chinmayadas/hostfully-python/blob/main/src/hostfully/versions.py):

* **Supported**: fully supported and covered by the compliance tests.
* **Deprecated**: still works, but Hostfully has deprecated it. Creating a client for it emits a `HostfullyDeprecationWarning`, shown by default. Deprecated versions are removed in the next major release of this SDK.
* **Removed**: selecting it raises `UnsupportedAPIVersionError`.

To silence the warning while you migrate:

```python
import warnings
from hostfully import HostfullyDeprecationWarning

warnings.filterwarnings("ignore", category=HostfullyDeprecationWarning)
```

## How the SDK is built

```
spec/hostfully-v3.x.json        OpenAPI definitions, fetched from dev.hostfully.com
tools/fetch_specs.py            refreshes spec/
tools/generate.py               generates the code below from spec/
src/hostfully/models/v3_x.py    generated: one Pydantic model per schema
src/hostfully/resources/v3_x.py generated: one resource class per endpoint group
src/hostfully/                  hand-written: client, auth, config, versions, transport, errors
```

To pick up changes in Hostfully's documentation:

```bash
python tools/fetch_specs.py
```

```bash
python tools/generate.py
```

```bash
pytest
```

Never edit the generated files by hand; change the generator (naming rules live at the top of `tools/generate.py`). CI fails if the generated code doesn't match the specs.

To add a new API version: add it to `VERSIONS` in `tools/fetch_specs.py` and `tools/generate.py`, register it in `hostfully/versions.py`, then fetch, generate and test. To deprecate or remove one, change its status in `hostfully/versions.py`.

### Live sandbox tests

`tests/live/` checks the SDK against the real Hostfully sandbox. It is skipped
unless you opt in, and only runs in sandbox mode, without a `base_url` override, against the sandbox host. Put your sandbox
credentials in a gitignored `.env` file at the repository root:

```
HOSTFULLY_API_KEY=your-sandbox-key
HOSTFULLY_SANDBOX_MODE=true
HOSTFULLY_API_VERSION=v3.3
```

```bash
HOSTFULLY_LIVE=1 pytest tests/live -v -rP
```

`tests/live/test_sandbox.py` is a quick, read-only smoke test. Add
`HOSTFULLY_LIVE_WRITE=1` to also run `tests/live/test_sandbox_lifecycle.py`,
which walks the whole API step by step: it creates a test property and
exercises everything attached to it, runs bookings through each lead workflow,
creates agency-level objects, and deletes everything it created at the end.
`HOSTFULLY_LIVE_MODIFY_EXISTING=1` adds no-op updates of existing employees,
owners and rate multipliers. The API version migration is never called.

At the end, a coverage report lists which operations succeeded, which the API
rejected, and which were not called, with the reason. Fields the API returns
that the spec doesn't document are printed as "not in spec".

## Contributing

Issues and pull requests are welcome. See [CONTRIBUTING.md](https://github.com/chinmayadas/hostfully-python/blob/main/CONTRIBUTING.md) for the development setup and checks, and please follow the [code of conduct](https://github.com/chinmayadas/hostfully-python/blob/main/CODE_OF_CONDUCT.md). Report security problems privately as described in [SECURITY.md](https://github.com/chinmayadas/hostfully-python/blob/main/SECURITY.md).

## License

MIT. See [LICENSE](https://github.com/chinmayadas/hostfully-python/blob/main/LICENSE). The vendored OpenAPI definitions in `spec/` are Hostfully's, published under the Apache 2.0 license.
