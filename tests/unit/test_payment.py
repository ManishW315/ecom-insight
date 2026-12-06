from datetime import UTC, datetime
from decimal import Decimal
from uuid import UUID

import pytest
from pydantic import ValidationError

from ecom.schemas.payment import (
    PaymentMethod,
    PaymentPayload,
    PaymentStatus,
    RefundPayload,
    RefundStatus,
)


@pytest.fixture
def valid_payment_data():
    return {
        "order_id": UUID("12345678-1234-5678-1234-567812345678"),
        "payment_method": PaymentMethod.UPI,
        "amount": Decimal("1599.98"),
        "payment_status": PaymentStatus.INITIATED,
    }


@pytest.fixture
def valid_refund_data():
    return {
        "payment_id": UUID("22345678-1234-5678-1234-567812345678"),
        "refund_amount": Decimal("500.00"),
        "refund_status": RefundStatus.INITIATED,
    }


# -------------------------------------------------------------------
# PaymentPayload tests
# -------------------------------------------------------------------


def test_payment_creation(valid_payment_data):
    payment = PaymentPayload(**valid_payment_data)

    assert isinstance(payment.payment_id, UUID)
    assert payment.order_id == valid_payment_data["order_id"]
    assert payment.payment_method == PaymentMethod.UPI
    assert payment.amount == Decimal("1599.98")
    assert payment.payment_status == PaymentStatus.INITIATED


def test_payment_default_values(valid_payment_data):
    payment = PaymentPayload(**valid_payment_data)

    assert payment.payment_time.tzinfo is not None


def test_payment_generates_unique_ids(valid_payment_data):
    payment_1 = PaymentPayload(**valid_payment_data)
    payment_2 = PaymentPayload(**valid_payment_data)

    assert payment_1.payment_id != payment_2.payment_id


@pytest.mark.parametrize("method", list(PaymentMethod))
def test_payment_accepts_all_payment_methods(valid_payment_data, method):
    valid_payment_data["payment_method"] = method

    payment = PaymentPayload(**valid_payment_data)

    assert payment.payment_method == method


def test_payment_rejects_invalid_payment_method(valid_payment_data):
    valid_payment_data["payment_method"] = "CRYPTO"

    with pytest.raises(ValidationError):
        PaymentPayload(**valid_payment_data)


@pytest.mark.parametrize("status", list(PaymentStatus))
def test_payment_accepts_all_payment_statuses(valid_payment_data, status):
    valid_payment_data["payment_status"] = status

    payment = PaymentPayload(**valid_payment_data)

    assert payment.payment_status == status


def test_payment_rejects_invalid_payment_status(valid_payment_data):
    valid_payment_data["payment_status"] = "PENDING"

    with pytest.raises(ValidationError):
        PaymentPayload(**valid_payment_data)


def test_payment_accepts_zero_amount(valid_payment_data):
    valid_payment_data["amount"] = Decimal("0.00")

    payment = PaymentPayload(**valid_payment_data)

    assert payment.amount == Decimal("0.00")


def test_payment_accepts_maximum_amount(valid_payment_data):
    valid_payment_data["amount"] = Decimal("9999999999.99")

    payment = PaymentPayload(**valid_payment_data)

    assert payment.amount == Decimal("9999999999.99")


@pytest.mark.parametrize(
    "amount",
    [
        Decimal("-0.01"),
        Decimal("10000000000.00"),
        Decimal("1599.999"),
    ],
)
def test_payment_rejects_invalid_amount(valid_payment_data, amount):
    valid_payment_data["amount"] = amount

    with pytest.raises(ValidationError):
        PaymentPayload(**valid_payment_data)


@pytest.mark.parametrize(
    "field",
    ["order_id", "payment_method", "amount", "payment_status"],
)
def test_payment_requires_mandatory_fields(valid_payment_data, field):
    data = valid_payment_data.copy()
    del data[field]

    with pytest.raises(ValidationError):
        PaymentPayload(**data)


@pytest.mark.parametrize(
    "field",
    ["order_id"],
)
def test_payment_rejects_invalid_uuids(valid_payment_data, field):
    valid_payment_data[field] = "invalid-uuid"

    with pytest.raises(ValidationError):
        PaymentPayload(**valid_payment_data)


