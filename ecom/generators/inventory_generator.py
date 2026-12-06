from uuid import UUID

from faker import Faker

from ecom.generators.reference import INDIAN_LOCATIONS
from ecom.schemas.inventory import (
    InventoryMovementPayload,
    InventoryPayload,
    MovementType,
    WarehousePayload,
)


class InventoryGenerator:
    def __init__(self, seed: int | None = None):
        self.fake = Faker("en_IN")

        if seed is not None:
            self.fake.seed_instance(seed)

    def generate_warehouse(self) -> WarehousePayload:
        """Generate a warehouse record."""
        state = self.fake.random_element(list(INDIAN_LOCATIONS.keys()))
        city = self.fake.random_element(INDIAN_LOCATIONS[state])

        return WarehousePayload(
            warehouse_name=f"{self.fake.city()} Warehouse",
            state=state,
            city=city,
            country="India",
        )

    def generate_inventory(
        self,
        product_id: UUID,
        warehouse_id: UUID,
    ) -> InventoryPayload:
        """Generate initial inventory for a product at a warehouse."""

        available_quantity = self.fake.random_int(min=0, max=1000)
        reserved_quantity = self.fake.random_int(
            min=0,
            max=min(100, available_quantity),
        )

        return InventoryPayload(
            product_id=product_id,
            warehouse_id=warehouse_id,
            available_quantity=available_quantity,
            reserved_quantity=reserved_quantity,
        )

    def generate_inventory_movement(
        self,
        product_id: UUID,
        warehouse_id: UUID,
        movement_type: MovementType | None = None,
    ) -> InventoryMovementPayload:
        """Generate an inventory movement record."""

        movement_type = movement_type or self.fake.random_element(list(MovementType))

        quantity = self.fake.random_int(min=1, max=100)

        if movement_type == MovementType.INBOUND:
            quantity_change = quantity

        elif movement_type == MovementType.OUTBOUND:
            quantity_change = -quantity

        else:
            quantity_change = self.fake.random_element([-quantity, quantity])

        return InventoryMovementPayload(
            product_id=product_id,
            warehouse_id=warehouse_id,
            movement_type=movement_type,
            quantity_change=quantity_change,
        )


# if __name__ == "__main__":
#     from ecom.generators.product_generator import ProductGenerator

#     product_gen = ProductGenerator()
#     inventory_gen = InventoryGenerator()

#     warehouse = inventory_gen.generate_warehouse()
#     products = [product_gen.generate_product() for _ in range(10)]

#     inventory_records = [
#         inventory_gen.generate_inventory(
#             product_id=product.product_id,
#             warehouse_id=warehouse.warehouse_id,
#         )
#         for product in products
#     ]

#     print("\nWarehouse:")
#     print(warehouse.model_dump(mode="json"))

#     print("\nInventory:")
#     for product, inventory in zip(products, inventory_records):
#         print(f"{product.product_name} | SKU: {product.sku} | Available: {inventory.available_quantity} | Reserved: {inventory.reserved_quantity}")

#     print("\nInventory movements:")
#     for product, inventory in zip(products, inventory_records):
#         movement = inventory_gen.generate_inventory_movement(
#             product_id=product.product_id,
#             warehouse_id=warehouse.warehouse_id,
#         )

#         print(movement.model_dump(mode="json"))
