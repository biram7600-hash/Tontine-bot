import os
import json
from upstash_redis import Redis

URL = os.environ.get("UPSTASH_REDIS_REST_URL")
TOKEN = os.environ.get("UPSTASH_REDIS_REST_TOKEN")

redis = None
if URL and TOKEN:
    try:
        redis = Redis(url=URL, token=TOKEN)
    except Exception as e:
        print(f"Erreur connexion Upstash: {e}")

def load_data():
    if redis is None:
        print("PAS DE UPSTASH - utilisation mémoire")
        return {"cycles": {}}
    try:
        data = redis.get("tontine_data")
        if not data:
            return {"cycles": {}}
        if isinstance(data, str):
            return json.loads(data)
        return data
    except Exception as e:
        print(f"Erreur load Upstash: {e}")
        return {"cycles": {}}

def save_data(data):
    if redis is None:
        print("PAS DE UPSTASH - pas de sauvegarde")
        return
    try:
        redis.set("tontine_data", json.dumps(data))
    except Exception as e:
        print(f"Erreur save Upstash: {e}")