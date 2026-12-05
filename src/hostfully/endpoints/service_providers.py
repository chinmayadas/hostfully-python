"""
This module provides a class for interacting with the Service Providers
endpoint of the Hostfully API.
"""
from typing import List, Optional
from .base import BaseResource
from ..models.service_provider import (
    ServiceProvider,
    ServiceProviderCreate,
    ServiceProviderUpdate
)
from ..models.api_wrapper import APIListResponse


class ServiceProvidersResource(BaseResource):
    """
    A class to interact with the Service Providers endpoint.
    """
    def list(
        self,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[ServiceProvider]:
        """
        Retrieves a paginated list of all service providers.

        Args:
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of ServiceProvider
            objects and pagination metadata.
        """
        params = {}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return self._request(
            "GET",
            "serviceproviders",
            params=params or None,
            response_model=ServiceProvider,
            is_list_response=True
        )

    async def alist(
        self,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[ServiceProvider]:
        """
        Asynchronously retrieves a paginated list of all service providers.

        Args:
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of ServiceProvider
            objects and pagination metadata.
        """
        params = {}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return await self._arequest(
            "GET",
            "serviceproviders",
            params=params or None,
            response_model=ServiceProvider,
            is_list_response=True
        )

    def get(self, uid: str) -> ServiceProvider:
        """
        Retrieves a single service provider by their UID.

        Args:
            uid: The unique identifier of the service provider.

        Returns:
            A ServiceProvider object.
        """
        return self._request(
            "GET",
            f"serviceproviders/{uid}",
            response_model=ServiceProvider
        )

    async def aget(self, uid: str) -> ServiceProvider:
        """
        Asynchronously retrieves a single service provider by their UID.

        Args:
            uid: The unique identifier of the service provider.

        Returns:
            A ServiceProvider object.
        """
        return await self._arequest(
            "GET",
            f"serviceproviders/{uid}",
            response_model=ServiceProvider
        )

    def create(self, payload: ServiceProviderCreate) -> ServiceProvider:
        """
        Creates a new service provider.

        Args:
            payload: A ServiceProviderCreate object with the provider's details.

        Returns:
            The created ServiceProvider object.
        """
        return self._request(
            "POST",
            "serviceproviders",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=ServiceProvider
        )

    async def acreate(self, payload: ServiceProviderCreate) -> ServiceProvider:
        """
        Asynchronously creates a new service provider.

        Args:
            payload: A ServiceProviderCreate object with the provider's details.

        Returns:
            The created ServiceProvider object.
        """
        return await self._arequest(
            "POST",
            "serviceproviders",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=ServiceProvider
        )

    def update(self, uid: str, payload: ServiceProviderUpdate) -> ServiceProvider:
        """
        Updates an existing service provider.

        Args:
            uid: The unique identifier of the provider to update.
            payload: A ServiceProviderUpdate object with the details to update.

        Returns:
            The updated ServiceProvider object.
        """
        return self._request(
            "PUT",
            f"serviceproviders/{uid}",
            json=payload.model_dump(mode="json", by_alias=True, exclude_unset=True),
            response_model=ServiceProvider
        )

    async def aupdate(self, uid: str, payload: ServiceProviderUpdate) -> ServiceProvider:
        """
        Asynchronously updates an existing service provider.

        Args:
            uid: The unique identifier of the provider to update.
            payload: A ServiceProviderUpdate object with the details to update.

        Returns:
            The updated ServiceProvider object.
        """
        return await self._arequest(
            "PUT",
            f"serviceproviders/{uid}",
            json=payload.model_dump(mode="json", by_alias=True, exclude_unset=True),
            response_model=ServiceProvider
        )

    def delete(self, uid: str) -> None:
        """
        Deletes a specific service provider by their UID.

        Args:
            uid: The unique identifier of the provider to delete.
        """
        self._request(
            "DELETE",
            f"serviceproviders/{uid}"
        )

    async def adelete(self, uid: str) -> None:
        """
        Asynchronously deletes a specific service provider by their UID.

        Args:
            uid: The unique identifier of the provider to delete.
        """
        await self._arequest(
            "DELETE",
            f"serviceproviders/{uid}"
        )