from datetime import UTC, datetime
from decimal import Decimal
from enum import StrEnum
from uuid import UUID, uuid4

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field


class PaymentMethod(StrEnum):
    CREDIT_CARD = "CREDIT_CARD"
    DEBIT_CARD = "DEBIT_CARD"
    NET_BANKING = "NET_BANKING"
    UPI = "UPI"
    CASH_ON_DELIVERY = "CASH_ON_DELIVERY"


class PaymentStatus(StrEnum):
    INITIATED = "INITIATED"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    PARTIALLY_REFUNDED = "PARTIALLY_REFUNDED"
    REFUNDED = "REFUNDED"


class RefundStatus(StrEnum):
    INITIATED = "INITIATED"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"


class PaymentPayload(BaseModel):
    """Payment information schema."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    payment_id: UUID = Field(description="Unique identifier for the payment", default_factory=uuid4)
    order_id: UUID = Field(description="Unique identifier for the order")
    payment_method: PaymentMethod
    amount: Decimal = Field(ge=Decimal("0.00"), max_digits=12, decimal_places=2)
    payment_status: PaymentStatus
    payment_time: AwareDatetime = Field(default_factory=lambda: datetime.now(UTC))


class RefundPayload(BaseModel):
    """Refund information schema."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    refund_id: UUID = Field(description="Unique identifier for the refund", default_factory=uuid4)
    payment_id: UUID = Field(description="Unique identifier for the payment")
    refund_amount: Decimal = Field(ge=Decimal("0.00"), max_digits=12, decimal_places=2)
    refund_status: RefundStatus
    refund_time: AwareDatetime = Field(default_factory=lambda: datetime.now(UTC))
