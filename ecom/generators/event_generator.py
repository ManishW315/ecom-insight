"""Generate coherent synthetic e-commerce business events.

Reference entities (products, categories and warehouse) are initialized once
per EventGenerator state and reused by subsequent batches. New customers are
created on every batch, while previously known customers remain eligible to
place orders.

This module does not publish to Kafka or manage scheduling. It returns
validated event envelopes for a separate producer/runner/Lambda handler.

For reuse across Lambda cold starts, serialize the state with
: meth:`export_state` and restore it when constructing the next instance.
Durable storage and concurrency control belong to the orchestration layer.
"""

from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import UUID

from faker import Faker
from pydantic import BaseModel

from ecom.generators.customer_generator import CustomerGenerator
from ecom.generators.inventory_generator import InventoryGenerator
from ecom.generators.order_generator import OrderGenerator
from ecom.generators.payment_generator import PaymentGenerator
from ecom.generators.product_generator import ProductGenerator
from ecom.generators.shipment_generator import ShipmentGenerator
from ecom.schemas.common import BaseEvent, EventType
from ecom.schemas.customer import CustomerAddressPayload, CustomerPayload
from ecom.schemas.inventory import InventoryPayload, WarehousePayload
from ecom.schemas.order import OrderItemPayload, OrderStatus
from ecom.schemas.payment import PaymentStatus
from ecom.schemas.product import CategoryPayload, ProductCategoryPayload, ProductPayload, ProductStatus
from ecom.schemas.shipment import ShipmentPayload, ShipmentStatus


