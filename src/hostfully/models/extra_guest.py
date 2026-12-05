"""
Pydantic models for the Extra Guest resource.
"""
from typing import Optional
from pydantic import Field
from .base import HostfullyBaseModel


class ExtraGuestBase(HostfullyBaseModel):
    """
    Base model for an Extra Guest.
    """
    booking_uid: str = Field(..., alias="bookingUid")
    first_name: str = Field(..., alias="firstName")
    last_name: str = Field(..., alias="lastName")
    age: Optional[int] = None


class ExtraGuestCreate(ExtraGuestBase):
    """
    The payload for creating a new Extra Guest.
    """
    pass


class ExtraGuestUpdate(HostfullyBaseModel):
    """
    The payload for updating an existing Extra Guest.
    """
    first_name: Optional[str] = Field(None, alias="firstName")
    last_name: Optional[str] = Field(None, alias="lastName")
    age: Optional[int] = None


class ExtraGuest(ExtraGuestBase):
    """
    Represents an Extra Guest object returned by the API.
    """
    uid: str
    email: Optional[str] = None
    phone_number: Optional[str] = None
    stay_id: Optional[str] = None