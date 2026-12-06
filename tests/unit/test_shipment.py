from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import pytest
from pydantic import ValidationError

from ecom.schemas.shipment import ShipmentItemPayload, ShipmentPayload, ShipmentStatus


@pytest.fixture
def valid_shipment_data():
    shipped_at = datetime.now(UTC)
    return {
        "order_id": uuid4(),
        "carrier": "BlueDart",
        "tracking_number": "BD123456789",
        "shipment_status": ShipmentStatus.SHIPPED,
        "shipped_at": shipped_at,
    }


@pytest.fixture
def valid_shipment_item_data():
    return {
        "shipment_id": uuid4(),
        "order_item_id": uuid4(),
        "shipped_quantity": 2,
    }


# ------------------------------------------------------------------
# ShipmentPayload tests
# ------------------------------------------------------------------


def test_shipment_creation(valid_shipment_data):
    shipment = ShipmentPayload(**valid_shipment_data)

    assert isinstance(shipment.shipment_id, UUID)
    assert shipment.order_id == valid_shipment_data["order_id"]
    assert shipment.carrier == "BlueDart"
    assert shipment.tracking_number == "BD123456789"
    assert shipment.shipment_status == ShipmentStatus.SHIPPED
    assert shipment.shipped_at == valid_shipment_data["shipped_at"]
    assert shipment.delivered_at is None


def test_shipment_id_is_generated():
    shipment1 = ShipmentPayload(
        order_id=uuid4(),
        carrier="BlueDart",
        shipment_status=ShipmentStatus.PENDING,
    )
    shipment2 = ShipmentPayload(
        order_id=uuid4(),
        carrier="BlueDart",
        shipment_status=ShipmentStatus.PENDING,
    )

    assert isinstance(shipment1.shipment_id, UUID)
    assert shipment1.shipment_id != shipment2.shipment_id


def test_tracking_number_is_optional():
    shipment = ShipmentPayload(
        order_id=uuid4(),
        carrier="BlueDart",
        shipment_status=ShipmentStatus.PENDING,
    )

    assert shipment.tracking_number is None


@pytest.mark.parametrize(
    "status",
    [
        ShipmentStatus.PENDING,
        ShipmentStatus.SHIPPED,
        ShipmentStatus.DELIVERED,
        ShipmentStatus.CANCELLED,
    ],
)
def test_valid_shipment_statuses(status, valid_shipment_data):
    data = valid_shipment_data.copy()

    if status == ShipmentStatus.PENDING:
        data.update(shipped_at=None, delivered_at=None)
    elif status == ShipmentStatus.SHIPPED:
        data.update(shipped_at=datetime.now(UTC), delivered_at=None)
    elif status == ShipmentStatus.DELIVERED:
        data.update(
            shipped_at=datetime.now(UTC) - timedelta(hours=2),
            delivered_at=datetime.now(UTC),
        )
    elif status == ShipmentStatus.CANCELLED:
        data.update(shipped_at=None, delivered_at=None)

    data["shipment_status"] = status

    shipment = ShipmentPayload(**data)
    assert shipment.shipment_status == status


def test_invalid_shipment_status():
    with pytest.raises(ValidationError):
        ShipmentPayload(
            order_id=uuid4(),
            carrier="BlueDart",
            shipment_status="IN_TRANSIT",
        )


@pytest.mark.parametrize(
    "timestamps",
    [
        # Pending shipment cannot have either timestamp.
        {
            "shipment_status": ShipmentStatus.PENDING,
            "shipped_at": datetime.now(UTC),
            "delivered_at": None,
        },
        {
            "shipment_status": ShipmentStatus.PENDING,
            "shipped_at": None,
            "delivered_at": datetime.now(UTC),
        },
        # Shipped shipment requires shipped_at.
        {
            "shipment_status": ShipmentStatus.SHIPPED,
            "shipped_at": None,
            "delivered_at": None,
        },
        # Shipped shipment cannot have delivered_at.
        {
            "shipment_status": ShipmentStatus.SHIPPED,
            "shipped_at": datetime.now(UTC),
            "delivered_at": datetime.now(UTC),
        },
        # Delivered shipment requires both timestamps.
        {
            "shipment_status": ShipmentStatus.DELIVERED,
            "shipped_at": datetime.now(UTC),
            "delivered_at": None,
        },
        {
            "shipment_status": ShipmentStatus.DELIVERED,
            "shipped_at": None,
            "delivered_at": datetime.now(UTC),
        },
        # Cancelled shipment cannot have delivered_at.
        {
            "shipment_status": ShipmentStatus.CANCELLED,
            "shipped_at": None,
            "delivered_at": datetime.now(UTC),
        },
    ],
)
def test_invalid_shipment_status_timestamp_combinations(timestamps, valid_shipment_data):
    data = valid_shipment_data.copy()
    data.update(timestamps)

    with pytest.raises(ValidationError):
        ShipmentPayload(**data)


