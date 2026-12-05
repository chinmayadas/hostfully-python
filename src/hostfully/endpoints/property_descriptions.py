"""
This module provides a class for interacting with the Property Descriptions
endpoint of the Hostfully API.
"""
import json
from typing import List, Optional
from .base import BaseResource
from ..models.property_description import (
    PropertyDescription,
    PropertyDescriptionCreate,
    PropertyDescriptionUpdate
)
from ..models.api_wrapper import APIListResponse


class PropertyDescriptionsResource(BaseResource):
    """
    A class to interact with the Property Descriptions endpoint.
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
    ) -> APIListResponse[PropertyDescription]:
        """Returns a single list of all reviews from all pages."""
        params = self._prepare_list_params(
            property_uid, agency_uid, limit, updatedsince=updatedsince
        )
        return super()._list_all(
            "GET", "property-descriptions", response_model=PropertyDescription, params=params
        )

    def list(
        self,
        property_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[PropertyDescription]:
        """
        Retrieves a paginated list of all descriptions for a specific property.

        Args:
            property_uid: The unique identifier of the property.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of PropertyDescription
            objects and pagination metadata.
        """
        params = {"propertyUid": property_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return self._request(
            "GET",
            "property-descriptions",
            params=params,
            response_model=PropertyDescription,
            is_list_response=True
        )

    async def alist(
        self,
        property_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[PropertyDescription]:
        """
        Asynchronously retrieves a paginated list of all descriptions for a property.

        Args:
            property_uid: The unique identifier of the property.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of PropertyDescription
            objects and pagination metadata.
        """
        params = {"propertyUid": property_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return await self._arequest(
            "GET",
            "property-descriptions",
            params=params,
            response_model=PropertyDescription,
            is_list_response=True
        )

    def create(self, payload: PropertyDescriptionCreate) -> PropertyDescription:
        """
        Creates a new property description.

        Args:
            payload: A PropertyDescriptionCreate object.

        Returns:
            The created PropertyDescription object.
        """
        # FIX: Use model_dump with by_alias=True to ensure camelCase keys.
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_none=True)
        return self._request(
            "POST",
            "property-descriptions",
            json=payload_dict,
            response_model=PropertyDescription
        )

    async def acreate(self, payload: PropertyDescriptionCreate) -> PropertyDescription:
        """
        Asynchronously creates a new property description.

        Args:
            payload: A PropertyDescriptionCreate object.

        Returns:
            The created PropertyDescription object.
        """
        # FIX: Use model_dump with by_alias=True for the async method as well.
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_none=True)
        return await self._arequest(
            "POST",
            "property-descriptions",
            json=payload_dict,
            response_model=PropertyDescription
        )

    def update(self, uid: str, payload: PropertyDescriptionUpdate) -> PropertyDescription:
        """
        Updates an existing property description.

        Args:
            uid: The unique identifier of the description to update.
            payload: A PropertyDescriptionUpdate object with the details.

        Returns:
            The updated PropertyDescription object.
        """
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_unset=True)
        return self._request(
            "PUT",
            f"property-descriptions/{uid}",
            json=payload_dict,
            response_model=PropertyDescription
        )

    async def aupdate(self, uid: str, payload: PropertyDescriptionUpdate) -> PropertyDescription:
        """
        Asynchronously updates an existing property description.

        Args:
            uid: The unique identifier of the description to update.
            payload: A PropertyDescriptionUpdate object with the details.

        Returns:
            The updated PropertyDescription object.
        """
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_unset=True)
        return await self._arequest(
            "PUT",
            f"property-descriptions/{uid}",
            json=payload_dict,
            response_model=PropertyDescription
        )

    def delete(self, uid: str) -> None:
        """
        Deletes a specific property description by its UID.

        Args:
            uid: The unique identifier of the description to delete.
        """
        self._request(
            "DELETE",
            f"property-descriptions/{uid}"
        )

    async def adelete(self, uid: str) -> None:
        """
        Asynchronously deletes a specific property description by its UID.

        Args:
            uid: The unique identifier of the description to delete.
        """
        await self._arequest(
            "DELETE",
            f"property-descriptions/{uid}"
        )