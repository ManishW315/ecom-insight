from datetime import UTC
from uuid import UUID

from faker import Faker

from ecom.generators.reference import CARRIER
from ecom.schemas.shipment import (
    ShipmentItemPayload,
    ShipmentPayload,
    ShipmentStatus,
)


class ShipmentGenerator:
    def __init__(self, seed: int | None = None):
        self.fake = Faker("en_IN")

        if seed is not None:
            self.fake.seed_instance(seed)

    def generate_shipment(
        self,
        order_id: UUID,
        shipment_status: ShipmentStatus | None = None,
    ) -> ShipmentPayload:
        """Generate a shipment record for an order."""

        shipment_status = shipment_status or self.fake.random_element(list(ShipmentStatus))

        carrier = self.fake.random_element(CARRIER)

        tracking_number = self.fake.bothify(text="??##########").upper()

        if shipment_status == ShipmentStatus.PENDING:
            shipped_at = None
            delivered_at = None
            tracking_number = None

        elif shipment_status == ShipmentStatus.SHIPPED:
            shipped_at = self.fake.date_time_between(
                start_date="-30d",
                end_date="now",
                tzinfo=UTC,
            )
            delivered_at = None

        elif shipment_status == ShipmentStatus.DELIVERED:
            shipped_at = self.fake.date_time_between(
                start_date="-30d",
                end_date="-1d",
                tzinfo=UTC,
            )
            delivered_at = self.fake.date_time_between(
                start_date=shipped_at,
                end_date="now",
                tzinfo=UTC,
            )

        else:
            # A cancelled shipment may have been dispatched before cancellation.
            shipped_at = (
                self.fake.date_time_between(
                    start_date="-30d",
                    end_date="now",
                    tzinfo=UTC,
                )
                if self.fake.boolean(chance_of_getting_true=30)
                else None
            )
            delivered_at = None

        return ShipmentPayload(
            order_id=order_id,
            carrier=carrier,
            tracking_number=tracking_number,
            shipment_status=shipment_status,
            shipped_at=shipped_at,
            delivered_at=delivered_at,
        )

    def generate_shipment_item(
        self,
        shipment_id: UUID,
        order_item_id: UUID,
        ordered_quantity: int,
    ) -> ShipmentItemPayload:
        """Generate a shipment item with a valid shipped quantity."""

        if ordered_quantity < 1:
            raise ValueError("ordered_quantity must be at least 1")

        shipped_quantity = self.fake.random_int(
            min=1,
            max=min(ordered_quantity, 1000),
        )

        return ShipmentItemPayload(
            shipment_id=shipment_id,
            order_item_id=order_item_id,
            shipped_quantity=shipped_quantity,
        )


# if __name__ == "__main__":
#     from ecom.generators.customer_generator import CustomerGenerator
#     from ecom.generators.order_generator import OrderGenerator
#     from ecom.generators.product_generator import ProductGenerator

#     customer_gen = CustomerGenerator()
#     product_gen = ProductGenerator()
#     order_gen = OrderGenerator()
#     shipment_gen = ShipmentGenerator()

#     customer = customer_gen.generate_customer()
#     products = [product_gen.generate_product() for _ in range(10)]

#     order, order_items = order_gen.generate_order(
#         customer_id=customer.customer_id,
#         products=products,
#     )

#     shipment = shipment_gen.generate_shipment(
#         order_id=order.order_id,
#         shipment_status=ShipmentStatus.DELIVERED,
#     )

#     shipment_items = [
#         shipment_gen.generate_shipment_item(
#             shipment_id=shipment.shipment_id,
#             order_item_id=item.order_item_id,
#             ordered_quantity=item.quantity,
#         )
#         for item in order_items
#     ]

#     print("\nShipment:")
#     print(shipment.model_dump(mode="json"))

#     print("\nShipment items:")
#     for item in shipment_items:
#         print(item.model_dump(mode="json"))
