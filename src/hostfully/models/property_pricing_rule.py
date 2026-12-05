"""
Pydantic models for the Property Pricing Rule resource.
"""
from datetime import date
from typing import Literal, Optional, List
from .base import HostfullyBaseModel

# Define the possible types for a pricing rule
# Using str instead of Literal to be more flexible with unknown rule types
PricingRuleType = str

# Define the possible price change types
# Using str instead of Literal to be more flexible with unknown types
PriceChangeType = str

class PricingRule(HostfullyBaseModel):
    """
    Individual pricing rule within the property pricing rules response.
    """
    uid: str
    ruleType: PricingRuleType
    threshold: int
    priceChange: float
    priceChangeType: PriceChangeType


class PropertyPricingRules(HostfullyBaseModel):
    """
    The main property pricing rules response structure.
    """
    increaseRate: float
    increaseRateLowerBound: float
    decreaseRate: float
    decreaseRateHigherBound: float
    decreaseRateMonthly: float
    decreaseRateHigherBoundMonthly: float
    enabledForAirbnb: bool
    pricingRules: List[PricingRule]


class PropertyPricingRuleCreate(HostfullyBaseModel):
    """
    The payload for creating a new Property Pricing Rule.
    """
    property_uid: str
    name: str
    type: PricingRuleType
    amount: Optional[float] = None
    percentage: Optional[float] = None
    start_date: date
    end_date: date
    min_nights: Optional[int] = None
    days_before_arrival: Optional[int] = None


class PropertyPricingRuleUpdate(HostfullyBaseModel):
    """
    The payload for updating an existing Property Pricing Rule.
    """
    name: Optional[str] = None
    type: Optional[PricingRuleType] = None
    amount: Optional[float] = None
    percentage: Optional[float] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    min_nights: Optional[int] = None
    days_before_arrival: Optional[int] = None


class PropertyPricingRule(HostfullyBaseModel):
    """
    Represents a Property Pricing Rule object returned by the API.
    """
    uid: str
    property_uid: str
    name: str
    type: PricingRuleType
    amount: Optional[float] = None
    percentage: Optional[float] = None
    start_date: date
    end_date: date
    min_nights: Optional[int] = None
    days_before_arrival: Optional[int] = None