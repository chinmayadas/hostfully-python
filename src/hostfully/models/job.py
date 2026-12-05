"""
Pydantic models for the Job resource.
"""
from datetime import date, datetime
from typing import Literal, Optional
from pydantic import Field
from .base import HostfullyBaseModel

# Define the possible statuses for a job
JobStatus = Literal[
    "OPEN",
    "IN_PROGRESS",
    "COMPLETED",
    "CANCELLED"
]


class JobBase(HostfullyBaseModel):
    """
    Base model for a Job.
    """
    property_uid: str = Field(..., alias="propertyUid")
    summary: str
    status: JobStatus
    description: Optional[str] = None
    due_date: Optional[date] = Field(None, alias="dueDate")
    assignee_uid: Optional[str] = Field(None, alias="assigneeUid")


class JobCreate(JobBase):
    """
    The payload for creating a new Job.
    """
    pass


class JobUpdate(HostfullyBaseModel):
    """
    The payload for updating an existing Job.
    All fields are optional for partial updates.
    """
    summary: Optional[str] = None
    status: Optional[JobStatus] = None
    description: Optional[str] = None
    due_date: Optional[date] = Field(None, alias="dueDate")
    assignee_uid: Optional[str] = Field(None, alias="assigneeUid")


class Job(JobBase):
    """
    Represents a Job object returned by the API.
    """
    uid: str
    created_date: Optional[datetime] = Field(None, alias="createdDate")
    updated_date: Optional[datetime] = Field(None, alias="updatedDate")
    created_by_uid: Optional[str] = Field(None, alias="createdByUid")
    updated_by_uid: Optional[str] = Field(None, alias="updatedByUid")
