"""
Pydantic models for the Rate Multiplier resource.
"""
from typing import Dict, Optional
from pydantic import Field
from .base import HostfullyBaseModel


class MultiplierValue(HostfullyBaseModel):
    """
    Represents a single multiplier value.
    """
    value: float


class RateMultiplierBase(HostfullyBaseModel):
    """
    Base model for Rate Multipliers response.
    """
    agency_uid: str = Field(..., alias="agencyUid")
    rate_multipliers: Dict[str, MultiplierValue] = Field(default_factory=dict, alias="rateMultipliers")


class RateMultiplierCreate(HostfullyBaseModel):
    """
    The payload for creating a new Rate Multiplier.
    """
    agency_uid: str = Field(..., alias="agencyUid")
    multiplier_key: str
    value: float


class RateMultiplierUpdate(HostfullyBaseModel):
    """
    The payload for updating an existing Rate Multiplier.
    """
    value: Optional[float] = None


class RateMultiplier(RateMultiplierBase):
    """
    Represents the Rate Multipliers object returned by the API.
    """
    pass