"""
This module provides a class for interacting with the Fees endpoint of the
Hostfully API.
"""
from typing import List, Optional
from .base import BaseResource
from ..models.fee import Fee, FeeCreate, FeeUpdate
from ..models.api_wrapper import APIListResponse


class FeesResource(BaseResource):
    """
    A class to interact with the Fees endpoint of the Hostfully API.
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
    ) -> APIListResponse[Fee]:
        """Returns a single list of all reviews from all pages."""
        params = self._prepare_list_params(
            property_uid, agency_uid, limit, updatedsince=updatedsince
        )
        return super()._list_all(
            "GET", "fees", response_model=Fee, params=params
        )

    def list(
        self,
        property_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[Fee]:
        """
        Retrieves a paginated list of all fees for a specific property.

        Args:
            property_uid: The unique identifier of the property.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of Fee objects
            and pagination metadata.
        """
        params = {"propertyUid": property_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return self._request(
            "GET",
            "fees",
            params=params,
            response_model=Fee,
            is_list_response=True
        )

    async def alist(
        self,
        property_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[Fee]:
        """
        Asynchronously retrieves a paginated list of all fees for a property.

        Args:
            property_uid: The unique identifier of the property.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of Fee objects
            and pagination metadata.
        """
        params = {"propertyUid": property_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return await self._arequest(
            "GET",
            "fees",
            params=params,
            response_model=Fee,
            is_list_response=True
        )

    def get(self, uid: str) -> Fee:
        """
        Retrieves a single fee by its UID.

        Args:
            uid: The unique identifier of the fee.

        Returns:
            A Fee object.
        """
        return self._request(
            "GET",
            f"fees/{uid}",
            response_model=Fee
        )

    async def aget(self, uid: str) -> Fee:
        """
        Asynchronously retrieves a single fee by its UID.

        Args:
            uid: The unique identifier of the fee.

        Returns:
            A Fee object.
        """
        return await self._arequest(
            "GET",
            f"fees/{uid}",
            response_model=Fee
        )

    def create(self, payload: FeeCreate) -> Fee:
        """
        Creates a new fee for a property.

        Args:
            payload: A FeeCreate object with the fee's details.

        Returns:
            The created Fee object.
        """
        # FIX: Use model_dump with by_alias=True and exclude_none=True
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_none=True)
        return self._request(
            "POST",
            "fees",
            json=payload_dict,
            response_model=Fee
        )

    async def acreate(self, payload: FeeCreate) -> Fee:
        """
        Asynchronously creates a new fee for a property.

        Args:
            payload: A FeeCreate object with the fee's details.

        Returns:
            The created Fee object.
        """
        # FIX: Use model_dump with by_alias=True and exclude_none=True
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_none=True)
        return await self._arequest(
            "POST",
            "fees",
            json=payload_dict,
            response_model=Fee
        )

    def update(self, uid: str, payload: FeeUpdate) -> Fee:
        """
        Updates an existing fee.

        Args:
            uid: The unique identifier of the fee to update.
            payload: A FeeUpdate object with the details to update.

        Returns:
            The updated Fee object.
        """
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_unset=True)
        return self._request(
            "PUT",
            f"fees/{uid}",
            json=payload_dict,
            response_model=Fee
        )

    async def aupdate(self, uid: str, payload: FeeUpdate) -> Fee:
        """
        Asynchronously updates an existing fee.

        Args:
            uid: The unique identifier of the fee to update.
            payload: A FeeUpdate object with the details to update.

        Returns:
            The updated Fee object.
        """
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_unset=True)
        return await self._arequest(
            "PUT",
            f"fees/{uid}",
            json=payload_dict,
            response_model=Fee
        )

    def delete(self, uid: str) -> None:
        """
        Deletes a specific fee by its UID.

        Args:
            uid: The unique identifier of the fee to delete.
        """
        self._request(
            "DELETE",
            f"fees/{uid}"
        )

    async def adelete(self, uid: str) -> None:
        """
        Asynchronously deletes a specific fee by their UID.

        Args:
            uid: The unique identifier of the fee to delete.
        """
        await self._arequest(
            "DELETE",
            f"fees/{uid}"
        )
