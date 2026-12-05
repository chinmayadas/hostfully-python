"""
Pydantic models for the general Rule resource.
"""
from typing import Optional
from .base import HostfullyBaseModel


class RuleBase(HostfullyBaseModel):
    """
    Base model for a general Rule.
    """
    name: str
    content: str


class RuleCreate(RuleBase):
    """
    The payload for creating a new Rule.
    """
    pass


class RuleUpdate(HostfullyBaseModel):
    """
    The payload for updating an existing Rule.
    """
    name: Optional[str] = None
    content: Optional[str] = None


class Rule(RuleBase):
    """
    Represents a Rule object returned by the API.
    """
    uid: str