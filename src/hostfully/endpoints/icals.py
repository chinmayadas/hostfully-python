"""
This module provides a class for interacting with the iCal endpoint of the
Hostfully API.
"""
from typing import List, Optional
from .base import BaseResource
from ..models.ical import ICal, ICalCreate
from ..models.api_wrapper import APIListResponse


class IcalsResource(BaseResource):
    """
    A class to interact with the iCal endpoint of the Hostfully API.
    """
    def list(
        self,
        property_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[ICal]:
        """
        Retrieves a paginated list of all iCal feeds for a specific property.

        Args:
            property_uid: The unique identifier of the property.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of ICal objects
            and pagination metadata.
        """
        params = {"propertyUid": property_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return self._request(
            "GET",
            "icals",
            params=params,
            response_model=ICal,
            is_list_response=True
        )

    async def alist(
        self,
        property_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[ICal]:
        """
        Asynchronously retrieves a paginated list of iCal feeds for a property.

        Args:
            property_uid: The unique identifier of the property.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of ICal objects
            and pagination metadata.
        """
        params = {"propertyUid": property_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return await self._arequest(
            "GET",
            "icals",
            params=params,
            response_model=ICal,
            is_list_response=True
        )

    def create(self, payload: ICalCreate) -> ICal:
        """
        Imports a new iCal feed for a property.

        Args:
            payload: An ICalCreate object with the iCal URL and property UID.

        Returns:
            The created ICal object.
        """
        # FIX: Use model_dump with by_alias=True to ensure camelCase keys.
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_none=True)
        return self._request(
            "POST",
            "icals",
            json=payload_dict,
            response_model=ICal
        )

    async def acreate(self, payload: ICalCreate) -> ICal:
        """
        Asynchronously imports a new iCal feed for a property.

        Args:
            payload: An ICalCreate object with the iCal URL and property UID.

        Returns:
            The created ICal object.
        """
        # FIX: Use model_dump with by_alias=True for the async method as well.
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_none=True)
        return await self._arequest(
            "POST",
            "icals",
            json=payload_dict,
            response_model=ICal
        )

    def delete(self, uid: str) -> None:
        """
        Deletes a specific iCal feed by its UID.

        Args:
            uid: The unique identifier of the iCal feed to delete.
        """
        self._request(
            "DELETE",
            f"icals/{uid}"
        )

    async def adelete(self, uid: str) -> None:
        """
        Asynchronously deletes a specific iCal feed by its UID.

        Args:
            uid: The unique identifier of the iCal feed to delete.
        """
        await self._arequest(
            "DELETE",
            f"icals/{uid}"
        )
