import os
import json
import requests

BIN_ID = os.environ.get("JSONBIN_BIN_ID")
API_KEY = os.environ.get("JSONBIN_API_KEY")
URL = f"https://api.jsonbin.io/v3/b/{BIN_ID}" if BIN_ID else None

def load_data():
    if not URL:
        try:
            with open("data.json", "r") as f:
                return json.load(f)
        except:
            return {"cycles": {}}
    try:
        headers = {"X-Master-Key": API_KEY}
        r = requests.get(URL + "/latest", headers=headers, timeout=10)
        if r.status_code == 200:
            data = r.json().get("record", {})
            if "cycles" not in data:
                return {"cycles": {}}
            return data
        return {"cycles": {}}
    except:
        return {"cycles": {}}

def save_data(data):
    if not URL:
        with open("data.json", "w") as f:
            json.dump(data, f)
        return
    headers = {"Content-Type": "application/json", "X-Master-Key": API_KEY}
    try:
        requests.put(URL, json=data, headers=headers, timeout=10)
    except Exception as e:
        print(f"Erreur save JSONBin: {e}")

def get_user(data, user_id):
    return data.get("users", {}).get(str(user_id))