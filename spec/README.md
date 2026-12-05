# Hostfully OpenAPI definitions

These files are the OpenAPI definitions of the Hostfully Property Management
Platform API, one per API version, merged from the per-endpoint definitions that
Hostfully publishes at <https://dev.hostfully.com> (declared there under the
Apache 2.0 license).

They are the source of truth for the generated code in
`src/hostfully/models/v3_x.py` and `src/hostfully/resources/v3_x.py`.

Refresh them with:

```bash
python tools/fetch_specs.py
```

then regenerate the SDK with `python tools/generate.py`. CI runs
`python tools/generate.py --check` to make sure the generated code matches the
specs.
