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

## How the SDK handles credentials

- Credentials are only sent over HTTPS (`base_url` must use `https://`;
  plain `http://` is accepted only for localhost).
- A `.env` file is never read unless you ask for it explicitly.
- API keys and access tokens are masked in settings, are never logged, and
  are redacted from the request kept on errors.
