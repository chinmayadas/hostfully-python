"""
Pydantic Model Override for a Webhook in API v3.1.

This module defines the data structure for a Webhook object as it existed
prior to the v3.2 update.
"""
from typing import Optional

from pydantic import Field

# Import the canonical (v3.2) model to inherit from.
from hostfully.models.webhook import Webhook as BaseWebhook


class Webhook(BaseWebhook):
    """
    Represents a Webhook object as it existed in API v3.1.

    The v3.2 changelog notes that for partner integrations, the `affiliateID`
    (as `objectUid`) is no longer required for registration. [1] This implies
    a change in validation logic. For demonstration, we will model this by
    making the `object_uid` field required in v3.1, whereas it might be
    optional in the canonical v3.2 model for certain use cases.
    """
    # In v3.1, we model `object_uid` as a required field for all webhooks.
    # The canonical v3.2 model might have this as `Optional[str]` to reflect
    # the updated, more flexible validation.
    object_uid: str = Field(alias="objectUid")