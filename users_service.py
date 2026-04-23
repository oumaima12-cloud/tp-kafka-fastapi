from fastapi import FastAPI
from kafka import KafkaProducer, KafkaConsumer
import json
import uuid

app = FastAPI()

KAFKA_BOOTSTRAP_SERVERS = "localhost:9092"

users_db = {
    1: {"id": 1, "name": "Alice"},
    2: {"id": 2, "name": "Bob"}
}

producer = KafkaProducer(
    bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
    value_serializer=lambda v: json.dumps(v).encode("utf-8")
)

@app.get("/users/{user_id}")
async def get_user(user_id: int):
    user = users_db.get(user_id)

    if not user:
        return {"error": "User not found"}

    
    consumer = KafkaConsumer(
        "product_responses",
        bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
        value_deserializer=lambda v: json.loads(v.decode("utf-8")),
        auto_offset_reset="latest",
        consumer_timeout_ms=10000,
        group_id=f"users-service-{uuid.uuid4()}"
    )

    try:

        
        producer.send("user_requests", {"user_id": user_id})
        producer.flush()

        for message in consumer:
            response = message.value
            if response.get("user_id") == user_id:
                return {
                    **user,
                    "products": response.get("products", [])
                }
    finally:
        consumer.close()

    return {
        **user,
        "products": []
    }