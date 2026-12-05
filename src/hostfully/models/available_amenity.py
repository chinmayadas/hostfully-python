"""
Pydantic model for the Available Amenity resource.
"""
from typing import Dict, Optional, Any
from .base import HostfullyBaseModel


class AvailableAmenity(HostfullyBaseModel):
    """
    Represents an amenity from the master list of available amenities.
    """
    amenity: str
    category: Optional[str] = None
    channels: Dict[str, Any] = {}