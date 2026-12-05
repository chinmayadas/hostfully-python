"""
Pydantic models for the Fee resource.
"""
from typing import Literal, Optional
from pydantic import Field
from .base import HostfullyBaseModel

# Define the possible fee types
FeeType = Literal[
    "CUSTOM",
    "CLEANING_FEE",
    "RESORT_FEE",
    "PET_FEE",
    "MANAGEMENT_FEE",
    "OTHER"
]

# Define amount types
AmountType = Literal[
    "AMOUNT",
    "PERCENTAGE",
    "TAX"
]

# Define fee scope (when/how often the fee is charged)
FeeScope = Literal[
    "PER_STAY",
    "PER_NIGHT",
    "PER_GUEST",
    "PER_PET"
]


class FeeBase(HostfullyBaseModel):
    """
    Base model for a Fee.
    """
    name: str
    type: FeeType
    amount: float
    amount_type: AmountType = Field(..., alias="amountType")
    scope: FeeScope
    optional: bool = False
    taxation_rate: float = Field(0.0, alias="taxationRate")
    attestation: bool = False
    long_term_stay_exemption: int = Field(0, alias="longTermStayExemption")


class FeeCreate(FeeBase):
    """
    The payload for creating a new Fee.
    """
    property_uid: str = Field(..., alias="propertyUid")


class FeeUpdate(HostfullyBaseModel):
    """
    The payload for updating an existing Fee.
    """
    name: Optional[str] = None
    type: Optional[FeeType] = None
    amount: Optional[float] = None
    amount_type: Optional[AmountType] = Field(None, alias="amountType")
    scope: Optional[FeeScope] = None
    optional: Optional[bool] = None
    taxation_rate: Optional[float] = Field(None, alias="taxationRate")
    attestation: Optional[bool] = None
    long_term_stay_exemption: Optional[int] = Field(None, alias="longTermStayExemption")


class Fee(FeeBase):
    """
    Represents a Fee object returned by the API.
    """
    uid: str
    property_uid: str = Field(..., alias="propertyUid")
    
    # Channel-specific type mappings (all optional/nullable)
    airbnb_type: Optional[str] = Field(None, alias="airbnbType")
    booking_dot_com_type: Optional[str] = Field(None, alias="bookingDotComType")
    hostfully_type: Optional[str] = Field(None, alias="hostfullyType")
    hvmi_type: Optional[str] = Field(None, alias="hvmiType")
    vrbo_type: Optional[str] = Field(None, alias="vrboType")
