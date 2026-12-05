"""
Pydantic models for the Service resource.
"""
from typing import Optional
from .base import HostfullyBaseModel


class ServiceBase(HostfullyBaseModel):
    """
    Base model for a Service.
    """
    name: str
    cost: float
    description: Optional[str] = None


class ServiceCreate(ServiceBase):
    """
    The payload for creating a new Service.
    """
    pass


class ServiceUpdate(HostfullyBaseModel):
    """
    The payload for updating an existing Service.
    """
    name: Optional[str] = None
    cost: Optional[float] = None
    description: Optional[str] = None


class Service(ServiceBase):
    """
    Represents a Service object returned by the API.
    """
    uid: str