"""
This module provides a class for interacting with the Sub-Units
endpoint of the Hostfully API.
"""
from typing import List, Optional
from .base import BaseResource
from ..models.sub_unit import SubUnit
from ..models.api_wrapper import APIListResponse


class SubUnitsResource(BaseResource):
    """
    A class to interact with the Sub-Units endpoint.
    """
    def list(
        self,
        agency_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[SubUnit]:
        """
        Retrieves a paginated list of all sub-units for a specific agency.

        Args:
            agency_uid: The unique identifier of the agency.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of SubUnit objects
            and pagination metadata.
        """
        params = {}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return self._request(
            "GET",
            f"sub-units/{agency_uid}",
            params=params or None,
            response_model=SubUnit,
            is_list_response=True
        )

    async def alist(
        self,
        agency_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[SubUnit]:
        """
        Asynchronously retrieves a paginated list of all sub-units for an agency.

        Args:
            agency_uid: The unique identifier of the agency.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of SubUnit objects
            and pagination metadata.
        """
        params = {}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return await self._arequest(
            "GET",
            f"sub-units/{agency_uid}",
            params=params or None,
            response_model=SubUnit,
            is_list_response=True
        )