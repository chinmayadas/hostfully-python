"""
Pydantic models for the Employee resource.
"""
from typing import Optional, Literal
from pydantic import Field
from .base import HostfullyBaseModel

# Define the possible roles for an employee
EmployeeRole = Literal[
    "Administrator",
    "Manager",
    "Staff",
    "Accountant",
    "Owner"
]


class EmployeeBase(HostfullyBaseModel):
    """
    Base model for an Employee.
    """
    first_name: str = Field(..., alias="firstName")
    last_name: str = Field(..., alias="lastName")
    email: str
    role: EmployeeRole
    phone_number: Optional[str] = Field(None, alias="phoneNumber")


class EmployeeCreate(EmployeeBase):
    """
    The payload for creating a new Employee.
    """
    pass


class EmployeeUpdate(HostfullyBaseModel):
    """
    The payload for updating an existing Employee.
    """
    first_name: Optional[str] = Field(None, alias="firstName")
    last_name: Optional[str] = Field(None, alias="lastName")
    email: Optional[str] = None
    role: Optional[EmployeeRole] = None
    phone_number: Optional[str] = Field(None, alias="phoneNumber")


class Employee(EmployeeBase):
    """
    Represents an Employee object returned by the API.
    """
    uid: str
    active: bool
