"""
Pydantic models for the Property Ownership resource.
"""
from typing import Optional
from pydantic import Field
from .base import HostfullyBaseModel


class PropertyOwnershipBase(HostfullyBaseModel):
    """
    Base model for a Property Ownership link.
    """
    owner_uid: str = Field(..., alias="ownerUid")
    property_uid: str = Field(..., alias="propertyUid")
    ownership_percentage: float = Field(..., alias="ownershipPercentage")


class PropertyOwnershipCreate(PropertyOwnershipBase):
    """
    The payload for creating a new Property Ownership link.
    """
    pass


class PropertyOwnershipUpdate(HostfullyBaseModel):
    """
    The payload for updating an existing Property Ownership link.
    """
    ownership_percentage: Optional[float] = Field(None, alias="ownershipPercentage")


class PropertyOwnership(PropertyOwnershipBase):
    """
    Represents a Property Ownership object returned by the API.
    """
    uid: str
    is_active: bool = Field(..., alias="isActive")
    is_primary: bool = Field(..., alias="isPrimary")