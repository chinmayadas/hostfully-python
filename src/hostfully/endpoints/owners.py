"""
This module provides a class for interacting with the Owners endpoint of the
Hostfully API.
"""
from typing import List, Optional
from .base import BaseResource
from ..models.owner import Owner, OwnerCreate, OwnerUpdate
from ..models.api_wrapper import APIListResponse


class OwnersResource(BaseResource):
    """
    A class to interact with the Owners endpoint of the Hostfully API.
    """
    def list(
        self,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[Owner]:
        """
        Retrieves a paginated list of all owners.

        Args:
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of Owner objects
            and pagination metadata.
        """
        params = {}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return self._request(
            "GET",
            "owners",
            params=params or None,
            response_model=Owner,
            is_list_response=True
        )

    async def alist(
        self,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[Owner]:
        """
        Asynchronously retrieves a paginated list of all owners.

        Args:
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of Owner objects
            and pagination metadata.
        """
        params = {}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return await self._arequest(
            "GET",
            "owners",
            params=params or None,
            response_model=Owner,
            is_list_response=True
        )

    def get(self, uid: str) -> Owner:
        """
        Retrieves a single owner by their UID.

        Args:
            uid: The unique identifier of the owner.

        Returns:
            An Owner object.
        """
        return self._request(
            "GET",
            f"owners/{uid}",
            response_model=Owner
        )

    async def aget(self, uid: str) -> Owner:
        """
        Asynchronously retrieves a single owner by their UID.

        Args:
            uid: The unique identifier of the owner.

        Returns:
            An Owner object.
        """
        return await self._arequest(
            "GET",
            f"owners/{uid}",
            response_model=Owner
        )

    def create(self, payload: OwnerCreate) -> Owner:
        """
        Creates a new owner.

        Args:
            payload: An OwnerCreate object with the owner's details.

        Returns:
            The created Owner object.
        """
        return self._request(
            "POST",
            "owners",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=Owner
        )

    async def acreate(self, payload: OwnerCreate) -> Owner:
        """
        Asynchronously creates a new owner.

        Args:
            payload: An OwnerCreate object with the owner's details.

        Returns:
            The created Owner object.
        """
        return await self._arequest(
            "POST",
            "owners",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=Owner
        )

    def update(self, uid: str, payload: OwnerUpdate) -> Owner:
        """
        Updates an existing owner.

        Args:
            uid: The unique identifier of the owner to update.
            payload: An OwnerUpdate object with the details to update.

        Returns:
            The updated Owner object.
        """
        return self._request(
            "PUT",
            f"owners/{uid}",
            json=payload.model_dump(mode="json", by_alias=True, exclude_unset=True),
            response_model=Owner
        )

    async def aupdate(self, uid: str, payload: OwnerUpdate) -> Owner:
        """
        Asynchronously updates an existing owner.

        Args:
            uid: The unique identifier of the owner to update.
            payload: An OwnerUpdate object with the details to update.

        Returns:
            The updated Owner object.
        """
        return await self._arequest(
            "PUT",
            f"owners/{uid}",
            json=payload.model_dump(mode="json", by_alias=True, exclude_unset=True),
            response_model=Owner
        )

    def delete(self, uid: str) -> None:
        """
        Deletes a specific owner by their UID.

        Args:
            uid: The unique identifier of the owner to delete.
        """
        self._request(
            "DELETE",
            f"owners/{uid}"
        )

    async def adelete(self, uid: str) -> None:
        """
        Asynchronously deletes a specific owner by their UID.

        Args:
            uid: The unique identifier of the owner to delete.
        """
        await self._arequest(
            "DELETE",
            f"owners/{uid}"
        )