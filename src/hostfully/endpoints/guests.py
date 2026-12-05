"""
This module provides a class for interacting with the Guests
endpoint of the Hostfully API.
"""
from typing import List, Optional
from .base import BaseResource
from ..models.guest import (
    Guest,
    GuestCreate,
    GuestUpdate
)
from ..models.api_wrapper import APIListResponse


class GuestsResource(BaseResource):
    """
    A class to interact with the Guests endpoint.
    """
    def list(
        self,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[Guest]:
        """
        Retrieves a paginated list of all guests.

        Args:
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of Guest objects
            and pagination metadata.
        """
        params = {}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return self._request(
            "GET",
            "guests",
            params=params or None,
            response_model=Guest,
            is_list_response=True
        )

    async def alist(
        self,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[Guest]:
        """
        Asynchronously retrieves a paginated list of all guests.

        Args:
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of Guest objects
            and pagination metadata.
        """
        params = {}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return await self._arequest(
            "GET",
            "guests",
            params=params or None,
            response_model=Guest,
            is_list_response=True
        )

    def get(self, uid: str) -> Guest:
        """
        Retrieves a single guest by their UID.

        Args:
            uid: The unique identifier of the guest.

        Returns:
            A Guest object.
        """
        return self._request(
            "GET",
            f"guests/{uid}",
            response_model=Guest
        )

    async def aget(self, uid: str) -> Guest:
        """
        Asynchronously retrieves a single guest by their UID.

        Args:
            uid: The unique identifier of the guest.

        Returns:
            A Guest object.
        """
        return await self._arequest(
            "GET",
            f"guests/{uid}",
            response_model=Guest
        )


    def create(self, payload: GuestCreate) -> Guest:
        """
        Creates a new guest.

        Args:
            payload: A GuestCreate object with the guest's details.

        Returns:
            The created Guest object.
        """
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_none=True)
        return self._request(
            "POST",
            "guests",
            json=payload_dict,
            response_model=Guest
        )

    async def acreate(self, payload: GuestCreate) -> Guest:
        """
        Asynchronously creates a new guest.

        Args:
            payload: A GuestCreate object with the guest's details.

        Returns:
            The created Guest object.
        """
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_none=True)
        return await self._arequest(
            "POST",
            "guests",
            json=payload_dict,
            response_model=Guest
        )

    def update(self, uid: str, payload: GuestUpdate) -> Guest:
        """
        Updates an existing guest.

        Args:
            uid: The unique identifier of the guest to update.
            payload: A GuestUpdate object with the details to update.

        Returns:
            The updated Guest object.
        """
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_none=True)
        return self._request(
            "PUT",
            f"guests/{uid}",
            json=payload_dict,
            response_model=Guest
        )

    async def aupdate(self, uid: str, payload: GuestUpdate) -> Guest:
        """
        Asynchronously updates an existing guest.

        Args:
            uid: The unique identifier of the guest to update.
            payload: A GuestUpdate object with the details to update.

        Returns:
            The updated Guest object.
        """
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_none=True)
        return await self._arequest(
            "PUT",
            f"guests/{uid}",
            json=payload_dict,
            response_model=Guest
        )

    def delete(self, uid: str) -> None:
        """
        Deletes a specific guest by their UID.

        Args:
            uid: The unique identifier of the guest to delete.
        """
        self._request(
            "DELETE",
            f"guests/{uid}"
        )

    async def adelete(self, uid: str) -> None:
        """
        Asynchronously deletes a specific guest by their UID.

        Args:
            uid: The unique identifier of the guest to delete.
        """
        await self._arequest(
            "DELETE",
            f"guests/{uid}"
        )
