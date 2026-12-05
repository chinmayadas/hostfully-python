"""
Pydantic models for the Custom Data resource.
"""
from typing import Dict, Any, Optional
from .base import HostfullyBaseModel


class CustomDataBase(HostfullyBaseModel):
    """
    Base model for Custom Data containing the data payload.
    """
    data: Dict[str, Any]


class CustomDataCreate(CustomDataBase):
    """
    The payload for creating or replacing a Custom Data object.
    """
    property_uid: Optional[str] = None
    lead_uid: Optional[str] = None


class CustomDataUpdate(HostfullyBaseModel):
    """
    The payload for updating an existing Custom Data object.
    """
    data: Dict[str, Any]


class CustomData(CustomDataCreate):
    """
    Represents a Custom Data object returned by the API.
    """
    pass
