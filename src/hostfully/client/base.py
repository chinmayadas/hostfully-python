"""
Base Client for the Hostfully Python SDK.

Shared by the synchronous and asynchronous clients. On initialization it
resolves the configured API version (enforcing the deprecation policy in
``hostfully.versions``) and attaches that version's generated resource
classes (``hostfully.resources.v3_x``) as attributes, e.g. ``client.leads``.
"""
from __future__ import annotations

import importlib
import logging
from typing import Any, Dict, Optional

from pydantic import SecretStr

from ..config import Settings, check_base_url, check_credential
from ..exceptions import APIConfigurationError
from ..resources import ALL_RESOURCE_NAMES, LatestResources
from ..versions import APIVersion, get_api_version

logger = logging.getLogger(__name__)


def resolve_settings(
    api_key: Optional[str],
    settings: Optional[Settings],
    access_token: Optional[str] = None,
) -> Settings:
    """
    Combines explicit credentials with a Settings object (or the environment),
    then re-checks the result before any request can be sent.

    Explicit `api_key` / `access_token` arguments replace the credentials, and
    an explicit `api_key` also discards an access token picked up from the
    environment (explicit beats ambient). Every other option keeps the value
    from `settings`, or from the environment when `settings` is omitted.

    Raises:
        APIConfigurationError: If the destination or credentials are not acceptable.
    """
    overrides: Dict[str, Any] = {}
    if api_key is not None:
        overrides["api_key"] = SecretStr(api_key)
        if access_token is None:
            overrides["access_token"] = None
    if access_token is not None:
        overrides["access_token"] = SecretStr(access_token)
    if settings is None:
        init_kwargs: Dict[str, Any] = {k: (v.get_secret_value() if isinstance(v, SecretStr) else v)
                                       for k, v in overrides.items()}
        resolved = Settings(**init_kwargs)
    else:
        # model_copy skips validation, so everything is checked again below.
        resolved = settings.model_copy(update=overrides) if overrides else settings
    for name in ("api_key", "access_token"):
        secret = getattr(resolved, name)
        if secret is not None:
            check_credential(name, secret.get_secret_value())
    if resolved.api_key is None and resolved.access_token is None:
        raise APIConfigurationError("Missing credentials: set api_key or access_token.")
    check_base_url(resolved.effective_base_url, allow_custom=resolved.allow_custom_base_url)
    return resolved


def load_resources(api_version: APIVersion) -> Dict[str, Any]:
    """Returns ``{attribute name: resource class}`` for an API version."""
    module_path = f"hostfully.resources.{api_version.module_name}"
    try:
        module = importlib.import_module(module_path)
    except ImportError as e:
        raise APIConfigurationError(
            f"Failed to load the resources for Hostfully API {api_version.name} ({module_path})."
        ) from e
    return dict(module.RESOURCES)


class BaseHostfullyClient(LatestResources):
    """
    Base resource loader for both sync and async clients.

    Resource attributes (``client.leads``, ``client.properties``, ...) are
    attached per instance for the configured API version. The class-level
    annotations inherited from ``LatestResources`` only serve IDEs and type
    checkers.
    """

    def __init__(self, http_client: Any, settings: Settings):
        self._client = http_client
        self.settings = settings
        # Enforces the deprecation policy (warns for deprecated versions). The
        # stacklevel points the warning at the user's `Client(...)` call.
        self.api_version = get_api_version(settings.api_version, stacklevel=4)
        self._version = self.api_version.name
        self._resources = load_resources(self.api_version)
        for name, resource_class in self._resources.items():
            setattr(self, name, resource_class(self._client, self._version, settings.raw_error_details))

    def __getattr__(self, name: str) -> Any:
        """
        Called only when an attribute is missing: explains whether the resource
        exists in another API version or not at all.
        """
        if name.startswith("_"):
            raise AttributeError(name)
        if name in ALL_RESOURCE_NAMES:
            raise AttributeError(
                f"Resource '{name}' is not available in Hostfully API version "
                f"{self.__dict__.get('_version')}."
            )
        raise AttributeError(f"No such resource '{name}'.")