class EventGenerator:
    """Generate batches of related events using reusable reference entities.

    Args:
        seed: Optional seed for repeatable Faker random streams.
        producer: Producer name written into each event envelope.
        customers: Previously generated customers to reuse.
        customer_addresses: Addresses belonging to the supplied customers.
        products: Existing product catalog.
        categories: Existing category catalog.
        product_categories: Existing product/category relationships.
        warehouse: Existing warehouse. This implementation models one
            warehouse; it can be extended to multiple warehouses later.
        inventory_by_product: Current inventory state keyed by product ID.

    Notes:
        * ``product_count`` in ``generate_batch`` is used only when the
          instance has no products yet. Later batches reuse the catalog.
        * ``customer_count`` is the number of *new* customers created in
          each batch. Both old and new customers can place orders.
        * Inventory is maintained in memory by this instance. Use
          ``export_state`` and persist the result externally for Lambda.
    """

    def __init__(
        self,
        seed: int | None = None,
        producer: str = "ecom-event-generator",
        *,
        customers: list[CustomerPayload] | None = None,
        customer_addresses: list[CustomerAddressPayload] | None = None,
        products: list[ProductPayload] | None = None,
        categories: list[CategoryPayload] | None = None,
        product_categories: list[ProductCategoryPayload] | None = None,
        warehouse: WarehousePayload | None = None,
        inventory_by_product: dict[UUID, InventoryPayload] | None = None,
    ) -> None:
        if not producer.strip():
            raise ValueError("producer cannot be empty")

        self.fake = Faker("en_IN")
        if seed is not None:
            self.fake.seed_instance(seed)

        self.customer_generator = CustomerGenerator(seed=self._child_seed(seed, 1))
        self.product_generator = ProductGenerator(seed=self._child_seed(seed, 2))
        self.order_generator = OrderGenerator(seed=self._child_seed(seed, 3))
        self.payment_generator = PaymentGenerator(seed=self._child_seed(seed, 4))
        self.inventory_generator = InventoryGenerator(seed=self._child_seed(seed, 5))
        self.shipment_generator = ShipmentGenerator(seed=self._child_seed(seed, 6))

        # These collections are the reusable state of this generator instance.
        self.customers = list(customers or [])
        self.customer_addresses = list(customer_addresses or [])
        self.products = list(products or [])
        self.categories = list(categories or [])
        self.product_categories = list(product_categories or [])
        self.warehouse = warehouse
        self.inventory_by_product = dict(inventory_by_product or {})
        # Product ID typed to UUID
        self.inventory_by_product = {UUID(str(k)): v for k, v in self.inventory_by_product.items()}

        self._category_by_name = {category.category_name.casefold(): category for category in self.categories}
        self._product_category_keys = {(association.product_id, association.category_id) for association in self.product_categories}

        self.producer = producer

    @staticmethod
    def _child_seed(seed: int | None, offset: int) -> int | None:
        return None if seed is None else seed + offset

    def _build_event(
        self,
        event_type: EventType,
        entity_id: UUID,
        payload: BaseModel,
        event_time: datetime,
    ) -> BaseEvent:
        """Wrap a domain payload in the common event envelope."""
        return BaseEvent[type(payload)](
            event_type=event_type,
            event_time=event_time,
            producer=self.producer,
            entity_id=str(entity_id),
            payload=payload,
        )

    def _initialize_products(self, product_count: int, event_time: datetime) -> list[BaseEvent]:
        """Create the initial catalog only when no products were supplied."""
        events: list[BaseEvent] = []

        for _ in range(product_count):
            product = self.product_generator.generate_product().model_copy(update={"status": ProductStatus.ACTIVE})
            if str(product.sku) + str(product.product_name) in [str(p.sku) + str(p.product_name) for p in self.products]:
                continue
            # ProductGenerator sets this while generating the product. Capture
            # it immediately because the next product may belong to another category.
            category_name = self.product_generator.category_name
            category_key = category_name.casefold()

            category = self._category_by_name.get(category_key)
            if category is None:
                category = self.product_generator.generate_category()
                self.categories.append(category)
                self._category_by_name[category_key] = category
                events.append(
                    self._build_event(
                        EventType.CATEGORY_CREATED,
                        category.category_id,
                        category,
                        event_time,
                    )
                )

            self.products.append(product)
            events.append(
                self._build_event(
                    EventType.PRODUCT_CREATED,
                    product.product_id,
                    product,
                    event_time,
                )
            )

            association = self.product_generator.generate_product_category(
                product_id=product.product_id,
                category_id=category.category_id,
            )
            self.product_categories.append(association)
            self._product_category_keys.add((association.product_id, association.category_id))
            events.append(
                self._build_event(
                    EventType.PRODUCT_CATEGORY_CREATED,
                    product.product_id,
                    association,
                    event_time,
                )
            )

        return events

    def _initialize_warehouse_and_inventory(
        self,
        order_count: int,
        event_time: datetime,
    ) -> list[BaseEvent]:
        """Create the warehouse and missing product inventory records once."""
        events: list[BaseEvent] = []

        if self.warehouse is None:
            self.warehouse = self.inventory_generator.generate_warehouse()
            events.append(
                self._build_event(
                    EventType.WAREHOUSE_CREATED,
                    self.warehouse.warehouse_id,
                    self.warehouse,
                    event_time,
                )
            )

        for product in self.products:
            if product.product_id in self.inventory_by_product:
                continue

            generated = self.inventory_generator.generate_inventory(
                product_id=product.product_id,
                warehouse_id=self.warehouse.warehouse_id,
            )
            # An order can contain each product at most once, with quantity
            # capped at 10 by OrderGenerator. This floor prevents accidental
            # stockouts during the first batch while still allowing later
            # batches to deplete inventory naturally.
            initial_available = max(generated.available_quantity, order_count * 10)
            inventory = generated.model_copy(
                update={
                    "available_quantity": initial_available,
                    "reserved_quantity": 0,
                }
            )
            self.inventory_by_product[product.product_id] = inventory
            events.append(
                self._build_event(
                    EventType.INVENTORY_UPDATED,
                    inventory.inventory_id,
                    inventory,
                    event_time,
                )
            )

        return events

    def _generate_customer_events(self, customer_count: int, event_time: datetime) -> list[BaseEvent]:
        """Create new customers and addresses, adding customers to the pool."""
        events: list[BaseEvent] = []

        for _ in range(customer_count):
            customer = self.customer_generator.generate_customer()
            address = self.customer_generator.generate_address(customer.customer_id)
            if str(customer.first_name) + str(customer.last_name) + str(customer.email) + str(customer.phone) not in [
                str(c.first_name) + str(c.last_name) + str(c.email) + str(c.phone) for c in self.customers
            ]:
                self.customers.append(customer)
                events.append(
                    self._build_event(
                        EventType.CUSTOMER_CREATED,
                        customer.customer_id,
                        customer,
                        customer.created_at,
                    ),
                )
                if str(address.customer_id) + str(address.address_type) + str(address.address_line1) + str(address.city) + str(
                    address.postal_code
                ) not in [
                    str(a.customer_id) + str(a.address_type) + str(a.address_line1) + str(a.city) + str(a.postal_code)
                    for a in self.customer_addresses
                ]:
                    self.customer_addresses.append(address)
                    events.append(
                        self._build_event(
                            EventType.CUSTOMER_ADDRESS_CREATED,
                            address.address_id,
                            address,
                            event_time,
                        ),
                    )

        return events

    def _generate_shipment_events(
        self,
        order_id: UUID,
        order_items: list[OrderItemPayload],
        event_time: datetime,
    ) -> tuple[list[BaseEvent], datetime, datetime]:
        """Generate a complete shipment lifecycle for one order."""
        generated = self.shipment_generator.generate_shipment(
            order_id=order_id,
            shipment_status=ShipmentStatus.SHIPPED,
        )
        shipment_id = generated.shipment_id
        shipped_at = event_time + timedelta(hours=1)
        delivered_at = event_time + timedelta(hours=24)

        created_payload = ShipmentPayload(
            shipment_id=shipment_id,
            order_id=order_id,
            carrier=generated.carrier,
            tracking_number=None,
            shipment_status=ShipmentStatus.PENDING,
        )
        shipped_payload = ShipmentPayload(
            shipment_id=shipment_id,
            order_id=order_id,
            carrier=generated.carrier,
            tracking_number=generated.tracking_number,
            shipment_status=ShipmentStatus.SHIPPED,
            shipped_at=shipped_at,
        )
        delivered_payload = ShipmentPayload(
            shipment_id=shipment_id,
            order_id=order_id,
            carrier=generated.carrier,
            tracking_number=generated.tracking_number,
            shipment_status=ShipmentStatus.DELIVERED,
            shipped_at=shipped_at,
            delivered_at=delivered_at,
        )

        events = [
            self._build_event(
                EventType.SHIPMENT_CREATED,
                shipment_id,
                created_payload,
                event_time,
            )
        ]

        for order_item in order_items:
            generated_item = self.shipment_generator.generate_shipment_item(
                shipment_id=shipment_id,
                order_item_id=order_item.order_item_id,
                ordered_quantity=order_item.quantity,
            )
            shipment_item = generated_item.model_copy(update={"shipped_quantity": order_item.quantity})
            events.append(
                self._build_event(
                    EventType.SHIPMENT_ITEM_CREATED,
                    shipment_item.shipment_item_id,
                    shipment_item,
                    event_time + timedelta(seconds=1),
                )
            )

        events.extend(
            [
                self._build_event(
                    EventType.SHIPMENT_SHIPPED,
                    shipment_id,
                    shipped_payload,
                    shipped_at,
                ),
                self._build_event(
                    EventType.SHIPMENT_DELIVERED,
                    shipment_id,
                    delivered_payload,
                    delivered_at,
                ),
            ]
        )
        return events, shipped_at, delivered_at

    def _has_sufficient_stock(self, order_items: list[OrderItemPayload]) -> bool:
        return all(self.inventory_by_product[item.product_id].available_quantity >= item.quantity for item in order_items)

    def generate_batch(
        self,
        customer_count: int = 1,
        product_count: int = 5,
        order_count: int = 1,
        payment_success_rate: float = 0.9,
    ) -> list[BaseEvent]:
        """Generate a batch of new customer and transactional events.

        ``customer_count`` is the number of new customers to add in this batch.
        Existing customers remain in the customer pool and may place orders.
        ``product_count`` initializes the product catalog only if it is empty;
        subsequent batches reuse the existing products and their categories.

        Orders with insufficient stock are cancelled before payment is
        initiated. Failed payments do not reserve inventory or create shipments.
        Successful payments reserve inventory and generate shipment lifecycle
        events. Order status is advanced consistently through delivery.
        """
        if customer_count < 0:
            raise ValueError("customer_count cannot be negative")
        if product_count < 1 and not self.products:
            raise ValueError("product_count must be at least 1 when initializing the catalog")
        if order_count < 1:
            raise ValueError("order_count must be at least 1")
        if not 0 <= payment_success_rate <= 1:
            raise ValueError("payment_success_rate must be between 0 and 1")

        batch_start = datetime.now(UTC)
        events: list[BaseEvent] = []

        # Reusable reference entities are created only when missing.
        events.extend(self._initialize_products(product_count, batch_start))
        events.extend(self._initialize_warehouse_and_inventory(order_count, batch_start))

        # New customers are added on every invocation; old customers remain usable.
        events.extend(self._generate_customer_events(customer_count, batch_start))
        if not self.customers:
            raise ValueError("At least one existing or newly generated customer is required")
        if not self.products:
            raise ValueError("At least one product is required to generate orders")

        for order_index in range(order_count):
            customer = self.fake.random_element(self.customers)
            order, order_items = self.order_generator.generate_order(
                customer_id=customer.customer_id,
                products=self.products,
            )
            order = order.model_copy(update={"order_status": OrderStatus.PENDING})
            order_event_time = batch_start + timedelta(seconds=order_index * 3)

            events.append(
                self._build_event(
                    EventType.ORDER_CREATED,
                    order.order_id,
                    order,
                    order_event_time,
                )
            )
            for order_item in order_items:
                events.append(
                    self._build_event(
                        EventType.ORDER_ITEM_CREATED,
                        order_item.order_item_id,
                        order_item,
                        order_event_time,
                    )
                )

            # Do not attempt payment for an order that cannot be fulfilled.
            if not self._has_sufficient_stock(order_items):
                cancelled_order = order.model_copy(update={"order_status": OrderStatus.CANCELLED})
                events.append(
                    self._build_event(
                        EventType.ORDER_CANCELLED,
                        cancelled_order.order_id,
                        cancelled_order,
                        order_event_time + timedelta(seconds=1),
                    )
                )
                continue

            payment = self.payment_generator.generate_payment(
                order_id=order.order_id,
                order_status=OrderStatus.PENDING,
                amount=order.total_amount,
            ).model_copy(update={"payment_time": order_event_time + timedelta(seconds=1)})
            events.append(
                self._build_event(
                    EventType.PAYMENT_INITIATED,
                    payment.payment_id,
                    payment,
                    payment.payment_time,
                )
            )

            outcome_time = order_event_time + timedelta(seconds=2)
            payment_succeeded = self.fake.random.random() < payment_success_rate

            if not payment_succeeded:
                failed_payment = payment.model_copy(update={"payment_status": PaymentStatus.FAILED})
                failed_order = order.model_copy(update={"order_status": OrderStatus.PAYMENT_FAILED})
                events.extend(
                    [
                        self._build_event(
                            EventType.PAYMENT_FAILED,
                            failed_payment.payment_id,
                            failed_payment,
                            outcome_time,
                        ),
                        self._build_event(
                            EventType.ORDER_UPDATED,
                            failed_order.order_id,
                            failed_order,
                            outcome_time + timedelta(seconds=1),
                        ),
                    ]
                )
                continue

            successful_payment = payment.model_copy(update={"payment_status": PaymentStatus.SUCCESS})
            confirmed_order = order.model_copy(update={"order_status": OrderStatus.CONFIRMED})
            events.extend(
                [
                    self._build_event(
                        EventType.PAYMENT_SUCCESS,
                        successful_payment.payment_id,
                        successful_payment,
                        outcome_time,
                    ),
                    self._build_event(
                        EventType.ORDER_UPDATED,
                        confirmed_order.order_id,
                        confirmed_order,
                        outcome_time + timedelta(seconds=1),
                    ),
                ]
            )

            # Reserve stock only after payment succeeds.
            for item in order_items:
                inventory = self.inventory_by_product[item.product_id]
                updated_inventory = inventory.model_copy(
                    update={
                        "available_quantity": inventory.available_quantity - item.quantity,
                        "reserved_quantity": inventory.reserved_quantity + item.quantity,
                    }
                )
                self.inventory_by_product[item.product_id] = updated_inventory
                events.append(
                    self._build_event(
                        EventType.INVENTORY_UPDATED,
                        updated_inventory.inventory_id,
                        updated_inventory,
                        outcome_time + timedelta(seconds=2),
                    )
                )

            shipment_events, shipped_at, delivered_at = self._generate_shipment_events(
                order_id=order.order_id,
                order_items=order_items,
                event_time=outcome_time + timedelta(minutes=5),
            )
            events.extend(shipment_events)

            shipped_order = confirmed_order.model_copy(update={"order_status": OrderStatus.SHIPPED})
            delivered_order = confirmed_order.model_copy(update={"order_status": OrderStatus.DELIVERED})
            events.extend(
                [
                    self._build_event(
                        EventType.ORDER_UPDATED,
                        shipped_order.order_id,
                        shipped_order,
                        shipped_at,
                    ),
                    self._build_event(
                        EventType.ORDER_UPDATED,
                        delivered_order.order_id,
                        delivered_order,
                        delivered_at,
                    ),
                ]
            )

            # Once delivered, reserved units leave the reserved bucket.
            for item in order_items:
                inventory = self.inventory_by_product[item.product_id]
                delivered_inventory = inventory.model_copy(
                    update={
                        "reserved_quantity": inventory.reserved_quantity - item.quantity,
                    }
                )
                self.inventory_by_product[item.product_id] = delivered_inventory
                events.append(
                    self._build_event(
                        EventType.INVENTORY_UPDATED,
                        delivered_inventory.inventory_id,
                        delivered_inventory,
                        delivered_at,
                    )
                )

        # Event time can move forward by hours/days within a batch. Sorting
        # makes the returned list follow event-time order for stream testing.
        events.sort(key=lambda generated_event: generated_event.event_time)
        return events

    def export_state(self) -> dict[str, Any]:
        """Return the reusable state as JSON-compatible data.

        Persist this result externally if state must survive process or Lambda
        execution-environment replacement. Restore it by validating each
        record into its corresponding Pydantic model and passing those models
        to the constructor.
        """
        return {
            "customers": [item.model_dump(mode="json") for item in self.customers],
            "customer_addresses": [item.model_dump(mode="json") for item in self.customer_addresses],
            "products": [item.model_dump(mode="json") for item in self.products],
            "categories": [item.model_dump(mode="json") for item in self.categories],
            "product_categories": [item.model_dump(mode="json") for item in self.product_categories],
            "warehouse": self.warehouse.model_dump(mode="json") if self.warehouse else None,
            "inventory": {str(product_id): inventory.model_dump(mode="json") for product_id, inventory in self.inventory_by_product.items()},
        }


