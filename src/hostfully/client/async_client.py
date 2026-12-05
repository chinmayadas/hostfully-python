"""
This module defines the asynchronous Hostfully Client.
"""
from typing import Optional

import httpx

from ..auth import build_auth
from ..config import Settings
from ..transport import AsyncRetryTransport
from .base import BaseHostfullyClient, resolve_settings


class AsyncClient(BaseHostfullyClient):
    """
    The asynchronous client for interacting with the Hostfully API.

    This client provides async methods for all API resources (e.g., `await
    client.properties.aget()`). It is suitable for use in modern async
    frameworks like FastAPI or with asyncio.

    Usage:
        >>> async with AsyncClient(api_key="YOUR_API_KEY") as client:
        ...     prop = await client.properties.aget(uid="PROPERTY_UID")
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        settings: Optional[Settings] = None,
        *,
        access_token: Optional[str] = None,
    ):
        """
        Initializes the asynchronous client.

        Args:
            api_key (Optional): Your Hostfully API key. If given, it takes
                precedence over the key in `settings` or the environment. All
                other options still come from `settings` or the environment.
            settings (Optional): A pre-configured Settings object. If not
                provided, settings are loaded from environment variables.
            access_token (Optional): A partner OAuth access token, sent in the
                Authorization header instead of an API key.
        """
        resolved_settings = resolve_settings(api_key, settings, access_token)
        client = httpx.AsyncClient(
            base_url=resolved_settings.effective_base_url,
            auth=build_auth(resolved_settings.api_key, resolved_settings.access_token),
            timeout=resolved_settings.request_timeout,
            transport=AsyncRetryTransport(
                httpx.AsyncHTTPTransport(), max_retries=resolved_settings.max_retries
            ),
        )
        super().__init__(client, resolved_settings)

    async def aclose(self) -> None:
        """Asynchronously closes the underlying httpx client and releases resources."""
        await self._client.aclose()

    async def __aenter__(self) -> "AsyncClient":
        """Allows the client to be used as an async context manager."""
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        """Ensures the client is closed when exiting an `async with` block."""
        await self.aclose()
