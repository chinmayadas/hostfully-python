"""
Pydantic models for the Bulk Review resource.
"""
from typing import List
from .base import HostfullyBaseModel
from .review import ReviewCreate


class ReviewBulkCreate(HostfullyBaseModel):
    """
    The payload for creating multiple Reviews in a single API call.
    """
    items: List[ReviewCreate]