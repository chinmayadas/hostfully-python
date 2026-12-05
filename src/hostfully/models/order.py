from typing import List, Optional, Union
from pydantic import BaseModel, Field
from datetime import datetime, date


# -----------------------------
# Nested Models
# -----------------------------
class RentBreakdown(BaseModel):
    nightly_amount: Optional[float] = Field(None, alias="nightlyAmount")
    nightly_date: Optional[date] = Field(None, alias="nightlyDate")


class Discount(BaseModel):
    discount_code: Optional[str] = Field(None, alias="discountCode")
    amount: Optional[float] = None
    percent: Optional[float] = None


class Rent(BaseModel):
    rent_net_price: Optional[float] = Field(None, alias="rentNetPrice")
    rent_breakdowns: List[RentBreakdown] = Field(default_factory=list, alias="rentBreakdowns")
    extra_guests_net_price: Optional[float] = Field(None, alias="extraGuestsNetPrice")
    list_price: Optional[float] = Field(None, alias="listPrice")

    # discount can be either a dict (object) or a simple float → handle both
    discount: Optional[Union[Discount, float]] = None

    net_price: Optional[float] = Field(None, alias="netPrice")
    taxation_rate: Optional[float] = Field(None, alias="taxationRate")
    tax_amount: Optional[float] = Field(None, alias="taxAmount")
    gross_price: Optional[float] = Field(None, alias="grossPrice")


class Fee(BaseModel):
    uid: Optional[str] = None
    name: Optional[str] = None
    amount_type: Optional[str] = Field(None, alias="amountType")
    is_editable: Optional[bool] = Field(None, alias="isEditable")
    net_price: Optional[float] = Field(None, alias="netPrice")
    taxation_rate: Optional[float] = Field(None, alias="taxationRate")
    tax_amount: Optional[float] = Field(None, alias="taxAmount")
    gross_amount: Optional[float] = Field(None, alias="grossAmount")
    gross_price: Optional[float] = Field(None, alias="grossPrice")


class Fees(BaseModel):
    cleaning_fee: Optional[Fee] = Field(None, alias="cleaningFee")
    other_fees: List[Fee] = Field(default_factory=list, alias="otherFees")


class ChannelCommission(BaseModel):
    amount: Optional[float] = None


class Metadata(BaseModel):
    count: Optional[int] = None
    total_count: Optional[int] = Field(None, alias="totalCount")


# -----------------------------
# Order Models
# -----------------------------
class OrderBase(BaseModel):
    uid: str  # always present

    lead_uid: Optional[str] = Field(None, alias="leadUid")
    creation_utc_date_time: Optional[datetime] = Field(None, alias="creationUtcDateTime")
    updated_utc_date_time: Optional[datetime] = Field(None, alias="updatedUtcDateTime")

    rent: Optional[Rent] = None
    security_deposit: Optional[float] = Field(None, alias="securityDeposit")
    fees: Optional[Fees] = None
    services: Optional[List] = Field(default_factory=list)
    adjustments: Optional[List] = Field(default_factory=list)
    rate_multiplier: Optional[float] = Field(None, alias="rateMultiplier")
    currency: Optional[str] = None
    total_amount: Optional[float] = Field(None, alias="totalAmount")
    total_taxes_amount: Optional[float] = Field(None, alias="totalTaxesAmount")
    channel_commission: Optional[ChannelCommission] = Field(None, alias="channelCommission")
    adjustment_items: Optional[List] = Field(default_factory=list, alias="adjustmentItems")
    external_order_id: Optional[str] = Field(None, alias="externalOrderId")


class OrderResponse(BaseModel):
    orders: List[OrderBase]
    _metadata: Optional[Metadata] = None


# -----------------------------
# Compatibility Stubs
# -----------------------------
class OrderCreate(BaseModel):
    """Stub for create order request (not used by API v3.2, kept for compatibility)."""
    pass


class OrderUpdate(BaseModel):
    """Stub for update order request (not used by API v3.2, kept for compatibility)."""
    pass


# Alias for compatibility
Order = OrderBase
