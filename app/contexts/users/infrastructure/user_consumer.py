import json
import time
import pika
from pika.exceptions import AMQPConnectionError
from app.shared.messaging import EXCHANGE, ROUTING_KEY_USER_CREATED
from app.config import get_settings

def on_message(ch, method, properties, body):
    try:
        event = json.loads(body.decode("utf-8"))
        print(f"[user_consumer] Event received: {event}", flush=True)
        # Here you could trigger read-model updates, send emails, etc.
        # Simulate some processing time
        time.sleep(1)
        ch.basic_ack(delivery_tag=method.delivery_tag)
        print(f"[user_consumer] Processed message: {event}", flush=True)
    except json.JSONDecodeError as e:
        print(f"[user_consumer] Error decoding JSON: {e}", flush=True)
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
    except Exception as e:
        print(f"[user_consumer] Error handling message: {e}", flush=True)
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)

def setup_rabbitmq_connection():
    settings = get_settings()
    params = pika.URLParameters(settings.rabbitmq_url)
    
    # Configure heartbeat and connection timeout
    params.heartbeat = 60
    params.connection_attempts = 5
    params.retry_delay = 5.0
    
    return pika.BlockingConnection(params)

def main():
    max_retries = 5
    retry_count = 0
    connection = None
    
    while retry_count < max_retries:
        try:
            print(f"[user_consumer] Attempting to connect to RabbitMQ (attempt {retry_count + 1}/{max_retries})...", flush=True)
            connection = setup_rabbitmq_connection()
            channel = connection.channel()
            
            # Declare exchange and queue
            channel.exchange_declare(
                exchange=EXCHANGE, 
                exchange_type="topic", 
                durable=True
            )
            
            queue_name = "user_events_queue"
            channel.queue_declare(
                queue=queue_name, 
                durable=True,
                arguments={
                    'x-message-ttl': 86400000,  # 1 day in milliseconds
                    'x-max-length': 10000,
                }
            )
            
            channel.queue_bind(
                exchange=EXCHANGE, 
                queue=queue_name, 
                routing_key=ROUTING_KEY_USER_CREATED
            )
            
            channel.basic_qos(prefetch_count=1)
            channel.basic_consume(
                queue=queue_name, 
                on_message_callback=on_message,
                auto_ack=False
            )
            
            print("[user_consumer] Connected to RabbitMQ. Waiting for messages...", flush=True)
            channel.start_consuming()
            
        except AMQPConnectionError as e:
            retry_count += 1
            wait_time = 2 ** retry_count  # Exponential backoff
            print(f"[user_consumer] Connection failed: {e}. Retrying in {wait_time} seconds... (attempt {retry_count}/{max_retries})", flush=True)
            time.sleep(wait_time)
            
        except KeyboardInterrupt:
            print("[user_consumer] Shutting down...", flush=True)
            if connection and connection.is_open:
                connection.close()
            break
            
        except Exception as e:
            print(f"[user_consumer] Unexpected error: {e}", flush=True)
            retry_count += 1
            time.sleep(5)
            
    print("[user_consumer] Maximum retries reached. Exiting...", flush=True)
    if connection and connection.is_open:
        connection.close()

if __name__ == "__main__":
    main()
