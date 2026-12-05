"""
Pydantic models for the Unit resource.
"""
from typing import Optional
from .base import HostfullyBaseModel


class UnitBase(HostfullyBaseModel):
    """
    Base model for a Unit.
    """
    multi_unit_uid: str
    unit_type_uid: str
    name: str
    is_active: bool = True


class UnitCreate(UnitBase):
    """
    The payload for creating a new Unit.
    """
    pass


class UnitUpdate(HostfullyBaseModel):
    """
    The payload for updating an existing Unit.
    """
    name: Optional[str] = None
    is_active: Optional[bool] = None
    unit_type_uid: Optional[str] = None


class Unit(UnitBase):
    """
    Represents a Unit object returned by the API.
    """
    uid: str