from datetime import date
from typing import List, Literal, Optional
from .base import HostfullyBaseModel

# Status mapping for Hostfully availability
CalendarDayStatus = Literal["AVAILABLE", "BLOCKED", "BOOKED"]

class Pricing(HostfullyBaseModel):
    currency: str
    value: float

class Availability(HostfullyBaseModel):
    unavailable: bool
    unavailabilityReason: Optional[str] = None
    availableForCheckIn: bool
    availableForCheckOut: bool
    minimumStayLength: int
    maximumStayLength: int
    notes: Optional[List[str]] = None

class CalendarDay(HostfullyBaseModel):
    date: date
    note: Optional[str] = None
    pricing: Optional[Pricing] = None
    availability: Optional[Availability] = None
    adjustedByCustomPricingPeriod: Optional[bool] = None

class PropertyCalendar(HostfullyBaseModel):
    propertyUid: str
    entries: List[CalendarDay]
