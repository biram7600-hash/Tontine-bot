import os, threading, asyncio, logging
from http.server import BaseHTTPRequestHandler, HTTPServer
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

logging.basicConfig(level=logging.INFO)
TOKEN = os.environ.get("TELEGRAM_TOKEN")
ADMIN_ID = int(os.environ.get("ADMIN_ID", "0"))

# Pour garder Render éveillé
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

# Petite mémoire en attendant, pas de fichier externe
DATA = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Salam, bot Tontine est en ligne ✅\nTape /myid pour voir ton ID.\nTape /creer Famille 5000 5 pour tester.")

async def myid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    is_admin = "Oui" if uid == ADMIN_ID else "Non"
    await update.message.reply_text(f"Ton ID est : {uid}\nAdmin ? {is_admin}")

async def creer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        nom, montant, nb = context.args[0], int(context.args[1]), int(context.args[2])
        total = montant * nb
        DATA[nom] = {"montant": montant, "nb": nb, "membres": []}
        await update.message.reply_text(f"✅ Tontine {nom} créée !\nPar personne : {montant} FCFA\nTu reçois par tour : {total} FCFA")
    except Exception as e:
        await update.message.reply_text(f"Utilise : /creer Famille 5000 5\nErreur : {e}")

async def solde(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not DATA:
        await update.message.reply_text("Aucune tontine créée pour le moment.")
        return
    txt = ""
    for nom, v in DATA.items():
        txt += f"{nom} : {v['montant']} FCFA x {v['nb']} membres\n"
    await update.message.reply_text(txt)

async def on_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("📸 Capture reçue ✅\nEn attente de validation par l'admin.")

async def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("myid", myid))
    app.add_handler(CommandHandler("creer", creer))
    app.add_handler(CommandHandler("solde", solde))
    app.add_handler(MessageHandler(filters.PHOTO, on_photo))
    print("Bot lancé")
    await app.run_polling()

if __name__ == "__main__":
    asyncio.run(main())