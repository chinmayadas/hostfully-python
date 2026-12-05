"""
This module provides a class for interacting with the Available Property Rules
endpoint of the Hostfully API.
"""
from typing import List, Optional
from .base import BaseResource
from ..models.available_property_rule import AvailablePropertyRule
from ..models.api_wrapper import APIListResponse


class AvailablePropertyRulesResource(BaseResource):
    """
    A class to interact with the Available Property Rules endpoint.
    """
    def list(
        self,
        property_uid: Optional[str] = None,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[AvailablePropertyRule]:
        """
        Retrieves a paginated master list of all available property rules.

        Args:
            property_uid (Optional): The property UID to filter rules (if supported by API).
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of AvailablePropertyRule
            objects and pagination metadata.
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
            "available-property-rules",
            params=params or None,
            response_model=AvailablePropertyRule,
            is_list_response=True
        )

    async def alist(
        self,
        property_uid: Optional[str] = None,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[AvailablePropertyRule]:
        """
        Asynchronously retrieves a paginated master list of all property rules.

        Args:
            property_uid (Optional): The property UID to filter rules (if supported by API).
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of AvailablePropertyRule
            objects and pagination metadata.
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
            "available-property-rules",
            params=params or None,
            response_model=AvailablePropertyRule,
            is_list_response=True
        )