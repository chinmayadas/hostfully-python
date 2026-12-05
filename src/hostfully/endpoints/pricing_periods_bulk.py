"""
This module provides a class for interacting with the Bulk Pricing Periods
endpoint of the Hostfully API.
"""
from .base import BaseResource
from ..models.pricing_period_bulk import PricingPeriodBulkCreate


class PricingPeriodsBulkResource(BaseResource):
    """
    A class to interact with the Bulk Pricing Periods endpoint.
    """

    def create(self, payload: PricingPeriodBulkCreate) -> None:
        """
        Creates multiple pricing periods for one or more properties in bulk.

        Args:
            payload: A PricingPeriodBulkCreate object containing a list of
                     pricing periods to create.
        """
        return self._request(
            "POST",
            "pricingperiods/bulk",
            json=payload.model_dump(mode="json", by_alias=True)
        )

    async def acreate(self, payload: PricingPeriodBulkCreate) -> None:
        """
        Asynchronously creates multiple pricing periods for one or more
        properties in bulk.

        Args:
            payload: A PricingPeriodBulkCreate object containing a list of
                     pricing periods to create.
        """
        return await self._arequest(
            "POST",
            "pricingperiods/bulk",
            json=payload.model_dump(mode="json", by_alias=True)
        )