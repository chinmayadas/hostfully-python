"""
Manages configuration for the Hostfully API client.
"""
from pydantic import Field, SecretStr, computed_field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from .versions import DEFAULT_VERSION, VERSIONS, VersionStatus, normalize_version, supported_versions

class Settings(BaseSettings):
    """
    Manages configuration for the Hostfully API client.
    Settings are loaded from environment variables by default.
    """
    model_config = SettingsConfigDict(
        env_prefix="HOSTFULLY_",
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    # Authentication
    api_key: SecretStr = Field(
       ...,
        description="Hostfully Agency API Key."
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

    @computed_field
    @property
    def effective_base_url(self) -> str:
        """Returns the correct base URL based on sandbox_mode."""
        if self.sandbox_mode:
            return "https://sandbox.hostfully.com"
        return "https://api.hostfully.com"
