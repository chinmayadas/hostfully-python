"""
Pydantic Model Override for a Message in API v3.1.

This module defines the data structure for a Message object as it existed
prior to the major messaging update in v3.2.
"""
from typing import Optional

from pydantic import Field

# Import the canonical (v3.2) model to inherit from. This allows us to only
# redefine the fields that have changed, keeping the override minimal.
from hostfully.models.message import Message as BaseMessage


class Message(BaseMessage):
    """
    Represents a Message object as it existed in API v3.1.

    The v3.2 update renamed several fields from camelCase to snake_case and
    introduced the `senderType` field. [1] This override model ensures that
    responses from the v3.1 API are parsed correctly using the old field names
    and structure.
    """
    # In v3.1, these fields were camelCase. We use `Field(alias=...)` to map
    # the old JSON field names to our consistent Python attribute names.
    thread_uid: Optional[str] = Field(None, alias="threadUid")
    lead_uid: Optional[str] = Field(None, alias="leadUid")
    message_uid: Optional[str] = Field(None, alias="messageUid")
    created: Optional[str] = Field(None, alias="createdTime")

    # The `senderType` field was explicitly added in v3.2, so it does not
    # exist in the v3.1 model. By inheriting from the v3.2 BaseMessage and
    # not including `sender_type` here, it will be correctly excluded during
    # validation for v3.1 responses.