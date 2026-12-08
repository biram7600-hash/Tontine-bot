import json, os, tempfile, shutil
from datetime import datetime

ETAT_VIDE = {"tontines": {}, "preuves": [], "hashes": [], "mode_test": False}

def dossier_donnees():
    """DATA_DIR, sinon le volume Railway (RAILWAY_VOLUME_MOUNT_PATH), sinon ./data (non persistant sur Railway sans volume)."""
    return os.getenv("DATA_DIR") or os.getenv("RAILWAY_VOLUME_MOUNT_PATH") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

def chemin_fichier():
    d = dossier_donnees()
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, "tontina.json")

def charger(chemin):
    # On part toujours d'un état vide complet
    etat = {k: type(v)() if not isinstance(v, bool) else False for k, v in ETAT_VIDE.items()}
    # type(v)() pour False donne False, mais on le fait explicite pour être sûr
    etat["mode_test"] = False
    try:
        with open(chemin, encoding="utf-8") as f:
            contenu = f.read().strip()
            if not contenu:
                # Fichier vide -> on garde l'état vide, on ne crash pas
                return etat
            donnees = json.loads(contenu)
            if not isinstance(donnees, dict):
                raise ValueError("Fichier JSON invalide : ce n'est pas un dict")
            etat.update(donnees)
    except FileNotFoundError:
        pass
    except (json.JSONDecodeError, ValueError) as e:
        # Fichier corrompu -> on le sauvegarde en .corrompu pour ne pas perdre les données
        # et on repart d'un état vide pour que le bot puisse démarrer
        print(f"⚠️ Fichier {chemin} corrompu ({e}), on repart d'un état vide")
        try:
            backup = f"{chemin}.corrompu-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
            shutil.copy2(chemin, backup)
            print(f"Backup du fichier corrompu : {backup}")
        except Exception as be:
            print(f"Impossible de backuper le fichier corrompu : {be}")
        # On ne touche pas à 'etat', il reste vide
        pass

    # Sécurité : si une clé manque ou a le mauvais type, on la répare
    if not isinstance(etat.get("tontines"), dict):
        etat["tontines"] = {}
    if not isinstance(etat.get("preuves"), list):
        etat["preuves"] = []
    if not isinstance(etat.get("hashes"), list):
        etat["hashes"] = []
    if not isinstance(etat.get("mode_test"), bool):
        etat["mode_test"] = False
    return etat

def sauver(chemin, etat):
    """Écriture atomique : fichier temporaire puis remplacement."""
    d = os.path.dirname(chemin)
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=d, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(etat, f, ensure_ascii=False)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, chemin)
    except Exception:
        if os.path.exists(tmp):
            try:
                os.remove(tmp)
            except Exception:
                pass
        raise