import re
from uuid import UUID

from faker import Faker

from ecom.generators.reference import INDIAN_LOCATIONS
from ecom.schemas.customer import (
    AddressType,
    CustomerAddressPayload,
    CustomerPayload,
    CustomerStatus,
)


class CustomerGenerator:
    def __init__(self, seed: int | None = None):
        self.fake = Faker("en_IN")

        if seed is not None:
            self.fake.seed_instance(seed)

        self.used_emails: set[str] = set()

    def _generate_email(
        self,
        first_name: str,
        last_name: str,
        rng: UUID,
    ) -> str:
        first = re.sub(r"[^a-z0-9]", "", first_name.lower())
        last = re.sub(r"[^a-z0-9]", "", last_name.lower())

        return f"{first}.{last}.{rng}@example.com"

    def generate_customer(self) -> CustomerPayload:
        first_name = self.fake.first_name()
        last_name = self.fake.last_name()
        rng = self.fake.numerify("##########")

        return CustomerPayload(
            first_name=first_name,
            last_name=last_name,
            email=self._generate_email(first_name, last_name, rng),
            phone=self.fake.numerify("+91-##########"),
            status=self.fake.random_element(list(CustomerStatus)),
        )

    def generate_address(
        self,
        customer_id,
        address_type: AddressType | None = None,
    ) -> CustomerAddressPayload:
        state = self.fake.random_element(list(INDIAN_LOCATIONS.keys()))
        city = self.fake.random_element(INDIAN_LOCATIONS[state])

        return CustomerAddressPayload(
            customer_id=customer_id,
            address_type=self.fake.random_element(list(AddressType)),
            address_line1=self.fake.street_address(),
            city=city,
            state=state,
            postal_code=self.fake.postcode(),
            country="India",
        )


# if __name__ == "__main__":
#     generator = CustomerGenerator()

#     for _ in range(5):
#         customer = generator.generate_customer()
#         address = generator.generate_address(customer.customer_id)

#         print(customer.model_dump(mode="json"))
#         print(address.model_dump(mode="json"))
