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
    APIConfigurationError,
    APITimeoutError,
    AuthenticationError,
    HostfullyException,
    InvalidRequestError,
    PermissionDeniedError,
    RateLimitError,
    ServerError,
    UnexpectedResponseError,
)
from .models.common import APIListResponse
from .transport import NO_RETRY


@dataclass(frozen=True)
class ResponseSpec:
    """How to turn an operation's JSON response into a Python value."""

    kind: str
    """``none`` (no body), ``raw`` (JSON as-is), ``model`` (the whole body),
    ``unwrap`` (the object under ``key``) or ``list`` (the array under ``key``)."""
    model: Any = None
    key: Optional[str] = None


_CONTROL_CHARACTERS = re.compile(r"[\x00-\x1f\x7f]")
_DEFAULT_PORTS = {"https": 443, "http": 80}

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

    def __init__(self, client: Any, api_version: str, raw_error_details: bool = False):
        self._client = client
        self._api_version = api_version
        # When False (the default), errors keep only safe fields: no raw response or body.
        self._raw_error_details = raw_error_details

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
            text = str(value)
            # "." and ".." survive URL encoding and would be resolved as path
            # segments, sending the request to a different endpoint.
            if text in ("", ".", ".."):
                raise ValueError(f"Invalid value for path parameter {name!r}: {text!r}")
            path = path.replace("{" + name + "}", quote(text, safe=""))
        # Documented parameters always win over extra_query.
        documented = {k: v for k, v in (query or {}).items() if v is not None}
        extra = {k: v for k, v in (extra_query or {}).items() if v is not None and k not in documented}
        params = {k: _encode_query_value(v) for k, v in {**extra, **documented}.items()}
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
        """
        Turns a successful response into the documented value.

        An empty body is None (an empty page for list calls). Any other body must
        have the documented shape;
        otherwise ValueError (reported as UnexpectedResponseError).
        """
        if spec.kind == "none" or response.status_code == 204 or not response.content:
            if spec.kind == "list":
                # An empty answer to a list call is an empty page, as the return type says.
                return TypeAdapter(APIListResponse[spec.model]).validate_python(  # type: ignore[name-defined]
                    {"data": []})
            return None
        try:
            data = response.json()
        except ValueError:
            raise ValueError("the response body is not valid JSON") from None
        if spec.kind == "raw":
            return data
        if not isinstance(data, dict):
            raise ValueError(f"expected a JSON object, got {type(data).__name__}")
        if spec.kind == "model":
            return TypeAdapter(spec.model).validate_python(data)
        if spec.kind == "unwrap":
            if spec.key not in data:
                raise ValueError(f"the response has no {spec.key!r} field")
            value = data[spec.key]
            return None if value is None else TypeAdapter(spec.model).validate_python(value)
        if spec.kind == "list":
            if spec.key not in data:
                raise ValueError(f"the response has no {spec.key!r} list")
            items = data[spec.key]
            if items is not None and not isinstance(items, list):
                raise ValueError(f"{spec.key!r} is not a list")
            paging = data.get("_paging") or {}
            metadata = data.get("_metadata")
            if not isinstance(paging, dict):
                raise ValueError("'_paging' is not an object")
            if metadata is not None and not isinstance(metadata, dict):
                raise ValueError("'_metadata' is not an object")
            next_cursor = paging.get("_nextCursor")
            page = {
                "data": items or [],
                "pagination": {
                    "has_next_page": bool(next_cursor),
                    "end_cursor": next_cursor,
                    "limit": paging.get("_limit"),
                },
                "metadata": metadata,
            }
            page_type = APIListResponse[spec.model]  # type: ignore[name-defined]  # item type known at runtime
            return TypeAdapter(page_type).validate_python(page)
        raise ValueError(f"unknown response kind: {spec.kind}")

    def _safe_url(self, url: httpx.URL) -> str:
        """The request URL for errors: without its query string unless raw details are enabled."""
        return str(url) if self._raw_error_details else str(url.copy_with(query=None))

    def _raise_for_status(self, response: httpx.Response, method: str) -> None:
        status = response.status_code
        if 200 <= status < 300:
            return
        kwargs = {"http_method": method, "url": self._safe_url(response.request.url), "response": response,
                  "raw_details": self._raw_error_details}
        if status < 400:
            # Redirects are never followed (that could send credentials elsewhere).
            raise UnexpectedResponseError(f"Unexpected HTTP {status} response", **kwargs)
        message = f"HTTP {status}"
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
        problem: Optional[str] = None
        details: Optional[list] = None
        try:
            return self._parse(response, spec)
        except ValidationError as e:
            # Summarize without the offending input values, which may be guest data.
            details = e.errors(include_input=False, include_url=False)
            problem = "; ".join(f"{'.'.join(str(p) for p in d['loc']) or '(root)'}: {d['msg']}"
                                for d in details[:5]) + (" ..." if len(details) > 5 else "")
        except ValueError as e:
            problem = str(e)
        # Raised outside the except block, so the original error (and its input) isn't chained.
        error = UnexpectedResponseError(
            f"Unexpected response from the API: {problem}", http_method=method,
            url=self._safe_url(response.request.url), response=response, raw_details=self._raw_error_details,
        )
        error.validation_errors = details
        raise error

    def _check_origin(self, http_request: httpx.Request) -> None:
        """
        Refuses to send a request anywhere but the configured API origin.

        Credentials are attached to every request the client sends, so the final
        URL's scheme, host, effective port and path prefix must match base_url.
        """
        base, url = self._client.base_url, http_request.url

        def origin(u: httpx.URL) -> tuple:
            return u.scheme, u.host, u.port or _DEFAULT_PORTS.get(u.scheme)

        if origin(url) != origin(base) or not url.raw_path.startswith(base.raw_path):
            raise APIConfigurationError("Refusing to send a request outside the configured API origin")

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
        retry: bool = True,
    ) -> Any:
        request = self._build(path, path_params, query, body, headers, extra_query)
        if not retry:
            request["extensions"] = {NO_RETRY: True}
        http_request = self._client.build_request(method, **request)
        self._check_origin(http_request)
        failure: Optional[HostfullyException] = None
        try:
            http_response = self._client.send(http_request)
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
        retry: bool = True,
    ) -> Any:
        request = self._build(path, path_params, query, body, headers, extra_query)
        if not retry:
            request["extensions"] = {NO_RETRY: True}
        http_request = self._client.build_request(method, **request)
        self._check_origin(http_request)
        failure: Optional[HostfullyException] = None
        try:
            http_response = await self._client.send(http_request)
        except httpx.HTTPError as e:
            failure = self._wrap_transport_error(e, method, request["url"])
        if failure is not None:
            raise failure  # raised outside the except block: no chained httpx error or request
        return self._finish(http_response, method, response)

    @staticmethod
    def _check_pagination_args(kwargs: Dict[str, Any]) -> None:
        if "_cursor" in (kwargs.get("extra_query") or {}):
            raise ValueError("_cursor is managed by list_all(); remove it from extra_query")

    @staticmethod
    def _next_cursor(page: Any, seen: set) -> Optional[str]:
        cursor = page.pagination.end_cursor if page.pagination.has_next_page else None
        if cursor is None:
            return None
        if cursor in seen:
            raise UnexpectedResponseError("Pagination stopped: the API returned a cursor it had already returned")
        seen.add(cursor)
        return cursor

    def _iterate(self, method: str, path: str, *, response: ResponseSpec,
                 query: Optional[Dict[str, Any]] = None, **kwargs: Any) -> Iterator[Any]:
        self._check_pagination_args(kwargs)
        query = dict(query or {})
        seen: set = set()
        while True:
            page = self._request(method, path, response=response, query=query, **kwargs)
            yield from page.data
            cursor = self._next_cursor(page, seen)
            if cursor is None:
                return
            query["_cursor"] = cursor

    async def _aiterate(self, method: str, path: str, *, response: ResponseSpec,
                        query: Optional[Dict[str, Any]] = None, **kwargs: Any) -> AsyncIterator[Any]:
        self._check_pagination_args(kwargs)
        query = dict(query or {})
        seen: set = set()
        while True:
            page = await self._arequest(method, path, response=response, query=query, **kwargs)
            for item in page.data:
                yield item
            cursor = self._next_cursor(page, seen)
            if cursor is None:
                return
            query["_cursor"] = cursor

    def _list_all(self, *args: Any, **kwargs: Any) -> List[Any]:
        return list(self._iterate(*args, **kwargs))

    async def _alist_all(self, *args: Any, **kwargs: Any) -> List[Any]:
        return [item async for item in self._aiterate(*args, **kwargs)]


ResourceType = Type[BaseResource]
