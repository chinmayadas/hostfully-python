from datetime import datetime
from typing import Literal, Optional, List
from pydantic import Field
from .base import HostfullyBaseModel

# Who sent the message
SenderType = Literal["GUEST", "HOST", "SYSTEM", "AGENCY"]

# Status of the message
MessageStatus = Literal["CREATED", "SENT", "DELIVERED", "READ", "FAILED"]

# Message transport/type
MessageType = Literal["EMAIL", "SMS", "HOSTFULLY_PMP"]

# Attachment type (examples)
AttachmentType = Literal["IMAGE_JPEG", "IMAGE_PNG", "PDF", "DOC", "OTHER"]


class MessageAttachment(HostfullyBaseModel):
    uid: str
    uri: str
    file_name: str = Field(..., alias="fileName")
    content_type: str = Field(..., alias="contentType")
    type: AttachmentType


class MessageContent(HostfullyBaseModel):
    subject: Optional[str] = None
    text: Optional[str] = None


class MessageBase(HostfullyBaseModel):
    thread_uid: str = Field(..., alias="threadUid")


class MessageCreate(MessageBase):
    """
    The payload for creating a new Message.
    """
    subject: Optional[str] = None
    text: str


class Message(MessageBase):
    """
    Represents a Message object returned by the API.
    """
    uid: str
    created_at: datetime = Field(..., alias="createdUtcDateTime")
    status: MessageStatus
    type: MessageType
    sender_type: SenderType = Field(..., alias="senderType")
    content: MessageContent
    attachments: Optional[List[MessageAttachment]] = None
