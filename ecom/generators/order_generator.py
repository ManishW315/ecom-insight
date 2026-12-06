from decimal import Decimal
from uuid import UUID, uuid4

from faker import Faker

from ecom.schemas.order import (
    OrderItemPayload,
    OrderPayload,
    OrderStatus,
)
from ecom.schemas.product import ProductPayload


class OrderGenerator:
    def __init__(self, seed: int | None = None):
        self.fake = Faker("en_IN")

        if seed is not None:
            self.fake.seed_instance(seed)

    def generate_order(
        self,
        customer_id: UUID,
        products: list[ProductPayload],
    ) -> tuple[OrderPayload, list[OrderItemPayload]]:

        if not products:
            raise ValueError("At least one product is required to generate an order.")

        order_id = uuid4()

        number_of_items = self.fake.random_int(
            min=1,
            max=min(5, len(products)),
        )

        selected_products = self.fake.random.sample(
            products,
            k=number_of_items,
        )

        order_items = [
            self.generate_order_item(
                order_id=order_id,
                product=product,
            )
            for product in selected_products
        ]

        total_amount = sum(
            (item.line_amount for item in order_items),
            Decimal("0.00"),
        )

        order = OrderPayload(
            order_id=order_id,
            customer_id=customer_id,
            order_status=self.fake.random_element(list(OrderStatus)),
            total_amount=total_amount,
        )

        return order, order_items

    def generate_order_item(
        self,
        order_id: UUID,
        product: ProductPayload,
    ) -> OrderItemPayload:

        quantity = self.fake.random_int(min=1, max=10)
        unit_price = product.current_price
        line_amount = Decimal(quantity) * unit_price

        return OrderItemPayload(
            order_id=order_id,
            product_id=product.product_id,
            quantity=quantity,
            unit_price=unit_price,
            line_amount=line_amount,
        )


# if __name__ == "__main__":
#     from ecom.generators.customer_generator import CustomerGenerator
#     from ecom.generators.product_generator import ProductGenerator

#     customer_gen = CustomerGenerator()
#     product_gen = ProductGenerator()
#     order_gen = OrderGenerator()

#     customer = customer_gen.generate_customer()
#     products = [product_gen.generate_product() for _ in range(10)]

#     product_lookup = {
#         product.product_id: product
#         for product in products
#     }

#     order, order_items = order_gen.generate_order(
#         customer_id=customer.customer_id,
#         products=products,
#     )

#     print(customer.model_dump(mode="json"))

#     print(order.model_dump(mode="json"))

#     for item in order_items:
#         product = product_lookup[item.product_id]

#         print(f"""
#         Product ID:   {product.product_id}
#         Product Name: {product.product_name}
#         SKU:          {product.sku}
#         Unit Price:   {item.unit_price}
#         Quantity:     {item.quantity}
#         Line Amount:  {item.line_amount}
#         """)
