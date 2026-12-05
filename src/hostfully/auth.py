"""
Authentication for the Hostfully API.

Hostfully documents two schemes (see the OpenAPI ``securitySchemes``):

* ``Agency-API-key``: premium customers send their agency API key in the
  ``X-HOSTFULLY-APIKEY`` header (:class:`ApiKeyAuth`).
* ``JWT-Authentication``: partner integrations send the OAuth access token
  obtained through Hostfully's partner OAuth flow in the ``Authorization``
  header (:class:`AccessTokenAuth`).
"""
from typing import Optional

import httpx
from pydantic import SecretStr


class ApiKeyAuth(httpx.Auth):
    """Adds the ``X-HOSTFULLY-APIKEY`` header to every request."""

    def __init__(self, api_key: SecretStr):
        self.api_key = api_key.get_secret_value()

    def auth_flow(self, request: httpx.Request):
        request.headers["X-HOSTFULLY-APIKEY"] = self.api_key
        yield request


class AccessTokenAuth(httpx.Auth):
    """
    Sends a partner OAuth access token in the ``Authorization`` header.

    The token is sent exactly as given. A request that already carries an
    ``Authorization`` header (e.g. the ``/api/version`` endpoints, which take
    ``clientId:clientSecret``) keeps it.
    """

    def __init__(self, access_token: SecretStr):
        self.access_token = access_token.get_secret_value()

    def auth_flow(self, request: httpx.Request):
        request.headers.setdefault("Authorization", self.access_token)
        yield request


def build_auth(api_key: Optional[SecretStr], access_token: Optional[SecretStr]) -> httpx.Auth:
    """The auth for the configured credentials; an access token takes precedence."""
    if access_token is not None:
        return AccessTokenAuth(access_token)
    if api_key is not None:
        return ApiKeyAuth(api_key)
    raise ValueError("Either an API key or an access token is required.")
