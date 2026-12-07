import logging
import os
import socket
from collections.abc import Sequence

from confluent_kafka import Producer as ConfluentProducer

logger = logging.getLogger(__name__)


class KafkaProducer:
    def __init__(self):
        bootstrap_servers = os.getenv("KAFKA_BOOTSTRAP_SERVERS")
        api_key = os.getenv("KAFKA_API_KEY")
        api_secret = os.getenv("KAFKA_API_SECRET")

        if not bootstrap_servers:
            raise ValueError("KAFKA_BOOTSTRAP_SERVERS is not configured.")

        if not api_key or not api_secret:
            raise ValueError("Confluent Kafka API credentials are missing.")

        self.topic = os.getenv("KAFKA_TOPIC", "ecom.events")

        self.producer = ConfluentProducer(
            {
                "bootstrap.servers": bootstrap_servers,
                "client.id": socket.gethostname(),
                # Confluent Cloud authentication
                "security.protocol": "SASL_SSL",
                "sasl.mechanism": "PLAIN",
                "sasl.username": api_key,
                "sasl.password": api_secret,
                # Producer reliability
                "acks": "all",
                "enable.idempotence": True,
            }
        )

    def publish_events(self, events: Sequence):
        delivered = 0
        delivery_errors = []

        def delivery_callback(error, message):
            nonlocal delivered

            if error:
                delivery_errors.append(str(error))
                logger.error("Kafka delivery failed: %s", error)
            else:
                delivered += 1

        for event in events:
            value = event.model_dump_json().encode("utf-8")
            key = str(event.entity_id).encode("utf-8")

            while True:
                try:
                    self.producer.produce(
                        topic=self.topic,
                        key=key,
                        value=value,
                        on_delivery=delivery_callback,
                    )
                    break
                except BufferError:
                    self.producer.poll(1)

            self.producer.poll(0)

        remaining = self.producer.flush(30)

        if remaining:
            raise TimeoutError(f"{remaining} Kafka messages were not delivered within 30 seconds.")

        if delivery_errors:
            raise RuntimeError(f"{len(delivery_errors)} Kafka messages failed: {delivery_errors[:5]}")

        logger.info(
            "Successfully delivered %s events to Kafka.",
            delivered,
        )

        return delivered
