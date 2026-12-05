"""
Pydantic models for the Property Calendar resource.
"""
from datetime import date
from typing import List, Literal, Optional
from pydantic import Field
from .base import HostfullyBaseModel

# Define the possible statuses for a calendar day
CalendarDayStatus = Literal["AVAILABLE", "BLOCKED", "BOOKED"]


class CalendarDay(HostfullyBaseModel):
    """
    Represents the state of a single day on a property's calendar.
    """
    date: date
    status: CalendarDayStatus
    booking_uid: Optional[str] = Field(None, alias="bookingUid")
    hold_uid: Optional[str] = Field(None, alias="holdUid")
    notes: Optional[str] = None

class Pricing(HostfullyBaseModel):
    currency: str
    value: float

class Availability(HostfullyBaseModel):
    unavailable: bool
    unavailability_reason: Optional[str] = Field(None, alias="unavailabilityReason")
    available_for_check_in: Optional[bool] = Field(None, alias="availableForCheckIn")
    available_for_check_out: Optional[bool] = Field(None, alias="availableForCheckOut")
    minimum_stay_length: Optional[int] = Field(None, alias="minimumStayLength")
    maximum_stay_length: Optional[int] = Field(None, alias="maximumStayLength")
    notes: Optional[List[str]] = []

class CalendarEntry(HostfullyBaseModel):
    date: date
    note: Optional[str] = None
    pricing: Optional[Pricing] = None
    availability: Availability
    adjusted_by_custom_pricing_period: Optional[bool] = Field(
        None, alias="adjustedByCustomPricingPeriod"
    )

class CalendarContainer(HostfullyBaseModel):
    entries: List[CalendarEntry]

class PropertyCalendar(HostfullyBaseModel):
    entries: List[CalendarEntry]
    property_uid: Optional[str] = Field(None, alias="propertyUid")
