from datetime import UTC, datetime
from uuid import UUID

import pytest
from pydantic import ValidationError

from ecom.schemas.inventory import (
    InventoryMovementPayload,
    InventoryPayload,
    MovementType,
    WarehousePayload,
)


@pytest.fixture
def valid_warehouse_data():
    return {
        "warehouse_name": "Pune Central Warehouse",
        "city": "Pune",
        "state": "Maharashtra",
        "country": "India",
    }


@pytest.fixture
def valid_inventory_data():
    return {
        "product_id": UUID("12345678-1234-5678-1234-567812345678"),
        "warehouse_id": UUID("22345678-1234-5678-1234-567812345678"),
        "available_quantity": 100,
        "reserved_quantity": 20,
    }


@pytest.fixture
def valid_inventory_movement_data():
    return {
        "product_id": UUID("12345678-1234-5678-1234-567812345678"),
        "warehouse_id": UUID("22345678-1234-5678-1234-567812345678"),
        "movement_type": MovementType.INBOUND,
        "quantity_change": 50,
    }


# -------------------------------------------------------------------
# WarehousePayload tests
# -------------------------------------------------------------------


def test_warehouse_creation(valid_warehouse_data):
    warehouse = WarehousePayload(**valid_warehouse_data)

    assert isinstance(warehouse.warehouse_id, UUID)
    assert warehouse.warehouse_name == "Pune Central Warehouse"
    assert warehouse.city == "Pune"
    assert warehouse.state == "Maharashtra"
    assert warehouse.country == "India"


def test_warehouse_generates_unique_ids(valid_warehouse_data):
    warehouse_1 = WarehousePayload(**valid_warehouse_data)
    warehouse_2 = WarehousePayload(**valid_warehouse_data)

    assert warehouse_1.warehouse_id != warehouse_2.warehouse_id


@pytest.mark.parametrize(
    "field,value",
    [
        ("warehouse_name", ""),
        ("warehouse_name", "W" * 256),
        ("city", ""),
        ("city", "C" * 101),
        ("state", ""),
        ("state", "S" * 101),
        ("country", ""),
        ("country", "C" * 101),
    ],
)
def test_warehouse_rejects_invalid_field_values(valid_warehouse_data, field, value):
    valid_warehouse_data[field] = value

    with pytest.raises(ValidationError):
        WarehousePayload(**valid_warehouse_data)


@pytest.mark.parametrize(
    "field",
    ["warehouse_name", "city", "state", "country"],
)
def test_warehouse_requires_mandatory_fields(valid_warehouse_data, field):
    del valid_warehouse_data[field]

    with pytest.raises(ValidationError):
        WarehousePayload(**valid_warehouse_data)


def test_warehouse_strips_whitespace(valid_warehouse_data):
    valid_warehouse_data["warehouse_name"] = "  Pune Central Warehouse  "
    valid_warehouse_data["city"] = "  Pune  "

    warehouse = WarehousePayload(**valid_warehouse_data)

    assert warehouse.warehouse_name == "Pune Central Warehouse"
    assert warehouse.city == "Pune"


def test_warehouse_rejects_extra_fields(valid_warehouse_data):
    valid_warehouse_data["unexpected_field"] = "unexpected"

    with pytest.raises(ValidationError):
        WarehousePayload(**valid_warehouse_data)


# -------------------------------------------------------------------
# InventoryPayload tests
# -------------------------------------------------------------------


def test_inventory_creation(valid_inventory_data):
    inventory = InventoryPayload(**valid_inventory_data)

    assert isinstance(inventory.inventory_id, UUID)
    assert inventory.product_id == valid_inventory_data["product_id"]
    assert inventory.warehouse_id == valid_inventory_data["warehouse_id"]
    assert inventory.available_quantity == 100
    assert inventory.reserved_quantity == 20


def test_inventory_generates_unique_ids(valid_inventory_data):
    inventory_1 = InventoryPayload(**valid_inventory_data)
    inventory_2 = InventoryPayload(**valid_inventory_data)

    assert inventory_1.inventory_id != inventory_2.inventory_id


def test_inventory_accepts_zero_quantities(valid_inventory_data):
    valid_inventory_data["available_quantity"] = 0
    valid_inventory_data["reserved_quantity"] = 0

    inventory = InventoryPayload(**valid_inventory_data)

    assert inventory.available_quantity == 0
    assert inventory.reserved_quantity == 0


@pytest.mark.parametrize(
    "field,quantity",
    [
        ("available_quantity", -1),
        ("reserved_quantity", -1),
    ],
)
def test_inventory_rejects_negative_quantities(valid_inventory_data, field, quantity):
    valid_inventory_data[field] = quantity

    with pytest.raises(ValidationError):
        InventoryPayload(**valid_inventory_data)


