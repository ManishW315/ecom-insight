from datetime import UTC, datetime
from decimal import Decimal
from enum import StrEnum
from uuid import UUID, uuid4

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, model_validator


class OrderStatus(StrEnum):
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    SHIPPED = "SHIPPED"
    DELIVERED = "DELIVERED"
    CANCELLED = "CANCELLED"
    PAYMENT_PENDING = "PAYMENT_PENDING"
    PAYMENT_FAILED = "PAYMENT_FAILED"
    REFUNDED = "REFUNDED"


class Currency(StrEnum):
    INR = "INR"


class OrderPayload(BaseModel):
    """Order information schema."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    order_id: UUID = Field(description="Unique identifier for the order", default_factory=uuid4)
    customer_id: UUID = Field(description="Unique identifier for the customer")
    order_time: AwareDatetime = Field(default_factory=lambda: datetime.now(UTC))
    order_status: OrderStatus = OrderStatus.PENDING
    total_amount: Decimal = Field(ge=Decimal("0.00"), max_digits=12, decimal_places=2)
    currency: Currency = Currency.INR


class OrderItemPayload(BaseModel):
    """Order item information schema."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    order_item_id: UUID = Field(description="Unique identifier for the order item", default_factory=uuid4)
    order_id: UUID = Field(description="Unique identifier for the order")
    product_id: UUID = Field(description="Unique identifier for the product")
    quantity: int = Field(ge=1, le=1000)
    unit_price: Decimal = Field(ge=Decimal("0.00"), max_digits=12, decimal_places=2)
    line_amount: Decimal = Field(ge=Decimal("0.00"), max_digits=12, decimal_places=2)

    @model_validator(mode="after")
    def validate_line_amount(self):
        expected_amount = self.quantity * self.unit_price

        if self.line_amount != expected_amount:
            raise ValueError(f"line_amount must equal quantity * unit_price. Expected {expected_amount}, got {self.line_amount}")

        return self
