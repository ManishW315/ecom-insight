from datetime import UTC, datetime
from enum import StrEnum
from uuid import UUID, uuid4

from pydantic import AwareDatetime, BaseModel, ConfigDict, EmailStr, Field


class CustomerStatus(StrEnum):
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"


class AddressType(StrEnum):
    HOME = "HOME"
    OFFICE = "OFFICE"
    BILLING = "BILLING"
    SHIPPING = "SHIPPING"


class CustomerPayload(BaseModel):
    """Customer information schema."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    customer_id: UUID = Field(description="Unique identifier for the customer", default_factory=uuid4)
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    phone: str = Field(min_length=10, max_length=20)
    status: CustomerStatus = CustomerStatus.ACTIVE
    created_at: AwareDatetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: AwareDatetime = Field(default_factory=lambda: datetime.now(UTC))


class CustomerAddressPayload(BaseModel):
    """Customer address schema."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    address_id: UUID = Field(description="Unique identifier for the address", default_factory=uuid4)
    customer_id: UUID = Field(description="Unique identifier for the customer")
    address_type: AddressType
    address_line1: str = Field(min_length=1, max_length=255)
    address_line2: str | None = Field(default=None, max_length=255)
    city: str = Field(min_length=1, max_length=100)
    state: str = Field(min_length=1, max_length=100)
    postal_code: str = Field(min_length=1, max_length=20)
    country: str = Field(min_length=1, max_length=100)
