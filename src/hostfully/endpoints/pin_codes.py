"""
This module provides a class for interacting with the PIN Codes endpoint of the
Hostfully API.
"""
from typing import List, Optional
from .base import BaseResource
from ..models.pin_code import PinCode, PinCodeCreate
from ..models.api_wrapper import APIListResponse


class PinCodesResource(BaseResource):
    """
    A class to interact with the PIN Codes endpoint of the Hostfully API.
    """
    def list(
        self,
        property_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[PinCode]:
        """
        Retrieves a paginated list of all PIN codes for a specific property.

        Args:
            property_uid: The unique identifier of the property.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of PinCode objects
            and pagination metadata.
        """
        params = {"propertyUid": property_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return self._request(
            "GET",
            "pincodes",
            params=params,
            response_model=PinCode,
            is_list_response=True
        )

    async def alist(
        self,
        property_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[PinCode]:
        """
        Asynchronously retrieves a paginated list of PIN codes for a property.

        Args:
            property_uid: The unique identifier of the property.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of PinCode objects
            and pagination metadata.
        """
        params = {"propertyUid": property_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return await self._arequest(
            "GET",
            "pincodes",
            params=params,
            response_model=PinCode,
            is_list_response=True
        )

    def create(self, payload: PinCodeCreate) -> PinCode:
        """
        Creates a new PIN code for a property.

        Args:
            payload: A PinCodeCreate object with the PIN code's details.

        Returns:
            The created PinCode object.
        """
        return self._request(
            "POST",
            "pincodes",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=PinCode
        )

    async def acreate(self, payload: PinCodeCreate) -> PinCode:
        """
        Asynchronously creates a new PIN code for a property.

        Args:
            payload: A PinCodeCreate object with the PIN code's details.

        Returns:
            The created PinCode object.
        """
        return await self._arequest(
            "POST",
            "pincodes",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=PinCode
        )

    def delete(self, uid: str) -> None:
        """
        Deletes a specific PIN code by its UID.

        Args:
            uid: The unique identifier of the PIN code to delete.
        """
        self._request(
            "DELETE",
            f"pincodes/{uid}"
        )

    async def adelete(self, uid: str) -> None:
        """
        Asynchronously deletes a specific PIN code by its UID.

        Args:
            uid: The unique identifier of the PIN code to delete.
        """
        await self._arequest(
            "DELETE",
            f"pincodes/{uid}"
        )