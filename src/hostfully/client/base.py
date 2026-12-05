"""
Base Client for the Hostfully Python SDK.

This module contains the shared logic for both the synchronous and asynchronous
clients. Its main role is to dynamically discover and attach the appropriate
API resource classes (e.g., PropertiesResource, LeadsResource) to the client
instance upon initialization.

It uses the `_compat.find_resource_override` helper to implement the hybrid
override architecture, ensuring the correct version of each endpoint is used.
"""
from __future__ import annotations

import logging
from typing import Any, Optional

from pydantic import SecretStr

from ..config import Settings
from .._compat import find_resource_override
from ..exceptions import APIConfigurationError
from ..versions import get_api_version

# Set up a logger for the client module. This allows the SDK user to
# control logging verbosity from their own application.
logger = logging.getLogger(__name__)


def resolve_settings(api_key: Optional[str], settings: Optional[Settings]) -> Settings:
    """
    Combines an explicit API key with a Settings object (or the environment).

    An explicit `api_key` only replaces the key; every other option keeps the
    value from `settings`, or from the environment when `settings` is omitted.
    """
    if api_key is None:
        return settings or Settings()
    if settings is None:
        return Settings(api_key=api_key)
    return settings.model_copy(update={"api_key": SecretStr(api_key)})

class BaseHostfullyClient:
    """
    Base resource loader for both sync and async clients.

    This class contains the core logic for the client. Its primary responsibility
    is to act as a factory that dynamically finds and attaches the correct,
    version-specific API resource classes (e.g., PropertiesResource, LeadsResource)
    to the client instance upon initialization.
    """


    # A manifest of all available resource names in the SDK. This list acts as a
    # single source of truth for which endpoints the client should try to load.
    _RESOURCES = [
        "agencies",
        "amenities",
        "available_amenities",
        "available_property_rules",
        "calendar",
        "channels",
        "custom_amenities",
        "custom_data",
        "custom_data_fields",
        "dbs",
        "employees",
        "extra_guests",
        "fees",
        "guests",
        "icals",
        "jobs",
        "leads",
        "messages",
        "multi_units",
        "orders",
        "owner_adjustments",
        "owners",
        "photos",
        "pin_codes",
        "pricing_periods",
        "pricing_periods_bulk",
        "promo_codes",
        "properties",
        "property_calendar",
        "property_channel_links",
        "property_descriptions",
        "property_ownership",
        "property_pricing_rules",
        "property_rules",
        "quotes",
        "rate_multipliers",
        "reviews",
        "reviews_bulk",
        "rooms",
        "rooms_bulk",
        "rules",
        "service_providers",
        "services",
        "sub_units",
        "tags",
        "threads",
        "transactions",
        "unit_types",
        "units",
        "version",
        "webhooks",
    ]

    def __init__(self, http_client: Any, settings: Settings):
        """
        Initializes the base client.

        Args:
            http_client: An instantiated httpx.Client or httpx.AsyncClient.
            settings: The resolved configuration object for the SDK.
        """
        self._client = http_client
        self.settings = settings
        # Enforces the deprecation policy (warns for deprecated versions). The
        # stacklevel points the warning at the user's `Client(...)` call.
        self.api_version = get_api_version(settings.api_version, stacklevel=4)
        self._version = self.api_version.name
        
        # Trigger the factory method to attach all API resources.
        self._attach_resources()

    def _attach_resources(self):
        """
        Dynamically find and attach resource classes to the client instance.

        This method iterates through the _RESOURCES manifest and uses the
        `find_resource_override` helper to load the appropriate class for the
        configured API version.
        """
        self._unavailable_resources = set()
        for name in self._RESOURCES:
            try:
                # Resolve the class from the version-specific 'overrides'
                # directory or the canonical 'endpoints' directory.
                Resource = find_resource_override(name, self._version)
            except ImportError as e:
                # A broken endpoint module must fail loudly, not silently.
                raise APIConfigurationError(
                    f"Failed to load the endpoint resource '{name}' for API version "
                    f"{self._version}. Please check for syntax or import errors in the "
                    f"endpoint file or its associated models."
                ) from e

            if Resource is None:
                # The resource does not exist in this API version.
                self._unavailable_resources.add(name)
                continue
            setattr(self, name, Resource(self._client, self._version))

    def __getattr__(self, name: str) -> Any:
        """
        Provide a clear error message if a resource is not a recognized attribute.

        This method is only called if a requested attribute (e.g., `client.dbs`)
        was not found on the instance.
        """
        unavailable = self.__dict__.get("_unavailable_resources", ())
        if name in unavailable:
            raise AttributeError(
                f"Resource '{name}' is not available in Hostfully API version "
                f"{self.__dict__.get('_version')}."
            )
        raise AttributeError(f"No such resource '{name}'.")
