"""
Pydantic models for the Tag resource.
"""
from typing import Optional
from .base import HostfullyBaseModel


class TagBase(HostfullyBaseModel):
    """
    Base model for a Tag.
    """
    name: str


class TagCreate(TagBase):
    """
    The payload for creating a new Tag.
    """
    pass


class TagUpdate(HostfullyBaseModel):
    """
    The payload for updating an existing Tag.
    """
    name: Optional[str] = None


class Tag(TagBase):
    """
    Represents a Tag object returned by the API.
    """
    uid: str