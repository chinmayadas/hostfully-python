"""
This module provides a class for interacting with the Rooms endpoint of the
Hostfully API.
"""
from typing import List, Optional
from .base import BaseResource
from ..models.room import Room, RoomCreate, RoomUpdate
from ..models.api_wrapper import APIListResponse


class RoomsResource(BaseResource):
    """
    A class to interact with the Rooms endpoint of the Hostfully API.
    """

    def _prepare_list_params(
        self,
        property_uid: Optional[str] = None,
        agency_uid: Optional[str] = None,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None,
        updatedsince: Optional[str] = None,
    ) -> dict:
        """Builds the dictionary of query parameters for list methods."""
        params = {}
        if property_uid:
            params["propertyUid"] = property_uid
        if agency_uid:
            params["agencyUid"] = agency_uid
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after
        if updatedsince:
            params["updatedSince"] = updatedsince
        return params

    def list_all(
        self,
        property_uid: Optional[str] = None,
        agency_uid: Optional[str] = None,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None,
        updatedsince: Optional[str] = None,
    ) -> APIListResponse[Room]:
        """Returns a single list of all reviews from all pages."""
        params = self._prepare_list_params(
            property_uid, agency_uid, limit, updatedsince=updatedsince
        )
        return super()._list_all(
            "GET", "rooms", response_model=Room, params=params
        )

    def list(
        self,
        property_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[Room]:
        """
        Retrieves a paginated list of all rooms for a specific property.

        Args:
            property_uid: The unique identifier of the property.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of Room objects
            and pagination metadata.
        """
        params = {"propertyUid": property_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return self._request(
            "GET",
            "rooms",
            params=params,
            response_model=Room,
            is_list_response=True
        )

    async def alist(
        self,
        property_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[Room]:
        """
        Asynchronously retrieves a paginated list of all rooms for a property.

        Args:
            property_uid: The unique identifier of the property.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of Room objects
            and pagination metadata.
        """
        params = {"propertyUid": property_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return await self._arequest(
            "GET",
            "rooms",
            params=params,
            response_model=Room,
            is_list_response=True
        )

    def create(self, payload: RoomCreate) -> Room:
        """
        Creates a new room for a property.

        Args:
            payload: A RoomCreate object with the room's details.

        Returns:
            The created Room object.
        """
        return self._request(
            "POST",
            "rooms",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=Room
        )

    async def acreate(self, payload: RoomCreate) -> Room:
        """
        Asynchronously creates a new room for a property.

        Args:
            payload: A RoomCreate object with the room's details.

        Returns:
            The created Room object.
        """
        return await self._arequest(
            "POST",
            "rooms",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=Room
        )

    def update(self, uid: str, payload: RoomUpdate) -> Room:
        """
        Updates an existing room.

        Args:
            uid: The unique identifier of the room to update.
            payload: A RoomUpdate object with the details to update.

        Returns:
            The updated Room object.
        """
        return self._request(
            "PUT",
            f"rooms/{uid}",
            json=payload.model_dump(mode="json", by_alias=True, exclude_unset=True),
            response_model=Room
        )

    async def aupdate(self, uid: str, payload: RoomUpdate) -> Room:
        """
        Asynchronously updates an existing room.

        Args:
            uid: The unique identifier of the room to update.
            payload: A RoomUpdate object with the details to update.

        Returns:
            The updated Room object.
        """
        return await self._arequest(
            "PUT",
            f"rooms/{uid}",
            json=payload.model_dump(mode="json", by_alias=True, exclude_unset=True),
            response_model=Room
        )

    def delete(self, uid: str) -> None:
        """
        Deletes a specific room by its UID.

        Args:
            uid: The unique identifier of the room to delete.
        """
        self._request(
            "DELETE",
            f"rooms/{uid}"
        )

    async def adelete(self, uid: str) -> None:
        """
        Asynchronously deletes a specific room by its UID.

        Args:
            uid: The unique identifier of the room to delete.
        """
        await self._arequest(
            "DELETE",
            f"rooms/{uid}"
        )