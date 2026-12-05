"""
Pydantic models for the Webhook resource, designed according to the official
Hostfully API documentation.
"""
from typing import Literal, Optional
from pydantic import Field
from .base import HostfullyBaseModel

# A Literal type for the supported webhook delivery formats.
WebhookType = Literal[
    "POST_FORM",
    "POST_JSON",
]

# A Literal type for the exact, supported webhook event types.
EventType = Literal[
    "NEW_INQUIRY",
    "NEW_BOOKING_REQUEST",
    "NEW_BOOKING",
    "NEW_BLOCKED_DATES",
    "UNIT_CHANGED",
    "BOOKING_UPDATED",
    "BOOKING_CANCELLED",
    "NEW_HOLD",
    "NEW_PROPERTY",
    "UPDATED_PROPERTY",
    "DELETED_PROPERTY",
    "ACTIVATED_PROPERTY",
    "DEACTIVATED_PROPERTY",
    "PINCODE_CREATED",
    "PINCODE_UPDATED",
    "PINCODE_DELETED",
    "NEW_INBOX_MESSAGE",
    "INTEGRATION_ACTIVATED",
    "INTEGRATION_DEACTIVATED",
    "CHANNEL_ACTIVATED",
    "CHANNEL_DEACTIVATED",
    "PROPERTY_AVAILABILITY_UPDATED"
]


class WebhookCreate(HostfullyBaseModel):
    """
    The data model for the payload required to create a new webhook.
    """
    callback_url: str = Field(..., alias="callbackUrl")
    event_type: EventType = Field(..., alias="eventType")
    webhook_type: WebhookType = Field(..., alias="webhookType")
    agency_uid: Optional[str] = Field(None, alias="agencyUid")
    object_uid: Optional[str] = Field(None, alias="objectUid")
    creator_identifier: Optional[str] = Field(None, alias="creatorIdentifier")


class Webhook(HostfullyBaseModel):
    """
    Represents a webhook object as returned by the API. The 'active' field
    is only present on a create response, so it is marked as optional to
    handle both list and create responses.
    """
    uid: str
    agency_uid: Optional[str] = Field(None, alias="agencyUid")
    webhook_type: WebhookType = Field(..., alias="webhookType")
    event_type: EventType = Field(..., alias="eventType")
    callback_url: str = Field(..., alias="callbackUrl")
    object_uid: Optional[str] = Field(None, alias="objectUid")
    creator_identifier: Optional[str] = Field(None, alias="creatorIdentifier")
    # FIX: The 'active' field is not present in list responses, so it must be Optional.
    active: Optional[bool] = None
