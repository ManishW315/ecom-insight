from datetime import UTC, datetime
from decimal import Decimal
from uuid import UUID

import pytest
from pydantic import ValidationError

from ecom.schemas.order import (
    Currency,
    OrderItemPayload,
    OrderPayload,
    OrderStatus,
)


@pytest.fixture
def valid_order_data():
    return {
        "customer_id": UUID("12345678-1234-5678-1234-567812345678"),
        "total_amount": Decimal("1599.98"),
    }


@pytest.fixture
def valid_order_item_data():
    return {
        "order_id": UUID("22345678-1234-5678-1234-567812345678"),
        "product_id": UUID("32345678-1234-5678-1234-567812345678"),
        "quantity": 2,
        "unit_price": Decimal("799.99"),
        "line_amount": Decimal("1599.98"),
    }


# -------------------------------------------------------------------
# OrderPayload tests
# -------------------------------------------------------------------


def test_order_creation(valid_order_data):
    order = OrderPayload(**valid_order_data)

    assert isinstance(order.order_id, UUID)
    assert order.customer_id == valid_order_data["customer_id"]
    assert order.total_amount == Decimal("1599.98")


def test_order_default_values(valid_order_data):
    order = OrderPayload(**valid_order_data)

    assert order.order_status == OrderStatus.PENDING
    assert order.currency == Currency.INR
    assert order.order_time.tzinfo is not None


def test_order_generates_unique_ids(valid_order_data):
    order_1 = OrderPayload(**valid_order_data)
    order_2 = OrderPayload(**valid_order_data)

    assert order_1.order_id != order_2.order_id


@pytest.mark.parametrize("status", list(OrderStatus))
def test_order_accepts_all_statuses(valid_order_data, status):
    valid_order_data["order_status"] = status

    order = OrderPayload(**valid_order_data)

    assert order.order_status == status


def test_order_rejects_invalid_status(valid_order_data):
    valid_order_data["order_status"] = "PROCESSING"

    with pytest.raises(ValidationError):
        OrderPayload(**valid_order_data)


def test_order_accepts_inr_currency(valid_order_data):
    order = OrderPayload(**valid_order_data)

    assert order.currency == Currency.INR


def test_order_rejects_unsupported_currency(valid_order_data):
    valid_order_data["currency"] = "USD"

    with pytest.raises(ValidationError):
        OrderPayload(**valid_order_data)


def test_order_accepts_zero_amount(valid_order_data):
    valid_order_data["total_amount"] = Decimal("0.00")

    order = OrderPayload(**valid_order_data)

    assert order.total_amount == Decimal("0.00")


def test_order_accepts_maximum_amount(valid_order_data):
    valid_order_data["total_amount"] = Decimal("9999999999.99")

    order = OrderPayload(**valid_order_data)

    assert order.total_amount == Decimal("9999999999.99")


@pytest.mark.parametrize(
    "amount",
    [
        Decimal("-0.01"),
        Decimal("10000000000.00"),
        Decimal("1599.999"),
    ],
)
def test_order_rejects_invalid_amount(valid_order_data, amount):
    valid_order_data["total_amount"] = amount

    with pytest.raises(ValidationError):
        OrderPayload(**valid_order_data)


def test_order_requires_customer_id():
    with pytest.raises(ValidationError):
        OrderPayload(total_amount=Decimal("1599.98"))


def test_order_rejects_invalid_customer_id(valid_order_data):
    valid_order_data["customer_id"] = "invalid-uuid"

    with pytest.raises(ValidationError):
        OrderPayload(**valid_order_data)


def test_order_rejects_naive_datetime(valid_order_data):
    valid_order_data["order_time"] = datetime(2026, 12, 6)

    with pytest.raises(ValidationError):
        OrderPayload(**valid_order_data)


def test_order_accepts_aware_datetime(valid_order_data):
    timestamp = datetime(2026, 12, 6, tzinfo=UTC)
    valid_order_data["order_time"] = timestamp

    order = OrderPayload(**valid_order_data)

    assert order.order_time == timestamp


def test_order_rejects_extra_fields(valid_order_data):
    valid_order_data["unexpected_field"] = "unexpected"

    with pytest.raises(ValidationError):
        OrderPayload(**valid_order_data)


# -------------------------------------------------------------------
# OrderItemPayload tests
# -------------------------------------------------------------------


