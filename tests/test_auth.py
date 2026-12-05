"""
Unit tests for the authentication module.
"""
import httpx
import pytest
from pydantic import SecretStr
from pytest_httpx import HTTPXMock

from hostfully.auth import ApiKeyAuth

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