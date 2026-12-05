"""
Pydantic models for the Property Channel Link resource.
"""
from typing import Optional
from .base import HostfullyBaseModel


class PropertyChannelLink(HostfullyBaseModel):
    """
    Represents the link between a Hostfully property and a channel property.
    """
    property_uid: str
    hostfully_property_uid: Optional[str] = None
    channel_property_uid: Optional[str] = None
    channel_code: Optional[str] = None
    is_active: Optional[bool] = None