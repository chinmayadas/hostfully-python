"""
Pydantic models for the Multi-Unit resource.
"""
from typing import List, Optional
from .base import HostfullyBaseModel


class MultiUnitBase(HostfullyBaseModel):
    """
    Base model for a Multi-Unit.
    """
    name: str
    description: Optional[str] = None
    property_uids: Optional[List[str]] = []


class MultiUnitCreate(MultiUnitBase):
    """
    The payload for creating a new Multi-Unit.
    """
    pass


class MultiUnitUpdate(HostfullyBaseModel):
    """
    The payload for updating an existing Multi-Unit.
    """
    name: Optional[str] = None
    description: Optional[str] = None
    property_uids: Optional[List[str]] = None


class MultiUnit(MultiUnitBase):
    """
    Represents a Multi-Unit object returned by the API.
    """
    uid: str
    active: bool