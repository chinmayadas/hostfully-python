"""
Spec compliance tests.

For every operation documented in spec/hostfully-v3.x.json, for every API
version, these tests call the SDK method that implements it and check that:

* the SDK covers the operation (and implements nothing undocumented),
* the request uses the documented HTTP method, path, query parameter names and
  header parameters,
* request bodies are serialized with the documented field names, and the
  request models enforce the documented required fields,
* the documented response is parsed into the documented model without losing
  any field, for both the sync and the async method,
* cursor-paginated operations follow ``_paging._nextCursor`` in ``list_all``.

Sample requests and responses are built from the spec (see spec_samples.py).
"""
import asyncio
import importlib.util
import inspect
import warnings
from typing import Any, Dict, List, Tuple
from urllib.parse import quote

import httpx
import pytest
from pydantic import BaseModel, ValidationError
from pytest_httpx import HTTPXMock

from . import spec_samples as ss
from hostfully import AsyncClient, Client, Settings
from hostfully.models.common import APIListResponse
from hostfully.versions import VERSIONS, get_api_version

_spec = importlib.util.spec_from_file_location("generate", ss.ROOT / "tools" / "generate.py")
generate = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(generate)

BASE_URL = "https://api.test"
SUPPORTED = [v for v in ss.spec_versions() if v in VERSIONS]


def modules(version: str):
    module = version.replace(".", "_")
    return (importlib.import_module(f"hostfully.models.{module}"),
            importlib.import_module(f"hostfully.resources.{module}"))


def settings(version: str) -> Settings:
    return Settings(api_key="test-key", api_version=version, base_url=BASE_URL, allow_custom_base_url=True,
                    max_retries=0)


def make_client(version: str, cls=Client):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # v3.0 is deprecated
        return cls(settings=settings(version))


def all_operations() -> List[Tuple[str, str, str, Dict[str, Any]]]:
    return [(v, method, path, op) for v in SUPPORTED for method, path, op in ss.operations(v)]


OPERATIONS = all_operations()
OPERATION_IDS = [f"{v}-{m}-{p}" for v, m, p, _ in OPERATIONS]


def call_kwargs(fn, kwargs):
    """Irreversible operations need confirm=True; everything else is called as built."""
    return {**kwargs, "confirm": True} if "confirm" in inspect.signature(fn).parameters else kwargs


def sdk_operation(version: str, method: str, path: str):
    _, resources = modules(version)
    matches = [o for o in resources.OPERATIONS if o.http_method == method and o.path == path]
    assert len(matches) == 1, f"{version}: {method} {path} is not implemented by the SDK"
    return matches[0]


# --- coverage -------------------------------------------------------------------

@pytest.mark.parametrize("version", SUPPORTED)
def test_every_documented_operation_is_implemented_and_nothing_else(version):
    _, resources = modules(version)
    documented = {(m, p) for m, p, _ in ss.operations(version)}
    implemented = {(o.http_method, o.path) for o in resources.OPERATIONS}
    assert implemented == documented


@pytest.mark.parametrize("version", SUPPORTED)
def test_every_operation_has_sync_and_async_methods(version):
    client = make_client(version)
    for op in modules(version)[1].OPERATIONS:
        resource = getattr(client, op.resource)
        assert callable(getattr(resource, op.method)), op
        assert asyncio.iscoroutinefunction(getattr(resource, "a" + op.method)), op
        if op.paginated:
            assert callable(getattr(resource, op.method + "_all")), op


@pytest.mark.parametrize("version", SUPPORTED)
def test_paths_use_the_registered_version_prefix(version):
    prefix = "/" + get_api_version(version, warn=False).path_prefix + "/"
    for _, path, _ in ss.operations(version):
        assert path.startswith(prefix) or path.startswith("/api/version"), path


# --- models ---------------------------------------------------------------------

@pytest.mark.parametrize("version", SUPPORTED)
def test_every_schema_has_a_model_with_every_documented_field(version):
    models, _ = modules(version)
    for name, schema in ss.load_spec(version)["components"]["schemas"].items():
        model = getattr(models, generate.class_name(name), None)
        assert model is not None, f"{version}: no model for schema {name}"
        aliases = {f.alias or n for n, f in model.model_fields.items()}
        assert aliases == set(schema.get("properties") or {}), f"{version}: {name}"


