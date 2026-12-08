import re
import unicodedata
from datetime import date

DEVISE = r"\s?(?:FCFA|F\s?CFA|CFA|XOF|F)\b"

MOTIFS_MONTANT = (
    # 158.415F, 1.000.000 F, 12.500,00F
    r"(?<![\d.,])(\d{1,3}(?:[.,]\d{3})+(?:,\d{1,2})?)" + DEVISE,
    # 10 000 FCFA
    r"(?<!\d)(?<!\d[ \u202f\u00a0])(\d{1,3}(?:[ \u202f\u00a0]\d{3})+)" + DEVISE,
    # 5000 F
    r"(?<![\d.,])(\d{1,7})" + DEVISE,
    # Montant ... 5.000 (sans devise, OCR a raté le F)
    r"Montant[^\d\n]{0,20}(\d{1,3}(?:[.,]\d{3})+)",
    r"(?<!\d[.,])(\d{1,3}(?:[.,]\d{3})+)(?![\d.,])",
)

# Lignes à ignorer : ce ne sont PAS le montant payé
LIGNES_A_IGNORER = re.compile(
    r"solde|balance|frais|commission|reference|référence|transaction\s*(n°|no|id)|"
    r"num[eé]ro\s*(de\s*)?(transaction|tontine|t[eé]l)|identifiant|ancien\s+solde|nouveau\s+solde",
    re.IGNORECASE
)

# Lignes prioritaires : c'est là qu'est le vrai montant
LIGNES_PRIORITAIRES = re.compile(
    r"montant|envoy[eé]|transf[eé]r[eé]|pay[eé]|re[cç]u|total",
    re.IGNORECASE
)

# Lignes écrites par le bot lui-même
LIGNE_DU_BOT = re.compile(r"/valider|détecté|detecte|Preuve re[cç]ue|Tape\b", re.IGNORECASE)

def _nettoyer_nombre(brut):
    # "12.500,00" -> "12500" (on enlève les centimes)
    if re.search(r"\.\d{3},\d{1,2}$", brut):
        brut = re.sub(r",\d{1,2}$", "", brut)
    # "1.000.000" -> "1000000"
    val = int(re.sub(r"\D", "", brut))
    return val

def _montants_ligne(ligne):
    trouves = []
    for motif in MOTIFS_MONTANT:
        for m in re.finditer(motif, ligne, re.IGNORECASE):
            brut = m.group(1)
            # On ignore les années et les numéros de téléphone déguisés
            # Ex: "2026" seul, ou "77 123 45 67"
            try:
                val = _nettoyer_nombre(brut)
            except ValueError:
                continue
            # Filtres : pas un numéro de téléphone (7 à 9 chiffres qui commence par 7)
            # et pas une année 2024-2030
            if val in (2024, 2025, 2026, 2027, 2028, 2029, 2030):
                continue
            if 700000000 <= val <= 799999999:
                continue
            if val > 0:
                trouves.append(val)
    return trouves

def extraire_montant(text):
    """Prend le montant de la ligne 'Montant / Envoyé' en priorité.
    Sinon, prend le plus petit montant plausible (pas le solde)."""
    montants_prioritaires = []
    montants_normaux = []

    for ligne in text.splitlines():
        if LIGNE_DU_BOT.search(ligne):
            continue
        if LIGNES_A_IGNORER.search(ligne):
            continue
        trouves = _montants_ligne(ligne)
        if not trouves:
            continue
        if LIGNES_PRIORITAIRES.search(ligne):
            montants_prioritaires += trouves
        else:
            montants_normaux += trouves

    # 1. Priorité : ligne Montant / Envoyé
    if montants_prioritaires:
        return montants_prioritaires[0]

    # 2. Sinon : on prend le PLUS PETIT, pas le plus grand.
    # Le solde est toujours plus grand que le montant envoyé.
    # Ex: solde 158415, montant 5000 -> on veut 5000
    if montants_normaux:
        # On filtre les montants absurdes > 1 000 000 (c'est un solde ou un ID)
        plausibles = [m for m in montants_normaux if m <= 1000000]
        if plausibles:
            return min(plausibles)
        return min(montants_normaux)

    return None

# ---------- dates ----------
_MOIS = {"jan": 1, "fev": 2, "feb": 2, "mar": 3, "avr": 4, "apr": 4, "mai": 5, "may": 5,
         "aou": 8, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12}

def _num_mois(mot):
    mot = unicodedata.normalize("NFKD", mot.lower())
    mot = "".join(c for c in mot if not unicodedata.combining(c))
    if mot[:3] == "jui":
        return 6 if mot[3:4] == "n" else 7 if mot[3:4] == "l" else None
    if mot[:3] == "jun":
        return 6
    if mot[:3] == "jul":
        return 7
    return _MOIS.get(mot[:3])

def _date(j, m, a):
    try:
        a = int(a)
        # Année à 2 chiffres : 26 -> 2026
        if a < 100:
            a += 2000
        return date(a, int(m), int(j))
    except (ValueError, TypeError):
        return None

def extraire_dates(text):
    """Toutes les dates complètes lues dans le texte."""
    trouvees = []
    # '31 juillet 2026', '04 déc. 2026', '04 Dec 2026'
    for j, mot, a in re.findall(r"(\d{1,2})\s+([A-Za-zÀ-ÿ]{3,9})\.?,?\s+(\d{2,4})", text):
        m = _num_mois(mot)
        d = _date(j, m, a) if m else None
        if d:
            trouvees.append(d)
    # '04/12/2026', '04/12/26', '04-12-2026'
    for j, m, a in re.findall(r"(?<!\d)(\d{1,2})[/.\-](\d{1,2})[/.\-](\d{2,4})(?!\d)", text):
        d = _date(j, m, a)
        if d:
            trouvees.append(d)
    # '2026-12-04'
    for a, m, j in re.findall(r"(?<!\d)(\d{4})-(\d{2})-(\d{2})(?!\d)", text):
        d = _date(j, m, a)
        if d:
            trouvees.append(d)
    return trouvees