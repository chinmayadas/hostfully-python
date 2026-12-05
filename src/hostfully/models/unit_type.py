"""
Pydantic models for the Unit Type resource.
"""
from typing import Optional
from .base import HostfullyBaseModel


class UnitTypeBase(HostfullyBaseModel):
    """
    Base model for a Unit Type.
    """
    multi_unit_uid: str
    name: str
    description: Optional[str] = None
    occupancy: Optional[int] = None


class UnitTypeCreate(UnitTypeBase):
    """
    The payload for creating a new Unit Type.
    """
    pass


class UnitTypeUpdate(HostfullyBaseModel):
    """
    The payload for updating an existing Unit Type.
    """
    name: Optional[str] = None
    description: Optional[str] = None
    occupancy: Optional[int] = None


class UnitType(UnitTypeBase):
    """
    Represents a Unit Type object returned by the API.
    """
    uid: str