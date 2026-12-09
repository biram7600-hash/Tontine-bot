import re
from datetime import date

DEVISE = r"\s?(?:FCFA|F\s?CFA|CFA|XOF|F)\b"
MOTIFS_MONTANT = [
    re.compile(r"(\d{1,3}(?:[.,]\d{3})+)" + DEVISE),
    re.compile(r"(\d{1,3}(?:[ \u202f\u00a0]\d{3})+)" + DEVISE),
    re.compile(r"(\d{1,3}(?:[.,]\d{3})+)(?![\d.,])"),
    re.compile(r"(\d{3,7})" + DEVISE),
]

LIGNES_A_IGNORER = re.compile(
    r"solde|balance|disponible|restant|total\s*(?:du\s*)?compte|relev[eé]|historique|"
    r"frais|commission|fee|"
    r"re[çc]u\s+de|envoy[eé]\s+[aà]|exp[eé]diteur|destinataire|"
    r"num[eé]ro|t[eé]l[eé]phone|transaction|id|ref[eé]rence|code|"
    r"tik\s*tok|@|www\.|http|suivez|abonn",
    re.IGNORECASE,
)
LIGNES_PRIORITAIRES = re.compile(
    r"montant|envoy[eé]|pay[eé]|transf[eé]r[eé]|cotisation|re[çc]u|"
    r"amount|total\s*(?:pay[eé]|envoy[eé])",
    re.IGNORECASE,
)
LIGNE_DU_BOT = re.compile(
    r"capture\s+re[çc]ue|paiement\s+de|valid[eé]|cotisation\s+de",
    re.IGNORECASE,
)

def _nettoyer_nombre(s):
    s = s.replace("\u202f", "").replace("\u00a0", "").replace(" ", "")
    s = s.replace(",", ".")
    if s.count(".") > 1:
        parts = s.split(".")
        s = "".join(parts[:-1]) + "." + parts[-1] if len(parts[-1]) != 3 else "".join(parts)
        if "." in s and len(s.split(".")[-1]) == 3:
            s = s.replace(".", "")
    elif "." in s and len(s.split(".")[-1]) == 3:
        s = s.replace(".", "")
    try:
        return int(float(s))
    except Exception:
        return None

def _montants_ligne(ligne):
    trouves = []
    for motif in MOTIFS_MONTANT:
        for m in motif.finditer(ligne):
            v = _nettoyer_nombre(m.group(1))
            if v is not None and 100 <= v <= 10000000:
                if v not in trouves:
                    trouves.append(v)
        if trouves:
            break
    return trouves

def extraire_montant(text):
    montants_recu = []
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
        if re.search(r"montant\s+re[cç]u", ligne, re.IGNORECASE):
            montants_recu += trouves
        elif LIGNES_PRIORITAIRES.search(ligne):
            montants_prioritaires += trouves
        else:
            montants_normaux += trouves
    if montants_recu:
        return montants_recu[0]
    if montants_prioritaires:
        return montants_prioritaires[0]
    if montants_normaux:
        plausibles = [m for m in montants_normaux if m <= 1000000]
        return min(plausibles) if plausibles else min(montants_normaux)
    return None

# ---------- dates ----------
MOIS = {
    "jan": 1, "janv": 1, "janvier": 1,
    "fev": 2, "fevr": 2, "févr": 2, "fevrier": 2, "février": 2,
    "mar": 3, "mars": 3,
    "avr": 4, "avril": 4,
    "mai": 5,
    "jun": 6, "juin": 6,
    "jul": 7, "juil": 7, "juillet": 7,
    "aou": 8, "aout": 8, "août": 8,
    "sep": 9, "sept": 9, "septembre": 9,
    "oct": 10, "octobre": 10,
    "nov": 11, "novembre": 11,
    "dec": 12, "déc": 12, "decembre": 12, "décembre": 12,
}

def _num_mois(mot):
    mot = mot.lower().strip(".").replace("é", "e").replace("è", "e").replace("û", "u")
    if mot in MOIS:
        return MOIS[mot]
    for k, v in MOIS.items():
        if mot.startswith(k[:3]):
            return v
    return None

def extraire_dates(text):
    dates = []
    # Format 23 oct. 2026 / 23 octobre 2026 / 23/10/2026 / 23-10-2026
    for m in re.finditer(r"(\d{1,2})\s+([A-Za-zÀ-ÿ]{3,9})\.?,?\s+(\d{2,4})", text):
        j = int(m.group(1))
        mois = _num_mois(m.group(2))
        a = int(m.group(3))
        if a < 100:
            a += 2000
        if mois and 1 <= j <= 31:
            try:
                dates.append(date(a, mois, j))
            except Exception:
                pass
    for m in re.finditer(r"(\d{1,2})[/\-\.](\d{1,2})[/\-\.](\d{2,4})", text):
        j, mo, a = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if a < 100:
            a += 2000
        try:
            dates.append(date(a, mo, j))
        except Exception:
            pass
    # Format 2026-10-23
    for m in re.finditer(r"(\d{4})-(\d{1,2})-(\d{1,2})", text):
        try:
            dates.append(date(int(m.group(1)), int(m.group(2)), int(m.group(3))))
        except Exception:
            pass
    return dates