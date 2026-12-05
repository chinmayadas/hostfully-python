"""
Pydantic models for the Message Thread resource.
"""
from datetime import datetime
from typing import List, Optional, Literal
from .base import HostfullyBaseModel


class ThreadParticipant(HostfullyBaseModel):
    """
    Represents a participant in a message thread.
    """
    participantType: Literal["AGENCY", "LEAD", "GUEST", "BOOKING"]
    participantUid: str
    uid: str


class ParticipantReadStatus(HostfullyBaseModel):
    """
    Represents the read status of a participant in the thread.
    """
    participantUid: str
    lastRead: Optional[datetime]
    readStatus: Literal["READ", "UNREAD"]


class Thread(HostfullyBaseModel):
    """
    Represents a Message Thread object returned by the API.
    """
    uid: str
    creationDate: datetime
    lastUpdateDate: datetime
    participants: List[ThreadParticipant]
    participantsReadStatuses: List[ParticipantReadStatus]
