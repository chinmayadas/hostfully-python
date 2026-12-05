"""
Hostfully API version registry and deprecation policy.

Every Hostfully API version the SDK knows about is listed in ``VERSIONS`` with
a lifecycle status:

* ``SUPPORTED`` - fully supported and covered by the compliance tests.
* ``DEPRECATED`` - still works, but Hostfully has deprecated it. Creating a
  client for it emits a :class:`HostfullyDeprecationWarning`. Deprecated
  versions are removed in the next major release of this SDK.
* ``REMOVED`` - no longer supported by this SDK. Selecting it raises
  :class:`~hostfully.exceptions.UnsupportedAPIVersionError`.

To deprecate or remove a version, change its ``status`` (and ``note``) here;
nothing else in the SDK needs to change.
"""
import enum
import warnings
from dataclasses import dataclass
from typing import Dict, Tuple

from .exceptions import UnsupportedAPIVersionError

MIGRATION_GUIDE_URL = "https://dev.hostfully.com/reference/version-migration-guide-for-api-v3x"


class HostfullyDeprecationWarning(FutureWarning):
    """
    Warns that the SDK is configured for a deprecated Hostfully API version.

    It derives from ``FutureWarning`` rather than ``DeprecationWarning`` so
    that Python shows it by default: the API version is a runtime setting of
    the application, and Hostfully will stop serving deprecated versions.
    Silence it with ``warnings.filterwarnings("ignore", category=HostfullyDeprecationWarning)``.
    """


class VersionStatus(str, enum.Enum):
    SUPPORTED = "supported"
    DEPRECATED = "deprecated"
    REMOVED = "removed"


@dataclass(frozen=True)
class APIVersion:
    """One Hostfully API version and how the SDK treats it."""

    name: str
    """Canonical name, e.g. ``"v3.2"``."""
    path_prefix: str
    """URL path prefix for the version's endpoints, e.g. ``"api/v3.2"``."""
    status: VersionStatus
    note: str = ""
    """Shown to users when the version is deprecated or removed."""

    @property
    def module_name(self) -> str:
        """Module-safe name, e.g. ``"v3_2"``."""
        return self.name.replace(".", "_")

    @property
    def is_deprecated(self) -> bool:
        return self.status is VersionStatus.DEPRECATED


VERSIONS: Dict[str, APIVersion] = {
    "v3.0": APIVersion(
        name="v3.0",
        # v3.0 is served under /api/v3, not /api/v3.0.
        path_prefix="api/v3",
        status=VersionStatus.DEPRECATED,
        note=(
            "Hostfully has deprecated API v3.0. Support for it will be removed in the next "
            "major release of hostfully-python. Upgrade your account to v3.1 or later "
            f"(see {MIGRATION_GUIDE_URL}) and set api_version accordingly."
        ),
    ),
    "v3.1": APIVersion(name="v3.1", path_prefix="api/v3.1", status=VersionStatus.SUPPORTED),
    "v3.2": APIVersion(name="v3.2", path_prefix="api/v3.2", status=VersionStatus.SUPPORTED),
    "v3.3": APIVersion(name="v3.3", path_prefix="api/v3.3", status=VersionStatus.SUPPORTED),
}

LATEST_VERSION = "v3.3"
DEFAULT_VERSION = LATEST_VERSION


def normalize_version(version: str) -> str:
    """Normalizes user input such as ``"3.1"``, ``"V3.1"`` or ``"v3"`` to ``"v3.1"`` / ``"v3.0"``."""
    name = str(version).strip().lower()
    if not name.startswith("v"):
        name = "v" + name
    if name == "v3":
        name = "v3.0"
    return name


def supported_versions() -> Tuple[str, ...]:
    """Versions that can be selected (supported or deprecated)."""
    return tuple(n for n, v in VERSIONS.items() if v.status is not VersionStatus.REMOVED)


def get_api_version(version: str, *, warn: bool = True, stacklevel: int = 2) -> APIVersion:
    """
    Looks up an API version, enforcing the deprecation policy.

    Raises:
        UnsupportedAPIVersionError: If the version is unknown or has been removed.

    Warns:
        HostfullyDeprecationWarning: If ``warn`` is true and the version is deprecated.
            ``stacklevel`` follows :func:`warnings.warn`, counted from this function
            (2 = the caller of ``get_api_version``).
    """
    name = normalize_version(version)
    api_version = VERSIONS.get(name)
    if api_version is None:
        raise UnsupportedAPIVersionError(
            f"Unknown Hostfully API version '{version}'. "
            f"Supported versions: {', '.join(supported_versions())}."
        )
    if api_version.status is VersionStatus.REMOVED:
        raise UnsupportedAPIVersionError(
            f"Hostfully API {name} is no longer supported by hostfully-python. {api_version.note}".strip()
        )
    if warn and api_version.is_deprecated:
        warnings.warn(api_version.note or f"Hostfully API {name} is deprecated.",
                      HostfullyDeprecationWarning, stacklevel=stacklevel)
    return api_version
