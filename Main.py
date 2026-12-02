import os
from flask import Flask, request, jsonify
from supabase import create_client

app = Flask(__name__)

# --- À REMPLACER AVEC TES VRAIES CLÉS ---
SUPABASE_URL = "https://xyjqjyqdraxiywvskhqx.supabase.co"
SUPABASE_KEY = "COLLE_ICI_TA_CLE_EYJ..."
# -----------------------------------------

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

@app.route("/")
def home():
    return "Bot Tontine en ligne ✅"

@app.route("/creer-tontine", methods=["POST"])
def creer_tontine():
    data = request.json
    nom = data.get("nom")
    montant = data.get("montant_par_tour")
    res = supabase.table("tontines").insert({
        "nom": nom,
        "montant_par_tour": montant
    }).execute()
    return jsonify(res.data)

@app.route("/ajouter-membre", methods=["POST"])
def ajouter_membre():
    data = request.json
    res = supabase.table("membres").insert({
        "tontine_id": data.get("tontine_id"),
        "nom": data.get("nom"),
        "numero_whatsapp": data.get("numero_whatsapp")
    }).execute()
    return jsonify(res.data)

@app.route("/creer-tour", methods=["POST"])
def creer_tour():
    data = request.json
    res = supabase.table("tours").insert({
        "tontine_id": data.get("tontine_id"),
        "beneficiaire_id": data.get("beneficiaire_id"),
        "numero_tour": data.get("numero_tour")
    }).execute()
    return jsonify(res.data)

@app.route("/payer", methods=["POST"])
def payer():
    data = request.json
    res = supabase.table("paiements").insert({
        "tour_id": data.get("tour_id"),
        "membre_id": data.get("membre_id"),
        "montant": data.get("montant"),
        "statut": "paye",
        "reference": data.get("reference", "")
    }).execute()
    return jsonify(res.data)

@app.route("/tontines", methods=["GET"])
def lister_tontines():
    res = supabase.table("tontines").select("*").execute()
    return jsonify(res.data)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
