from pathlib import Path

from ecom.schemas.customer import CustomerAddressPayload, CustomerPayload
from ecom.schemas.inventory import InventoryPayload, WarehousePayload
from ecom.schemas.product import CategoryPayload, ProductCategoryPayload, ProductPayload

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent

SYNTHETIC_DIMENSION_DATA_PATH = PROJECT_ROOT / "data"

ENTITY_MODELS = {
    "customers": CustomerPayload,
    "customer_addresses": CustomerAddressPayload,
    "products": ProductPayload,
    "categories": CategoryPayload,
    "product_categories": ProductCategoryPayload,
    "warehouse": WarehousePayload,
    "inventory": InventoryPayload,
}