def test_delivered_at_cannot_be_earlier_than_shipped_at(valid_shipment_data):
    shipped_at = datetime.now(UTC)
    delivered_at = shipped_at - timedelta(hours=1)

    valid_shipment_data.update(
        shipment_status=ShipmentStatus.DELIVERED,
        shipped_at=shipped_at,
        delivered_at=delivered_at,
    )

    with pytest.raises(ValidationError, match="delivered_at cannot be earlier"):
        ShipmentPayload(**valid_shipment_data)


def test_delivered_at_can_equal_shipped_at(valid_shipment_data):
    timestamp = datetime.now(UTC)

    valid_shipment_data.update(
        shipment_status=ShipmentStatus.DELIVERED,
        shipped_at=timestamp,
        delivered_at=timestamp,
    )

    shipment = ShipmentPayload(**valid_shipment_data)
    assert shipment.delivered_at == shipment.shipped_at


@pytest.mark.parametrize(
    "field,value",
    [
        ("carrier", ""),
        ("carrier", " " * 5),
        ("carrier", "A" * 101),
        ("tracking_number", "T" * 101),
    ],
)
def test_shipment_string_constraints(field, value, valid_shipment_data):
    data = valid_shipment_data.copy()
    data[field] = value

    with pytest.raises(ValidationError):
        ShipmentPayload(**data)


def test_shipment_whitespace_is_stripped(valid_shipment_data):
    valid_shipment_data["carrier"] = "  BlueDart  "
    valid_shipment_data["tracking_number"] = "  BD123  "

    shipment = ShipmentPayload(**valid_shipment_data)

    assert shipment.carrier == "BlueDart"
    assert shipment.tracking_number == "BD123"


def test_shipment_required_fields():
    with pytest.raises(ValidationError):
        ShipmentPayload()


def test_shipment_invalid_order_id():
    with pytest.raises(ValidationError):
        ShipmentPayload(
            order_id="not-a-uuid",
            carrier="BlueDart",
            shipment_status=ShipmentStatus.PENDING,
        )


def test_shipment_rejects_naive_datetime():
    with pytest.raises(ValidationError):
        ShipmentPayload(
            order_id=uuid4(),
            carrier="BlueDart",
            shipment_status=ShipmentStatus.SHIPPED,
            shipped_at=datetime.now(),
        )


def test_shipment_accepts_aware_datetime():
    timestamp = datetime.now(UTC)

    shipment = ShipmentPayload(
        order_id=uuid4(),
        carrier="BlueDart",
        shipment_status=ShipmentStatus.SHIPPED,
        shipped_at=timestamp,
    )

    assert shipment.shipped_at == timestamp


def test_shipment_rejects_extra_fields(valid_shipment_data):
    valid_shipment_data["unexpected_field"] = "unexpected"

    with pytest.raises(ValidationError):
        ShipmentPayload(**valid_shipment_data)


# ------------------------------------------------------------------
# ShipmentItemPayload tests
# ------------------------------------------------------------------


def test_shipment_item_creation(valid_shipment_item_data):
    item = ShipmentItemPayload(**valid_shipment_item_data)

    assert isinstance(item.shipment_item_id, UUID)
    assert item.shipment_id == valid_shipment_item_data["shipment_id"]
    assert item.order_item_id == valid_shipment_item_data["order_item_id"]
    assert item.shipped_quantity == 2


def test_shipment_item_id_is_generated():
    data = {
        "shipment_id": uuid4(),
        "order_item_id": uuid4(),
        "shipped_quantity": 1,
    }

    item1 = ShipmentItemPayload(**data)
    item2 = ShipmentItemPayload(**data)

    assert isinstance(item1.shipment_item_id, UUID)
    assert item1.shipment_item_id != item2.shipment_item_id


@pytest.mark.parametrize("quantity", [1, 2, 100, 1000])
def test_shipment_item_accepts_valid_quantities(quantity, valid_shipment_item_data):
    valid_shipment_item_data["shipped_quantity"] = quantity

    item = ShipmentItemPayload(**valid_shipment_item_data)

    assert item.shipped_quantity == quantity


@pytest.mark.parametrize("quantity", [0, -1, 1001])
def test_shipment_item_rejects_invalid_quantities(quantity, valid_shipment_item_data):
    valid_shipment_item_data["shipped_quantity"] = quantity

    with pytest.raises(ValidationError):
        ShipmentItemPayload(**valid_shipment_item_data)


@pytest.mark.parametrize("field", ["shipment_id", "order_item_id", "shipped_quantity"])
def test_shipment_item_required_fields(field, valid_shipment_item_data):
    data = valid_shipment_item_data.copy()
    del data[field]

    with pytest.raises(ValidationError):
        ShipmentItemPayload(**data)


@pytest.mark.parametrize("field", ["shipment_id", "order_item_id"])
def test_shipment_item_rejects_invalid_uuids(field, valid_shipment_item_data):
    valid_shipment_item_data[field] = "not-a-uuid"

    with pytest.raises(ValidationError):
        ShipmentItemPayload(**valid_shipment_item_data)


def test_shipment_item_rejects_extra_fields(valid_shipment_item_data):
    valid_shipment_item_data["unexpected_field"] = "unexpected"

    with pytest.raises(ValidationError):
        ShipmentItemPayload(**valid_shipment_item_data)
