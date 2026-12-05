"""
Retrying httpx transports used by the Hostfully clients.

Retry policy (applied up to `max_retries` times, with exponential backoff):

* Connection failures (``httpx.ConnectError``, ``httpx.ConnectTimeout``) are
  retried for every HTTP method, because the request never reached the server.
* Other network errors (read errors, read timeouts, protocol errors) and
  HTTP 5xx responses are retried only for idempotent methods (GET, HEAD,
  OPTIONS, PUT, DELETE), so a POST is never silently sent twice.
* HTTP 429 is not retried; it surfaces as ``RateLimitError``.
* A request whose ``extensions`` contain ``NO_RETRY`` is sent exactly once
  (used for irreversible operations such as the API version migration).
"""
import asyncio
import time

import httpx

IDEMPOTENT_METHODS = frozenset({"GET", "HEAD", "OPTIONS", "PUT", "DELETE"})
NO_RETRY = "hostfully_no_retry"
_CONNECT_ERRORS = (httpx.ConnectError, httpx.ConnectTimeout)


class _RetryPolicy:
    def __init__(self, max_retries: int, backoff_factor: float, max_backoff: float):
        if max_retries < 0:
            raise ValueError("max_retries must be >= 0")
        self.max_retries = max_retries
        self.backoff_factor = backoff_factor
        self.max_backoff = max_backoff

    def delay(self, attempt: int) -> float:
        return min(self.backoff_factor * (2 ** attempt), self.max_backoff)

    def should_retry_error(self, request: httpx.Request, exc: Exception, attempt: int) -> bool:
        if attempt >= self.max_retries or request.extensions.get(NO_RETRY):
            return False
        if isinstance(exc, _CONNECT_ERRORS):
            return True
        return isinstance(exc, httpx.TransportError) and request.method in IDEMPOTENT_METHODS

    def should_retry_response(self, request: httpx.Request, response: httpx.Response, attempt: int) -> bool:
        return (
            attempt < self.max_retries
            and not request.extensions.get(NO_RETRY)
            and response.status_code >= 500
            and request.method in IDEMPOTENT_METHODS
        )


class RetryTransport(httpx.BaseTransport):
    """A synchronous transport that retries transient failures."""

    def __init__(
        self,
        transport: httpx.BaseTransport,
        max_retries: int = 3,
        backoff_factor: float = 0.5,
        max_backoff: float = 8.0,
    ):
        self._transport = transport
        self._policy = _RetryPolicy(max_retries, backoff_factor, max_backoff)

    def handle_request(self, request: httpx.Request) -> httpx.Response:
        attempt = 0
        while True:
            try:
                response = self._transport.handle_request(request)
            except Exception as exc:
                if not self._policy.should_retry_error(request, exc, attempt):
                    raise
            else:
                if not self._policy.should_retry_response(request, response, attempt):
                    return response
                response.close()
            time.sleep(self._policy.delay(attempt))
            attempt += 1

    def close(self) -> None:
        self._transport.close()


class AsyncRetryTransport(httpx.AsyncBaseTransport):
    """An asynchronous transport that retries transient failures."""

    def __init__(
        self,
        transport: httpx.AsyncBaseTransport,
        max_retries: int = 3,
        backoff_factor: float = 0.5,
        max_backoff: float = 8.0,
    ):
        self._transport = transport
        self._policy = _RetryPolicy(max_retries, backoff_factor, max_backoff)

    async def handle_async_request(self, request: httpx.Request) -> httpx.Response:
        attempt = 0
        while True:
            try:
                response = await self._transport.handle_async_request(request)
            except Exception as exc:
                if not self._policy.should_retry_error(request, exc, attempt):
                    raise
            else:
                if not self._policy.should_retry_response(request, response, attempt):
                    return response
                await response.aclose()
            await asyncio.sleep(self._policy.delay(attempt))
            attempt += 1

    async def aclose(self) -> None:
        await self._transport.aclose()
