"""
Pydantic models for the Bulk Room resource.
"""
from typing import List
from .base import HostfullyBaseModel
from .room import RoomCreate


class RoomBulkCreate(HostfullyBaseModel):
    """
    The payload for creating multiple Rooms in a single API call.
    """
    items: List[RoomCreate]