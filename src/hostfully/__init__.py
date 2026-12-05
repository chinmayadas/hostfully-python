"""
Hostfully Python SDK
~~~~~~~~~~~~~~~~~~~~

An unofficial, typed Python SDK for the Hostfully Property Management Platform API
(v3.1-v3.3), generated from Hostfully's OpenAPI definitions.

This package provides both synchronous and asynchronous clients for interacting
with the Hostfully API.

Usage:

    >>> from hostfully import Client
    >>> with Client(api_key="YOUR_API_KEY") as client:
    ...     properties = client.properties.list_all(agency_uid="AGENCY_UID")

:copyright: (c) 2025-2026 Chinmaya Das
:license: MIT, see LICENSE for more details.
"""

__version__ = "2.0.0"

# Import the primary client interfaces to make them accessible at the top level.
# e.g., `from hostfully import Client`
from .client.sync import Client
from .client.async_client import AsyncClient
from .config import Settings
from .exceptions import (
    HostfullyException,
    AuthenticationError,
    PermissionDeniedError,
    RateLimitError,
    InvalidRequestError,
    ServerError,
    APITimeoutError,
    APIConfigurationError,
    APIVersionMismatchError,
    UnsupportedAPIVersionError,
    UnexpectedResponseError,
)
from .versions import HostfullyDeprecationWarning

__all__ = [
    "__version__",
    "Client",
    "AsyncClient",
    "Settings",
    "HostfullyException",
    "AuthenticationError",
    "PermissionDeniedError",
    "RateLimitError",
    "InvalidRequestError",
    "ServerError",
    "APITimeoutError",
    "APIConfigurationError",
    "APIVersionMismatchError",
    "UnsupportedAPIVersionError",
    "UnexpectedResponseError",
    "HostfullyDeprecationWarning",
]