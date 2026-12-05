"""
Pydantic model for the Channel resource.
"""
from typing import Literal, Optional
from .base import HostfullyBaseModel

# Define the possible statuses for a channel connection
ChannelStatus = Literal["ACTIVE", "INACTIVE", "PENDING"]


class Channel(HostfullyBaseModel):
    """
    Represents a channel connection for a specific property.
    """
    uid: str
    name: str
    status: ChannelStatus
    property_uid: str
    hostfully_property_uid: str
    channel_property_uid: Optional[str] = None
    integration_uid: Optional[str] = None