@pytest.mark.parametrize(
    "field",
    [
        "product_id",
        "warehouse_id",
        "available_quantity",
        "reserved_quantity",
    ],
)
def test_inventory_requires_mandatory_fields(valid_inventory_data, field):
    del valid_inventory_data[field]

    with pytest.raises(ValidationError):
        InventoryPayload(**valid_inventory_data)


@pytest.mark.parametrize(
    "field",
    ["product_id", "warehouse_id"],
)
def test_inventory_rejects_invalid_uuids(valid_inventory_data, field):
    valid_inventory_data[field] = "invalid-uuid"

    with pytest.raises(ValidationError):
        InventoryPayload(**valid_inventory_data)


def test_inventory_rejects_extra_fields(valid_inventory_data):
    valid_inventory_data["unexpected_field"] = "unexpected"

    with pytest.raises(ValidationError):
        InventoryPayload(**valid_inventory_data)


# -------------------------------------------------------------------
# InventoryMovementPayload tests
# -------------------------------------------------------------------


def test_inventory_movement_creation(valid_inventory_movement_data):
    movement = InventoryMovementPayload(**valid_inventory_movement_data)

    assert isinstance(movement.movement_id, UUID)
    assert movement.product_id == valid_inventory_movement_data["product_id"]
    assert movement.warehouse_id == valid_inventory_movement_data["warehouse_id"]
    assert movement.movement_type == MovementType.INBOUND
    assert movement.quantity_change == 50


def test_inventory_movement_default_values(valid_inventory_movement_data):
    movement = InventoryMovementPayload(**valid_inventory_movement_data)

    assert movement.movement_time.tzinfo is not None


def test_inventory_movement_generates_unique_ids(valid_inventory_movement_data):
    movement_1 = InventoryMovementPayload(**valid_inventory_movement_data)
    movement_2 = InventoryMovementPayload(**valid_inventory_movement_data)

    assert movement_1.movement_id != movement_2.movement_id


@pytest.mark.parametrize(
    "movement_type,quantity",
    [
        (MovementType.INBOUND, 50),
        (MovementType.OUTBOUND, -50),
        (MovementType.ADJUSTMENT, 50),
        (MovementType.ADJUSTMENT, -50),
    ],
)
def test_inventory_movement_accepts_valid_direction(valid_inventory_movement_data, movement_type, quantity):
    valid_inventory_movement_data["movement_type"] = movement_type
    valid_inventory_movement_data["quantity_change"] = quantity

    movement = InventoryMovementPayload(**valid_inventory_movement_data)

    assert movement.movement_type == movement_type
    assert movement.quantity_change == quantity


@pytest.mark.parametrize(
    "movement_type,quantity",
    [
        (MovementType.INBOUND, -50),
        (MovementType.OUTBOUND, 50),
        (MovementType.INBOUND, 0),
        (MovementType.OUTBOUND, 0),
        (MovementType.ADJUSTMENT, 0),
    ],
)
def test_inventory_movement_rejects_invalid_direction(valid_inventory_movement_data, movement_type, quantity):
    valid_inventory_movement_data["movement_type"] = movement_type
    valid_inventory_movement_data["quantity_change"] = quantity

    with pytest.raises(ValidationError):
        InventoryMovementPayload(**valid_inventory_movement_data)


def test_inventory_movement_rejects_invalid_movement_type(valid_inventory_movement_data):
    valid_inventory_movement_data["movement_type"] = "TRANSFER"

    with pytest.raises(ValidationError):
        InventoryMovementPayload(**valid_inventory_movement_data)


def test_inventory_movement_requires_mandatory_fields(valid_inventory_movement_data):
    for field in ["product_id", "warehouse_id", "movement_type", "quantity_change"]:
        data = valid_inventory_movement_data.copy()
        del data[field]

        with pytest.raises(ValidationError):
            InventoryMovementPayload(**data)


@pytest.mark.parametrize(
    "field",
    ["product_id", "warehouse_id"],
)
def test_inventory_movement_rejects_invalid_uuids(valid_inventory_movement_data, field):
    valid_inventory_movement_data[field] = "invalid-uuid"

    with pytest.raises(ValidationError):
        InventoryMovementPayload(**valid_inventory_movement_data)


def test_inventory_movement_rejects_naive_datetime(valid_inventory_movement_data):
    valid_inventory_movement_data["movement_time"] = datetime(2026, 12, 6)

    with pytest.raises(ValidationError):
        InventoryMovementPayload(**valid_inventory_movement_data)


def test_inventory_movement_accepts_aware_datetime(valid_inventory_movement_data):
    timestamp = datetime(2026, 12, 6, tzinfo=UTC)
    valid_inventory_movement_data["movement_time"] = timestamp

    movement = InventoryMovementPayload(**valid_inventory_movement_data)

    assert movement.movement_time == timestamp


def test_inventory_movement_rejects_extra_fields(valid_inventory_movement_data):
    valid_inventory_movement_data["unexpected_field"] = "unexpected"

    with pytest.raises(ValidationError):
        InventoryMovementPayload(**valid_inventory_movement_data)
