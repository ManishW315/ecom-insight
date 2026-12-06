from enum import StrEnum
from uuid import UUID, uuid4

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, model_validator


class ShipmentStatus(StrEnum):
    PENDING = "PENDING"
    SHIPPED = "SHIPPED"
    DELIVERED = "DELIVERED"
    CANCELLED = "CANCELLED"


class ShipmentPayload(BaseModel):
    """Shipment information schema."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    shipment_id: UUID = Field(description="Unique identifier for the shipment", default_factory=uuid4)
    order_id: UUID = Field(description="Unique identifier for the order")
    carrier: str = Field(description="Name of the logistics or courier company responsible for delivering the shipment", min_length=1, max_length=100)
    tracking_number: str | None = Field(
        description="Unique tracking reference assigned by the carrier to track the shipment", default=None, max_length=100
    )
    shipment_status: ShipmentStatus
    shipped_at: AwareDatetime | None = Field(default=None)
    delivered_at: AwareDatetime | None = Field(default=None)

    @model_validator(mode="after")
    def validate_shipment_times(self):
        if self.shipment_status == ShipmentStatus.PENDING:
            if self.shipped_at or self.delivered_at:
                raise ValueError("PENDING shipment cannot have shipment timestamps")

        elif self.shipment_status == ShipmentStatus.SHIPPED:
            if self.shipped_at is None:
                raise ValueError("SHIPPED shipment must have shipped_at")
            if self.delivered_at is not None:
                raise ValueError("SHIPPED shipment cannot have delivered_at")

        elif self.shipment_status == ShipmentStatus.DELIVERED:
            if self.shipped_at is None or self.delivered_at is None:
                raise ValueError("DELIVERED shipment must have both timestamps")

        elif self.shipment_status == ShipmentStatus.CANCELLED:
            if self.delivered_at is not None:
                raise ValueError("CANCELLED shipment cannot have delivered_at")

        if self.shipped_at and self.delivered_at:
            if self.delivered_at < self.shipped_at:
                raise ValueError("delivered_at cannot be earlier than shipped_at")

        return self


class ShipmentItemPayload(BaseModel):
    """Shipment item information schema."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    shipment_item_id: UUID = Field(description="Unique identifier for the shipment item", default_factory=uuid4)
    shipment_id: UUID = Field(description="Unique identifier for the shipment")
    order_item_id: UUID = Field(description="Unique identifier for the order item")
    shipped_quantity: int = Field(ge=1, le=1000)
