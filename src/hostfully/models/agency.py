"""
Pydantic models for the Agency resource.
"""
from typing import Optional
from .base import HostfullyBaseModel


class AgencyBase(HostfullyBaseModel):
    """
    Base model for an Agency, containing fields common across responses.
    """
    uid: str
    name: str
    agency_email_address: Optional[str] = None
    phone_number: Optional[str] = None
    website: Optional[str] = None
    address1: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    country_code: Optional[str] = None
    default_check_in_time: Optional[str] = None
    default_check_out_time: Optional[str] = None
    currency_code: Optional[str] = None


class AgencyUpdate(HostfullyBaseModel):
    """
    The payload for updating an existing Agency.
    All fields are optional.
    """
    name: Optional[str] = None
    agency_email_address: Optional[str] = None
    phone_number: Optional[str] = None
    website: Optional[str] = None
    address1: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    country_code: Optional[str] = None
    default_check_in_time: Optional[str] = None
    default_check_out_time: Optional[str] = None


class Agency(AgencyBase):
    """
    Represents an Agency object as returned by the API.
    """
    pass
