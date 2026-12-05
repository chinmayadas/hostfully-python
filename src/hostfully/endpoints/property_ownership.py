"""
This module provides a class for interacting with the Property Ownership
endpoint of the Hostfully API.
"""
from typing import List, Optional
from .base import BaseResource
from ..models.property_ownership import (
    PropertyOwnership,
    PropertyOwnershipCreate,
    PropertyOwnershipUpdate
)
from ..models.api_wrapper import APIListResponse


class PropertyOwnershipResource(BaseResource):
    """
    A class to interact with the Property Ownership endpoint.
    """
    def list(
        self,
        property_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[PropertyOwnership]:
        """
        Retrieves a paginated list of all ownership links for a specific property.

        Args:
            property_uid: The unique identifier of the property.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of PropertyOwnership
            objects and pagination metadata.
        """
        params = {"propertyUid": property_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return self._request(
            "GET",
            "property-ownership",
            params=params,
            response_model=PropertyOwnership,
            is_list_response=True
        )

    async def alist(
        self,
        property_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[PropertyOwnership]:
        """
        Asynchronously retrieves a paginated list of all ownership links for a property.

        Args:
            property_uid: The unique identifier of the property.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of PropertyOwnership
            objects and pagination metadata.
        """
        params = {"propertyUid": property_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return await self._arequest(
            "GET",
            "property-ownership",
            params=params,
            response_model=PropertyOwnership,
            is_list_response=True
        )

    def create(self, payload: PropertyOwnershipCreate) -> PropertyOwnership:
        """
        Creates a new ownership link between an owner and a property.

        Args:
            payload: A PropertyOwnershipCreate object with the link details.

        Returns:
            The created PropertyOwnership object.
        """
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_none=True)
        return self._request(
            "POST",
            "property-ownership",
            json=payload_dict,
            response_model=PropertyOwnership
        )

    async def acreate(self, payload: PropertyOwnershipCreate) -> PropertyOwnership:
        """
        Asynchronously creates a new ownership link.

        Args:
            payload: A PropertyOwnershipCreate object with the link details.

        Returns:
            The created PropertyOwnership object.
        """
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_none=True)
        return await self._arequest(
            "POST",
            "property-ownership",
            json=payload_dict,
            response_model=PropertyOwnership
        )

    def update(self, uid: str, payload: PropertyOwnershipUpdate) -> PropertyOwnership:
        """
        Updates an existing ownership link.

        Args:
            uid: The unique identifier of the ownership link to update.
            payload: A PropertyOwnershipUpdate object with the details to update.

        Returns:
            The updated PropertyOwnership object.
        """
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_none=True)
        return self._request(
            "PUT",
            f"property-ownership/{uid}",
            json=payload_dict,
            response_model=PropertyOwnership
        )

    async def aupdate(self, uid: str, payload: PropertyOwnershipUpdate) -> PropertyOwnership:
        """
        Asynchronously updates an existing ownership link.

        Args:
            uid: The unique identifier of the ownership link to update.
            payload: A PropertyOwnershipUpdate object with the details to update.

        Returns:
            The updated PropertyOwnership object.
        """
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_none=True)
        return await self._arequest(
            "PUT",
            f"property-ownership/{uid}",
            json=payload_dict,
            response_model=PropertyOwnership
        )

    def delete(self, uid: str) -> None:
        """
        Deletes a specific ownership link by its UID.

        Args:
            uid: The unique identifier of the ownership link to delete.
        """
        self._request(
            "DELETE",
            f"property-ownership/{uid}"
        )

    async def adelete(self, uid: str) -> None:
        """
        Asynchronously deletes a specific ownership link by its UID.

        Args:
            uid: The unique identifier of the ownership link to delete.
        """
        await self._arequest(
            "DELETE",
            f"property-ownership/{uid}"
        )