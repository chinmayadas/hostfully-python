"""
Pydantic models for the Pricing Period resource.
"""
from datetime import date
from typing import Optional
from pydantic import Field
from .base import HostfullyBaseModel


class PricingPeriodBase(HostfullyBaseModel):
    """
    Base model for a Pricing Period.
    """
    property_uid: str = Field(..., alias="propertyUid")
    date: date
    price: float
    minimum_stay: Optional[int] = Field(None, alias="minimumStay")
    available_for_check_in: bool = Field(True, alias="availableForCheckIn")
    available_for_check_out: bool = Field(True, alias="availableForCheckOut")
    name: Optional[str] = None


class PricingPeriodCreate(HostfullyBaseModel):
    """
    The payload for creating a new Pricing Period.
    """
    property_uid: str = Field(..., alias="propertyUid")
    date: date
    price: float
    minimum_stay: Optional[int] = Field(None, alias="minimumStay")
    available_for_check_in: Optional[bool] = Field(True, alias="availableForCheckIn")
    available_for_check_out: Optional[bool] = Field(True, alias="availableForCheckOut")
    name: Optional[str] = None


class PricingPeriodUpdate(HostfullyBaseModel):
    """
    The payload for updating an existing Pricing Period.
    """
    date: Optional[date] = None
    price: Optional[float] = None
    minimum_stay: Optional[int] = Field(None, alias="minimumStay")
    available_for_check_in: Optional[bool] = Field(None, alias="availableForCheckIn")
    available_for_check_out: Optional[bool] = Field(None, alias="availableForCheckOut")
    name: Optional[str] = None


class PricingPeriod(PricingPeriodBase):
    """
    Represents a Pricing Period object returned by the API.
    """
    pass