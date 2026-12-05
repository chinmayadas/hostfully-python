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


class _CredentialAuth(httpx.Auth):
    """Holds a credential as a SecretStr and only unwraps it when setting the header."""

    def __init__(self, secret: SecretStr):
        self._secret = secret

    def __repr__(self) -> str:
        return f"{type(self).__name__}(**********)"

    def __reduce__(self):
        raise TypeError(f"{type(self).__name__} holds a credential and cannot be pickled")


class ApiKeyAuth(_CredentialAuth):
    """Adds the ``X-HOSTFULLY-APIKEY`` header to every request."""

    def __init__(self, api_key: SecretStr):
        super().__init__(api_key)

    def auth_flow(self, request: httpx.Request):
        request.headers["X-HOSTFULLY-APIKEY"] = self._secret.get_secret_value()
        yield request


class AccessTokenAuth(_CredentialAuth):
    """
    Sends a partner OAuth access token in the ``Authorization`` header.

    The token is sent exactly as given. A request that already carries an
    ``Authorization`` header (e.g. the ``/api/version`` endpoints, which take
    ``clientId:clientSecret``) keeps it.
    """

    def __init__(self, access_token: SecretStr):
        super().__init__(access_token)

    def auth_flow(self, request: httpx.Request):
        request.headers.setdefault("Authorization", self._secret.get_secret_value())
        yield request


def build_auth(api_key: Optional[SecretStr], access_token: Optional[SecretStr]) -> httpx.Auth:
    """The auth for the configured credentials; an access token takes precedence."""
    if access_token is not None:
        return AccessTokenAuth(access_token)
    if api_key is not None:
        return ApiKeyAuth(api_key)
    raise ValueError("Either an API key or an access token is required.")
