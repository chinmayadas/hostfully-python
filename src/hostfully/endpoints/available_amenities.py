"""
This module provides a class for interacting with the Available Amenities
endpoint of the Hostfully API.
"""
from typing import List, Optional
from .base import BaseResource
from ..models.available_amenity import AvailableAmenity
from ..models.api_wrapper import APIListResponse


class AvailableAmenitiesResource(BaseResource):
    """
    A class to interact with the Available Amenities endpoint.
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
    ) -> APIListResponse[AvailableAmenity]:
        """Returns a single list of all reviews from all pages."""
        params = self._prepare_list_params(
            property_uid, agency_uid, limit, updatedsince=updatedsince
        )
        return super()._list_all(
            "GET", "available-amenities", response_model=AvailableAmenity, params=params
        )

    def list(
        self,
        property_uid: Optional[str] = None,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[AvailableAmenity]:
        """
        Retrieves a paginated master list of all available amenities.

        Args:
            property_uid (Optional): The property UID to filter amenities (if supported by API).
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of AvailableAmenity objects
            and pagination metadata.
        """
        params = {}
        if property_uid:
            params["propertyUid"] = property_uid
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return self._request(
            "GET",
            "available-amenities",
            params=params or None,
            response_model=AvailableAmenity,
            is_list_response=True
        )

    async def alist(
        self,
        property_uid: Optional[str] = None,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[AvailableAmenity]:
        """
        Asynchronously retrieves a paginated master list of all available amenities.

        Args:
            property_uid (Optional): The property UID to filter amenities (if supported by API).
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of AvailableAmenity objects
            and pagination metadata.
        """
        params = {}
        if property_uid:
            params["propertyUid"] = property_uid
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return await self._arequest(
            "GET",
            "available-amenities",
            params=params or None,
            response_model=AvailableAmenity,
            is_list_response=True
        )