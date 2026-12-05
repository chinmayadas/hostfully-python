"""
This module provides a class for interacting with the API Version
endpoint of the Hostfully API.
"""
from .base import BaseResource
from ..models.version import Version


class VersionResource(BaseResource):
    """
    A class to interact with the API Version endpoint.
    """
    def get(self) -> Version:
        """
        Retrieves the current API version for the account.

        Returns:
            A Version object.
        """
        return self._request(
            "GET",
            "version",
            response_model=Version
        )

    async def aget(self) -> Version:
        """
        Asynchronously retrieves the current API version for the account.

        Returns:
            A Version object.
        """
        return await self._arequest(
            "GET",
            "version",
            response_model=Version
        )