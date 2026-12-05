"""
Pydantic models for the Property Description resource.
"""
from typing import Optional
from pydantic import Field
from .base import HostfullyBaseModel


class PropertyDescriptionBase(HostfullyBaseModel):
    """
    Base model for a Property Description.
    """
    propertyUid: Optional[str] = None
    locale: str
    name: Optional[str] = None
    shortSummary: Optional[str] = None
    summary: Optional[str] = None
    notes: Optional[str] = None
    access: Optional[str] = None
    transit: Optional[str] = None
    interaction: Optional[str] = None
    neighbourhood: Optional[str] = None
    space: Optional[str] = None
    houseManual: Optional[str] = None


class PropertyDescriptionCreate(PropertyDescriptionBase):
    """
    The payload for creating a new Property Description.
    """
    pass


class PropertyDescriptionUpdate(HostfullyBaseModel):
    """
    The payload for updating an existing Property Description.
    """
    locale: Optional[str] = None
    name: Optional[str] = None
    shortSummary: Optional[str] = None
    summary: Optional[str] = None
    notes: Optional[str] = None
    access: Optional[str] = None
    transit: Optional[str] = None
    interaction: Optional[str] = None
    neighbourhood: Optional[str] = None
    space: Optional[str] = None
    houseManual: Optional[str] = None


class PropertyDescription(PropertyDescriptionBase):
    """
    Represents a Property Description object returned by the API.
    """
    uid: Optional[str] = None
    isActive: Optional[bool] = None
    isDefault: Optional[bool] = None