def test_payment_rejects_naive_datetime(valid_payment_data):
    valid_payment_data["payment_time"] = datetime(2026, 12, 6)

    with pytest.raises(ValidationError):
        PaymentPayload(**valid_payment_data)


def test_payment_accepts_aware_datetime(valid_payment_data):
    timestamp = datetime(2026, 12, 6, tzinfo=UTC)
    valid_payment_data["payment_time"] = timestamp

    payment = PaymentPayload(**valid_payment_data)

    assert payment.payment_time == timestamp


def test_payment_rejects_extra_fields(valid_payment_data):
    valid_payment_data["unexpected_field"] = "unexpected"

    with pytest.raises(ValidationError):
        PaymentPayload(**valid_payment_data)


# -------------------------------------------------------------------
# RefundPayload tests
# -------------------------------------------------------------------


def test_refund_creation(valid_refund_data):
    refund = RefundPayload(**valid_refund_data)

    assert isinstance(refund.refund_id, UUID)
    assert refund.payment_id == valid_refund_data["payment_id"]
    assert refund.refund_amount == Decimal("500.00")
    assert refund.refund_status == RefundStatus.INITIATED


def test_refund_default_values(valid_refund_data):
    refund = RefundPayload(**valid_refund_data)

    assert refund.refund_time.tzinfo is not None


def test_refund_generates_unique_ids(valid_refund_data):
    refund_1 = RefundPayload(**valid_refund_data)
    refund_2 = RefundPayload(**valid_refund_data)

    assert refund_1.refund_id != refund_2.refund_id


@pytest.mark.parametrize("status", list(RefundStatus))
def test_refund_accepts_all_refund_statuses(valid_refund_data, status):
    valid_refund_data["refund_status"] = status

    refund = RefundPayload(**valid_refund_data)

    assert refund.refund_status == status


def test_refund_rejects_invalid_status(valid_refund_data):
    valid_refund_data["refund_status"] = "PROCESSING"

    with pytest.raises(ValidationError):
        RefundPayload(**valid_refund_data)


def test_refund_accepts_zero_amount(valid_refund_data):
    valid_refund_data["refund_amount"] = Decimal("0.00")

    refund = RefundPayload(**valid_refund_data)

    assert refund.refund_amount == Decimal("0.00")


def test_refund_accepts_maximum_amount(valid_refund_data):
    valid_refund_data["refund_amount"] = Decimal("9999999999.99")

    refund = RefundPayload(**valid_refund_data)

    assert refund.refund_amount == Decimal("9999999999.99")


@pytest.mark.parametrize(
    "amount",
    [
        Decimal("-0.01"),
        Decimal("10000000000.00"),
        Decimal("500.999"),
    ],
)
def test_refund_rejects_invalid_amount(valid_refund_data, amount):
    valid_refund_data["refund_amount"] = amount

    with pytest.raises(ValidationError):
        RefundPayload(**valid_refund_data)


@pytest.mark.parametrize(
    "field",
    ["payment_id", "refund_amount", "refund_status"],
)
def test_refund_requires_mandatory_fields(valid_refund_data, field):
    data = valid_refund_data.copy()
    del data[field]

    with pytest.raises(ValidationError):
        RefundPayload(**data)


def test_refund_rejects_invalid_payment_id(valid_refund_data):
    valid_refund_data["payment_id"] = "invalid-uuid"

    with pytest.raises(ValidationError):
        RefundPayload(**valid_refund_data)


def test_refund_rejects_naive_datetime(valid_refund_data):
    valid_refund_data["refund_time"] = datetime(2026, 12, 6)

    with pytest.raises(ValidationError):
        RefundPayload(**valid_refund_data)


def test_refund_accepts_aware_datetime(valid_refund_data):
    timestamp = datetime(2026, 12, 6, tzinfo=UTC)
    valid_refund_data["refund_time"] = timestamp

    refund = RefundPayload(**valid_refund_data)

    assert refund.refund_time == timestamp


def test_refund_rejects_extra_fields(valid_refund_data):
    valid_refund_data["unexpected_field"] = "unexpected"

    with pytest.raises(ValidationError):
        RefundPayload(**valid_refund_data)
