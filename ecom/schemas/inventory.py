from datetime import UTC, datetime
from enum import StrEnum
from uuid import UUID, uuid4

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, model_validator


class MovementType(StrEnum):
    INBOUND = "INBOUND"
    OUTBOUND = "OUTBOUND"
    ADJUSTMENT = "ADJUSTMENT"


class WarehousePayload(BaseModel):
    """Warehouse information schema."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    warehouse_id: UUID = Field(description="Unique identifier for the warehouse", default_factory=uuid4)
    warehouse_name: str = Field(min_length=1, max_length=255)
    city: str = Field(min_length=1, max_length=100)
    state: str = Field(min_length=1, max_length=100)
    country: str = Field(min_length=1, max_length=100)


class InventoryPayload(BaseModel):
    """Inventory information schema."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    inventory_id: UUID = Field(description="Unique identifier for the inventory record", default_factory=uuid4)
    product_id: UUID = Field(description="Unique identifier for the product")
    warehouse_id: UUID = Field(description="Unique identifier for the warehouse")
    available_quantity: int = Field(description="Units available for customers to purchase.", ge=0)
    reserved_quantity: int = Field(description="Units allocated to orders but not yet dispatched.", ge=0)


class InventoryMovementPayload(BaseModel):
    """Inventory movement information schema."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    movement_id: UUID = Field(description="Unique identifier for the inventory movement", default_factory=uuid4)
    product_id: UUID = Field(description="Unique identifier for the product")
    warehouse_id: UUID = Field(description="Unique identifier for the warehouse")
    movement_type: MovementType
    quantity_change: int
    movement_time: AwareDatetime = Field(default_factory=lambda: datetime.now(UTC))

    @model_validator(mode="after")
    def validate_quantity_change(self):
        if self.quantity_change == 0:
            raise ValueError("quantity_change cannot be zero")

        if self.movement_type == MovementType.INBOUND and self.quantity_change < 0:
            raise ValueError("INBOUND movement must have a positive quantity")

        if self.movement_type == MovementType.OUTBOUND and self.quantity_change > 0:
            raise ValueError("OUTBOUND movement must have a negative quantity")

        return self