# if __name__ == "__main__":
#     entity_data = {}

#     for entity, model in ENTITY_MODELS.items():
#         SYNTHETIC_DIMENSION_DATA_PATH.mkdir(parents=True, exist_ok=True)
#         file_path = SYNTHETIC_DIMENSION_DATA_PATH / f"{entity}.json"

#         if file_path.exists() and file_path.stat().st_size > 0:
#             with file_path.open("r", encoding="utf-8") as file:
#                 data = json.load(file)

#             if entity == "inventory":
#                 entity_data[entity] = {k: model.model_validate(v) for k, v in data.items()}
#             else:
#                 d = data
#                 if isinstance(d, list):
#                     entity_data[entity] = [model.model_validate(record) for record in d]
#                 else:
#                     entity_data[entity] = model.model_validate(data)

#     generator = EventGenerator(
#         seed=42,
#         customers=entity_data.get("customers", None),
#         customer_addresses=entity_data.get("customer_addresses", None),
#         products=entity_data.get("products", None),
#         categories=entity_data.get("categories", None),
#         product_categories=entity_data.get("product_categories", None),
#         warehouse=entity_data.get("warehouse", None),
#         inventory_by_product=entity_data.get("inventory", None),
#     )

#     events_data_path = SYNTHETIC_DIMENSION_DATA_PATH / f"events.json"
#     events_data = []
#     if events_data_path.exists() and events_data_path.stat().st_size > 0:
#         with open(events_data_path, "r", encoding="utf-8") as f:
#             events_data = json.load(f)
#     for _batch_number in range(1, 2):
#         batch = generator.generate_batch(
#             customer_count=1,
#             product_count=1,  # Used only for the first batch.
#             order_count=1,
#             payment_success_rate=0.9,
#         )
#         events_data.extend([b.model_dump(mode="json") for b in batch])

#         with open(events_data_path, "w", encoding="utf-8") as file:
#             json.dump(events_data, file, indent=4, ensure_ascii=False)

#         state = generator.export_state()

#         for k in state.keys():
#             with open(SYNTHETIC_DIMENSION_DATA_PATH / f"{k}.json", "w", encoding="utf-8") as file:
#                 json.dump(state[k], file, indent=4, ensure_ascii=False)
