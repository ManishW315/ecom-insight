from datetime import UTC, datetime
from enum import StrEnum
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field


class EventType(StrEnum):
    CUSTOMER_CREATED = "CUSTOMER_CREATED"
    CUSTOMER_UPDATED = "CUSTOMER_UPDATED"
    CUSTOMER_ADDRESS_CREATED = "CUSTOMER_ADDRESS_CREATED"
    CUSTOMER_ADDRESS_UPDATED = "CUSTOMER_ADDRESS_UPDATED"

    PRODUCT_CREATED = "PRODUCT_CREATED"
    PRODUCT_UPDATED = "PRODUCT_UPDATED"
    CATEGORY_CREATED = "CATEGORY_CREATED"
    CATEGORY_UPDATED = "CATEGORY_UPDATED"
    PRODUCT_CATEGORY_CREATED = "PRODUCT_CATEGORY_CREATED"
    PRODUCT_CATEGORY_UPDATED = "PRODUCT_CATEGORY_UPDATED"

    ORDER_CREATED = "ORDER_CREATED"
    ORDER_ITEM_CREATED = "ORDER_ITEM_CREATED"
    ORDER_UPDATED = "ORDER_UPDATED"
    ORDER_CANCELLED = "ORDER_CANCELLED"

    PAYMENT_INITIATED = "PAYMENT_INITIATED"
    PAYMENT_SUCCESS = "PAYMENT_SUCCESS"
    PAYMENT_FAILED = "PAYMENT_FAILED"
    PAYMENT_REFUNDED = "PAYMENT_REFUNDED"

    WAREHOUSE_CREATED = "WAREHOUSE_CREATED"
    INVENTORY_CREATED = "INVENTORY_CREATED"
    INVENTORY_UPDATED = "INVENTORY_UPDATED"

    SHIPMENT_CREATED = "SHIPMENT_CREATED"
    SHIPMENT_ITEM_CREATED = "SHIPMENT_ITEM_CREATED"
    SHIPMENT_SHIPPED = "SHIPMENT_SHIPPED"
    SHIPMENT_DELIVERED = "SHIPMENT_DELIVERED"


class BasePayload(BaseModel):
    """Base class for all domain-specific event payloads."""

    model_config = ConfigDict(extra="forbid")


class BaseEvent[PayloadT: BaseModel](BaseModel):
    """Common envelope shared by all domain events."""

    model_config = ConfigDict(
        extra="forbid",
        validate_assignment=True,
    )

    event_id: UUID = Field(default_factory=uuid4)

    event_type: EventType

    event_time: datetime = Field(default_factory=lambda: datetime.now(UTC))

    event_version: int = Field(default=1, ge=1)

    schema_version: str = "1.0"

    producer: str = Field(min_length=1)

    entity_id: str = Field(min_length=1)

    payload: PayloadT
