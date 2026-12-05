"""
This module provides a class for interacting with the Quotes
endpoint of the Hostfully API.
"""
from .base import BaseResource
from ..models.quote import Quote, QuoteCreate


class QuotesResource(BaseResource):
    """
    A class to interact with the Quotes endpoint.
    """
    def create(self, payload: QuoteCreate) -> Quote:
        """
        Calculates a quote for a potential stay at a property.

        Args:
            payload: A QuoteCreate object with the stay details.

        Returns:
            The calculated Quote object.
        """
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_none=True)
        return self._request(
            "POST",
            "quotes",
            json=payload_dict,
            response_model=Quote
        )

    async def acreate(self, payload: QuoteCreate) -> Quote:
        """
        Asynchronously calculates a quote for a potential stay at a property.

        Args:
            payload: A QuoteCreate object with the stay details.

        Returns:
            The calculated Quote object.
        """
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_none=True)
        return await self._arequest(
            "POST",
            "quotes",
            json=payload_dict,
            response_model=Quote
        )