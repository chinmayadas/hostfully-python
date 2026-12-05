"""
This module provides a class for interacting with the Bulk Reviews
endpoint of the Hostfully API.
"""
from .base import BaseResource
from ..models.review_bulk import ReviewBulkCreate


class ReviewsBulkResource(BaseResource):
    """
    A class to interact with the Bulk Reviews endpoint.
    """

    def create(self, payload: ReviewBulkCreate) -> None:
        """
        Creates multiple reviews in bulk.

        Args:
            payload: A ReviewBulkCreate object containing a list of
                     reviews to create.
        """
        return self._request(
            "POST",
            "reviews/bulk",
            json=payload.model_dump(mode="json", by_alias=True)
        )

    async def acreate(self, payload: ReviewBulkCreate) -> None:
        """
        Asynchronously creates multiple reviews in bulk.

        Args:
            payload: A ReviewBulkCreate object containing a list of
                     reviews to create.
        """
        return await self._arequest(
            "POST",
            "reviews/bulk",
            json=payload.model_dump(mode="json", by_alias=True)
        )