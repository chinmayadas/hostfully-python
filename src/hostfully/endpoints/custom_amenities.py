"""
This module provides a class for interacting with the Custom Amenities
endpoint of the Hostfully API.
"""
from typing import List, Optional
from .base import BaseResource
from ..models.custom_amenity import (
    CustomAmenity,
    CustomAmenityCreate,
    CustomAmenityUpdate
)
from ..models.api_wrapper import APIListResponse


class CustomAmenitiesResource(BaseResource):
    """
    A class to interact with the Custom Amenities endpoint.
    """
    def list(
        self,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[CustomAmenity]:
        """
        Retrieves a paginated list of all custom amenities.

        Args:
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of CustomAmenity
            objects and pagination metadata.
        """
        params = {}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return self._request(
            "GET",
            "customamenities",
            params=params or None,
            response_model=CustomAmenity,
            is_list_response=True
        )

    async def alist(
        self,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[CustomAmenity]:
        """
        Asynchronously retrieves a paginated list of all custom amenities.

        Args:
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of CustomAmenity
            objects and pagination metadata.
        """
        params = {}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return await self._arequest(
            "GET",
            "customamenities",
            params=params or None,
            response_model=CustomAmenity,
            is_list_response=True
        )

    def create(self, payload: CustomAmenityCreate) -> CustomAmenity:
        """
        Creates a new custom amenity.

        Args:
            payload: A CustomAmenityCreate object with the amenity's details.

        Returns:
            The created CustomAmenity object.
        """
        return self._request(
            "POST",
            "customamenities",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=CustomAmenity
        )

    async def acreate(self, payload: CustomAmenityCreate) -> CustomAmenity:
        """
        Asynchronously creates a new custom amenity.

        Args:
            payload: A CustomAmenityCreate object with the amenity's details.

        Returns:
            The created CustomAmenity object.
        """
        return await self._arequest(
            "POST",
            "customamenities",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=CustomAmenity
        )

    def update(self, uid: str, payload: CustomAmenityUpdate) -> CustomAmenity:
        """
        Updates an existing custom amenity.

        Args:
            uid: The unique identifier of the amenity to update.
            payload: A CustomAmenityUpdate object with the details to update.

        Returns:
            The updated CustomAmenity object.
        """
        return self._request(
            "PUT",
            f"customamenities/{uid}",
            json=payload.model_dump(mode="json", by_alias=True, exclude_unset=True),
            response_model=CustomAmenity
        )

    async def aupdate(self, uid: str, payload: CustomAmenityUpdate) -> CustomAmenity:
        """
        Asynchronously updates an existing custom amenity.

        Args:
            uid: The unique identifier of the amenity to update.
            payload: A CustomAmenityUpdate object with the details to update.

        Returns:
            The updated CustomAmenity object.
        """
        return await self._arequest(
            "PUT",
            f"customamenities/{uid}",
            json=payload.model_dump(mode="json", by_alias=True, exclude_unset=True),
            response_model=CustomAmenity
        )

    def delete(self, uid: str) -> None:
        """
        Deletes a specific custom amenity by its UID.

        Args:
            uid: The unique identifier of the amenity to delete.
        """
        self._request(
            "DELETE",
            f"customamenities/{uid}"
        )

    async def adelete(self, uid: str) -> None:
        """
        Asynchronously deletes a specific custom amenity by its UID.

        Args:
            uid: The unique identifier of the amenity to delete.
        """
        await self._arequest(
            "DELETE",
            f"customamenities/{uid}"
        )