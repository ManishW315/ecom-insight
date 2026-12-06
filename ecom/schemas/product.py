from datetime import UTC, datetime
from decimal import Decimal
from enum import StrEnum
from uuid import UUID, uuid4

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field


class ProductStatus(StrEnum):
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"


class ProductPayload(BaseModel):
    """Product information schema."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    product_id: UUID = Field(description="Unique identifier for the product", default_factory=uuid4)
    sku: str = Field(min_length=1, max_length=50)
    product_name: str = Field(min_length=1, max_length=255)
    current_price: Decimal = Field(ge=Decimal("0.00"), max_digits=12, decimal_places=2)
    status: ProductStatus = ProductStatus.ACTIVE
    created_at: AwareDatetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: AwareDatetime = Field(default_factory=lambda: datetime.now(UTC))


class CategoryPayload(BaseModel):
    """Category information schema."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    category_id: UUID = Field(description="Unique identifier for the category", default_factory=uuid4)
    category_name: str = Field(min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=500)


class ProductCategoryPayload(BaseModel):
    """Product-category association schema."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    product_id: UUID = Field(description="Unique identifier for the product")
    category_id: UUID = Field(description="Unique identifier for the category")
