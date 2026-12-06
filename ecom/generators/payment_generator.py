from decimal import Decimal
from uuid import UUID, uuid4

from faker import Faker

from ecom.schemas.order import OrderStatus
from ecom.schemas.payment import (
    PaymentMethod,
    PaymentPayload,
    PaymentStatus,
    RefundPayload,
    RefundStatus,
)


class PaymentGenerator:
    def __init__(self, seed: int | None = None):
        self.fake = Faker("en_IN")

        if seed is not None:
            self.fake.seed_instance(seed)

    def generate_payment(
        self,
        order_id: UUID,
        order_status: OrderStatus,
        amount: Decimal,
    ) -> PaymentPayload:

        payment_id = uuid4()
        order_id = order_id
        if order_status == OrderStatus.PENDING:
            avl_payment_status = [
                PaymentStatus.INITIATED,
            ]
        elif order_status in [OrderStatus.CANCELLED, OrderStatus.PAYMENT_FAILED]:
            avl_payment_status = [
                PaymentStatus.FAILED,
            ]
        else:
            avl_payment_status = list(set(PaymentStatus) - set([PaymentStatus.INITIATED, PaymentStatus.FAILED]))

        if order_status == OrderStatus.SHIPPED:
            avl_payment_methods = list(
                set(PaymentMethod)
                - set(
                    [
                        PaymentMethod.CASH_ON_DELIVERY,
                    ]
                )
            )
        else:
            avl_payment_methods = list(PaymentMethod)
        payment_method = self.fake.random_element(avl_payment_methods)
        amount = amount
        payment_status = self.fake.random_element(avl_payment_status)

        return PaymentPayload(payment_id=payment_id, order_id=order_id, payment_method=payment_method, amount=amount, payment_status=payment_status)

    def generate_refund(
        self,
        payment_id: UUID,
        refund_amount: Decimal,
    ) -> RefundPayload:

        payment_id = payment_id
        refund_amount = refund_amount
        refund_status = self.fake.random_element(list(RefundStatus))

        return RefundPayload(payment_id=payment_id, refund_amount=refund_amount, refund_status=refund_status)


# if __name__ == "__main__":
#     from ecom.generators.customer_generator import CustomerGenerator
#     from ecom.generators.product_generator import ProductGenerator
#     from ecom.generators.order_generator import OrderGenerator

#     customer_gen = CustomerGenerator()
#     product_gen = ProductGenerator()
#     order_gen = OrderGenerator()
#     payment_gen = PaymentGenerator()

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

#     payment = payment_gen.generate_payment(order_id=order.order_id, order_status=order.order_status, amount=order.total_amount)

#     print(payment.model_dump(mode="json"))

#     if payment.payment_status == PaymentStatus.REFUNDED:
#         refund = payment_gen.generate_refund(payment_id=payment.payment_id, refund_amount=payment.amount)
#         print(refund.model_dump(mode="json"))
