# Hostfully Python SDK

> **Unofficial.** This is a community-maintained client. It is not affiliated with, endorsed by, or supported by Hostfully. "Hostfully" is a trademark of its respective owner.

A modern, scalable, and version-aware Python SDK for the Hostfully Property Management Platform (PMP) API.

This library provides a robust and developer-friendly interface for interacting with all core functionalities of the Hostfully API. It is designed from the ground up to handle the specific nuances of Hostfully's versioning system, offering both synchronous and asynchronous clients out of the box.

---

## Key Features

* **Hybrid Versioning Architecture**
  Intelligently handles Hostfully's incremental API versions (v3.0, v3.1, v3.2) without code duplication, ensuring long-term maintainability.

* **Sync & Async Ready**
  Powered by httpx, the SDK provides both a standard synchronous `Client` for traditional applications and an `AsyncClient` for modern, high-performance asyncio projects.

* **Type-Safe & IDE-Friendly**
  Leverages Pydantic for rigorous data validation and serialization. You get rich, type-hinted objects back from the API, enabling auto-completion and static analysis in your IDE.

* **Automated Pagination Handling**
  Features a standardized `APIListResponse` wrapper that simplifies iterating through paginated results.

* **Robust Error Handling**
  A comprehensive hierarchy of custom exceptions allows for precise and predictable error handling.

* **Configuration Flexibility**
  Easily configure the client via environment variables or direct instantiation for maximum flexibility.

---

## Installation

This package requires **Python 3.9 or higher**.

### For Production / General Use

To use the SDK in a project, install it directly from PyPI:

```bash
pip install hostfully-python
```

### For Development

1. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```
2. Install the SDK in editable mode (with test dependencies):

   ```bash
   pip install -e '.[test]'
   ```

---

## Configuration

The SDK is configured primarily through environment variables, but these can be easily overridden in your code.

| Parameter         | Environment Variable        | Default      | Description                                           |
| ----------------- | --------------------------- | ------------ | ----------------------------------------------------- |
| `api_key`         | `HOSTFULLY_API_KEY`         | **Required** | Your Hostfully Agency API Key.                        |
| `api_version`     | `HOSTFULLY_API_VERSION`     | `v3.2`       | The target API version (`v3.0`, `v3.1`, `v3.2`).      |
| `sandbox_mode`    | `HOSTFULLY_SANDBOX_MODE`    | `False`      | Set to `True` to use the sandbox environment.         |
| `base_url`        | `HOSTFULLY_BASE_URL`        | *(none)*     | Overrides the API host, e.g. for a proxy. Takes precedence over `sandbox_mode`. |
| `request_timeout` | `HOSTFULLY_REQUEST_TIMEOUT` | `30.0`       | Default timeout in seconds for API requests.          |
| `max_retries`     | `HOSTFULLY_MAX_RETRIES`     | `3`          | Retries on transient failures (see [Retries](#retries-and-rate-limiting)). `0` disables. |

### Step 1: Set API Key

You must set your Hostfully API key.

* **macOS/Linux**:

  ```bash
  export HOSTFULLY_API_KEY="your_actual_api_key_here"
  ```
* **Windows (CMD)**:

  ```cmd
  set HOSTFULLY_API_KEY="your_actual_api_key_here"
  ```
* **Windows (PowerShell)**:

  ```powershell
  $env:HOSTFULLY_API_KEY="your_actual_api_key_here"
  ```

### Step 2: Set Environment (Sandbox vs. Production)

Set the `HOSTFULLY_SANDBOX_MODE` environment variable to true to use the sandbox URL.

* **macOS/Linux**:

  ```bash
  export HOSTFULLY_SANDBOX_MODE=true
  ```
* **Windows (CMD)**:

  ```cmd
  set HOSTFULLY_SANDBOX_MODE=true
  ```
* **Windows (PowerShell)**:

  ```powershell
  $env:HOSTFULLY_SANDBOX_MODE="true"
  ```

To use the production URL (default), unset the variable or set it to `false`.

---

### Configuration Override (Example)

You can override any environment settings by passing a configuration object directly to the client.

```python
from hostfully import Client
from hostfully.config import Settings

custom_settings = Settings(
    api_key="explicit_api_key_here",
    sandbox_mode=True,
    request_timeout=45.0
)

client = Client(settings=custom_settings)
```

You can also pass just the API key. Every other option still comes from your environment (production by default):

```python
client = Client(api_key="explicit_api_key_here")
```

Both clients can be used as context managers so the connection pool is closed for you:

```python
with Client() as client:
    ...
```

---

## Usage Examples

### Synchronous Client

Ideal for standard Python scripts, Django/Flask apps, and general-purpose use.

```python
import pprint
from hostfully import Client
from hostfully.exceptions import InvalidRequestError, HostfullyException

