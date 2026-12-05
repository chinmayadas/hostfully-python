"""
Pydantic models for the Custom Data Fields resource.
"""
from typing import List, Literal, Optional
from pydantic import Field
from .base import HostfullyBaseModel

# Define the possible types for a custom data field
CustomFieldType = Literal[
    "Text",
    "Number",
    "Date",
    "Dropdown"
]

# Define what the custom field applies to
CustomFieldFor = Literal[
    "Property",
    "Lead"
]


class CustomDataFieldBase(HostfullyBaseModel):
    """
    Base model for a Custom Data Field.
    """
    name: str
    type: CustomFieldType
    for_: CustomFieldFor = Field(..., alias="for")
    required: bool
    options: Optional[List[str]] = None


class CustomDataFieldCreate(CustomDataFieldBase):
    """
    The payload for creating a new Custom Data Field.
    """
    pass


class CustomDataField(CustomDataFieldBase):
    """
    Represents a Custom Data Field object returned by the API.
    """
    uid: str
    active: bool