def test_order_item_creation(valid_order_item_data):
    item = OrderItemPayload(**valid_order_item_data)

    assert isinstance(item.order_item_id, UUID)
    assert item.order_id == valid_order_item_data["order_id"]
    assert item.product_id == valid_order_item_data["product_id"]
    assert item.quantity == 2
    assert item.unit_price == Decimal("799.99")
    assert item.line_amount == Decimal("1599.98")


def test_order_item_generates_unique_ids(valid_order_item_data):
    item_1 = OrderItemPayload(**valid_order_item_data)
    item_2 = OrderItemPayload(**valid_order_item_data)

    assert item_1.order_item_id != item_2.order_item_id


@pytest.mark.parametrize(
    "quantity",
    [1, 10, 100, 1000],
)
def test_order_item_accepts_valid_quantity(valid_order_item_data, quantity):
    valid_order_item_data["quantity"] = quantity
    valid_order_item_data["unit_price"] = Decimal("10.00")
    valid_order_item_data["line_amount"] = Decimal(str(quantity * 10))

    item = OrderItemPayload(**valid_order_item_data)

    assert item.quantity == quantity


@pytest.mark.parametrize(
    "quantity",
    [0, -1, 1001],
)
def test_order_item_rejects_invalid_quantity(valid_order_item_data, quantity):
    valid_order_item_data["quantity"] = quantity

    with pytest.raises(ValidationError):
        OrderItemPayload(**valid_order_item_data)


def test_order_item_accepts_zero_price(valid_order_item_data):
    valid_order_item_data["unit_price"] = Decimal("0.00")
    valid_order_item_data["line_amount"] = Decimal("0.00")

    item = OrderItemPayload(**valid_order_item_data)

    assert item.unit_price == Decimal("0.00")
    assert item.line_amount == Decimal("0.00")


@pytest.mark.parametrize(
    "field,amount",
    [
        ("unit_price", Decimal("-0.01")),
        ("unit_price", Decimal("10000000000.00")),
        ("unit_price", Decimal("799.999")),
        ("line_amount", Decimal("-0.01")),
        ("line_amount", Decimal("10000000000.00")),
        ("line_amount", Decimal("1599.999")),
    ],
)
def test_order_item_rejects_invalid_amounts(valid_order_item_data, field, amount):
    valid_order_item_data[field] = amount

    with pytest.raises(ValidationError):
        OrderItemPayload(**valid_order_item_data)


# -------------------------------------------------------------------
# OrderItemPayload model validator tests
# -------------------------------------------------------------------


def test_order_item_validates_line_amount(valid_order_item_data):
    item = OrderItemPayload(**valid_order_item_data)

    expected_amount = item.quantity * item.unit_price

    assert item.line_amount == expected_amount


@pytest.mark.parametrize(
    "quantity,unit_price,line_amount",
    [
        (2, Decimal("799.99"), Decimal("1500.00")),
        (3, Decimal("100.00"), Decimal("200.00")),
        (5, Decimal("50.00"), Decimal("300.00")),
    ],
)
def test_order_item_rejects_incorrect_line_amount(quantity, unit_price, line_amount, valid_order_item_data):
    valid_order_item_data["quantity"] = quantity
    valid_order_item_data["unit_price"] = unit_price
    valid_order_item_data["line_amount"] = line_amount

    with pytest.raises(ValidationError, match="line_amount must equal quantity"):
        OrderItemPayload(**valid_order_item_data)


def test_order_item_accepts_decimal_calculation(valid_order_item_data):
    valid_order_item_data["quantity"] = 3
    valid_order_item_data["unit_price"] = Decimal("19.99")
    valid_order_item_data["line_amount"] = Decimal("59.97")

    item = OrderItemPayload(**valid_order_item_data)

    assert item.line_amount == Decimal("59.97")


def test_order_item_requires_mandatory_fields(valid_order_item_data):
    for field in ["order_id", "product_id", "quantity", "unit_price", "line_amount"]:
        data = valid_order_item_data.copy()
        del data[field]

        with pytest.raises(ValidationError):
            OrderItemPayload(**data)


@pytest.mark.parametrize(
    "field",
    ["order_id", "product_id"],
)
def test_order_item_rejects_invalid_uuids(valid_order_item_data, field):
    valid_order_item_data[field] = "invalid-uuid"

    with pytest.raises(ValidationError):
        OrderItemPayload(**valid_order_item_data)


def test_order_item_rejects_extra_fields(valid_order_item_data):
    valid_order_item_data["unexpected_field"] = "unexpected"

    with pytest.raises(ValidationError):
        OrderItemPayload(**valid_order_item_data)
