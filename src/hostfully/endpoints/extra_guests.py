"""
This module provides a class for interacting with the Extra Guests
endpoint of the Hostfully API.
"""
from typing import List, Optional
from .base import BaseResource
from ..models.extra_guest import (
    ExtraGuest,
    ExtraGuestCreate,
    ExtraGuestUpdate
)
from ..models.api_wrapper import APIListResponse


class ExtraGuestsResource(BaseResource):
    """
    A class to interact with the Extra Guests endpoint.
    """
    def list(
        self,
        lead_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[ExtraGuest]:
        """
        Retrieves a paginated list of all extra guests for a specific lead/booking.

        Args:
            lead_uid: The unique identifier of the lead/booking.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of ExtraGuest objects
            and pagination metadata.
        """
        params = {}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return self._request(
            "GET",
            f"extra-guests/{lead_uid}",
            params=params,
            response_model=ExtraGuest,
            is_list_response=True
        )

    async def alist(
        self,
        lead_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[ExtraGuest]:
        """
        Asynchronously retrieves a paginated list of all extra guests for a lead/booking.

        Args:
            lead_uid: The unique identifier of the lead/booking.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of ExtraGuest objects
            and pagination metadata.
        """
        params = {}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return await self._arequest(
            "GET",
            f"extra-guests/{lead_uid}",
            params=params,
            response_model=ExtraGuest,
            is_list_response=True
        )

    def create(self, payload: ExtraGuestCreate) -> ExtraGuest:
        """
        Creates a new extra guest for a booking.

        Args:
            payload: An ExtraGuestCreate object with the guest's details.

        Returns:
            The created ExtraGuest object.
        """
        # FIX: Use model_dump with by_alias=True to ensure camelCase keys.
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_none=True)
        return self._request(
            "POST",
            "extra-guests",
            json=payload_dict,
            response_model=ExtraGuest
        )

    async def acreate(self, payload: ExtraGuestCreate) -> ExtraGuest:
        """
        Asynchronously creates a new extra guest for a booking.

        Args:
            payload: An ExtraGuestCreate object with the guest's details.

        Returns:
            The created ExtraGuest object.
        """
        # FIX: Use model_dump with by_alias=True for the async method as well.
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_none=True)
        return await self._arequest(
            "POST",
            "extra-guests",
            json=payload_dict,
            response_model=ExtraGuest
        )

    def update(self, uid: str, payload: ExtraGuestUpdate) -> ExtraGuest:
        """
        Updates an existing extra guest.

        Args:
            uid: The unique identifier of the extra guest to update.
            payload: An ExtraGuestUpdate object with the details to update.

        Returns:
            The updated ExtraGuest object.
        """
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_unset=True)
        return self._request(
            "PUT",
            f"extra-guests/{uid}",
            json=payload_dict,
            response_model=ExtraGuest
        )

    async def aupdate(self, uid: str, payload: ExtraGuestUpdate) -> ExtraGuest:
        """
        Asynchronously updates an existing extra guest.

        Args:
            uid: The unique identifier of the extra guest to update.
            payload: An ExtraGuestUpdate object with the details to update.

        Returns:
            The updated ExtraGuest object.
        """
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_unset=True)
        return await self._arequest(
            "PUT",
            f"extra-guests/{uid}",
            json=payload_dict,
            response_model=ExtraGuest
        )

    def delete(self, uid: str) -> None:
        """
        Deletes a specific extra guest by their UID.

        Args:
            uid: The unique identifier of the extra guest to delete.
        """
        self._request(
            "DELETE",
            f"extra-guests/{uid}"
        )

    async def adelete(self, uid: str) -> None:
        """
        Asynchronously deletes a specific extra guest by their UID.

        Args:
            uid: The unique identifier of the extra guest to delete.
        """
        await self._arequest(
            "DELETE",
            f"extra-guests/{uid}"
        )
