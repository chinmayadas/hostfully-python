"""
Pydantic model for the Available Property Rule resource.
"""
from typing import Dict, Any
from .base import HostfullyBaseModel


class AvailablePropertyRule(HostfullyBaseModel):
    """
    Represents a rule from the master list of available property rules.
    """
    rule: str
    channels: Dict[str, Any] = {}