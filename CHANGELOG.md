# Changelog

All notable changes to this project are documented here. The project follows
[Semantic Versioning](https://semver.org/).

## 2.0.0

A rewrite of the SDK around Hostfully's published OpenAPI definitions.

### Added

- **Hostfully API v3.3**, now the default version: group bookings
  (`client.group_bookings`) and order adjustments (`client.order_adjustments`).
- **Every documented endpoint** of API v3.0-v3.3, generated from the vendored
  specs in `spec/` by `tools/generate.py`. Previously missing endpoints include
  all lead actions (`cancel`, `put_on_hold`, `mark_as_booked`, ...), job
  actions, multi-unit properties, unit types, units, threads, promo codes,
  direct booking site settings, photos, reviews statistics and bulk endpoints.
- **API version registry and deprecation policy** (`hostfully.versions`).
  Deprecated versions emit `HostfullyDeprecationWarning`; removed or unknown
  versions raise `UnsupportedAPIVersionError`.
- **Partner OAuth access tokens**: `Client(access_token=...)` /
  `HOSTFULLY_ACCESS_TOKEN`.
- `base_url` setting (`HOSTFULLY_BASE_URL`) to override the API host.
- `list_all()` / `alist_all()` on every cursor-paginated endpoint.
- `extra_query=` on every method, for query parameters not in the spec.
- `property_pricing_rules.get()` (v3.3) lists the `sort` values Hostfully
  support confirmed but the spec leaves open: `NAME` and `TYPE`. `sort`
  must always be sent with `sort_direction` (`ASC` or `DESC`).
- Errors expose Hostfully's `apiErrorMessage`, the error `error_uid` and
  `status_code`. HTTP 403 raises `PermissionDeniedError`, a subclass of
  `AuthenticationError`.
- `Model.to_api()` serializes a model exactly as it is sent to the API.
- Spec compliance tests for every operation of every version, and tests that
  run every example against a spec-based mock.

### Changed

- **Breaking:** models and resources are generated per API version. Model
  classes use the Hostfully schema names (e.g. `LeadApiV3_1CreationDto`) and
  live in `hostfully.models.v3_x`; `hostfully.models` exports the latest
  version. The hand-written modules such as `hostfully.models.property` and
  `hostfully.endpoints.*` are gone.
- **Breaking:** some method names and signatures changed to match the API:
  path parameters are positional, query parameters are `snake_case` keyword
  arguments (`cursor` and `limit` for `_cursor` and `_limit`), and resources
  that never existed in the API (e.g. `client.rules`, `client.calendar`,
  `client.pricing_periods_bulk`) were removed. See the README for the naming rules.
- **Breaking:** the default API version is now v3.3.
- The sandbox host is now `https://sandbox-api.hostfully.com`, as documented.
- v3.0 requests use `/api/v3/`, the prefix Hostfully actually serves.
- The `/api/version` endpoints (`client.version`) are called without a
  version prefix and take the `Authorization` header they require.
- Response fields and enum values the API adds later are kept instead of
  causing validation errors.
- Guest `preferredLocale` fields are strings, as the API sends them; the spec
  wrongly documents them as `java.util.Locale` objects.

### Removed

- Support for Python 3.8 and 3.9, which have reached end of life. Python 3.10+ is required.

### Security

- A `.env` file is no longer read automatically from the working directory,
  where an unexpected file could redirect credentials. Load one explicitly
  with `Settings(_env_file=".env")`.
- `base_url` must use HTTPS (plain HTTP only for localhost) and may not
  contain user info, a query or a fragment. A host other than Hostfully's or
  localhost needs `allow_custom_base_url=True`. The destination is checked
  again when the client is built and whenever settings are assigned.
- Credentials containing control characters (such as line breaks) are
  rejected, credentials stay masked until the request header is set, and
  network errors no longer carry the original httpx error or request.
- Errors keep only safe fields by default: status, an SDK-written message,
  Hostfully's error code and UID (only when they look like a code and an ID),
  method, and the URL without its query string. `raw_error_details=True` uses
  Hostfully's own message and keeps the raw response and body for debugging. Validation errors no longer quote the
  response values they rejected.
- Responses that aren't the documented shape, and redirects, raise the new
  `UnexpectedResponseError` instead of returning `None`, an empty list or a
  raw `AttributeError`. An empty body is `None` for single-object calls
  (annotated `Optional[...]`) and an empty page for list calls.
- Every request is checked before it is sent: its scheme, host, port and
  path prefix must match `base_url`. The generator only accepts operation
  paths that are relative `/api/...` templates.
- Path parameters `.` and `..` are rejected (they would change the endpoint),
  documented query parameters win over `extra_query`, and `list_all` refuses a
  `_cursor` in `extra_query` and stops if the API repeats a cursor.
- The API version migration (`version.update`) only runs with
  `confirm=True` and is never retried, since it cannot be undone.
- Configuration errors raise `APIConfigurationError` without repeating the
  rejected value. An explicit `api_key` replaces an access token from the
  environment.
- Errors no longer keep credentials: the API key and `Authorization` headers
  of the request stored on an exception are replaced with `[redacted]`.

### Known issues

- The default sandbox host is `sandbox-api.hostfully.com` for every API
  version. Hostfully's v3.0 and v3.1 reference names `sandbox.hostfully.com`;
  both hosts answer, but which one v3.0/v3.1 accounts should use is not yet
  confirmed. Set `base_url="https://sandbox.hostfully.com"` if needed.
- Updating property pricing rules (`PUT /property-pricing-rules`) fails with
  "Pricing rule name is required" whatever the payload. Hostfully support
  has confirmed this as a bug and escalated it to their development team.
- Getting property pricing rules returns `ruleType: null` for length-of-stay
  and short-stay-premium rules (Hostfully bug, ticket open).

### Deprecated

- Hostfully API **v3.0**. It still works but warns; support will be removed
  in the next major release.

## 1.x

Hand-written client for API v3.0-v3.2.
