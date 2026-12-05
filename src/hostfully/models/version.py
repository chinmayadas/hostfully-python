"""
Pydantic models for the API Version resource.
"""
from .base import HostfullyBaseModel


class Version(HostfullyBaseModel):
    """
    Represents the API Version object returned by the API.
    """
    version: str
