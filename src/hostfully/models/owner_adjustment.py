"""
Pydantic models for the Owner Adjustment resource.
"""
from datetime import date
from typing import Literal, Optional
from .base import HostfullyBaseModel

# Define the possible types for an owner adjustment
AdjustmentType = Literal[
    "DEBIT",
    "CREDIT"
]


class OwnerAdjustmentBase(HostfullyBaseModel):
    """
    Base model for an Owner Adjustment.
    """
    owner_uid: str
    property_uid: str
    amount: float
    description: str
    type: AdjustmentType
    adjustment_date: date


class OwnerAdjustmentCreate(OwnerAdjustmentBase):
    """
    The payload for creating a new Owner Adjustment.
    """
    pass


class OwnerAdjustmentUpdate(HostfullyBaseModel):
    """
    The payload for updating an existing Owner Adjustment.
    """
    amount: Optional[float] = None
    description: Optional[str] = None
    type: Optional[AdjustmentType] = None
    adjustment_date: Optional[date] = None


class OwnerAdjustment(OwnerAdjustmentBase):
    """
    Represents an Owner Adjustment object returned by the API.
    """
    uid: str