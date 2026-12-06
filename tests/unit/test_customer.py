from datetime import UTC, datetime
from uuid import UUID

import pytest
from pydantic import ValidationError

from ecom.schemas.customer import (
    AddressType,
    CustomerAddressPayload,
    CustomerPayload,
    CustomerStatus,
)


@pytest.fixture
def valid_customer_data():
    return {
        "first_name": "Manish",
        "last_name": "Wahale",
        "email": "manishdrw1.wahale@gmail.com",
        "phone": "+911234567890",
    }


@pytest.fixture
def valid_address_data():
    return {
        "customer_id": UUID("12345678-1234-5678-1234-567812345678"),
        "address_type": AddressType.HOME,
        "address_line1": "123 Main St",
        "city": "Pune",
        "state": "Maharashtra",
        "postal_code": "411001",
        "country": "India",
    }


# -------------------------------------------------------------------
# CustomerPayload tests
# -------------------------------------------------------------------


def test_customer_creation(valid_customer_data):
    customer = CustomerPayload(**valid_customer_data)

    assert customer.first_name == "Manish"
    assert customer.last_name == "Wahale"
    assert customer.email == "manishdrw1.wahale@gmail.com"
    assert customer.phone == "+911234567890"


def test_customer_default_values(valid_customer_data):
    customer = CustomerPayload(**valid_customer_data)

    assert customer.status == CustomerStatus.ACTIVE
    assert isinstance(customer.customer_id, UUID)
    assert customer.created_at.tzinfo is not None
    assert customer.updated_at.tzinfo is not None


def test_customer_generates_unique_ids(valid_customer_data):
    customer_1 = CustomerPayload(**valid_customer_data)
    customer_2 = CustomerPayload(**valid_customer_data)

    assert customer_1.customer_id != customer_2.customer_id


def test_customer_accepts_custom_status(valid_customer_data):
    valid_customer_data["status"] = CustomerStatus.INACTIVE

    customer = CustomerPayload(**valid_customer_data)

    assert customer.status == CustomerStatus.INACTIVE


def test_customer_rejects_invalid_status(valid_customer_data):
    valid_customer_data["status"] = "SUSPENDED"

    with pytest.raises(ValidationError):
        CustomerPayload(**valid_customer_data)


@pytest.mark.parametrize(
    "field,value",
    [
        ("first_name", ""),
        ("first_name", "A" * 101),
        ("last_name", ""),
        ("last_name", "B" * 101),
        ("phone", "12345"),
        ("phone", "1" * 21),
        ("email", "invalid-email"),
    ],
)
def test_customer_rejects_invalid_field_values(valid_customer_data, field, value):
    valid_customer_data[field] = value

    with pytest.raises(ValidationError):
        CustomerPayload(**valid_customer_data)


@pytest.mark.parametrize(
    "field",
    ["first_name", "last_name", "email", "phone"],
)
def test_customer_requires_mandatory_fields(valid_customer_data, field):
    del valid_customer_data[field]

    with pytest.raises(ValidationError):
        CustomerPayload(**valid_customer_data)


def test_customer_strips_whitespace(valid_customer_data):
    valid_customer_data["first_name"] = "  Manish  "
    valid_customer_data["last_name"] = "  Wahale  "
    valid_customer_data["phone"] = "  9876543210  "

    customer = CustomerPayload(**valid_customer_data)

    assert customer.first_name == "Manish"
    assert customer.last_name == "Wahale"
    assert customer.phone == "9876543210"


def test_customer_rejects_naive_datetime(valid_customer_data):
    valid_customer_data["created_at"] = datetime(2026, 12, 6)

    with pytest.raises(ValidationError):
        CustomerPayload(**valid_customer_data)


def test_customer_accepts_aware_datetime(valid_customer_data):
    timestamp = datetime(2026, 12, 6, tzinfo=UTC)
    valid_customer_data["created_at"] = timestamp

    customer = CustomerPayload(**valid_customer_data)

    assert customer.created_at == timestamp


def test_customer_rejects_extra_fields(valid_customer_data):
    valid_customer_data["unexpected_field"] = "unexpected"

    with pytest.raises(ValidationError):
        CustomerPayload(**valid_customer_data)


# -------------------------------------------------------------------
# CustomerAddressPayload tests
# -------------------------------------------------------------------


def test_customer_address_creation(valid_address_data):
    address = CustomerAddressPayload(**valid_address_data)

    assert address.address_type == AddressType.HOME
    assert address.address_line1 == "123 Main St"
    assert address.city == "Pune"
    assert address.state == "Maharashtra"
    assert address.postal_code == "411001"
    assert address.country == "India"


def test_customer_address_default_values(valid_address_data):
    address = CustomerAddressPayload(**valid_address_data)

    assert isinstance(address.address_id, UUID)
    assert address.address_line2 is None


def test_customer_address_generates_unique_ids(valid_address_data):
    address_1 = CustomerAddressPayload(**valid_address_data)
    address_2 = CustomerAddressPayload(**valid_address_data)

    assert address_1.address_id != address_2.address_id


def test_customer_address_accepts_optional_address_line2(valid_address_data):
    valid_address_data["address_line2"] = "Near City Mall"

    address = CustomerAddressPayload(**valid_address_data)

    assert address.address_line2 == "Near City Mall"


@pytest.mark.parametrize(
    "address_type",
    list(AddressType),
)
def test_customer_address_accepts_all_address_types(valid_address_data, address_type):
    valid_address_data["address_type"] = address_type

    address = CustomerAddressPayload(**valid_address_data)

    assert address.address_type == address_type


def test_customer_address_rejects_invalid_address_type(valid_address_data):
    valid_address_data["address_type"] = "OTHER"

    with pytest.raises(ValidationError):
        CustomerAddressPayload(**valid_address_data)


@pytest.mark.parametrize(
    "field,value",
    [
        ("address_line1", ""),
        ("address_line1", "A" * 256),
        ("address_line2", "A" * 256),
        ("city", ""),
        ("city", "A" * 101),
        ("state", ""),
        ("state", "A" * 101),
        ("postal_code", ""),
        ("postal_code", "A" * 21),
        ("country", ""),
        ("country", "A" * 101),
    ],
)
def test_customer_address_rejects_invalid_field_values(valid_address_data, field, value):
    valid_address_data[field] = value

    with pytest.raises(ValidationError):
        CustomerAddressPayload(**valid_address_data)


@pytest.mark.parametrize(
    "field",
    [
        "customer_id",
        "address_type",
        "address_line1",
        "city",
        "state",
        "postal_code",
        "country",
    ],
)
def test_customer_address_requires_mandatory_fields(valid_address_data, field):
    del valid_address_data[field]

    with pytest.raises(ValidationError):
        CustomerAddressPayload(**valid_address_data)


def test_customer_address_strips_whitespace(valid_address_data):
    valid_address_data["address_line1"] = "  123 Main St  "
    valid_address_data["address_line2"] = "  Apt 4B  "
    valid_address_data["city"] = "  Pune  "
    valid_address_data["country"] = "  India  "

    address = CustomerAddressPayload(**valid_address_data)

    assert address.address_line1 == "123 Main St"
    assert address.address_line2 == "Apt 4B"
    assert address.city == "Pune"
    assert address.country == "India"


def test_customer_address_rejects_extra_fields(valid_address_data):
    valid_address_data["unexpected_field"] = "unexpected"

    with pytest.raises(ValidationError):
        CustomerAddressPayload(**valid_address_data)
