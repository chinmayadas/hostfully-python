"""
This module provides a custom authentication class for use with httpx,
handling the specific requirements of the Hostfully API.
"""
import httpx
from pydantic import SecretStr

class ApiKeyAuth(httpx.Auth):
    """
    Custom authentication class for httpx to handle Hostfully API Key authentication.

    This class is instantiated with the API key and attached to the httpx client.
    It automatically injects the required `X-HOSTFULLY-APIKEY` header into every
    outgoing request.
    """
    def __init__(self, api_key: SecretStr):
        self.api_key = api_key.get_secret_value()

    def auth_flow(self, request: httpx.Request):
        """
        Adds the X-HOSTFULLY-APIKEY header to the request.
        
        This is the core method called by httpx during the request cycle.
        """
        request.headers["X-HOSTFULLY-APIKEY"] = self.api_key
        yield request
