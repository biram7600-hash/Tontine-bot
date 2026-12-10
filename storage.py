import os
import json

DATA_FILE = "/data/tontine.json" if os.path.exists("/data") else "tontine.json"

def load_data():
    try:
        if not os.path.exists(DATA_FILE):
            return {"cycles": {}}
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except:
        return {"cycles": {}}

def save_data(data):
    try:
        os.makedirs(os.path.dirname(DATA_FILE) or ".", exist_ok=True)
        with open(DATA_FILE, "w") as f:
            json.dump(data, f)
    except Exception as e:
        print(f"Erreur save fichier: {e}")

def get_user(data, user_id):
    return data.get("users", {}).get(str(user_id))