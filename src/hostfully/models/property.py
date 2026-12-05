from typing import List, Literal, Optional, Dict, Any, Union
from datetime import date, datetime
from pydantic import Field
from .base import HostfullyBaseModel  # assuming your Base handles camelCase, etc.

# --- Literals / Enums ---
PropertyType = Literal[
    "APARTMENT", "HOUSE", "VILLA", "CABIN", "CONDO", "LOFT", "OTHER", "SAMPLE",
    "COTTAGE", "BEDANDBREAKFAST", "CHALET", "STUDIO", "ROOM", "HOTEL", "HOSTEL",
    "LODGE", "TOWNHOUSE", "DUPLEX", "TRIPLEX", "FOURPLEX", "BUNGALOW",
    "FARMHOUSE", "BOAT", "HOUSEBOAT", "RESORT", "PENTHOUSE", "CHATEAU",
    "GUESTHOUSE", "HOMESTAY", "CAMPGROUND", "MOTELROOM", "COUNTRYHOUSE",
    "DORM", "TREEHOUSE", "PLANE", "IGLOO", "RV", "LIGHTHOUSE", "YURT", "TIPI",
    "CAVE", "ISLAND", "EARTHHOUSE", "HUT", "TRAIN", "TENT", "SERVICED_APARTMENT",
    "TINY_HOUSE", "BOUTIQUE_HOTEL", "APARTHOTEL", "DOME_HOUSE", "CYCLADIC_HOUSE",
    "DAMMUSO", "GUEST_SUITE", "HERITAGE_HOTEL", "HOLIDAY_PARK", "KEZHAN", "MINSU",
    "PENSION", "RANCH", "RELIGIOUS_BUILDING", "RIAD", "RYOKAN", "SHEPHERDS_HUT",
    "HOLIDAY_HOME",
    "SHIPPING_CONTAINER", "TOWER", "TRULLO", "BARN", "WINDMILL", "CASA_PARTICULAR"
]

DayOfWeek = Literal["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY"]

BookingStrategy = Literal["BOOKING_INQUIRY", "BOOKING_REQUEST", "INSTANT_BOOKING"]

AreaUnitType = Literal["SQUARE_METERS", "SQUARE_FEET"]

ListingType = Literal["ENTIREHOME", "PRIVATE_ROOM", "SHARED_ROOM"]

# --- Nested Models ---
class Address(HostfullyBaseModel):
    address: str
    address2: Optional[str] = None
    city: str
    state: Optional[str] = ""
    zipCode: Optional[str] = ""
    countryCode: str
    longitude: Optional[float] = None
    latitude: Optional[float] = None

class Area(HostfullyBaseModel):
    size: float
    unitType: AreaUnitType

class Availability(HostfullyBaseModel):
    baseGuests: int
    maxGuests: int
    minimumStay: int
    dayOfWeekMinimumStay: Optional[Dict[DayOfWeek, int]] = {}
    maximumStay: int = 0
    minimumWeekendStay: int = 0
    allowBookingRequestsAboveMaximumStay: bool = False
    bookingWindow: int = -1
    turnOverDays: int = 0
    bookingLeadTime: int = 0
    allowBookingRequestWhenOutOfLeadTime: bool = False

    checkInTimeStart: Optional[int] = None
    checkInTimeEnd: Optional[int] = None
    checkInTimeEndFlexible: Optional[bool] = True
    checkOutTime: Optional[int] = None
    daysOfTheWeekToCheckInOn: Optional[List[DayOfWeek]] = []

    hostfullyBookingStrategy: Optional[BookingStrategy] = None
    airbnbBookingStrategy: Optional[BookingStrategy] = None
    vrboBookingStrategy: Optional[BookingStrategy] = None
    bookingDotComBookingStrategy: Optional[BookingStrategy] = None

class Pricing(HostfullyBaseModel):
    currency: str
    dailyRate: float
    weekendAdjustmentRate: float = 0.0
    taxRate: float = 0.0
    ignoreTaxRateChargeOverXDays: bool = False
    daysOverWhichTaxRateChargeShouldBeIgnored: int = 0
    securityDeposit: float = 0.0
    cleaningFee: float = 0.0
    cleaningFeeTaxRate: float = 0.0
    extraGuestFee: float = 0.0
    percentageUponReservation: float = 0.5
    fullPaymentTiming: int = 45

