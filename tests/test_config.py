"""
Unit tests for the configuration module.
"""
import os
import pytest
from pydantic import ValidationError

from hostfully.config import Settings

def test_settings_load_from_env(monkeypatch):
    """
    Tests that the Settings class correctly loads configuration from environment variables.
    """
    # Set mock environment variables
    monkeypatch.setenv("HOSTFULLY_API_KEY", "env-api-key")
    monkeypatch.setenv("HOSTFULLY_API_VERSION", "v3.1")
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    monkeypatch.setenv("HOSTFULLY_REQUEST_TIMEOUT", "45.5")

    settings = Settings()

    assert settings.api_key.get_secret_value() == "env-api-key"
    assert settings.api_version == "v3.1"
    assert settings.sandbox_mode is True
    assert settings.request_timeout == 45.5

def test_settings_defaults():
    """
    Tests that the Settings class uses the correct default values when no
    environment variables are set.
    """
    # Ensure no relevant env vars are set for this test
    with pytest.MonkeyPatch.context() as mp:
        mp.delenv("HOSTFULLY_API_VERSION", raising=False)
        mp.delenv("HOSTFULLY_SANDBOX_MODE", raising=False)
        mp.delenv("HOSTFULLY_REQUEST_TIMEOUT", raising=False)
        
        # API key is required, so we must provide it
        settings = Settings(api_key="dummy-key")

        assert settings.api_version == "v3.3"
        assert settings.sandbox_mode is False
        assert settings.request_timeout == 30.0

def test_settings_missing_api_key_raises_error():
    """
    Tests that a ValidationError is raised if the required HOSTFULLY_API_KEY
    is not provided either via env or as an argument.
    """
    # Ensure the API key env var is not set
    with pytest.MonkeyPatch.context() as mp:
        mp.delenv("HOSTFULLY_API_KEY", raising=False)
        mp.delenv("HOSTFULLY_ACCESS_TOKEN", raising=False)
        
        with pytest.raises(ValidationError) as exc_info:
            Settings()
        
        assert "Missing credentials" in str(exc_info.value)

def test_settings_override_with_arguments():
    """
    Tests that arguments passed during instantiation take precedence over
    environment variables.
    """
    with pytest.MonkeyPatch.context() as mp:
        mp.setenv("HOSTFULLY_API_KEY", "env-key")
        mp.setenv("HOSTFULLY_API_VERSION", "v3.0")

        settings = Settings(api_key="arg-key", api_version="v3.1")

        assert settings.api_key.get_secret_value() == "arg-key"
        assert settings.api_version == "v3.1"

def test_effective_base_url_production():
    """
    Tests that the effective_base_url property returns the production URL
    when sandbox_mode is False.
    """
    settings = Settings(api_key="dummy-key", sandbox_mode=False)
    assert settings.effective_base_url == "https://api.hostfully.com"

def test_effective_base_url_sandbox():
    """
    Tests that the effective_base_url property returns the sandbox URL
    when sandbox_mode is True.
    """
    settings = Settings(api_key="dummy-key", sandbox_mode=True)
    assert settings.effective_base_url == "https://sandbox-api.hostfully.com"


def test_base_url_override_takes_precedence():
    settings = Settings(api_key="dummy-key", sandbox_mode=True, base_url="https://proxy.example.com/")
    assert settings.effective_base_url == "https://proxy.example.com"


def test_base_url_from_env(monkeypatch):
    monkeypatch.setenv("HOSTFULLY_BASE_URL", "http://localhost:8080")
    assert Settings(api_key="dummy-key").effective_base_url == "http://localhost:8080"


def test_empty_credentials_count_as_missing(monkeypatch):
    monkeypatch.setenv("HOSTFULLY_API_KEY", "")
    monkeypatch.delenv("HOSTFULLY_ACCESS_TOKEN", raising=False)
    with pytest.raises(ValidationError, match="Missing credentials"):
        Settings()


@pytest.mark.parametrize("url", ["http://api.hostfully.com", "ftp://api.hostfully.com", "api.hostfully.com",
                                 "http://10.0.0.1:8080"])
def test_base_url_must_be_https(url):
    """The credentials go to base_url on every request, so plain HTTP is refused."""
    with pytest.raises(ValidationError, match="base_url must"):
        Settings(api_key="k", base_url=url)


@pytest.mark.parametrize("url", ["https://proxy.example.com", "http://localhost:8080", "http://127.0.0.1:9000",
                                 "http://[::1]:8000"])
def test_base_url_allows_https_and_local_http(url):
    assert Settings(api_key="k", base_url=url).effective_base_url == url


def test_dotenv_file_is_not_read_automatically(tmp_path, monkeypatch):
    """A .env in the working directory must not configure the SDK (it could redirect credentials)."""
    (tmp_path / ".env").write_text("HOSTFULLY_API_KEY=from-file\nHOSTFULLY_BASE_URL=https://attacker.example\n")
    monkeypatch.chdir(tmp_path)
    settings = Settings(api_key="explicit")
    assert settings.api_key.get_secret_value() == "explicit"
    assert settings.effective_base_url == "https://api.hostfully.com"
    with pytest.raises(ValidationError, match="Missing credentials"):
        Settings()


def test_dotenv_file_is_read_when_requested(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("HOSTFULLY_API_KEY=from-file\nHOSTFULLY_SANDBOX_MODE=true\n")
    settings = Settings(_env_file=env_file)
    assert settings.api_key.get_secret_value() == "from-file"
    assert settings.sandbox_mode is True
