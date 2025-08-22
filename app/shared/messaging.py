import json
import pika
from typing import Dict, Any
from app.config import get_settings

EXCHANGE = "domain_events"
ROUTING_KEY_USER_CREATED = "user.created"

def get_connection():
    settings = get_settings()
    params = pika.URLParameters(settings.rabbitmq_url)
    return pika.BlockingConnection(params)

def publish_event(routing_key: str, event: Dict[str, Any]) -> None:
    connection = get_connection()
    channel = connection.channel()
    # Use topic exchange to route domain events
    channel.exchange_declare(exchange=EXCHANGE, exchange_type="topic", durable=True)
    body = json.dumps(event).encode("utf-8")
    channel.basic_publish(exchange=EXCHANGE, routing_key=routing_key, body=body)
    connection.close()
