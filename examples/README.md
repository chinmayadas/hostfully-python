# Examples

Runnable scripts for common tasks. Each one reads its inputs from environment
variables and talks to the real API, so point them at the sandbox:

```bash
export HOSTFULLY_API_KEY="your-sandbox-key"
export HOSTFULLY_SANDBOX_MODE=true
```

| Script | What it does | Variables |
| --- | --- | --- |
| `list_properties.py` | Page through an agency's properties, then fetch them all with `list_all` | `AGENCY_UID` |
| `get_property.py` | One property with its descriptions and amenities | `PROPERTY_UID` |
| `create_property.py` | Create a property and an amenity, then delete both | `AGENCY_UID` |
| `manage_leads.py` | Create a booking, read it, update the guest, cancel it | `AGENCY_UID`, `PROPERTY_UID` |
| `messaging.py` | Read a lead's threads and messages; pass text as an argument to reply | `LEAD_UID` |
| `manage_webhooks.py` | Register a webhook, list webhooks, remove it | `AGENCY_UID`, `CALLBACK_URL` |
| `group_bookings.py` | List v3.3 group bookings and their rooms | `PROPERTY_UID` |
| `async_properties.py` | Fetch several properties concurrently with `AsyncClient` | `PROPERTY_UIDS` (comma-separated) |

`create_property.py`, `manage_leads.py` and `manage_webhooks.py` create data in
your account (the first and last clean up after themselves).

Every example is exercised by `tests/test_examples.py` against mocked API
responses built from the OpenAPI spec, so they stay in sync with the SDK.
