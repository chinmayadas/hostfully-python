"""
Unit tests for the configuration module.
"""
import pytest

from hostfully.exceptions import APIConfigurationError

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
        
        with pytest.raises(APIConfigurationError) as exc_info:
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
    settings = Settings(api_key="dummy-key", sandbox_mode=True, base_url="https://proxy.example.com/",
                        allow_custom_base_url=True)
    assert settings.effective_base_url == "https://proxy.example.com"


def test_base_url_from_env(monkeypatch):
    monkeypatch.setenv("HOSTFULLY_BASE_URL", "http://localhost:8080")
    assert Settings(api_key="dummy-key").effective_base_url == "http://localhost:8080"


def test_empty_credentials_count_as_missing(monkeypatch):
    monkeypatch.setenv("HOSTFULLY_API_KEY", "")
    monkeypatch.delenv("HOSTFULLY_ACCESS_TOKEN", raising=False)
    with pytest.raises(APIConfigurationError, match="Missing credentials"):
        Settings()


@pytest.mark.parametrize("url", ["http://api.hostfully.com", "ftp://api.hostfully.com", "api.hostfully.com",
                                 "http://10.0.0.1:8080"])
def test_base_url_must_be_https(url):
    """The credentials go to base_url on every request, so plain HTTP is refused."""
    with pytest.raises(APIConfigurationError, match="base_url must"):
        Settings(api_key="k", base_url=url)


@pytest.mark.parametrize("url", ["https://api.hostfully.com", "https://sandbox-api.hostfully.com",
                                 "https://sandbox.hostfully.com", "http://localhost:8080", "http://127.0.0.1:9000",
                                 "http://[::1]:8000", "https://localhost:8443"])
def test_base_url_allows_hostfully_hosts_and_localhost(url):
    assert Settings(api_key="k", base_url=url).effective_base_url == url


def test_other_hosts_need_an_explicit_opt_in():
    with pytest.raises(APIConfigurationError, match="not a Hostfully host"):
        Settings(api_key="k", base_url="https://proxy.example.com")
    allowed = Settings(api_key="k", base_url="https://proxy.example.com/prefix", allow_custom_base_url=True)
    assert allowed.effective_base_url == "https://proxy.example.com/prefix"


def test_custom_host_opt_in_from_environment(monkeypatch):
    monkeypatch.setenv("HOSTFULLY_BASE_URL", "https://proxy.example.com")
    with pytest.raises(APIConfigurationError):
        Settings(api_key="k")
    monkeypatch.setenv("HOSTFULLY_ALLOW_CUSTOM_BASE_URL", "true")
    assert Settings(api_key="k").effective_base_url == "https://proxy.example.com"


@pytest.mark.parametrize("url, problem", [
    ("https://user:hunter2@api.hostfully.com", "user name or password"),
    ("https://api.hostfully.com?token=1", "query string"),
    ("https://api.hostfully.com#fragment", "fragment"),
])
def test_base_url_rejects_userinfo_query_and_fragment(url, problem):
    with pytest.raises(APIConfigurationError, match=problem) as info:
        Settings(api_key="k", base_url=url, allow_custom_base_url=True)
    assert "hunter2" not in str(info.value)


def test_assigning_base_url_later_is_validated_too():
    settings = Settings(api_key="k")
    with pytest.raises(APIConfigurationError):
        settings.base_url = "http://evil.example"
    with pytest.raises(APIConfigurationError):
        settings.base_url = "https://evil.example"


def test_client_rechecks_settings_copied_without_validation():
    from hostfully import Client
    bypassed = Settings(api_key="k").model_copy(update={"base_url": "http://evil.example"})
    with pytest.raises(APIConfigurationError):
        Client(settings=bypassed)


@pytest.mark.parametrize("field", ["api_key", "access_token"])
def test_credentials_with_control_characters_are_rejected_without_echo(field):
    with pytest.raises(APIConfigurationError, match="control characters") as info:
        Settings(**{field: "secret-value\r\nX-Injected: 1"})
    assert "secret-value" not in str(info.value)


def test_credentials_are_trimmed():
    assert Settings(api_key="  key-with-spaces  ").api_key.get_secret_value() == "key-with-spaces"


def test_dotenv_file_is_not_read_automatically(tmp_path, monkeypatch):
    """A .env in the working directory must not configure the SDK (it could redirect credentials)."""
    (tmp_path / ".env").write_text("HOSTFULLY_API_KEY=from-file\nHOSTFULLY_BASE_URL=https://attacker.example\n")
    monkeypatch.chdir(tmp_path)
    settings = Settings(api_key="explicit")
    assert settings.api_key.get_secret_value() == "explicit"
    assert settings.effective_base_url == "https://api.hostfully.com"
    with pytest.raises(APIConfigurationError, match="Missing credentials"):
        Settings()


def test_dotenv_file_is_read_when_requested(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("HOSTFULLY_API_KEY=from-file\nHOSTFULLY_SANDBOX_MODE=true\n")
    settings = Settings(_env_file=env_file)
    assert settings.api_key.get_secret_value() == "from-file"
    assert settings.sandbox_mode is True
