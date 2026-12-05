"""
Pydantic models for the Transaction resource.
"""
from datetime import datetime
from typing import List, Literal, Optional
from pydantic import Field
from .base import HostfullyBaseModel

# Define the possible types for a transaction
TransactionType = Literal[
    "SALE",
    "REFUND",
    "AUTHORIZATION",
    "CAPTURE",
    "VOID"
]

# Define the possible statuses for a transaction
TransactionStatus = Literal[
    "SUCCESS",
    "FAILED",
    "PENDING",
    "CANCELLED"
]


class TransactionFee(HostfullyBaseModel):
    """
    Represents a transaction fee.
    """
    label: str
    amount: float


class TransactionBase(HostfullyBaseModel):
    """
    Base model for a Transaction.
    """
    order_uid: str = Field(..., alias="orderUid")
    amount: float
    type: TransactionType
    notes: Optional[str] = None


class TransactionCreate(TransactionBase):
    """
    The payload for creating a new Transaction.
    """
    pass


class Transaction(HostfullyBaseModel):
    """
    Represents a Transaction object returned by the API.
    """
    uid: str
    transactionId: Optional[str] = None
    created_zoned_date_time: datetime = Field(..., alias="createdZonedDateTime")
    type: TransactionType
    amount: float
    manual: bool
    reference_transaction_id: Optional[str] = Field(None, alias="referenceTransactionId")
    notes: Optional[str] = None
    error_message: Optional[str] = Field(None, alias="errorMessage")
    status: TransactionStatus
    transaction_fees: List[TransactionFee] = Field(default_factory=list, alias="transactionFees")
    order_uid: str = Field(..., alias="orderUid")