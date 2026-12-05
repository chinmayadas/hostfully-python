"""
Pydantic models for the iCal resource.
"""
from typing import Optional
from pydantic import Field
from .base import HostfullyBaseModel


class ICalBase(HostfullyBaseModel):
    """
    Base model for an iCal feed.
    """
    url: str
    # FIX: Add Field alias to ensure correct camelCase serialization
    property_uid: str = Field(..., alias="propertyUid")


class ICalCreate(ICalBase):
    """
    The payload for importing a new iCal feed.
    """
    pass


class ICal(ICalBase):
    """
    Represents an iCal feed object returned by the API.
    """
    uid: str
    status: Optional[str] = None
    notes: Optional[str] = None
