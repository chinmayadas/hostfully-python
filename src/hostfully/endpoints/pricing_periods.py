"""
This module provides a class for interacting with the Pricing Periods
endpoint of the Hostfully API.
"""
from datetime import date
from typing import List, Optional
from .base import BaseResource
from ..models.pricing_period import (
    PricingPeriod,
    PricingPeriodCreate,
    PricingPeriodUpdate
)
from ..models.api_wrapper import APIListResponse


class PricingPeriodsResource(BaseResource):
    """
    A class to interact with the Pricing Periods endpoint.
    """
    def list(
        self,
        property_uid: str,
        from_date: date,
        to_date: date,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[PricingPeriod]:
        """
        Retrieves a paginated list of all pricing periods for a property within a date range.

        Args:
            property_uid: The unique identifier of the property.
            from_date: Start date for the pricing period query (required).
            to_date: End date for the pricing period query (required).
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of PricingPeriod
            objects and pagination metadata.
        """
        params = {
            "propertyUid": property_uid,
            "from": from_date.isoformat(),
            "to": to_date.isoformat()
        }
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return self._request(
            "GET",
            "pricing-periods",
            params=params,
            response_model=PricingPeriod,
            is_list_response=True
        )

    async def alist(
        self,
        property_uid: str,
        from_date: date,
        to_date: date,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[PricingPeriod]:
        """
        Asynchronously retrieves a paginated list of pricing periods within a date range.

        Args:
            property_uid: The unique identifier of the property.
            from_date: Start date for the pricing period query (required).
            to_date: End date for the pricing period query (required).
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of PricingPeriod
            objects and pagination metadata.
        """
        params = {
            "propertyUid": property_uid,
            "from": from_date.isoformat(),
            "to": to_date.isoformat()
        }
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return await self._arequest(
            "GET",
            "pricing-periods",
            params=params,
            response_model=PricingPeriod,
            is_list_response=True
        )

    def create(self, payload: PricingPeriodCreate) -> PricingPeriod:
        """
        Creates a new pricing period for a property.

        Args:
            payload: A PricingPeriodCreate object with the period's details.

        Returns:
            The created PricingPeriod object.
        """
        return self._request(
            "POST",
            "pricing-periods",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=PricingPeriod
        )

    async def acreate(self, payload: PricingPeriodCreate) -> PricingPeriod:
        """
        Asynchronously creates a new pricing period for a property.

        Args:
            payload: A PricingPeriodCreate object with the period's details.

        Returns:
            The created PricingPeriod object.
        """
        return await self._arequest(
            "POST",
            "pricing-periods",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=PricingPeriod
        )

    def update(self, uid: str, payload: PricingPeriodUpdate) -> PricingPeriod:
        """
        Updates an existing pricing period.

        Args:
            uid: The unique identifier of the pricing period to update.
            payload: A PricingPeriodUpdate object with the details to update.

        Returns:
            The updated PricingPeriod object.
        """
        return self._request(
            "PUT",
            f"pricing-periods/{uid}",
            json=payload.model_dump(mode="json", by_alias=True, exclude_unset=True),
            response_model=PricingPeriod
        )

    async def aupdate(self, uid: str, payload: PricingPeriodUpdate) -> PricingPeriod:
        """
        Asynchronously updates an existing pricing period.

        Args:
            uid: The unique identifier of the pricing period to update.
            payload: A PricingPeriodUpdate object with the details to update.

        Returns:
            The updated PricingPeriod object.
        """
        return await self._arequest(
            "PUT",
            f"pricing-periods/{uid}",
            json=payload.model_dump(mode="json", by_alias=True, exclude_unset=True),
            response_model=PricingPeriod
        )

    def delete(self, uid: str) -> None:
        """
        Deletes a specific pricing period by its UID.

        Args:
            uid: The unique identifier of the pricing period to delete.
        """
        self._request(
            "DELETE",
            f"pricing-periods/{uid}"
        )

    async def adelete(self, uid: str) -> None:
        """
        Asynchronously deletes a specific pricing period by its UID.

        Args:
            uid: The unique identifier of the pricing period to delete.
        """
        await self._arequest(
            "DELETE",
            f"pricing-periods/{uid}"
        )