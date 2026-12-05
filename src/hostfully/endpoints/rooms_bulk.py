"""
This module provides a class for interacting with the Bulk Rooms
endpoint of the Hostfully API.
"""
from .base import BaseResource
from ..models.room_bulk import RoomBulkCreate


class RoomsBulkResource(BaseResource):
    """
    A class to interact with the Bulk Rooms endpoint.
    """

    def create(self, payload: RoomBulkCreate) -> None:
        """
        Creates multiple rooms in bulk.

        Args:
            payload: A RoomBulkCreate object containing a list of
                     rooms to create.
        """
        return self._request(
            "POST",
            "rooms/bulk",
            json=payload.model_dump(mode="json", by_alias=True)
        )

    async def acreate(self, payload: RoomBulkCreate) -> None:
        """
        Asynchronously creates multiple rooms in bulk.

        Args:
            payload: A RoomBulkCreate object containing a list of
                     rooms to create.
        """
        return await self._arequest(
            "POST",
            "rooms/bulk",
            json=payload.model_dump(mode="json", by_alias=True)
        )