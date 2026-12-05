"""
Pydantic Model Override for a Lead in API v3.0.

This module defines the data structure for a Lead object specifically for
version 3.0 of the Hostfully API.
"""
from typing import Optional

# Import the base model from the canonical implementation to ensure
# consistent settings (e.g., populate_by_name).
from hostfully.models.base import HostfullyBaseModel


class Lead(HostfullyBaseModel):
    """
    Represents a Lead object as it existed in API v3.0.

    This version of the model explicitly excludes the `referrer` field.
    According to the Hostfully API changelog, the `referrer` field was
    reintroduced in a later version and was not present in v3.0. [1]

    This override prevents validation errors when parsing v3.0 API responses.
    """
    uid: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    phone_number: Optional[str] = None
    # Note the intentional absence of the 'referrer' field.