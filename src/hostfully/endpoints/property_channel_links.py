"""
This module provides a class for interacting with the Property Channel Links
endpoint of the Hostfully API.
"""
from typing import List, Optional
from .base import BaseResource
from ..models.property_channel_link import PropertyChannelLink
from ..models.api_wrapper import APIListResponse


class PropertyChannelLinksResource(BaseResource):
    """
    A class to interact with the Property Channel Links endpoint.
    """
    def list(
        self,
        agency_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[PropertyChannelLink]:
        """
        Retrieves a paginated list of all property-channel links for an agency.

        Args:
            agency_uid: The unique identifier of the agency.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of PropertyChannelLink
            objects and pagination metadata.
        """
        params = {"agencyUid": agency_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return self._request(
            "GET",
            "property-channel-links",
            params=params,
            response_model=PropertyChannelLink,
            is_list_response=True
        )

    async def alist(
        self,
        agency_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[PropertyChannelLink]:
        """
        Asynchronously retrieves a paginated list of all property-channel links.

        Args:
            agency_uid: The unique identifier of the agency.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of PropertyChannelLink
            objects and pagination metadata.
        """
        params = {"agencyUid": agency_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return await self._arequest(
            "GET",
            "property-channel-links",
            params=params,
            response_model=PropertyChannelLink,
            is_list_response=True
        )