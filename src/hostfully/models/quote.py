"""
Pydantic models for the Quote resource.
"""
from datetime import date
from typing import List, Optional, Dict, Any
from pydantic import Field
from .base import HostfullyBaseModel


# Sub-models for the nested structures
class RentBreakdown(HostfullyBaseModel):
    nightly_amount: float = Field(..., alias="nightlyAmount")
    nightly_date: str = Field(..., alias="nightlyDate")
    nightly_base_amount: float = Field(..., alias="nightlyBaseAmount")


class CleaningFee(HostfullyBaseModel):
    net_price: float = Field(..., alias="netPrice")
    taxation_rate: float = Field(..., alias="taxationRate")
    tax_amount: float = Field(..., alias="taxAmount")
    gross_price: float = Field(..., alias="grossPrice")


class OtherFee(HostfullyBaseModel):
    fee_id: int = Field(..., alias="feeId")
    fee_uid: str = Field(..., alias="feeUid")
    name: str
    amount_type: str = Field(..., alias="amountType")
    is_editable: bool = Field(..., alias="isEditable")
    net_price: float = Field(..., alias="netPrice")
    taxation_rate: float = Field(..., alias="taxationRate")
    tax_amount: float = Field(..., alias="taxAmount")
    gross_price: float = Field(..., alias="grossPrice")
    type: str


class Fees(HostfullyBaseModel):
    cleaning_fee: CleaningFee = Field(..., alias="cleaningFee")
    other_fees: List[OtherFee] = Field(..., alias="otherFees")
    total_fee_amount: float = Field(..., alias="totalFeeAmount")


class CleaningFeeOverride(HostfullyBaseModel):
    net_price: Optional[float] = Field(None, alias="netPrice")
    taxation_rate: Optional[float] = Field(None, alias="taxationRate")


class OtherFeeOverride(HostfullyBaseModel):
    fee_id: int = Field(..., alias="feeId")
    fee_uid: str = Field(..., alias="feeUid")
    name: str
    amount_type: str = Field(..., alias="amountType")
    amount: float
    taxation_rate: float = Field(..., alias="taxationRate")
    scope: str = Field(..., alias="scope")
    type: Optional[str] = None
    is_optional: bool = Field(..., alias="isOptional")
    net_price: Optional[float] = Field(None, alias="netPrice")
    enabled: bool
    removed: Optional[Any] = None


class FeesOverride(HostfullyBaseModel):
    cleaning_fee: CleaningFeeOverride = Field(..., alias="cleaningFee")
    other_fees: List[OtherFeeOverride] = Field(..., alias="otherFees")


class Overrides(HostfullyBaseModel):
    rent: Optional[Any] = None
    security_deposit: Optional[Any] = None
    fees: FeesOverride
    total_price: Optional[float] = Field(None, alias="totalPrice")
    force100_percent_payment_at_reservation: Optional[bool] = Field(
        None, alias="force100PercentPaymentAtReservation"
    )


class RentDetails(HostfullyBaseModel):
    rent_net_price: float = Field(..., alias="rentNetPrice")
    rent_breakdowns: List[RentBreakdown] = Field(..., alias="rentBreakdowns")
    extra_guests_net_price: float = Field(..., alias="extraGuestsNetPrice")
    extra_guests_base_net_price: float = Field(..., alias="extraGuestsBaseNetPrice")
    list_price: float = Field(..., alias="listPrice")
    discount: Optional[Any] = None
    net_price: float = Field(..., alias="netPrice")
    taxation_rate: float = Field(..., alias="taxationRate")
    tax_amount: float = Field(..., alias="taxAmount")
    gross_price: float = Field(..., alias="grossPrice")
    rent_base_net_price: float = Field(..., alias="rentBaseNetPrice")
    rate_multiplier: Optional[Any] = None
    rate_multiplier_amount: float = Field(..., alias="rateMultiplierAmount")
    pricing_rule_amount_applied: float = Field(..., alias="pricingRuleAmountApplied")


class QuoteCreate(HostfullyBaseModel):
    """
    The data model for the payload required to calculate a new quote.
    """
    property_uid: str = Field(..., alias="propertyUid")
    check_in_date: str = Field(..., alias="checkInDate")
    check_out_date: str = Field(..., alias="checkOutDate")
    number_of_adults: Optional[int] = Field(None, alias="numberOfAdults")
    number_of_children: Optional[int] = Field(None, alias="numberOfChildren")
    guests: Optional[int] = None
    notes: Optional[str] = None
    agency_uid: Optional[str] = Field(None, alias="agencyUid")


class Quote(HostfullyBaseModel):
    """
    Represents a full Quote object as returned by the API after calculation.
    """
    rent: RentDetails
    security_deposit: float = Field(..., alias="securityDeposit")
    include_security_deposit_in_total: bool = Field(..., alias="includeSecurityDepositInTotal")
    fees: Fees
    services: List[Any]  # Empty array in the example
    adjustments: List[Any]  # Empty array in the example
    adjustment_items: List[Any] = Field(..., alias="adjustmentItems")  # Empty array in the example
    total_amount: float = Field(..., alias="totalAmount")
    total_without_discount: float = Field(..., alias="totalWithoutDiscount")
    currency: str
    currency_symbol: str = Field(..., alias="currencySymbol")
    overrides: Overrides
    total_tax_amount: float = Field(..., alias="totalTaxAmount")
    total_price: float = Field(..., alias="totalPrice")