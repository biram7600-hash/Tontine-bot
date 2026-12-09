def normaliser(t):
    t.setdefault("membres", [])
    t.setdefault("montant", 0)
    t.setdefault("tour", 1)
    t.setdefault("paiements_tour", {})
    t.setdefault("attente", {})
    t.setdefault("cotisations", {})
    t.setdefault("historique", [])
    t.setdefault("ordre_tirage", [])
    return t

def trouver_membre(t, nom):
    nom = str(nom).strip().lower()
    for m in t["membres"]:
        if m.lower() == nom or nom in m.lower() or m.lower() in nom:
            return m
    return None

def ajouter_membre(t, membre):
    membre = str(membre).strip()
    for i, m in enumerate(t["membres"], 1):
        if m.lower() == membre.lower():
            return False, i
    t["membres"].append(membre)
    return True, len(t["membres"])

def ont_paye(t):
    return [m for m in t["membres"] if m in t["paiements_tour"]]

def en_attente(t):
    return [m for m in t["membres"] if m in t.get("attente", {}) and m not in t["paiements_tour"]]

def impayes(t):
    return [m for m in t["membres"] if m not in t["paiements_tour"] and m not in t.get("attente", {})]

def collecte(t):
    return sum(t["paiements_tour"].values())

def cagnotte(t):
    return (t.get("montant") or 0) * len(t["membres"])

def beneficiaire_du_tour(t):
    if not t["membres"]:
        return "personne"
    idx = (t.get("tour", 1) - 1) % len(t["membres"])
    return t["membres"][idx]

def tirage(t, mode_test=False):
    if not t["membres"]:
        return {"statut": "vide"}
    # Si on a fini tous les tours, nouveau cycle
    if t.get("tour", 1) > len(t["membres"]):
        t["tour"] = 1
        t["paiements_tour"] = {}
        t["attente"] = {}
        t["historique"] = []
        return {"statut": "nouveau_cycle"}
    # En mode réel, il faut que tout le monde ait payé
    imp = [m for m in t["membres"] if m not in t["paiements_tour"]]
    if imp and not mode_test:
        return {"statut": "impayes", "impayes": imp}
    beneficiaire = beneficiaire_du_tour(t)
    montant = collecte(t) if collecte(t) else cagnotte(t)
    tour_actuel = t.get("tour", 1)
    t["historique"].append({"tour": tour_actuel, "beneficiaire": beneficiaire, "montant": montant, "impayes": imp})
    t["tour"] = tour_actuel + 1
    # On vide les paiements pour le tour suivant
    t["paiements_tour"] = {}
    t["attente"] = {}
    return {"statut": "ok", "tour": tour_actuel, "beneficiaire": beneficiaire, "montant": montant, "impayes": imp}