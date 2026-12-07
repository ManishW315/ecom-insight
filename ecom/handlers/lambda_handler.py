import json
import logging
import os
from uuid import UUID

import boto3
from botocore.exceptions import ClientError
from dotenv import load_dotenv

from ecom.config.settings import ENTITY_MODELS
from ecom.generators.event_generator import EventGenerator
from ecom.producers.kafka_producer import KafkaProducer

# Load .env during local development.
# Lambda will use its configured environment variables.
load_dotenv()

logger = logging.getLogger()
logger.setLevel(logging.INFO)


# Configuration
S3_STATE_BUCKET = os.environ.get("S3_STATE_BUCKET")
S3_STATE_KEY = os.getenv("S3_STATE_KEY", "generator/state.json")

ORDER_COUNT = int(os.getenv("ORDER_COUNT", "1"))
CUSTOMER_COUNT = int(os.getenv("CUSTOMER_COUNT", "1"))
PRODUCT_COUNT = int(os.getenv("PRODUCT_COUNT", "5"))

PAYMENT_SUCCESS_RATE = float(os.getenv("PAYMENT_SUCCESS_RATE", "0.9"))

AWS_REGION = os.getenv("AWS_REGION", "ap-south-1")

s3_client = boto3.client("s3", region_name=AWS_REGION)


def load_generator_state() -> dict:
    """
    Load the previously persisted generator state from S3.

    Returns an empty dictionary if this is the first invocation.
    """

    try:
        response = s3_client.get_object(Bucket=S3_STATE_BUCKET, Key=S3_STATE_KEY)

        state = json.loads(response["Body"].read())

        logger.info("Generator state loaded successfully from S3.")

        return state

    except ClientError as error:
        error_code = error.response["Error"]["Code"]

        if error_code in ("NoSuchKey", "404", "NotFound"):
            logger.info("No previous generator state found. Initializing a new generator.")
            return {}

        raise


def restore_generator_state(state: dict) -> dict:
    """
    Convert JSON state from S3 into the Pydantic models
    expected by EventGenerator.
    """

    restored_state = {}

    list_entities = ["customers", "customer_addresses", "products", "categories", "product_categories"]

    for entity in list_entities:
        model = ENTITY_MODELS[entity]

        restored_state[entity] = [model.model_validate(record) for record in state.get(entity, [])]

    # Warehouse is a single record, not a list.
    warehouse = state.get("warehouse")

    restored_state["warehouse"] = ENTITY_MODELS["warehouse"].model_validate(warehouse) if warehouse is not None else None

    # Inventory is stored as a dictionary keyed by product UUID.
    inventory = state.get("inventory", {})

    restored_state["inventory_by_product"] = {
        UUID(product_id): ENTITY_MODELS["inventory"].model_validate(inventory_record) for product_id, inventory_record in inventory.items()
    }

    return restored_state


def save_generator_state(state: dict) -> None:
    """
    Persist the updated generator state to S3.
    """

    s3_client.put_object(Bucket=S3_STATE_BUCKET, Key=S3_STATE_KEY, Body=json.dumps(state).encode("utf-8"), ContentType="application/json")

    logger.info("Updated generator state saved to S3.")


def lambda_handler(event, context):

    if not S3_STATE_BUCKET:
        raise ValueError("S3_STATE_BUCKET environment variable is missing.")

    logger.info("EcomInsight event generator started.")

    # 1. Load previous state from S3.
    state = load_generator_state()

    # 2. Restore Pydantic models.
    restored_state = restore_generator_state(state)

    # 3. Initialize EventGenerator.
    generator = EventGenerator(producer="ecom-event-generator", **restored_state)

    # 4. Generate a batch of events.
    generated_events = generator.generate_batch(
        customer_count=CUSTOMER_COUNT, product_count=PRODUCT_COUNT, order_count=ORDER_COUNT, payment_success_rate=PAYMENT_SUCCESS_RATE
    )

    logger.info("Generated %s events.", len(generated_events))

    # 5. Export updated generator state.
    kafka = KafkaProducer()
    delivered_count = kafka.publish_events(generated_events)

    # 6. Persist updated state to S3.
    updated_state = generator.export_state()
    save_generator_state(updated_state)

    # 7. Return execution summary.
    event_types = {}

    for generated_event in generated_events:
        event_type = generated_event.event_type.value

        event_types[event_type] = event_types.get(event_type, 0) + 1

    logger.info("Event generation completed successfully.")

    return {
        "statusCode": 200,
        "body": json.dumps(
            {
                "message": "Events generated and published successfully.",
                "event_count": len(generated_events),
                "delivered_count": delivered_count,
                "event_types": event_types,
            }
        ),
    }
