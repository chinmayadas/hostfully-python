# Security policy

## Supported versions

| Version | Supported |
| ------- | --------- |
| 2.x     | Yes       |
| 1.x     | No        |

## Reporting a vulnerability

Please **do not open a public issue** for security problems.

Report them privately through GitHub instead: open the repository's
**Security** tab and choose **Report a vulnerability**. Include:

- what the problem is and its impact,
- the affected version, and
- steps or code to reproduce it.

Never include real API keys, access tokens or guest data in a report; use
placeholders or sandbox values.

The maintainer aims to acknowledge reports within 7 days and will keep you
updated until the issue is resolved. Please give us a reasonable chance to
release a fix before disclosing the problem publicly.

## Scope

This policy covers the code in this repository: the `hostfully` Python
package, its code generator and its tests. Problems with the Hostfully API
itself should be reported to Hostfully at api@hostfully.com.

## What the SDK guarantees

These are tested in `tests/`; anything not listed here is not promised.

- **Destination.** Credentials are only sent to the configured `base_url`:
  `https://` only (plain `http://` only for localhost), no user info, query
  or fragment, and a host other than Hostfully's or localhost only with
  `allow_custom_base_url=True`. This is checked when settings are created or
  assigned, and again when the client is built. Redirects are not followed.
- **Credentials.** Values containing control characters are rejected. They are
  stored as `SecretStr`, masked in `repr`, only unwrapped when the request
  header is set, and the auth objects can't be pickled. A `.env` file is never
  read unless you ask for it explicitly.
- **Errors.** By default an error keeps only its status, an SDK-written
  message, Hostfully's error code and UID (only if they look like a code and
  an ID), the HTTP method, and the URL without its query string. Hostfully's
  free-text message is only used with `raw_error_details=True`.
  Network errors don't chain the underlying httpx error or its request.
  Validation errors name the failing fields without their values. With
  `raw_error_details=True` the raw response and body are kept too (their
  credential headers replaced with `[redacted]`).
- **Requests.** Every request is built and checked before it is sent: its
  scheme, host, port and path prefix must match `base_url`, so credentials
  can't reach another origin. Path parameters are URL-encoded and `.`/`..`
  are rejected; query parameters are encoded by httpx.
- **Irreversible operations.** The API version migration only runs with
  `confirm=True` and is never retried.
- **Generated code.** The code generator escapes all spec text and refuses
  names that aren't plain identifiers and operation paths that aren't
  relative `/api/...` templates; the spec fetcher only downloads from
  `https://dev.hostfully.com` and verifies what it merges.

## Known limitations

- Timeouts (`request_timeout`) apply to each phase of a request (connect,
  read, write), not to the request as a whole, and retries add to the total.
- Response bodies are read fully into memory; there is no size limit, and
  `list_all()` holds every item in memory.
- Credentials are only as safe as the environment the SDK runs in: settings
  objects can be pickled (the secrets with them), and a debugger or a custom
  httpx event hook can see request headers.
