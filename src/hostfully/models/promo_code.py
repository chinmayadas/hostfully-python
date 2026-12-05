"""
Pydantic models for the Promo Code resource.
"""
from datetime import datetime
from typing import Optional, List
from .base import HostfullyBaseModel

class PromoCode(HostfullyBaseModel):
    """
    Represents a Promo Code object returned by the API.
    """
    uid: str
    code: str
    status: Optional[str] = None  # "ACTIVE", "INACTIVE", etc.
    type: Optional[str] = None    # "AMOUNT", "PERCENTAGE", etc.
    value: Optional[float] = None
    currency: Optional[str] = None
    singleUsage: Optional[bool] = None
    validFromZonedDateTime: Optional[datetime] = None
    validToZonedDateTime: Optional[datetime] = None
    expirationZonedDateTime: Optional[datetime] = None
    validFromUTCDateTime: Optional[datetime] = None
    validToUTCDateTime: Optional[datetime] = None
    expirationUTCDateTime: Optional[datetime] = None
    propertyUid: Optional[str] = None
    agencyUid: Optional[str] = None


class PromoCodeCreate(HostfullyBaseModel):
    """
    The payload for creating a new Promo Code.
    """
    code: str
    status: str = "ACTIVE"
    type: str
    value: float
    currency: Optional[str] = None
    singleUsage: bool = True
    validFromZonedDateTime: Optional[datetime] = None
    validToZonedDateTime: Optional[datetime] = None
    expirationZonedDateTime: Optional[datetime] = None
    validFromUTCDateTime: Optional[datetime] = None
    validToUTCDateTime: Optional[datetime] = None
    expirationUTCDateTime: Optional[datetime] = None
    propertyUid: Optional[str] = None
    agencyUid: str


class PromoCodeUpdate(HostfullyBaseModel):
    """
    The payload for updating an existing Promo Code.
    """
    code: Optional[str] = None
    status: Optional[str] = None
    type: Optional[str] = None
    value: Optional[float] = None
    currency: Optional[str] = None
    singleUsage: Optional[bool] = None
    validFromZonedDateTime: Optional[datetime] = None
    validToZonedDateTime: Optional[datetime] = None
    expirationZonedDateTime: Optional[datetime] = None
    validFromUTCDateTime: Optional[datetime] = None
    validToUTCDateTime: Optional[datetime] = None
    expirationUTCDateTime: Optional[datetime] = None
    propertyUid: Optional[str] = None
    agencyUid: Optional[str] = None
