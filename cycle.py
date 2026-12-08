"""Logique du cycle d'une tontine : ordre des membres, paiements du tour, bénéficiaire, tirage."""

def normaliser(t):
    t.setdefault("membres", [])
    t.setdefault("tour", 1)
    t.setdefault("recus", [])            # membres qui ont déjà reçu dans le cycle en cours
    t.setdefault("paiements_tour", {})   # membre -> montant validé pour le tour en cours
    t.setdefault("attente", {})          # membre -> {"user_id", "nom_telegram"} : cotisation déclarée, pas encore validée
    t.setdefault("historique", [])
    t.setdefault("montant", None)
    return t

def trouver_membre(t, nom):
    if not nom:
        return None
    nom = nom.strip()
    for m in t["membres"]:
        if m.lower() == nom.lower():
            return m
    return None

def ajouter_membre(t, nom):
    """Ajoute à la fin de l'ordre. Renvoie (ajouté, position)."""
    nom = nom.strip()
    existant = trouver_membre(t, nom)
    if existant:
        return False, t["membres"].index(existant) + 1
    t["membres"].append(nom)
    return True, len(t["membres"])

def ont_paye(t):
    return [m for m in t["membres"] if m in t["paiements_tour"]]

def impayes(t):
    return [m for m in t["membres"] if m not in t["paiements_tour"]]

def en_attente(t):
    return [m for m in impayes(t) if m in t["attente"]]

def collecte(t):
    return sum(t["paiements_tour"].values())

def cagnotte(t):
    """Ce que reçoit le bénéficiaire : cotisation x nombre de membres."""
    if t.get("montant"):
        return t["montant"] * len(t["membres"])
    return collecte(t)

def beneficiaire(t):
    """Premier membre, dans l'ordre, qui n'a pas encore reçu dans ce cycle. None si tout le monde a reçu."""
    for m in t["membres"]:
        if m not in t["recus"]:
            return m
    return None

def beneficiaire_du_tour(t):
    """Qui va recevoir à ce tour. Si le cycle est fini, on recommence par le 1er."""
    b = beneficiaire(t)
    if b:
        return b
    # Cycle fini -> le prochain bénéficiaire sera le 1er de l'ordre
    return t["membres"][0] if t["membres"] else None

def tirage(t, mode_test=False):
    normaliser(t)
    if not t["membres"]:
        return {"statut": "vide"}

    # --- CORRECTION : si tout le monde a déjà reçu, on reset ET on continue le tirage ---
    # Avant : on retournait "nouveau_cycle" et il fallait refaire /tirage une 2e fois
    # Maintenant : on reset recus et on donne tout de suite au 1er membre
    cycle_recommence = False
    if beneficiaire(t) is None:
        t["recus"] = []
        cycle_recommence = True

    manquants = impayes(t)
    if manquants and not mode_test:
        return {"statut": "impayes", "impayes": manquants}

    benef = beneficiaire(t)
    # Sécurité : si toujours pas de bénéficiaire (ne devrait pas arriver)
    if not benef:
        return {"statut": "vide"}

    montant = cagnotte(t)
    tour = t["tour"]
    t["recus"].append(benef)
    t["historique"].append({"tour": tour, "beneficiaire": benef, "montant": montant})
    t["tour"] = tour + 1
    t["paiements_tour"] = {}
    t["attente"] = {}
    return {
        "statut": "ok",
        "tour": tour,
        "beneficiaire": benef,
        "montant": montant,
        "impayes": manquants,
        "nouveau_cycle": cycle_recommence,
    }