class AirbnbData(HostfullyBaseModel):
    activeForAgency: bool
    active: bool
    airbnbId: Optional[str] = None
    instantBookingGuestRequirement: Optional[str] = None
    checkInOptionType: Optional[str] = None
    cancellationPolicy: Optional[str] = None
    eligibleForPassThroughTaxes: Optional[bool] = False
    allowBookingRequestAsFallback: Optional[bool] = None
    nonRefundableRateEnabled: Optional[bool] = False
    nonRefundableRateDiscount: Optional[float] = 0.0
    flexibleCheckIn: Optional[bool] = None

class BookingDotComData(HostfullyBaseModel):
    activeForAgency: bool
    active: bool
    roomName: Optional[str] = None
    contactEmployeeUid: Optional[str] = None
    cancellationPolicyCode: Optional[Any] = None


class HvmiData(HostfullyBaseModel):
    activeForAgency: bool
    active: bool

class VrboData(HostfullyBaseModel):
    activeForAgency: bool
    active: bool
    cancellationPolicy: Optional[str] = None
    customPolicies: Optional[List[Any]] = []

# --- Base Property Model ---
class PropertyBase(HostfullyBaseModel):
    name: str
    agencyUid: str
    propertyType: PropertyType
    listingType: Optional[ListingType] = None
    roomType: Optional[str] = None
    businessType: Optional[str] = None
    isActive: bool

    address: Address
    area: Optional[Area] = None
    numberOfFloors: Optional[int] = 0
    bedrooms: int
    beds: int
    bathrooms: str

    pricing: Pricing
    availability: Availability

    pictureLink: Optional[str] = None
    webLink: Optional[str] = None
    rentalLicenseNumber: Optional[str] = None
    rentalLicenseExpirationDate: Optional[date] = None

    airbnbData: Optional[AirbnbData] = None
    bookingDotComData: Optional[BookingDotComData] = None
    hvmiData: Optional[HvmiData] = None
    vrboData: Optional[VrboData] = None

    externalId: Optional[str] = None
    accountingId: Optional[str] = None
    agentUid: Optional[str] = None

    showPropertyExactLocation: Optional[bool] = True

    wifiNetwork: Optional[str] = None
    wifiPassword: Optional[str] = None
    bookingNotes: Optional[str] = None
    extraNotes: Optional[str] = None
    ownerNotes: Optional[str] = None
    cancellationPolicy: Optional[str] = None
    useMinimumPriceRule: Optional[bool] = False
    integrationsData: Optional[Dict[str, Any]] = None
    guideBookUrl: Optional[str] = None
    guideBookRecsOnlyUrl: Optional[str] = None

# --- Create / Update Models ---
class PropertyCreate(PropertyBase):
    """Model for creating a new property."""
    pass

class PropertyUpdate(HostfullyBaseModel):
    """Model for updating a property; all fields optional."""
    name: Optional[str] = None
    agencyUid: Optional[str] = None
    propertyType: Optional[PropertyType] = None
    listingType: Optional[ListingType] = None
    roomType: Optional[str] = None
    businessType: Optional[str] = None
    isActive: Optional[bool] = None

    address: Optional[Address] = None
    area: Optional[Area] = None
    numberOfFloors: Optional[int] = None
    bedrooms: Optional[int] = None
    beds: Optional[int] = None
    bathrooms: Optional[str] = None

    pricing: Optional[Pricing] = None
    availability: Optional[Availability] = None

    pictureLink: Optional[str] = None
    webLink: Optional[str] = None
    rentalLicenseNumber: Optional[str] = None
    rentalLicenseExpirationDate: Optional[date] = None

    airbnbData: Optional[AirbnbData] = None
    bookingDotComData: Optional[BookingDotComData] = None
    hvmiData: Optional[HvmiData] = None
    vrboData: Optional[VrboData] = None

    externalId: Optional[str] = None
    accountingId: Optional[str] = None
    agentUid: Optional[str] = None

    showPropertyExactLocation: Optional[bool] = None
    wifiNetwork: Optional[str] = None
    wifiPassword: Optional[str] = None
    bookingNotes: Optional[str] = None
    extraNotes: Optional[str] = None
    ownerNotes: Optional[str] = None
    cancellationPolicy: Optional[str] = None
    useMinimumPriceRule: Optional[bool] = None
    integrationsData: Optional[Dict[str, Any]] = None
    guideBookUrl: Optional[str] = None
    guideBookRecsOnlyUrl: Optional[str] = None

# --- Full Property Model returned by API ---
class Property(PropertyBase):
    uid: str
    createdUtcDateTime: Optional[datetime] = None
    updatedUtcDateTime: Optional[datetime] = None
