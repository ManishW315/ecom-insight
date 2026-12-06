from datetime import UTC, datetime
from decimal import Decimal
from uuid import UUID

import pytest
from pydantic import ValidationError

from ecom.schemas.product import (
    CategoryPayload,
    ProductCategoryPayload,
    ProductPayload,
    ProductStatus,
)


@pytest.fixture
def valid_product_data():
    return {
        "sku": "SKU-1001",
        "product_name": "Wireless Mouse",
        "current_price": Decimal("799.99"),
    }


@pytest.fixture
def valid_category_data():
    return {
        "category_name": "Electronics",
    }


@pytest.fixture
def valid_product_category_data():
    return {
        "product_id": UUID("12345678-1234-5678-1234-567812345678"),
        "category_id": UUID("22345678-1234-5678-1234-567812345678"),
    }


# -------------------------------------------------------------------
# ProductPayload tests
# -------------------------------------------------------------------


def test_product_creation(valid_product_data):
    product = ProductPayload(**valid_product_data)

    assert product.sku == "SKU-1001"
    assert product.product_name == "Wireless Mouse"
    assert product.current_price == Decimal("799.99")


def test_product_default_values(valid_product_data):
    product = ProductPayload(**valid_product_data)

    assert product.status == ProductStatus.ACTIVE
    assert isinstance(product.created_at, datetime)
    assert isinstance(product.updated_at, datetime)
    assert product.created_at.tzinfo is not None
    assert product.updated_at.tzinfo is not None


def test_product_generates_unique_ids(valid_product_data):
    product_1 = ProductPayload(**valid_product_data)
    product_2 = ProductPayload(**valid_product_data)

    assert product_1.product_id != product_2.product_id


def test_product_accepts_custom_status(valid_product_data):
    valid_product_data["status"] = ProductStatus.INACTIVE

    product = ProductPayload(**valid_product_data)

    assert product.status == ProductStatus.INACTIVE


def test_product_rejects_invalid_status(valid_product_data):
    valid_product_data["status"] = "DISCONTINUED"

    with pytest.raises(ValidationError):
        ProductPayload(**valid_product_data)


def test_product_accepts_zero_price(valid_product_data):
    valid_product_data["current_price"] = Decimal("0.00")

    product = ProductPayload(**valid_product_data)

    assert product.current_price == Decimal("0.00")


def test_product_accepts_maximum_price_precision(valid_product_data):
    valid_product_data["current_price"] = Decimal("9999999999.99")

    product = ProductPayload(**valid_product_data)

    assert product.current_price == Decimal("9999999999.99")


@pytest.mark.parametrize(
    "price",
    [
        Decimal("-0.01"),
        Decimal("10000000000.00"),
        Decimal("799.999"),
    ],
)
def test_product_rejects_invalid_price(valid_product_data, price):
    valid_product_data["current_price"] = price

    with pytest.raises(ValidationError):
        ProductPayload(**valid_product_data)


@pytest.mark.parametrize(
    "field,value",
    [
        ("sku", ""),
        ("sku", "S" * 51),
        ("product_name", ""),
        ("product_name", "P" * 256),
    ],
)
def test_product_rejects_invalid_field_values(valid_product_data, field, value):
    valid_product_data[field] = value

    with pytest.raises(ValidationError):
        ProductPayload(**valid_product_data)


@pytest.mark.parametrize(
    "field",
    ["sku", "product_name", "current_price"],
)
def test_product_requires_mandatory_fields(valid_product_data, field):
    del valid_product_data[field]

    with pytest.raises(ValidationError):
        ProductPayload(**valid_product_data)


def test_product_rejects_invalid_uuid():
    with pytest.raises(ValidationError):
        ProductPayload(
            product_id="not-a-valid-uuid",
            sku="SKU-1001",
            product_name="Wireless Mouse",
            current_price=Decimal("799.99"),
        )


def test_product_strips_whitespace(valid_product_data):
    valid_product_data["sku"] = "  SKU-1001  "
    valid_product_data["product_name"] = "  Wireless Mouse  "

    product = ProductPayload(**valid_product_data)

    assert product.sku == "SKU-1001"
    assert product.product_name == "Wireless Mouse"