try:
    client = Client()
    property_uid = "PROPERTY_UID_HERE"
    property_details = client.properties.get(uid=property_uid)

    print("✅ Successfully fetched property:")
    pprint.pprint(property_details.model_dump())

except InvalidRequestError as e:
    print(f"Error: Property not found or request was invalid.\n{e}")
except HostfullyException as e:
    print(f"An API error occurred: {e}")
```

---

### Asynchronous Client

Perfect for high-concurrency asyncio apps like FastAPI or aiohttp.

```python
import asyncio
import pprint
from hostfully import AsyncClient
from hostfully.exceptions import InvalidRequestError, HostfullyException

async def main():
    try:
        async with AsyncClient() as async_client:
            property_uid = "PROPERTY_UID_HERE"
            property_details = await async_client.properties.aget(uid=property_uid)

        print("✅ Successfully fetched property:")
        pprint.pprint(property_details.model_dump())

    except InvalidRequestError as e:
        print(f"Error: Property not found or request was invalid.\n{e}")
    except HostfullyException as e:
        print(f"An API error occurred: {e}")

if __name__ == "__main__":
    asyncio.run(main())
```

---

### Listing Objects & Handling Pagination

Fetch a complete list of all properties for an agency, auto-handling pagination:

```python
from hostfully import Client
from hostfully.exceptions import HostfullyException

def fetch_all_agency_properties(agency_uid: str):
    all_properties = []
    current_cursor = None
    client = Client()

    print(f"Fetching all properties for agency UID: {agency_uid}...")

    try:
        while True:
            print(f"Fetching page with cursor: {current_cursor or 'Initial'}")
            response = client.properties.list(
                agency_uid=agency_uid,
                starting_after=current_cursor
            )
            if response.data:
                all_properties.extend(response.data)
            if response.pagination.has_next_page:
                current_cursor = response.pagination.end_cursor
            else:
                break

        print(f"\n✅ Success! Total properties found: {len(all_properties)}")
        for prop in all_properties:
            print(f"  - {prop.name} (UID: {prop.uid})")

    except HostfullyException as e:
        print(f"\n❌ An API error occurred: {e}")

SAMPLE_AGENCY_UID = "AGENCY_UID_HERE"
fetch_all_agency_properties(agency_uid=SAMPLE_AGENCY_UID)
```

---

## Error Handling

The SDK raises specific exceptions for different error types. All inherit from `HostfullyException`.

```python
from hostfully import Client
from hostfully.exceptions import InvalidRequestError, AuthenticationError, RateLimitError

client = Client()

try:
    client.properties.get(uid="invalid-uid")
except InvalidRequestError as e:
    print(f"Bad Request: {e}")
except AuthenticationError:
    print("Authentication failed. Please check your API key.")
except RateLimitError:
    print("Rate limit exceeded. Please try again later.")
```

---

## Retries and Rate Limiting

Both clients retry transient failures up to `max_retries` times (default `3`) with exponential backoff (0.5s, 1s, 2s, … capped at 8s):

* **Connection failures** (the request never reached Hostfully) are retried for every HTTP method.
* **Other network errors and HTTP 5xx responses** are retried only for idempotent methods (`GET`, `HEAD`, `OPTIONS`, `PUT`, `DELETE`). A `POST` is never re-sent automatically, so a create call can't be duplicated.
* **HTTP 429** is not retried and raises `RateLimitError`. Back off and try again.

The Hostfully API is rate-limited to **10,000 calls per hour**.

---

## Architectural Deep Dive: The Hybrid Override Model

A core design challenge is the **stateful, incremental versioning** of Hostfully’s API.

### How It Works

1. **Canonical Baseline**
   `endpoints/` and `models/` directories contain the full implementation for the latest stable version (v3.2).

2. **Targeted Overrides**
   `overrides/` holds subfolders (`v3_1/`, `v3_0/`) with only files that differ from the baseline.

3. **Dynamic Loading**
   Initializing `Client(settings=Settings(api_key=..., api_version="v3.0"))` loads overrides if present; otherwise falls back to the baseline. Response models are resolved the same way.

4. **Unavailable Resources**
   An override module that exists but does not define the class marks that resource as absent from the version (for example, `dbs` on v3.0). Accessing it raises an `AttributeError` that names the API version.

This approach balances explicit version handling with maintainability.

---

## Development & Contributing

1. Clone the repo
2. Create and activate a virtual environment
3. Install in editable mode with tests:

   ```bash
   pip install -e ".[test]"
   ```
4. Run tests:

   ```bash
   pytest
   ```

Contributions welcome—open issues or PRs!

---

## License

Licensed under the MIT License. See the LICENSE file for details.
