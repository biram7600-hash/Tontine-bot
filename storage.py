import os, json

def chemin_fichier():
    return os.path.join(os.path.dirname(__file__), "tontines.json")

def charger(chemin):
    try:
        with open(chemin, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, dict):
                data.setdefault("tontines", {})
                data.setdefault("preuves", [])
                data.setdefault("mode_test", False)
                return data
    except Exception:
        pass
    return {"tontines": {}, "preuves": [], "mode_test": False}

def sauver(chemin, etat):
    try:
        with open(chemin, "w", encoding="utf-8") as f:
            json.dump(etat, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print("Erreur sauvegarde:", repr(e))