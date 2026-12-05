"""
Compatibility and Override Loader for the Hostfully Python SDK.

This module is the engine of the hybrid override architecture. It resolves
endpoint and model implementations per API version:

* If ``overrides/<version>/<kind>/<name>.py`` does not exist, the canonical
  implementation under ``endpoints/`` or ``models/`` is used.
* If the override module exists and defines the class, that class is used.
* If the override module exists but does *not* define the class, the resource
  is treated as unavailable in that API version (endpoints only).
"""

import importlib
from functools import lru_cache
from typing import Any, Optional, Type


def _normalize_version(version: str) -> str:
    """Converts an API version string like 'v3.1' to a module-safe 'v3_1'."""
    return version.lower().replace('.', '_')


def _normalize_class_name(name: str) -> str:
    """Converts a resource name like 'property_calendar' to 'PropertyCalendar'."""
    return ''.join(part.capitalize() for part in name.strip().split('_'))


def _import_override_module(path: str) -> Optional[Any]:
    """
    Imports an override module, returning None only if that module (or one of
    its parent packages) does not exist. Errors raised *inside* an existing
    override module propagate, so broken overrides are never silently skipped.
    """
    try:
        return importlib.import_module(path)
    except ModuleNotFoundError as e:
        if e.name and (path == e.name or path.startswith(e.name + ".")):
            return None
        raise


class _Unavailable:
    """Sentinel: the override module exists but deliberately omits the class."""


UNAVAILABLE = _Unavailable()


def _find_override(resource_type: str, name: str, version: str, class_name: str) -> Any:
    """
    Resolves a class from a versioned override or the canonical module.

    Returns the class, or ``UNAVAILABLE`` when an override module exists for
    this version but does not define ``class_name``.

    Raises:
        ImportError: If no override applies and the canonical class is missing.
    """
    version_mod = _normalize_version(version)
    override_path = f"hostfully.overrides.{version_mod}.{resource_type}.{name}"
    default_path = f"hostfully.{resource_type}.{name}"

    override_module = _import_override_module(override_path)
    if override_module is not None:
        cls = getattr(override_module, class_name, None)
        return cls if cls is not None else UNAVAILABLE

    try:
        module = importlib.import_module(default_path)
        return getattr(module, class_name)
    except (ImportError, AttributeError) as e:
        raise ImportError(
            f"Could not find class '{class_name}' for resource '{name}' "
            f"in either override path ({override_path}) or default path ({default_path}) "
            f"for API version {version}."
        ) from e


def find_resource_override(name: str, version: str) -> Optional[Type[Any]]:
    """
    Resolves the endpoint resource class for ``name`` in ``version``.

    Returns None if the resource does not exist in that API version.
    """
    cls = _find_override("endpoints", name, version, f"{_normalize_class_name(name)}Resource")
    return None if cls is UNAVAILABLE else cls


def find_model_override(name: str, version: str, class_name: Optional[str] = None) -> Type[Any]:
    """
    Resolves a model class for a given models module and version.

    Args:
        name: The models module name (e.g., 'lead').
        version: The API version string (e.g., 'v3.1').
        class_name: The class to resolve. Defaults to the CamelCase of `name`.
    """
    cls = _find_override("models", name, version, class_name or _normalize_class_name(name))
    if cls is UNAVAILABLE:
        # A model override module that omits a class falls back to the canonical one.
        module = importlib.import_module(f"hostfully.models.{name}")
        return getattr(module, class_name or _normalize_class_name(name))
    return cls


@lru_cache(maxsize=None)
def resolve_model_for_version(model: Type[Any], version: str) -> Type[Any]:
    """
    Returns the version-specific override of a canonical model class, if any.

    Canonical models live in ``hostfully.models.<name>``; an override with the
    same class name in ``hostfully.overrides.<version>.models.<name>`` replaces
    it for that API version. Any other class is returned unchanged.
    """
    module = getattr(model, "__module__", "")
    prefix = "hostfully.models."
    if not module.startswith(prefix):
        return model
    name = module[len(prefix):]
    override_module = _import_override_module(
        f"hostfully.overrides.{_normalize_version(version)}.models.{name}"
    )
    if override_module is None:
        return model
    return getattr(override_module, model.__name__, model)
