"""
This module defines the synchronous Hostfully Client.
"""
from typing import Optional

import httpx

from ..auth import build_auth
from ..config import Settings
from ..transport import RetryTransport
from .base import BaseHostfullyClient, resolve_settings


class Client(BaseHostfullyClient):
    """
    The synchronous client for interacting with the Hostfully API.

    This client provides access to all API resources through attribute-based
    access (e.g., client.properties, client.webhooks).

    Usage:
        >>> with Client(api_key="YOUR_API_KEY") as client:
        ...     prop = client.properties.get(uid="PROPERTY_UID")
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        settings: Optional[Settings] = None,
        *,
        access_token: Optional[str] = None,
    ):
        """
        Initializes the synchronous client.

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
        client = httpx.Client(
            base_url=resolved_settings.effective_base_url,
            auth=build_auth(resolved_settings.api_key, resolved_settings.access_token),
            timeout=resolved_settings.request_timeout,
            transport=RetryTransport(
                httpx.HTTPTransport(), max_retries=resolved_settings.max_retries
            ),
        )
        super().__init__(client, resolved_settings)

    def close(self) -> None:
        """Closes the underlying httpx client and releases resources."""
        self._client.close()

    def __enter__(self) -> "Client":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.close()
