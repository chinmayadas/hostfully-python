"""
Pydantic models for the PIN Code resource.
"""
from datetime import datetime
from typing import Optional
from .base import HostfullyBaseModel


class PinCodeBase(HostfullyBaseModel):
    """
    Base model for a PIN Code.
    """
    property_uid: str
    code: str
    start_date: datetime
    end_date: datetime


class PinCodeCreate(PinCodeBase):
    """
    The payload for creating a new PIN Code.
    """
    pass


class PinCode(PinCodeBase):
    """
    Represents a PIN Code object returned by the API.
    """
    uid: str
    status: Optional[str] = None