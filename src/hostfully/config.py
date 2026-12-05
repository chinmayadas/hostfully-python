"""
Manages configuration for the Hostfully API client.
"""
import re
from typing import Any, Optional

import httpx
from pydantic import Field, SecretStr, ValidationInfo, computed_field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from .exceptions import APIConfigurationError, UnsupportedAPIVersionError
from .versions import DEFAULT_VERSION, VERSIONS, VersionStatus, normalize_version, supported_versions

PRODUCTION_BASE_URL = "https://api.hostfully.com"
# The sandbox host named in the v3.2+ API reference.
SANDBOX_BASE_URL = "https://sandbox-api.hostfully.com"
LOCAL_HOSTS = frozenset({"localhost", "127.0.0.1", "::1"})
# Hosts credentials may be sent to without allow_custom_base_url. sandbox.hostfully.com
# is the sandbox host named in the v3.0/v3.1 reference.
HOSTFULLY_HOSTS = frozenset({"api.hostfully.com", "sandbox-api.hostfully.com", "sandbox.hostfully.com"})

_CONTROL_CHARACTERS = re.compile(r"[\x00-\x1f\x7f]")


def check_base_url(url: str, *, allow_custom: bool = False) -> str:
    """
    Validates where credentials will be sent, with the URL parser used for sending.

    Rules: https (plain http only for localhost); no user info, query or
    fragment; and a Hostfully host or localhost unless ``allow_custom`` is set.
    Errors never repeat the URL, which could contain a password.

    Raises:
        APIConfigurationError: If the URL breaks a rule.
    """
    try:
        parsed = httpx.URL(url.strip())
    except Exception:
        raise APIConfigurationError("base_url is not a valid URL") from None
    host = (parsed.host or "").lower()
    if parsed.scheme not in ("https", "http") or not host:
        raise APIConfigurationError("base_url must be an absolute https:// URL")
    if parsed.userinfo:
        raise APIConfigurationError("base_url must not contain a user name or password")
    if parsed.query or parsed.fragment:
        raise APIConfigurationError("base_url must not contain a query string or fragment")
    local = host in LOCAL_HOSTS
    if parsed.scheme != "https" and not local:
        raise APIConfigurationError("base_url must use https:// (plain http:// is only allowed for localhost)")
    if not (local or host in HOSTFULLY_HOSTS or allow_custom):
        raise APIConfigurationError(
            f"base_url points to {host}, which is not a Hostfully host. Credentials are sent with every "
            "request; set allow_custom_base_url=True (HOSTFULLY_ALLOW_CUSTOM_BASE_URL=true) if you trust it."
        )
    return url.strip()


def check_credential(name: str, value: str) -> str:
    """
    Rejects credentials that are not safe HTTP header values. Errors never repeat the value.

    Raises:
        APIConfigurationError: If the value contains control characters (e.g. a line break).
    """
    if _CONTROL_CHARACTERS.search(value):
        raise APIConfigurationError(f"{name} contains control characters (such as a line break) and was rejected")
    return value


class Settings(BaseSettings):
    """
    Manages configuration for the Hostfully API client.

    Settings are read from HOSTFULLY_* environment variables. A `.env` file is
    only read when asked for explicitly, e.g. ``Settings(_env_file=".env")``:
    reading one automatically would let any `.env` in an application's working
    directory redirect where credentials are sent.
    """
    model_config = SettingsConfigDict(
        env_prefix="HOSTFULLY_",
        env_file=None,
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
        # Re-run the checks when a setting is assigned after construction.
        validate_assignment=True,
    )

    # Authentication: an agency API key (premium customers) or a partner OAuth
    # access token. One of them is required.
    api_key: Optional[SecretStr] = Field(
        None,
        description="Hostfully agency API key, sent in the X-HOSTFULLY-APIKEY header.",
    )
    access_token: Optional[SecretStr] = Field(
        None,
        description=(
            "Partner OAuth access token, sent as-is in the Authorization header. "
            "Takes precedence over api_key."
        ),
    )

    # API Behavior
    api_version: str = Field(
        DEFAULT_VERSION,
        description="Target Hostfully API version, e.g. 'v3.2'. See hostfully.versions.",
    )
    sandbox_mode: bool = Field(
        False,
        description="If True, uses the sandbox URL."
    )
    allow_custom_base_url: bool = Field(
        False,
        description="Allow base_url to point to a host other than Hostfully's or localhost (e.g. a proxy).",
    )
    base_url: Optional[str] = Field(
        None,
        description="Overrides the API host (e.g. for a proxy). Takes precedence over sandbox_mode.",
    )
    raw_error_details: bool = Field(
        False,
        description=(
            "Keep the raw response, body and full URL on errors for debugging. Off by default: "
            "they may contain guest data."
        ),
    )
    request_timeout: float = Field(
        30.0,
        description="Default timeout for API requests in seconds."
    )
    max_retries: int = Field(
        3,
        description="Number of retries on transient network errors or 5xx server errors."
    )

    @field_validator("api_version", mode="before")
    @classmethod
    def _validate_api_version(cls, value: object) -> str:
        name = normalize_version(str(value))
        version = VERSIONS.get(name)
        if version is None or version.status is VersionStatus.REMOVED:
            raise UnsupportedAPIVersionError(
                f"Unsupported Hostfully API version '{value}'. "
                f"Supported versions: {', '.join(supported_versions())}."
            )
        return name

    # Configuration errors raise APIConfigurationError directly (not a pydantic
    # ValidationError), so the rejected value -- possibly a secret -- is never echoed.

    @field_validator("base_url")
    @classmethod
    def _check_base_url(cls, value: Optional[str], info: ValidationInfo) -> Optional[str]:
        if value is None:
            return None
        return check_base_url(value, allow_custom=bool(info.data.get("allow_custom_base_url")))

    @field_validator("api_key", "access_token", mode="before")
    @classmethod
    def _clean_credential(cls, value: Any, info: ValidationInfo) -> Any:
        raw = value.get_secret_value() if isinstance(value, SecretStr) else value
        if isinstance(raw, str):
            raw = raw.strip()
            if not raw:
                return None  # an empty credential counts as missing
            return SecretStr(check_credential(info.field_name or "credential", raw))
        return value

    @model_validator(mode="after")
    def _require_credentials(self) -> "Settings":
        if self.api_key is None and self.access_token is None:
            raise APIConfigurationError(
                "Missing credentials: set api_key (HOSTFULLY_API_KEY) for an agency API key, "
                "or access_token (HOSTFULLY_ACCESS_TOKEN) for a partner integration."
            )
        if self.base_url is not None:  # allow_custom_base_url may have been set after base_url
            check_base_url(self.base_url, allow_custom=self.allow_custom_base_url)
        return self

    @computed_field  # type: ignore[prop-decorator]  # the pattern pydantic documents
    @property
    def effective_base_url(self) -> str:
        """Returns the API host: base_url if set, else the sandbox or production host."""
        if self.base_url:
            return self.base_url.rstrip("/")
        if self.sandbox_mode:
            return SANDBOX_BASE_URL
        return PRODUCTION_BASE_URL
