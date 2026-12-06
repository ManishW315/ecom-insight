from datetime import UTC
from uuid import UUID

from ecom.schemas.common import BaseEvent, BasePayload, EventType


class SamplePayload(BasePayload):
    customer_id: str
    amount: float


def test_base_event_creation():
    event = BaseEvent[SamplePayload](
        event_type=EventType.ORDER_CREATED,
        producer="order-service",
        entity_id="ORD-10001",
        payload=SamplePayload(
            customer_id="CUS-1001",
            amount=2998.00,
        ),
    )

    assert isinstance(event.event_id, UUID)
    assert event.event_type == EventType.ORDER_CREATED
    assert event.producer == "order-service"
    assert event.entity_id == "ORD-10001"
    assert event.event_time.tzinfo == UTC


def test_each_event_gets_unique_id():
    payload = SamplePayload(customer_id="CUS-1001", amount=100.00)

    event1 = BaseEvent[SamplePayload](
        event_type=EventType.ORDER_CREATED,
        producer="order-service",
        entity_id="ORD-10001",
        payload=payload,
    )

    event2 = BaseEvent[SamplePayload](
        event_type=EventType.ORDER_CREATED,
        producer="order-service",
        entity_id="ORD-10002",
        payload=payload,
    )

    assert event1.event_id != event2.event_id
