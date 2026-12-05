"""
Pydantic models for the Owner resource.
"""
from typing import List, Optional
from .base import HostfullyBaseModel


class OwnerBase(HostfullyBaseModel):
    """
    Base model for a property Owner.
    """
    first_name: str
    last_name: str
    email: str
    phone_number: Optional[str] = None
    property_uids: Optional[List[str]] = []


class OwnerCreate(OwnerBase):
    """
    The payload for creating a new Owner.
    """
    pass


class OwnerUpdate(HostfullyBaseModel):
    """
    The payload for updating an existing Owner.
    """
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    phone_number: Optional[str] = None
    property_uids: Optional[List[str]] = None


class Owner(OwnerBase):
    """
    Represents an Owner object returned by the API.
    """
    uid: str