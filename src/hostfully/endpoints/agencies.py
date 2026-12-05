"""
This module provides a class for interacting with the Agencies
endpoint of the Hostfully API.
"""
from typing import List, Optional
from .base import BaseResource
from ..models.agency import Agency, AgencyUpdate
from ..models.api_wrapper import APIListResponse


class AgenciesResource(BaseResource):
    """
    A class to interact with the Agencies endpoint.
    """
    def list(
        self,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[Agency]:
        """
        Retrieves a paginated list of agencies.

        Args:
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of Agency objects
            and pagination metadata.
        """
        params = {}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return self._request(
            "GET",
            "agencies",
            params=params or None,
            response_model=Agency,
            is_list_response=True
        )

    async def alist(
        self,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[Agency]:
        """
        Asynchronously retrieves a paginated list of agencies.

        Args:
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of Agency objects
            and pagination metadata.
        """
        params = {}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return await self._arequest(
            "GET",
            "agencies",
            params=params or None,
            response_model=Agency,
            is_list_response=True
        )

    def get(self, uid: str) -> Agency:
        """
        Retrieves a single agency by its UID.

        Args:
            uid: The unique identifier of the agency.

        Returns:
            An Agency object.
        """
        return self._request(
            "GET",
            f"agencies/{uid}",
            response_model=Agency
        )

    async def aget(self, uid: str) -> Agency:
        """
        Asynchronously retrieves a single agency by its UID.

        Args:
            uid: The unique identifier of the agency.

        Returns:
            An Agency object.
        """
        return await self._arequest(
            "GET",
            f"agencies/{uid}",
            response_model=Agency
        )

    def update(self, uid: str, payload: AgencyUpdate) -> Agency:
        """
        Updates an existing agency.

        Args:
            uid: The unique identifier of the agency to update.
            payload: An AgencyUpdate object with the details to update.

        Returns:
            The updated Agency object.
        """
        return self._request(
            "PUT",
            f"agencies/{uid}",
            json=payload.model_dump(mode="json", by_alias=True, exclude_unset=True),
            response_model=Agency
        )

    async def aupdate(self, uid: str, payload: AgencyUpdate) -> Agency:
        """
        Asynchronously updates an existing agency.

        Args:
            uid: The unique identifier of the agency to update.
            payload: An AgencyUpdate object with the details to update.

        Returns:
            The updated Agency object.
        """
        return await self._arequest(
            "PUT",
            f"agencies/{uid}",
            json=payload.model_dump(mode="json", by_alias=True, exclude_unset=True),
            response_model=Agency
        )