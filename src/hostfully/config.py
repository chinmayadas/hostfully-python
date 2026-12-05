"""
Manages configuration for the Hostfully API client.
"""
import os
from typing import Literal
from pydantic import Field, SecretStr, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict

# Supported Hostfully API versions
ApiVersion = Literal["v3.0", "v3.1", "v3.2"]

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
    api_version: ApiVersion = Field(
        "v3.2",
        description="Target Hostfully API version."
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

    @computed_field
    @property
    def effective_base_url(self) -> str:
        """Returns the correct base URL based on sandbox_mode."""
        if self.sandbox_mode:
            return "https://sandbox.hostfully.com"
        return "https://api.hostfully.com"
