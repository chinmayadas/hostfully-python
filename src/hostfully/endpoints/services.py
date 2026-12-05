"""
This module provides a class for interacting with the Services
endpoint of the Hostfully API.
"""
from typing import List, Optional
from .base import BaseResource
from ..models.service import (
    Service,
    ServiceCreate,
    ServiceUpdate
)
from ..models.api_wrapper import APIListResponse


class ServicesResource(BaseResource):
    """
    A class to interact with the Services endpoint.
    """
    def list(
        self,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[Service]:
        """
        Retrieves a paginated list of all services.

        Args:
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of Service objects
            and pagination metadata.
        """
        params = {}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return self._request(
            "GET",
            "services",
            params=params or None,
            response_model=Service,
            is_list_response=True
        )

    async def alist(
        self,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[Service]:
        """
        Asynchronously retrieves a paginated list of all services.

        Args:
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of Service objects
            and pagination metadata.
        """
        params = {}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return await self._arequest(
            "GET",
            "services",
            params=params or None,
            response_model=Service,
            is_list_response=True
        )

    def get(self, uid: str) -> Service:
        """
        Retrieves a single service by its UID.

        Args:
            uid: The unique identifier of the service.

        Returns:
            A Service object.
        """
        return self._request(
            "GET",
            f"services/{uid}",
            response_model=Service
        )

    async def aget(self, uid: str) -> Service:
        """
        Asynchronously retrieves a single service by its UID.

        Args:
            uid: The unique identifier of the service.

        Returns:
            A Service object.
        """
        return await self._arequest(
            "GET",
            f"services/{uid}",
            response_model=Service
        )

    def create(self, payload: ServiceCreate) -> Service:
        """
        Creates a new service.

        Args:
            payload: A ServiceCreate object with the service's details.

        Returns:
            The created Service object.
        """
        return self._request(
            "POST",
            "services",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=Service
        )

    async def acreate(self, payload: ServiceCreate) -> Service:
        """
        Asynchronously creates a new service.

        Args:
            payload: A ServiceCreate object with the service's details.

        Returns:
            The created Service object.
        """
        return await self._arequest(
            "POST",
            "services",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=Service
        )

    def update(self, uid: str, payload: ServiceUpdate) -> Service:
        """
        Updates an existing service.

        Args:
            uid: The unique identifier of the service to update.
            payload: A ServiceUpdate object with the details to update.

        Returns:
            The updated Service object.
        """
        return self._request(
            "PUT",
            f"services/{uid}",
            json=payload.model_dump(mode="json", by_alias=True, exclude_unset=True),
            response_model=Service
        )

    async def aupdate(self, uid: str, payload: ServiceUpdate) -> Service:
        """
        Asynchronously updates an existing service.

        Args:
            uid: The unique identifier of the service to update.
            payload: A ServiceUpdate object with the details to update.

        Returns:
            The updated Service object.
        """
        return await self._arequest(
            "PUT",
            f"services/{uid}",
            json=payload.model_dump(mode="json", by_alias=True, exclude_unset=True),
            response_model=Service
        )

    def delete(self, uid: str) -> None:
        """
        Deletes a specific service by its UID.

        Args:
            uid: The unique identifier of the service to delete.
        """
        self._request(
            "DELETE",
            f"services/{uid}"
        )

    async def adelete(self, uid: str) -> None:
        """
        Asynchronously deletes a specific service by its UID.

        Args:
            uid: The unique identifier of the service to delete.
        """
        await self._arequest(
            "DELETE",
            f"services/{uid}"
        )