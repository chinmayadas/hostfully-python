"""
Pydantic models for the Service Provider resource.
"""
from typing import Optional
from .base import HostfullyBaseModel


class ServiceProviderBase(HostfullyBaseModel):
    """
    Base model for a Service Provider.
    """
    name: str
    email: Optional[str] = None
    phone_number: Optional[str] = None
    company_name: Optional[str] = None


class ServiceProviderCreate(ServiceProviderBase):
    """
    The payload for creating a new Service Provider.
    """
    pass


class ServiceProviderUpdate(HostfullyBaseModel):
    """
    The payload for updating an existing Service Provider.
    """
    name: Optional[str] = None
    email: Optional[str] = None
    phone_number: Optional[str] = None
    company_name: Optional[str] = None


class ServiceProvider(ServiceProviderBase):
    """
    Represents a Service Provider object returned by the API.
    """
    uid: str