def test_product_rejects_naive_datetime(valid_product_data):
    valid_product_data["created_at"] = datetime(2026, 12, 6)

    with pytest.raises(ValidationError):
        ProductPayload(**valid_product_data)


def test_product_accepts_aware_datetime(valid_product_data):
    timestamp = datetime(2026, 12, 6, tzinfo=UTC)
    valid_product_data["created_at"] = timestamp

    product = ProductPayload(**valid_product_data)

    assert product.created_at == timestamp


def test_product_rejects_extra_fields(valid_product_data):
    valid_product_data["unexpected_field"] = "unexpected"

    with pytest.raises(ValidationError):
        ProductPayload(**valid_product_data)


# -------------------------------------------------------------------
# CategoryPayload tests
# -------------------------------------------------------------------


def test_category_creation(valid_category_data):
    category = CategoryPayload(**valid_category_data)

    assert category.category_name == "Electronics"
    assert category.description is None


def test_category_generates_unique_ids(valid_category_data):
    category_1 = CategoryPayload(**valid_category_data)
    category_2 = CategoryPayload(**valid_category_data)

    assert category_1.category_id != category_2.category_id


def test_category_accepts_description(valid_category_data):
    valid_category_data["description"] = "Electronic accessories and devices"

    category = CategoryPayload(**valid_category_data)

    assert category.description == "Electronic accessories and devices"


def test_category_accepts_empty_description(valid_category_data):
    valid_category_data["description"] = ""

    category = CategoryPayload(**valid_category_data)

    assert category.description == ""


@pytest.mark.parametrize(
    "field,value",
    [
        ("category_name", ""),
        ("category_name", "C" * 256),
        ("description", "D" * 501),
    ],
)
def test_category_rejects_invalid_field_values(valid_category_data, field, value):
    valid_category_data[field] = value

    with pytest.raises(ValidationError):
        CategoryPayload(**valid_category_data)


def test_category_requires_mandatory_fields(valid_category_data):
    del valid_category_data["category_name"]

    with pytest.raises(ValidationError):
        CategoryPayload(**valid_category_data)


def test_category_rejects_invalid_uuid():
    with pytest.raises(ValidationError):
        CategoryPayload(
            category_id="invalid-uuid",
            category_name="Electronics",
        )


def test_category_strips_whitespace(valid_category_data):
    valid_category_data["category_name"] = "  Electronics  "
    valid_category_data["description"] = "  Electronic devices  "

    category = CategoryPayload(**valid_category_data)

    assert category.category_name == "Electronics"
    assert category.description == "Electronic devices"


def test_category_rejects_extra_fields(valid_category_data):
    valid_category_data["unexpected_field"] = "unexpected"

    with pytest.raises(ValidationError):
        CategoryPayload(**valid_category_data)


# -------------------------------------------------------------------
# ProductCategoryPayload tests
# -------------------------------------------------------------------


def test_product_category_creation(valid_product_category_data):
    association = ProductCategoryPayload(**valid_product_category_data)

    assert association.product_id == valid_product_category_data["product_id"]
    assert association.category_id == valid_product_category_data["category_id"]


def test_product_category_requires_both_ids(valid_product_category_data):
    del valid_product_category_data["product_id"]

    with pytest.raises(ValidationError):
        ProductCategoryPayload(**valid_product_category_data)


def test_product_category_rejects_invalid_product_id(valid_product_category_data):
    valid_product_category_data["product_id"] = "invalid-uuid"

    with pytest.raises(ValidationError):
        ProductCategoryPayload(**valid_product_category_data)


def test_product_category_rejects_invalid_category_id(valid_product_category_data):
    valid_product_category_data["category_id"] = "invalid-uuid"

    with pytest.raises(ValidationError):
        ProductCategoryPayload(**valid_product_category_data)


def test_product_category_rejects_extra_fields(valid_product_category_data):
    valid_product_category_data["unexpected_field"] = "unexpected"

    with pytest.raises(ValidationError):
        ProductCategoryPayload(**valid_product_category_data)
