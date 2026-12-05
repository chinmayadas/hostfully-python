"""
Runtime support for the generated resource classes.

The classes in ``hostfully.resources.v3_x`` are generated from the OpenAPI
definitions. Each method describes one operation (HTTP method, path, path and
query parameters, body, response shape) and delegates the HTTP work to
:class:`BaseResource`.
"""
import datetime as _dt
import enum
import re
from dataclasses import dataclass
from typing import Any, AsyncIterator, Dict, Iterator, List, Mapping, NamedTuple, Optional, Type
from urllib.parse import quote

import httpx
from pydantic import BaseModel, TypeAdapter, ValidationError

from .exceptions import (
    APITimeoutError,
    AuthenticationError,
    HostfullyException,
    InvalidRequestError,
    PermissionDeniedError,
    RateLimitError,
    ServerError,
)
from .models.common import APIListResponse


@dataclass(frozen=True)
class ResponseSpec:
    """How to turn an operation's JSON response into a Python value."""

    kind: str
    """``none`` (no body), ``raw`` (JSON as-is), ``model`` (the whole body),
    ``unwrap`` (the object under ``key``) or ``list`` (the array under ``key``)."""
    model: Any = None
    key: Optional[str] = None


_CONTROL_CHARACTERS = re.compile(r"[\x00-\x1f\x7f]")

NONE = ResponseSpec("none")
RAW = ResponseSpec("raw")


class Operation(NamedTuple):
    """Maps one OpenAPI operation to the SDK method that implements it."""

    operation_id: str
    http_method: str
    path: str
    resource: str
    method: str
    paginated: bool


def _encode_query_value(value: Any) -> Any:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (_dt.date, _dt.datetime)):
        return value.isoformat()
    if isinstance(value, enum.Enum):
        return value.value
    if isinstance(value, (list, tuple, set, frozenset)):
        return [_encode_query_value(v) for v in value]
    return value


def _encode_body(body: Any) -> Any:
    if isinstance(body, BaseModel):
        return body.model_dump(mode="json", by_alias=True, exclude_unset=True)
    if isinstance(body, (list, tuple)):
        return [_encode_body(item) for item in body]
    if isinstance(body, dict):
        return {key: _encode_body(value) for key, value in body.items()}
    if isinstance(body, (_dt.date, _dt.datetime)):
        return body.isoformat()
    return body


