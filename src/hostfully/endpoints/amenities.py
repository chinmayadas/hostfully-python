"""
This module provides a class for interacting with the Amenities endpoint of the
Hostfully API.
"""
from typing import List, Optional
from .base import BaseResource
from ..models.amenity import Amenity, AmenityCreate, AmenityUpdate
from ..models.api_wrapper import APIListResponse


class AmenitiesResource(BaseResource):
    """
    A class to interact with the Amenities endpoint of the Hostfully API.
    """
    def list(
        self,
        property_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[Amenity]:
        """
        Retrieves a paginated list of all amenities for a specific property.

        Args:
            property_uid: The unique identifier of the property.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of Amenity objects
            and pagination metadata.
        """
        params = {"propertyUid": property_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return self._request(
            "GET",
            "amenities",
            params=params,
            response_model=Amenity,
            is_list_response=True
        )

    async def alist(
        self,
        property_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[Amenity]:
        """
        Asynchronously retrieves a paginated list of all amenities for a property.

        Args:
            property_uid: The unique identifier of the property.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of Amenity objects
            and pagination metadata.
        """
        params = {"propertyUid": property_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return await self._arequest(
            "GET",
            "amenities",
            params=params,
            response_model=Amenity,
            is_list_response=True
        )

    def create(self, payload: AmenityCreate) -> Amenity:
        """
        Creates a new amenity for a property.

        Args:
            payload: An AmenityCreate object with the amenity's details.

        Returns:
            The created Amenity object.
        """
        # FIX: The API expects a flat payload, not one nested under an 'amenity' key.
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_none=True)
        return self._request(
            "POST",
            "amenities",
            json=payload_dict,
            response_model=Amenity
        )

    async def acreate(self, payload: AmenityCreate) -> Amenity:
        """
        Asynchronously creates a new amenity for a property.

        Args:
            payload: An AmenityCreate object with the amenity's details.

        Returns:
            The created Amenity object.
        """
        # FIX: Apply the same flat payload structure for the async method.
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_none=True)
        return await self._arequest(
            "POST",
            "amenities",
            json=payload_dict,
            response_model=Amenity
        )

    def update(self, uid: str, payload: AmenityUpdate) -> Amenity:
        """
        Updates an existing amenity.

        Args:
            uid: The unique identifier of the amenity to update.
            payload: An AmenityUpdate object with the details to update.

        Returns:
            The updated Amenity object.
        """
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_unset=True)
        return self._request(
            "PUT",
            f"amenities/{uid}",
            json=payload_dict,
            response_model=Amenity
        )

    async def aupdate(self, uid: str, payload: AmenityUpdate) -> Amenity:
        """
        Asynchronously updates an existing amenity.

        Args:
            uid: The unique identifier of the amenity to update.
            payload: An AmenityUpdate object with the details to update.

        Returns:
            The updated Amenity object.
        """
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_unset=True)
        return await self._arequest(
            "PUT",
            f"amenities/{uid}",
            json=payload_dict,
            response_model=Amenity
        )

    def delete(self, uid: str) -> None:
        """
        Deletes a specific amenity by its UID.

        Args:
            uid: The unique identifier of the amenity to delete.
        """
        self._request(
            "DELETE",
            f"amenities/{uid}"
        )

    async def adelete(self, uid: str) -> None:
        """
        Asynchronously deletes a specific amenity by its UID.

        Args:
            uid: The unique identifier of the amenity to delete.
        """
        await self._arequest(
            "DELETE",
            f"amenities/{uid}"
        )
