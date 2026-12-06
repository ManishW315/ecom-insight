from decimal import Decimal
from uuid import UUID, uuid4

from faker import Faker

from ecom.generators.reference import PRODUCT_CATALOG
from ecom.schemas.product import (
    CategoryPayload,
    ProductCategoryPayload,
    ProductPayload,
    ProductStatus,
)


class ProductGenerator:
    def __init__(self, seed: int | None = None):
        self.fake = Faker("en_IN")

        if seed is not None:
            self.fake.seed_instance(seed)

    def generate_product(self) -> ProductPayload:
        product_id = uuid4()

        sku = f"SKU-{product_id.hex[:3].upper()}-{product_id.hex[3:5].upper()}-{product_id.hex[5:9].upper()}"
        self.category_name = self.fake.random_element(list(PRODUCT_CATALOG))
        product_name = self.fake.random_element(PRODUCT_CATALOG[self.category_name])
        current_price = self.fake.pydecimal(
            min_value=Decimal("50.00"),
            max_value=Decimal("100000.00"),
            right_digits=2,
        )
        status = self.fake.random_element(list(ProductStatus))

        return ProductPayload(sku=sku, product_name=product_name, current_price=current_price, status=status)

    def generate_category(self) -> CategoryPayload:
        category_name = self.category_name
        description = f"Products belonging to the {category_name} category."

        return CategoryPayload(category_name=category_name, description=description)

    def generate_product_category(
        self,
        product_id: UUID,
        category_id: UUID,
    ) -> ProductCategoryPayload:
        return ProductCategoryPayload(product_id=product_id, category_id=category_id)


# if __name__ == "__main__":
#     generator = ProductGenerator()

#     for _ in range(2):
#         product = generator.generate_product()
#         category = generator.generate_category()
#         product_category = generator.generate_product_category(product.product_id, category.category_id)
#         print(product.model_dump(mode="json"))
#         print(category.model_dump(mode="json"))
#         print(product_category.model_dump(mode="json"))
