"""
Pydantic models for the Bulk Pricing Period resource.
"""
from typing import List
from .base import HostfullyBaseModel
from .pricing_period import PricingPeriodCreate


class PricingPeriodBulkCreate(HostfullyBaseModel):
    """
    The payload for creating multiple Pricing Periods in a single API call.
    """
    items: List[PricingPeriodCreate]