class BaseResource:
    """Base class of every generated resource class."""

    def __init__(self, client: Any, api_version: str):
        self._client = client
        self._api_version = api_version

    # --- request building -------------------------------------------------

    @staticmethod
    def _build(
        path: str,
        path_params: Optional[Mapping[str, Any]],
        query: Optional[Mapping[str, Any]],
        body: Any,
        headers: Optional[Mapping[str, Any]],
        extra_query: Optional[Mapping[str, Any]],
    ) -> Dict[str, Any]:
        for name, value in (path_params or {}).items():
            path = path.replace("{" + name + "}", quote(str(value), safe=""))
        params = {k: _encode_query_value(v) for k, v in {**(query or {}), **(extra_query or {})}.items()
                  if v is not None}
        request: Dict[str, Any] = {"url": path}
        if params:
            request["params"] = params
        if body is not None:
            request["json"] = _encode_body(body)
        if headers:
            request["headers"] = {}
            for name, value in headers.items():
                if value is None:
                    continue
                if _CONTROL_CHARACTERS.search(str(value)):
                    raise ValueError(f"The {name} header contains control characters (such as a line break)")
                request["headers"][name] = str(value)
        return request

    # --- response handling ------------------------------------------------

    @staticmethod
    def _parse(response: httpx.Response, spec: ResponseSpec) -> Any:
        if spec.kind == "none" or response.status_code == 204 or not response.content:
            return None
        data = response.json()
        if spec.kind == "raw":
            return data
        if spec.kind == "model":
            return TypeAdapter(spec.model).validate_python(data)
        if spec.kind == "unwrap":
            value = data.get(spec.key) if isinstance(data, dict) else None
            return None if value is None else TypeAdapter(spec.model).validate_python(value)
        if spec.kind == "list":
            items = data.get(spec.key) if isinstance(data, dict) else data
            paging = (data.get("_paging") or {}) if isinstance(data, dict) else {}
            next_cursor = paging.get("_nextCursor")
            page = {
                "data": items or [],
                "pagination": {
                    "has_next_page": bool(next_cursor),
                    "end_cursor": next_cursor,
                    "limit": paging.get("_limit"),
                },
                "metadata": data.get("_metadata") if isinstance(data, dict) else None,
            }
            return TypeAdapter(APIListResponse[spec.model]).validate_python(page)
        raise ValueError(f"Unknown response kind: {spec.kind}")

    @staticmethod
    def _raise_for_status(response: httpx.Response, method: str) -> None:
        status = response.status_code
        if status < 400:
            return
        url = str(response.request.url)
        message = f"HTTP {status}"
        kwargs = {"http_method": method, "url": url, "response": response}
        if status == 401:
            raise AuthenticationError(message, **kwargs)
        if status == 403:
            raise PermissionDeniedError(message, **kwargs)
        if status == 429:
            raise RateLimitError(message, **kwargs)
        if status < 500:
            raise InvalidRequestError(message, **kwargs)
        raise ServerError(message, **kwargs)

    def _finish(self, response: httpx.Response, method: str, spec: ResponseSpec) -> Any:
        self._raise_for_status(response, method)
        try:
            return self._parse(response, spec)
        except (ValidationError, ValueError) as e:
            raise HostfullyException(
                f"Failed to parse API response: {e}", http_method=method, url=str(response.request.url)
            ) from e

    @staticmethod
    def _wrap_transport_error(e: httpx.HTTPError, method: str, url: str) -> HostfullyException:
        """
        A safe SDK error for a network failure. It keeps the failure type but not
        the httpx exception or its request (whose headers carry credentials), and
        it only repeats the underlying message for plain connection/timeout errors:
        protocol errors can quote header values.
        """
        if isinstance(e, httpx.TimeoutException):
            error: HostfullyException = APITimeoutError(http_method=method, url=url)
        elif isinstance(e, (httpx.ConnectError, httpx.ReadError, httpx.WriteError, httpx.CloseError)):
            error = HostfullyException(f"Network error ({type(e).__name__}): {e}", http_method=method, url=url)
        else:
            error = HostfullyException(f"Network error ({type(e).__name__})", http_method=method, url=url)
        error.error_type = type(e).__name__
        return error

    # --- public helpers used by generated code -----------------------------

    def _request(
        self,
        method: str,
        path: str,
        *,
        response: ResponseSpec = RAW,
        path_params: Optional[Mapping[str, Any]] = None,
        query: Optional[Mapping[str, Any]] = None,
        body: Any = None,
        headers: Optional[Mapping[str, Any]] = None,
        extra_query: Optional[Mapping[str, Any]] = None,
    ) -> Any:
        request = self._build(path, path_params, query, body, headers, extra_query)
        failure: Optional[HostfullyException] = None
        try:
            http_response = self._client.request(method, **request)
        except httpx.HTTPError as e:
            failure = self._wrap_transport_error(e, method, request["url"])
        if failure is not None:
            raise failure  # raised outside the except block: no chained httpx error or request
        return self._finish(http_response, method, response)

    async def _arequest(
        self,
        method: str,
        path: str,
        *,
        response: ResponseSpec = RAW,
        path_params: Optional[Mapping[str, Any]] = None,
        query: Optional[Mapping[str, Any]] = None,
        body: Any = None,
        headers: Optional[Mapping[str, Any]] = None,
        extra_query: Optional[Mapping[str, Any]] = None,
    ) -> Any:
        request = self._build(path, path_params, query, body, headers, extra_query)
        failure: Optional[HostfullyException] = None
        try:
            http_response = await self._client.request(method, **request)
        except httpx.HTTPError as e:
            failure = self._wrap_transport_error(e, method, request["url"])
        if failure is not None:
            raise failure  # raised outside the except block: no chained httpx error or request
        return self._finish(http_response, method, response)

    def _iterate(self, method: str, path: str, *, response: ResponseSpec,
                 query: Optional[Dict[str, Any]] = None, **kwargs: Any) -> Iterator[Any]:
        query = dict(query or {})
        while True:
            page = self._request(method, path, response=response, query=query, **kwargs)
            yield from page.data
            if not (page.pagination.has_next_page and page.pagination.end_cursor):
                return
            query["_cursor"] = page.pagination.end_cursor

    async def _aiterate(self, method: str, path: str, *, response: ResponseSpec,
                        query: Optional[Dict[str, Any]] = None, **kwargs: Any) -> AsyncIterator[Any]:
        query = dict(query or {})
        while True:
            page = await self._arequest(method, path, response=response, query=query, **kwargs)
            for item in page.data:
                yield item
            if not (page.pagination.has_next_page and page.pagination.end_cursor):
                return
            query["_cursor"] = page.pagination.end_cursor

    def _list_all(self, *args: Any, **kwargs: Any) -> List[Any]:
        return list(self._iterate(*args, **kwargs))

    async def _alist_all(self, *args: Any, **kwargs: Any) -> List[Any]:
        return [item async for item in self._aiterate(*args, **kwargs)]


ResourceType = Type[BaseResource]
