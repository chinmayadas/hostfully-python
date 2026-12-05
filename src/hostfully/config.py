"""
Manages configuration for the Hostfully API client.
"""
from typing import Optional
from urllib.parse import urlsplit

from pydantic import Field, SecretStr, computed_field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from .versions import DEFAULT_VERSION, VERSIONS, VersionStatus, normalize_version, supported_versions

PRODUCTION_BASE_URL = "https://api.hostfully.com"
# The sandbox host named in the v3.2+ API reference.
SANDBOX_BASE_URL = "https://sandbox-api.hostfully.com"
LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}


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
        extra="ignore"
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
    base_url: Optional[str] = Field(
        None,
        description="Overrides the API host (e.g. for a proxy). Takes precedence over sandbox_mode.",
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
            raise ValueError(
                f"Unsupported Hostfully API version '{value}'. "
                f"Supported versions: {', '.join(supported_versions())}."
            )
        return name

    @field_validator("base_url")
    @classmethod
    def _require_https(cls, value: Optional[str]) -> Optional[str]:
        """Credentials are sent with every request, so only HTTPS is allowed (plain HTTP only for localhost)."""
        if value is None:
            return None
        parts = urlsplit(value.strip())
        if not parts.hostname:
            raise ValueError(f"base_url must be an absolute URL, got {value!r}")
        local = parts.hostname in LOCAL_HOSTS
        if parts.scheme != "https" and not (parts.scheme == "http" and local):
            raise ValueError("base_url must use https:// (plain http:// is only allowed for localhost)")
        return value.strip()

    @field_validator("api_key", "access_token", mode="before")
    @classmethod
    def _empty_credential_is_missing(cls, value: object) -> object:
        if isinstance(value, str) and not value.strip():
            return None
        return value

    @model_validator(mode="after")
    def _require_credentials(self) -> "Settings":
        if self.api_key is None and self.access_token is None:
            raise ValueError(
                "Missing credentials: set api_key (HOSTFULLY_API_KEY) for an agency API key, "
                "or access_token (HOSTFULLY_ACCESS_TOKEN) for a partner integration."
            )
        return self

    @computed_field
    @property
    def effective_base_url(self) -> str:
        """Returns the API host: base_url if set, else the sandbox or production host."""
        if self.base_url:
            return self.base_url.rstrip("/")
        if self.sandbox_mode:
            return SANDBOX_BASE_URL
        return PRODUCTION_BASE_URL
