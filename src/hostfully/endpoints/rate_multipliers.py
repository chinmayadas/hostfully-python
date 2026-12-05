"""
This module provides a class for interacting with the Rate Multipliers
endpoint of the Hostfully API.
"""
from typing import List, Optional
from .base import BaseResource
from ..models.rate_multiplier import (
    RateMultiplier,
    RateMultiplierCreate,
    RateMultiplierUpdate
)
from ..models.api_wrapper import APIListResponse


class RateMultipliersResource(BaseResource):
    """
    A class to interact with the Rate Multipliers endpoint.
    """
    def list(
        self,
        agency_uid: str,
        property_uid: Optional[str] = None,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[RateMultiplier]:
        """
        Retrieves a paginated list of all rate multipliers for an agency or specific property.

        Args:
            agency_uid: The unique identifier of the agency (required).
            property_uid (Optional): The unique identifier of the property to filter by.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of RateMultiplier
            objects and pagination metadata.
        """
        params = {"agencyUid": agency_uid}
        if property_uid:
            params["propertyUid"] = property_uid
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return self._request(
            "GET",
            "rate-multipliers",
            params=params,
            response_model=RateMultiplier,
            is_list_response=True
        )

    async def alist(
        self,
        agency_uid: str,
        property_uid: Optional[str] = None,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[RateMultiplier]:
        """
        Asynchronously retrieves a paginated list of rate multipliers for an agency or specific property.

        Args:
            agency_uid: The unique identifier of the agency (required).
            property_uid (Optional): The unique identifier of the property to filter by.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of RateMultiplier
            objects and pagination metadata.
        """
        params = {"agencyUid": agency_uid}
        if property_uid:
            params["propertyUid"] = property_uid
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return await self._arequest(
            "GET",
            "rate-multipliers",
            params=params,
            response_model=RateMultiplier,
            is_list_response=True
        )

    def create(self, payload: RateMultiplierCreate) -> RateMultiplier:
        """
        Creates a new rate multiplier for a property.

        Args:
            payload: A RateMultiplierCreate object with the multiplier's details.

        Returns:
            The created RateMultiplier object.
        """
        return self._request(
            "POST",
            "rate-multipliers",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=RateMultiplier
        )

    async def acreate(self, payload: RateMultiplierCreate) -> RateMultiplier:
        """
        Asynchronously creates a new rate multiplier for a property.

        Args:
            payload: A RateMultiplierCreate object with the multiplier's details.

        Returns:
            The created RateMultiplier object.
        """
        return await self._arequest(
            "POST",
            "rate-multipliers",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=RateMultiplier
        )

    def update(self, uid: str, payload: RateMultiplierUpdate) -> RateMultiplier:
        """
        Updates an existing rate multiplier.

        Args:
            uid: The unique identifier of the rate multiplier to update.
            payload: A RateMultiplierUpdate object with the details to update.

        Returns:
            The updated RateMultiplier object.
        """
        return self._request(
            "PUT",
            f"rate-multipliers/{uid}",
            json=payload.model_dump(mode="json", by_alias=True, exclude_unset=True),
            response_model=RateMultiplier
        )

    async def aupdate(self, uid: str, payload: RateMultiplierUpdate) -> RateMultiplier:
        """
        Asynchronously updates an existing rate multiplier.

        Args:
            uid: The unique identifier of the rate multiplier to update.
            payload: A RateMultiplierUpdate object with the details to update.

        Returns:
            The updated RateMultiplier object.
        """
        return await self._arequest(
            "PUT",
            f"rate-multipliers/{uid}",
            json=payload.model_dump(mode="json", by_alias=True, exclude_unset=True),
            response_model=RateMultiplier
        )

    def delete(self, uid: str) -> None:
        """
        Deletes a specific rate multiplier by its UID.

        Args:
            uid: The unique identifier of the rate multiplier to delete.
        """
        self._request(
            "DELETE",
            f"rate-multipliers/{uid}"
        )

    async def adelete(self, uid: str) -> None:
        """
        Asynchronously deletes a specific rate multiplier by its UID.

        Args:
            uid: The unique identifier of the rate multiplier to delete.
        """
        await self._arequest(
            "DELETE",
            f"rate-multipliers/{uid}"
        )