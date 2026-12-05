"""
Pydantic models for the Custom Amenity resource.
"""
from typing import Optional
from .base import HostfullyBaseModel


class CustomAmenityBase(HostfullyBaseModel):
    """
    Base model for a Custom Amenity.
    """
    name: str


class CustomAmenityCreate(CustomAmenityBase):
    """
    The payload for creating a new Custom Amenity.
    """
    pass


class CustomAmenityUpdate(HostfullyBaseModel):
    """
    The payload for updating an existing Custom Amenity.
    """
    name: Optional[str] = None


class CustomAmenity(CustomAmenityBase):
    """
    Represents a Custom Amenity object returned by the API.
    """
    uid: str