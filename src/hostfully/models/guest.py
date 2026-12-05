"""
Pydantic models for the Guest resource.
"""
from typing import Optional
from pydantic import Field
from .base import HostfullyBaseModel


class GuestBase(HostfullyBaseModel):
    """
    Base model for a Guest.
    """
    first_name: str = Field(..., alias="firstName")
    last_name: str = Field(..., alias="lastName")
    email: Optional[str] = None
    phone_number: Optional[str] = Field(None, alias="phoneNumber")


class GuestCreate(GuestBase):
    """
    The payload for creating a new Guest.
    """
    pass


class GuestUpdate(HostfullyBaseModel):
    """
    The payload for updating an existing Guest.
    """
    first_name: Optional[str] = Field(None, alias="firstName")
    last_name: Optional[str] = Field(None, alias="lastName")
    email: Optional[str] = None
    phone_number: Optional[str] = Field(None, alias="phoneNumber")


class Guest(GuestBase):
    """
    Represents a Guest object returned by the API.
    """
    uid: str
