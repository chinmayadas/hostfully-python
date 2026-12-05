"""
Pydantic models for the Property Rule resource.
"""
from typing import Literal, Optional
from .base import HostfullyBaseModel

# Define the possible types for a property rule based on the actual response
RuleType = Literal[
    "IS_EVENT_FRIENDLY",
    "ALLOWS_PETS",
    "ALLOWS_SMOKING",
    "MINIMUM_STAY",
    "MAXIMUM_STAY",
    "CHECK_IN_DAY",
    "CHILDREN_NOT_ALLOWED",
    "INFANT_NOT_ALLOWED",
    "IS_FAMILY_FRIENDLY",
    # Add any other rule types you encounter
]


class PropertyRuleBase(HostfullyBaseModel):
    """
    Base model for a Property Rule.
    """
    uid: str
    rule: RuleType
    property_uid: str
    description: Optional[str] = None


class PropertyRuleCreate(HostfullyBaseModel):
    """
    The payload for creating a new Property Rule.
    """
    rule: RuleType
    property_uid: str
    description: Optional[str] = None


class PropertyRuleUpdate(HostfullyBaseModel):
    """
    The payload for updating an existing Property Rule.
    """
    rule: Optional[RuleType] = None
    description: Optional[str] = None


class PropertyRule(PropertyRuleBase):
    """
    Represents a Property Rule object returned by the API.
    """
    # All fields are already in PropertyRuleBase
    pass