@pytest.mark.parametrize("version", SUPPORTED)
def test_request_models_enforce_documented_required_fields(version):
    """Request-only models enforce `required`; models shared with responses stay lenient."""
    models, _ = modules(version)
    spec = ss.load_spec(version)
    strict = generate.strict_schemas(spec)
    for name in generate.request_schemas(spec) - strict:
        model = getattr(models, generate.class_name(name))
        assert not any(f.is_required() for f in model.model_fields.values()), f"{version}: {name}"
        model()
    for name in strict:
        schema = spec["components"]["schemas"][name]
        model = getattr(models, generate.class_name(name))
        required = {(f.alias or n) for n, f in model.model_fields.items() if f.is_required()}
        assert required == set(schema.get("required", [])), f"{version}: {name}"
        if required:
            with pytest.raises(ValidationError):
                model()
        # A payload with exactly the required fields is valid.
        model.model_validate(ss.sample(version, schema, required_only=True))


# --- per-operation request/response checks ----------------------------------------

def build_call(version: str, method: str, path: str, op: Dict[str, Any], *, include_cursor: bool = True):
    """Returns (args, kwargs, expected path, expected query, expected headers, body info)."""
    args: List[Any] = []
    kwargs: Dict[str, Any] = {}
    expected_path = path
    params = op.get("parameters", [])
    declared_path = [p for p in params if p["in"] == "path"]
    names = [p["name"] for p in declared_path] + [n for n in ss.path_param_names(path)
                                                  if n not in {p["name"] for p in declared_path}]
    for name in names:
        value = f"{name}-1"
        args.append(value)
        expected_path = expected_path.replace("{" + name + "}", quote(value, safe=""))

    body = op.get("requestBody")
    body_info = None
    if body:
        body_schema = next(iter(body["content"].values())).get("schema", {})
        body_info = body_schema
        args.append(None)  # placeholder, filled per test

    expected_query: Dict[str, List[str]] = {}
    for p in params:
        if p["in"] != "query" or (p["name"] == "_cursor" and not include_cursor):
            continue
        python_value, wire = ss.query_sample(p.get("schema", {}))
        kwargs[generate.param_name(p["name"])] = python_value
        expected_query[p["name"]] = wire

    expected_headers = {}
    for p in params:
        if p["in"] == "header":
            kwargs[generate.param_name(p["name"])] = "client-id:client-secret"
            expected_headers[p["name"]] = "client-id:client-secret"
    return args, kwargs, expected_path, expected_query, expected_headers, body_info


def response_kind(version: str, response_schema):
    """(kind, key, model schema name) of the documented success response."""
    if response_schema is None:
        return "none", None, None
    if "$ref" not in response_schema:
        return "raw", None, None
    wrapper_name = ss.ref_name(response_schema)
    wrapper = ss.schema(version, response_schema)
    props = {k: v for k, v in (wrapper.get("properties") or {}).items() if not k.startswith("_")}
    if len(props) == 1:
        key, prop = next(iter(props.items()))
        if prop.get("type") == "array":
            return "list", key, ss.ref_name(prop.get("items", {}))
        if "$ref" in prop:
            return "unwrap", key, ss.ref_name(prop)
    return "model", None, wrapper_name


def body_payloads(version: str, body_schema: Dict[str, Any]):
    """(model-or-dict payload, expected JSON) using every documented field."""
    models, _ = modules(version)
    full = ss.sample(version, body_schema)
    if "$ref" in body_schema:
        model = getattr(models, generate.class_name(ss.ref_name(body_schema)))
        return model.model_validate(full), full
    if body_schema.get("type") == "array" and "$ref" in body_schema.get("items", {}):
        model = getattr(models, generate.class_name(ss.ref_name(body_schema["items"])))
        return [model.model_validate(item) for item in full], full
    return full, full


def response_body(version: str, response_schema, kind: str):
    if kind == "none":
        return None
    if kind == "raw":
        return {"anything": {"goes": [1, 2]}}
    body = ss.sample(version, response_schema)
    return body


def check_parsed(version: str, result: Any, kind: str, key, model_name, body) -> None:
    models, _ = modules(version)
    if kind == "none":
        assert result is None
        return
    if kind == "raw":
        assert result == body
        return
    if kind == "list":
        assert isinstance(result, APIListResponse)
        items = body[key]
        assert len(result.data) == len(items)
        expected_items = items
        actual = [i.model_dump(mode="json", by_alias=True, exclude_unset=True) if isinstance(i, BaseModel) else i
                  for i in result.data]
        assert actual == expected_items
        if model_name:
            assert all(isinstance(i, getattr(models, generate.class_name(model_name))) for i in result.data)
        return
    expected = body[key] if kind == "unwrap" else body
    assert isinstance(result, getattr(models, generate.class_name(model_name)))
    assert result.model_dump(mode="json", by_alias=True, exclude_unset=True) == expected


