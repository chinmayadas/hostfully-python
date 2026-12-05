"""
This module defines the base resource from which all other endpoint resources
in the SDK will inherit. It contains shared request logic that handles
authentication, response parsing, and error mapping.
"""
import warnings
from typing import (
    Any,
    AsyncIterator,
    Dict,
    Iterator,
    List,
    Optional,
    Tuple,
    Type,
    TypeVar,
)

from pydantic import TypeAdapter, ValidationError

# Assuming these are in your project structure
from ..exceptions import (
    AuthenticationError,
    HostfullyException,
    InvalidRequestError,
    RateLimitError,
    ServerError,
)
from ..models.api_wrapper import APIListResponse
from .._compat import resolve_model_for_version
from ..versions import get_api_version

# Generic type variable for Pydantic models.
T = TypeVar("T")


class BaseResource:
    """
    The base class for all API resource classes. It abstracts away the details
    of making HTTP requests, handling responses, and managing pagination.
    """

    # Define the maximum page size allowed by the Hostfully API.
    API_MAX_LIMIT = 300
    
    # A tuple of common keys for list responses to improve maintainability.
    _COMMON_LIST_KEYS: Tuple[str, ...] = (
        "leads", "properties", "bookings", "guests", "messages", "orders",
        "webhooks", "calendars", "threads", "amenities", "fees", "pricingPeriods",
        "availablePropertyRules", "rateMultipliers",
    )

    def __init__(self, client: Any, api_version: str):
        self._client = client
        self._api_version = api_version

    # --- New, Non-Breaking Pagination Methods ---

    # --- Internal Generic Pagination Helpers ---

    def _list_iterator(
        self,
        method: str,
        path: str,
        response_model: Type[T],
        **kwargs: Any,
    ) -> Iterator[T]:
        """
        Internal generator to handle pagination. This is the core logic engine.
        """
        kwargs.setdefault("params", {})
        
        user_limit = kwargs["params"].get("limit")
        if user_limit and user_limit > self.API_MAX_LIMIT:
            warnings.warn(
                f"Requested limit of {user_limit} exceeds the API maximum of {self.API_MAX_LIMIT}. "
                f"The limit will be capped at {self.API_MAX_LIMIT}.",
                UserWarning
            )
            kwargs["params"]["limit"] = self.API_MAX_LIMIT

        while True:
            page: APIListResponse[T] = self._request(
                method,
                path,
                response_model=response_model,
                is_list_response=True,
                **kwargs,
            )
            
            yield from page.data
            
            if page.pagination.has_next_page and page.pagination.end_cursor:
                kwargs["params"]["_cursor"] = page.pagination.end_cursor
            else:
                break

    def _list_all(
        self,
        method: str,
        path: str,
        response_model: Type[T],
        **kwargs: Any,
    ) -> List[T]:
        """
        Internal helper to fetch all items from all pages into a single list.
        It calls the internal `_list_iterator`.
        """
        return list(self._list_iterator(method, path, response_model, **kwargs))

    async def _alist_iterator(
        self,
        method: str,
        path: str,
        response_model: Type[T],
        **kwargs: Any,
    ) -> AsyncIterator[T]:
        """
        Internal async generator to handle pagination.
        """
        # ... (implementation is the same as the previous list_iterator, just async) ...
        kwargs.setdefault("params", {})
        
        user_limit = kwargs["params"].get("limit")
        if user_limit and user_limit > self.API_MAX_LIMIT:
            warnings.warn(f"Requested limit of {user_limit} exceeds the API maximum of {self.API_MAX_LIMIT}. The limit will be capped at {self.API_MAX_LIMIT}.", UserWarning)
            kwargs["params"]["limit"] = self.API_MAX_LIMIT

        while True:
            page: APIListResponse[T] = await self._arequest(
                method, path, response_model=response_model, is_list_response=True, **kwargs,
            )
            
            for item in page.data:
                yield item

            if page.pagination.has_next_page and page.pagination.end_cursor:
                kwargs["params"]["_cursor"] = page.pagination.end_cursor
            else:
                break
                
    async def _alist_all(
        self,
        method: str,
        path: str,
        response_model: Type[T],
        **kwargs: Any,
    ) -> List[T]:
        """
        Internal async helper to fetch all items into a single list.
        """
        return [item async for item in self._alist_iterator(method, path, response_model, **kwargs)]

    # --- Core Internal Request Logic (Supports both old and new methods) ---
    
    def _request(self, method: str, path: str, **kwargs: Any) -> Any:
        full_path, response_model, is_list_response = self._prepare_request(path, kwargs)
        try:
            response = self._client.request(method, full_path, **kwargs)
            return self._process_response(response, response_model, is_list_response)
        except ValidationError as e:
            url = str(self._client.build_request(method, full_path, **kwargs).url)
            raise HostfullyException(f"Failed to parse API response: {e}", http_method=method, url=url) from e
        except Exception as e:
            request = getattr(e, "request", None)
            url = str(request.url) if request else str(self._client.build_request(method, full_path, **kwargs).url)
            self._handle_api_error(e, method, url)

    async def _arequest(self, method: str, path: str, **kwargs: Any) -> Any:
        full_path, response_model, is_list_response = self._prepare_request(path, kwargs)
        try:
            response = await self._client.request(method, full_path, **kwargs)
            return self._process_response(response, response_model, is_list_response)
        except ValidationError as e:
            url = str(self._client.build_request(method, full_path, **kwargs).url)
            raise HostfullyException(f"Failed to parse API response: {e}", http_method=method, url=url) from e
        except Exception as e:
            request = getattr(e, "request", None)
            url = str(request.url) if request else str(self._client.build_request(method, full_path, **kwargs).url)
            self._handle_api_error(e, method, url)

    # --- Internal Helper Methods ---

    def _prepare_request(self, path: str, kwargs: Dict[str, Any]) -> Tuple[str, Optional[Type[T]], bool]:
        response_model = kwargs.pop("response_model", None)
        if response_model is not None:
            # Swap in the version-specific model override, if one exists.
            response_model = resolve_model_for_version(response_model, self._api_version)
        is_list_response = kwargs.pop("is_list_response", False)
        prefix = get_api_version(self._api_version, warn=False).path_prefix
        full_path = f"{prefix}/{path}"
        if 'params' in kwargs and kwargs.get('params') and 'startingAfter' in kwargs['params']:
            kwargs['params']['_cursor'] = kwargs['params'].pop('startingAfter')
        return full_path, response_model, is_list_response

    def _process_response(self, response: Any, response_model: Optional[Type[T]], is_list_response: bool) -> Any:
        response.raise_for_status()
        if response.status_code == 204:
            return None
        data = response.json()
        if not response_model:
            return data
        if is_list_response:
            items_list = self._extract_list_from_data(data)
            paging_info = data.get("_paging", {}) if isinstance(data, dict) else {}
            end_cursor = paging_info.get("_nextCursor")
            has_next_page = bool(end_cursor)
            standardized_data = {
                "data": items_list,
                "pagination": {"hasNextPage": has_next_page, "endCursor": end_cursor},
            }
            wrapper_model = APIListResponse[response_model]
            return TypeAdapter(wrapper_model).validate_python(standardized_data)
        unwrapped_data = self._unwrap_single_object(data)
        return TypeAdapter(response_model).validate_python(unwrapped_data)

    def _extract_list_from_data(self, data: Any) -> List[Any]:
        if isinstance(data, list): return data
        if isinstance(data, dict):
            for key in self._COMMON_LIST_KEYS:
                if key in data and isinstance(data[key], list): return data[key]
            for value in data.values():
                if isinstance(value, list): return value
                if isinstance(value, dict):
                    for nested_value in value.values():
                        if isinstance(nested_value, list): return nested_value
        return []

    def _unwrap_single_object(self, data: Dict[str, Any]) -> Dict[str, Any]:
        if len(data) == 1:
            first_value = next(iter(data.values()))
            if isinstance(first_value, dict): return first_value
        return data

    def _handle_api_error(self, e: Exception, method: str, url: str) -> None:
        response = getattr(e, "response", None)
        status_code = getattr(response, "status_code", None)
        if status_code in {401, 403}: raise AuthenticationError(str(e), http_method=method, url=url, response=response) from e
        if status_code == 429: raise RateLimitError(str(e), http_method=method, url=url, response=response) from e
        if status_code and 400 <= status_code < 500: raise InvalidRequestError(str(e), http_method=method, url=url, response=response) from e
        if status_code and status_code >= 500: raise ServerError(str(e), http_method=method, url=url, response=response) from e
        raise HostfullyException(str(e), http_method=method, url=url, response=response) from e