"""
Pydantic models for the Sub-Unit resource.
"""
from typing import Optional
from .base import HostfullyBaseModel


class SubUnit(HostfullyBaseModel):
    """
    Represents a Sub-Unit object, which is a child property of a multi-unit property.
    """
    uid: str
    name: str
    property_uid: str
    is_active: bool
    description: Optional[str] = None