def check_request(request: httpx.Request, method: str, expected_path: str, expected_query, expected_headers,
                  expected_body) -> None:
    assert request.method == method
    assert request.url.raw_path.decode().split("?")[0] == expected_path
    sent: Dict[str, List[str]] = {}
    for name, value in request.url.params.multi_items():
        sent.setdefault(name, []).append(value)
    assert sent == expected_query
    for name, value in expected_headers.items():
        assert request.headers[name] == value
    if expected_body is None:
        assert request.content == b""
    else:
        import json
        assert json.loads(request.content) == expected_body


@pytest.mark.parametrize("version, method, path, op", OPERATIONS, ids=OPERATION_IDS)
def test_operation_sync(version, method, path, op, httpx_mock: HTTPXMock):
    sdk_op = sdk_operation(version, method, path)
    status, response_schema = ss.success_response(op)
    kind, key, model_name = response_kind(version, response_schema)
    body = response_body(version, response_schema, kind)
    httpx_mock.add_response(status_code=status if body is not None else 204, json=body)

    args, kwargs, expected_path, expected_query, expected_headers, body_schema = build_call(version, method, path, op)
    expected_body = None
    if body_schema is not None:
        payload, expected_body = body_payloads(version, body_schema)
        args[-1] = payload

    client = make_client(version)
    fn = getattr(getattr(client, sdk_op.resource), sdk_op.method)
    result = fn(*args, **call_kwargs(fn, kwargs))

    check_request(httpx_mock.get_request(), method, expected_path, expected_query, expected_headers, expected_body)
    check_parsed(version, result, kind, key, model_name, body)


@pytest.mark.parametrize("version, method, path, op", OPERATIONS, ids=OPERATION_IDS)
@pytest.mark.asyncio
async def test_operation_async(version, method, path, op, httpx_mock: HTTPXMock):
    """The async method sends the same request; bodies are passed as plain dicts with only required fields."""
    sdk_op = sdk_operation(version, method, path)
    status, response_schema = ss.success_response(op)
    kind, key, model_name = response_kind(version, response_schema)
    body = response_body(version, response_schema, kind)
    httpx_mock.add_response(status_code=status if body is not None else 204, json=body)

    args, kwargs, expected_path, expected_query, expected_headers, body_schema = build_call(version, method, path, op)
    expected_body = None
    if body_schema is not None:
        expected_body = ss.sample(version, body_schema, required_only=True)
        args[-1] = expected_body

    async with make_client(version, AsyncClient) as client:
        fn = getattr(getattr(client, sdk_op.resource), "a" + sdk_op.method)
        result = await fn(*args, **call_kwargs(fn, kwargs))

    check_request(httpx_mock.get_request(), method, expected_path, expected_query, expected_headers, expected_body)
    check_parsed(version, result, kind, key, model_name, body)


PAGINATED = [(v, m, p, op) for v, m, p, op in OPERATIONS
             if any(prm["name"] == "_cursor" for prm in op.get("parameters", []))]


@pytest.mark.parametrize("version, method, path, op", PAGINATED,
                         ids=[f"{v}-{m}-{p}" for v, m, p, _ in PAGINATED])
def test_paginated_list_all_follows_cursor(version, method, path, op, httpx_mock: HTTPXMock):
    sdk_op = sdk_operation(version, method, path)
    assert sdk_op.paginated
    _, response_schema = ss.success_response(op)
    kind, key, _ = response_kind(version, response_schema)
    assert kind == "list"
    page = ss.sample(version, response_schema)
    httpx_mock.add_response(json={**page, "_paging": {"_limit": 1, "_nextCursor": "cursor-2"}})
    httpx_mock.add_response(json={**page, "_paging": {"_limit": 1}})

    args, kwargs, *_ = build_call(version, method, path, op, include_cursor=False)
    client = make_client(version)
    items = getattr(getattr(client, sdk_op.resource), sdk_op.method + "_all")(*args, **kwargs)

    first, second = httpx_mock.get_requests()
    assert "_cursor" not in first.url.params
    assert second.url.params["_cursor"] == "cursor-2"
    assert len(items) == 2 * len(page[key])
