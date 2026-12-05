"""
Pydantic models for the Direct Booking Site (DBS) resource.
"""
from typing import Optional
from pydantic import Field
from .base import HostfullyBaseModel


class DbsSettingsBase(HostfullyBaseModel):
    """
    Base model for Direct Booking Site settings.
    """
    is_active: bool = Field(..., alias="isActive")
    domain: Optional[str] = None
    website_title: Optional[str] = Field(None, alias="websiteTitle")
    website_description: Optional[str] = Field(None, alias="websiteDescription")
    contact_email: Optional[str] = Field(None, alias="contactEmail")
    theme: Optional[str] = None
    logo_url: Optional[str] = Field(None, alias="logoUrl")
    favicon_url: Optional[str] = Field(None, alias="faviconUrl")
    header_code: Optional[str] = Field(None, alias="headerCode")
    footer_code: Optional[str] = Field(None, alias="footerCode")
    custom_css: Optional[str] = Field(None, alias="customCss")


class DbsSettingsUpdate(HostfullyBaseModel):
    """
    The payload for updating DBS settings. All fields are optional.
    """
    is_active: Optional[bool] = Field(None, alias="isActive")
    domain: Optional[str] = None
    website_title: Optional[str] = Field(None, alias="websiteTitle")
    website_description: Optional[str] = Field(None, alias="websiteDescription")
    contact_email: Optional[str] = Field(None, alias="contactEmail")
    theme: Optional[str] = None
    logo_url: Optional[str] = Field(None, alias="logoUrl")
    favicon_url: Optional[str] = Field(None, alias="faviconUrl")
    header_code: Optional[str] = Field(None, alias="headerCode")
    footer_code: Optional[str] = Field(None, alias="footerCode")
    custom_css: Optional[str] = Field(None, alias="customCss")


class DbsSettings(DbsSettingsBase):
    """
    Represents the DBS Settings object returned by the API.
    """
    pass
