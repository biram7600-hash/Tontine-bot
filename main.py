import os, threading
from http.server import BaseHTTPRequestHandler, HTTPServer

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is alive")
    def log_message(self, *args):
        pass

def keep_alive():
    port = int(os.environ.get("PORT", 10000))
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()

threading.Thread(target=keep_alive, daemon=True).start()

import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
from storage import load_data, save_data, get_user
from cycle import creer_cycle, rejoindre_cycle, ajouter_cotisation, valider_paiement, solde_cycle

logging.basicConfig(level=logging.INFO)
TOKEN = os.environ.get("TELEGRAM_TOKEN")
ADMIN_ID = int(os.environ.get("ADMIN_ID", "0"))
TEST_MODE = {"on": False}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Bienvenue au bot Tontine. Tape /myid pour voir ton ID.")

async def myid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    is_admin = "Oui" if uid == ADMIN_ID else "Non"
    await update.message.reply_text(f"Ton ID est : {uid}\nAdmin ? {is_admin}")

async def mode_test(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    if not context.args:
        await update.message.reply_text("Utilise: /mode_test on ou /mode_test off")
        return
    TEST_MODE["on"] = context.args[0].lower() == "on"
    await update.message.reply_text(f"Mode test : {'ON' if TEST_MODE['on'] else 'OFF'}")

async def creer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        nom, montant, nb = context.args[0], int(context.args[1]), int(context.args[2])
        data = load_data()
        creer_cycle(data, nom, montant, nb)
        save_data(data)
        await update.message.reply_text(f"Cycle {nom} cree : {montant} FCFA, {nb} membres.")
    except Exception as e:
        await update.message.reply_text(f"Erreur: {e}\nUtilise: /creer nom montant nb_membres")

async def rejoindre(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        nom, membre = context.args[0], context.args[1]
        data = load_data()
        rejoindre_cycle(data, nom, membre)
        save_data(data)
        await update.message.reply_text(f"{membre} a rejoint {nom}.")
    except Exception as e:
        await update.message.reply_text(f"Erreur: {e}")

async def cotiser(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        nom, membre = context.args[0], context.args[1]
        await update.message.reply_text(f"{membre}, envoie maintenant ta capture pour {nom}.")
    except Exception as e:
        await update.message.reply_text(f"Erreur: {e}")

async def valider(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("Seul l'admin peut valider.")
        return
    try:
        nom, membre, montant = context.args[0], context.args[1], int(context.args[2])
        data = load_data()
        valider_paiement(data, nom, membre, montant)
        save_data(data)
        await update.message.reply_text(f"✅ Paiement de {membre} valide : {montant} FCFA pour {nom}")
    except Exception as e:
        await update.message.reply_text(f"Erreur: {e}\nUtilise: /valider nom membre montant")

async def solde(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        nom = context.args[0]
        data = load_data()
        txt = solde_cycle(data, nom)
        await update.message.reply_text(txt)
    except Exception as e:
        await update.message.reply_text(f"Erreur: {e}")

async def on_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    await update.message.reply_text(
        f"📸 Capture recue de {user.first_name}.\n"
        f"⏳ En attente de validation par l'admin.\n"
        f"Admin, regarde la capture et fais /valider nom membre montant"
    )

def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("myid", myid))
    app.add_handler(CommandHandler("mode_test", mode_test))
    app.add_handler(CommandHandler("creer", creer))
    app.add_handler(CommandHandler("rejoindre", rejoindre))
    app.add_handler(CommandHandler("cotiser", cotiser))
    app.add_handler(CommandHandler("valider", valider))
    app.add_handler(CommandHandler("solde", solde))
    app.add_handler(MessageHandler(filters.PHOTO, on_photo))
    print("Bot lancé")
    app.run_polling()

if __name__ == "__main__":
    main()
