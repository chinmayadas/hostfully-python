"""
Unit tests for the authentication module.
"""
import httpx
import pytest
from pydantic import SecretStr
from pytest_httpx import HTTPXMock

from hostfully import AsyncClient, Client, Settings
from hostfully.auth import AccessTokenAuth, ApiKeyAuth, build_auth

def test_api_key_auth_adds_header():
    """
    Tests that the ApiKeyAuth class correctly adds the X-HOSTFULLY-APIKEY
    header to an httpx request.
    """
    api_key = "my-secret-api-key"
    auth = ApiKeyAuth(api_key=SecretStr(api_key))
    
    request = httpx.Request("GET", "https://api.hostfully.com/test")
    
    auth_flow = auth.auth_flow(request)
    updated_request = next(auth_flow)
    
    assert "X-HOSTFULLY-APIKEY" in updated_request.headers
    assert updated_request.headers["X-HOSTFULLY-APIKEY"] == api_key

def test_api_key_auth_integration_with_client(httpx_mock: HTTPXMock):
    """
    Tests that the ApiKeyAuth class integrates correctly with an httpx.Client
    when a request is actually sent.
    """
    api_key = "my-secret-api-key"
    auth = ApiKeyAuth(api_key=SecretStr(api_key))

    # Mock the response for the test request
    httpx_mock.add_response(url="https://api.hostfully.com/test")

    # The client will automatically use the auth object to add the header
    with httpx.Client(auth=auth) as client:
        # Actually send the request to trigger the auth flow
        client.get("https://api.hostfully.com/test")

    # Inspect the request that was sent to the mock
    sent_requests = httpx_mock.get_requests()
    assert len(sent_requests) == 1
    assert "X-HOSTFULLY-APIKEY" in sent_requests[0].headers
    assert sent_requests[0].headers["X-HOSTFULLY-APIKEY"] == api_key

# --- partner access tokens --------------------------------------------------------


def test_access_token_is_sent_in_authorization_header(httpx_mock: HTTPXMock, monkeypatch):
    monkeypatch.delenv("HOSTFULLY_API_KEY", raising=False)
    httpx_mock.add_response(json={"agencies": []})
    client = Client(settings=Settings(access_token="Bearer jwt-token", base_url="https://api.test",
                                      allow_custom_base_url=True))
    client.agencies.list()
    request = httpx_mock.get_request()
    assert request.headers["Authorization"] == "Bearer jwt-token"
    assert "X-HOSTFULLY-APIKEY" not in request.headers


def test_access_token_argument_overrides_environment_key(httpx_mock: HTTPXMock, monkeypatch):
    monkeypatch.setenv("HOSTFULLY_API_KEY", "env-key")
    monkeypatch.setenv("HOSTFULLY_BASE_URL", "https://api.test")
    monkeypatch.setenv("HOSTFULLY_ALLOW_CUSTOM_BASE_URL", "true")
    httpx_mock.add_response(json={"agencies": []})
    Client(access_token="token-1").agencies.list()
    assert httpx_mock.get_request().headers["Authorization"] == "token-1"


@pytest.mark.asyncio
async def test_async_client_accepts_access_token(httpx_mock: HTTPXMock, monkeypatch):
    monkeypatch.setenv("HOSTFULLY_BASE_URL", "https://api.test")
    monkeypatch.setenv("HOSTFULLY_ALLOW_CUSTOM_BASE_URL", "true")
    httpx_mock.add_response(json={"agencies": []})
    async with AsyncClient(access_token="token-2") as client:
        await client.agencies.alist()
    assert httpx_mock.get_request().headers["Authorization"] == "token-2"


def test_explicit_authorization_header_is_not_overwritten():
    auth = AccessTokenAuth(SecretStr("token"))
    request = httpx.Request("GET", "https://api.test/api/version", headers={"Authorization": "id:secret"})
    assert next(auth.auth_flow(request)).headers["Authorization"] == "id:secret"


def test_build_auth_requires_credentials():
    with pytest.raises(ValueError):
        build_auth(None, None)


def test_explicit_api_key_beats_an_access_token_from_the_environment(httpx_mock: HTTPXMock, monkeypatch):
    monkeypatch.setenv("HOSTFULLY_ACCESS_TOKEN", "ambient-token")
    httpx_mock.add_response(json={"agencies": []})
    Client(api_key="explicit-key").agencies.list()
    request = httpx_mock.get_request()
    assert request.headers["X-HOSTFULLY-APIKEY"] == "explicit-key"
    assert "Authorization" not in request.headers


def test_auth_objects_mask_and_refuse_to_pickle_credentials():
    import pickle
    for auth in (ApiKeyAuth(SecretStr("value-123")), AccessTokenAuth(SecretStr("value-123"))):
        assert "value-123" not in repr(auth)
        assert "value-123" not in repr(vars(auth))
        with pytest.raises(TypeError, match="cannot be pickled"):
            pickle.dumps(auth)
