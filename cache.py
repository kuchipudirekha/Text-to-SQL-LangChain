import hashlib, json, os
import redis
from dotenv import load_dotenv
from record import app_chain

load_dotenv()
client = redis.from_url(os.environ["REDIS_URL"], decode_responses=True)

def cached_invoke(inputs, config=None):
    clean = {k: v.strip() for k, v in inputs.items()}
    # change v1 to v2 whenever you change prompts or the model
    key = "sql:v3:" + hashlib.sha256(json.dumps(clean, sort_keys=True).encode()).hexdigest()
    try:
        saved = client.get(key)
        if saved:
            return {**json.loads(saved), "cached": True}
    except redis.RedisError as error:
        print("Cache read failed:", error)

    record = app_chain.invoke(clean, config=config)
    try:
        client.setex(key, 3600, json.dumps(record))  # keep for 1 hour
    except redis.RedisError as error:
        print("Cache write failed:", error)
    return {**record, "cached": False}