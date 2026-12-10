import os
import json
from upstash_redis import Redis

redis = Redis(
    url=os.environ.get("UPSTASH_REDIS_REST_URL"),
    token=os.environ.get("UPSTASH_REDIS_REST_TOKEN")
)

def load_data():
    try:
        data = redis.get("tontine_data")
        if not data:
            return {"cycles": {}}
        if isinstance(data, str):
            return json.loads(data)
        return data
    except:
        return {"cycles": {}}

def save_data(data):
    try:
        redis.set("tontine_data", json.dumps(data))
    except Exception as e:
        print(f"Erreur save Upstash: {e}")

def get_user(data, user_id):
    return data.get("users", {}).get(str(user_id))