from typing import Optional
from pydantic import BaseModel, ConfigDict
from datetime import datetime


class Assignee(BaseModel):
    """Assignee information for a lead"""
    model_config = ConfigDict(
        populate_by_name=True,
        use_enum_values=True,
        validate_assignment=True,
        extra='ignore'
    )
    
    uid: Optional[str] = None
    type: Optional[str] = None


class Metadata(BaseModel):
    """Metadata for tracking lead creation and updates"""
    model_config = ConfigDict(
        populate_by_name=True,
        use_enum_values=True,
        validate_assignment=True,
        extra='ignore'
    )
    
    createdUtcDateTime: datetime
    updatedUtcDateTime: datetime
    creationCircumstances: Optional[str] = None


class GuestInformation(BaseModel):
    """Guest information associated with a lead"""
    model_config = ConfigDict(
        populate_by_name=True,
        use_enum_values=True,
        validate_assignment=True,
        extra='ignore'
    )
    
    firstName: Optional[str] = None
    lastName: Optional[str] = None
    address1: Optional[str] = None
    address2: Optional[str] = None
    zipCode: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    countryCode: Optional[str] = None
    passportId: Optional[str] = None
    passportCountryCode: Optional[str] = None
    adultCount: Optional[int] = None  # Changed from 0 to None to allow proper parsing
    childrenCount: Optional[int] = None  # Changed from 0 to None to allow proper parsing
    petCount: Optional[int] = None  # Changed from 0 to None to allow proper parsing
    infantCount: Optional[int] = None  # Changed from 0 to None to allow proper parsing
    riskScore: Optional[int] = None  # Changed from 0 to None to allow proper parsing
    email: Optional[str] = None
    secondaryEmail: Optional[str] = None
    phoneNumber: Optional[str] = None
    cellPhoneNumber: Optional[str] = None
    flightNumber: Optional[str] = None
    reasonForTrip: Optional[str] = None
    willHaveParty: Optional[bool] = None  # Changed from False to None to allow proper parsing
    willHaveVisit: Optional[bool] = None  # Changed from False to None to allow proper parsing
    preferredCurrency: Optional[str] = None
    preferredLocale: Optional[str] = None
    arrivalLocalDateTime: Optional[datetime] = None
    departureLocalDateTime: Optional[datetime] = None


class LeadBase(BaseModel):
    """Base model for lead with all common fields"""
    model_config = ConfigDict(
        populate_by_name=True,
        use_enum_values=True,
        validate_assignment=True,
        extra='ignore'
    )
    
    propertyUid: Optional[str] = None
    agencyUid: Optional[str] = None
    checkInZonedDateTime: Optional[datetime] = None
    checkOutZonedDateTime: Optional[datetime] = None
    checkInLocalDateTime: Optional[datetime] = None
    checkOutLocalDateTime: Optional[datetime] = None
    status: Optional[str] = None
    type: Optional[str] = None
    source: Optional[str] = None
    externalBookingId: Optional[str] = None
    notes: Optional[str] = None
    extraNotes: Optional[str] = None
    assignee: Optional[Assignee] = None
    guestInformation: Optional[GuestInformation] = None
    referrer: Optional[str] = None
    unitUid: Optional[str] = None


class Lead(LeadBase):
    """Complete lead model including server-generated fields"""
    model_config = ConfigDict(
        populate_by_name=True,
        use_enum_values=True,
        validate_assignment=True,
        extra='ignore'
    )
    
    uid: str
    bookedUtcDateTime: Optional[datetime] = None
    metadata: Optional[Metadata] = None


class LeadCreate(LeadBase):
    """Model for creating a new lead"""
    model_config = ConfigDict(
        populate_by_name=True,
        use_enum_values=True,
        validate_assignment=True,
        extra='ignore'
    )
    
    # Make propertyUid required for creation
    propertyUid: str


class LeadUpdate(BaseModel):
    """Model for updating a lead - all fields optional"""
    model_config = ConfigDict(
        populate_by_name=True,
        use_enum_values=True,
        validate_assignment=True,
        extra='ignore'
    )
    
    propertyUid: Optional[str] = None
    agencyUid: Optional[str] = None
    checkInZonedDateTime: Optional[datetime] = None
    checkOutZonedDateTime: Optional[datetime] = None
    checkInLocalDateTime: Optional[datetime] = None
    checkOutLocalDateTime: Optional[datetime] = None
    status: Optional[str] = None
    type: Optional[str] = None
    source: Optional[str] = None
    externalBookingId: Optional[str] = None
    notes: Optional[str] = None
    extraNotes: Optional[str] = None
    assignee: Optional[Assignee] = None
    guestInformation: Optional[GuestInformation] = None
    referrer: Optional[str] = None
    unitUid: Optional[str] = None
