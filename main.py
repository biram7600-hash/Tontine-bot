import os, logging, asyncio, json
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

logging.basicConfig(level=logging.INFO)
TOKEN = os.environ.get("TELEGRAM_TOKEN")
ADMIN_ID = int(os.environ.get("ADMIN_ID", "0"))

FICHIER = "data.json"

# --- SAUVEGARDE ---
def charger():
    if os.path.exists(FICHIER):
        try:
            with open(FICHIER, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return {}
    return {}

def sauvegarder():
    try:
        with open(FICHIER, "w", encoding="utf-8") as f:
            json.dump(DATA, f, ensure_ascii=False, indent=2)
        print("Sauvegardé")
    except Exception as e:
        print(f"Erreur sauvegarde: {e}")

DATA = charger()
print(f"Chargé: {list(DATA.keys())}")

async def handle_http(reader, writer):
    try:
        await reader.read(1024)
        writer.write(b"HTTP/1.1 200 OK\r\nContent-Length: 12\r\n\r\nBot is alive")
        await writer.drain()
    except Exception:
        pass
    finally:
        writer.close()

async def keep_alive():
    port = int(os.environ.get("PORT", 10000))
    server = await asyncio.start_server(handle_http, "0.0.0.0", port)
    print(f"Serveur web sur port {port}")
    async with server:
        await server.serve_forever()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Salam, bot Tontine est en ligne ✅\n\n/creer Famille 5000 5 - Créer\n/rejoindre Famille Biram - Rejoindre\n/liste Famille - Voir membres\n/cotiser Famille Biram - Cotiser\n/solde Famille - Voir solde\n/myid - Voir ton ID")

async def myid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    is_admin = "Oui" if uid == ADMIN_ID else "Non"
    await update.message.reply_text(f"Ton ID est : {uid}\nAdmin ? {is_admin}")

async def creer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        nom, montant, nb = context.args[0], int(context.args[1]), int(context.args[2])
        total = montant * nb
        DATA[nom] = {"montant": montant, "nb": nb, "membres": [], "cotisations": {}}
        sauvegarder()
        await update.message.reply_text(f"✅ Tontine {nom} créée et sauvegardée !\nPar personne : {montant} FCFA\nMembres max : {nb}\nTu reçois par tour : {total} FCFA\n\nLes autres font : /rejoindre {nom} LeurNom")
    except Exception as e:
        await update.message.reply_text(f"Utilise : /creer Famille 5000 5\nErreur : {e}")

async def rejoindre(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        nom, membre = context.args[0], context.args[1]
        if nom not in DATA:
            await update.message.reply_text(f"❌ Tontine {nom} n'existe pas. Crée-la avec /creer {nom} 5000 5")
            return
        if membre in DATA[nom]["membres"]:
            await update.message.reply_text(f"{membre} est déjà dans {nom}.")
            return
        if len(DATA[nom]["membres"]) >= DATA[nom]["nb"]:
            await update.message.reply_text(f"❌ {nom} est déjà complète.")
            return
        DATA[nom]["membres"].append(membre)
        DATA[nom]["cotisations"][membre] = 0
        sauvegarder()
        await update.message.reply_text(f"✅ {membre} a rejoint {nom} !\nMembres : {len(DATA[nom]['membres'])}/{DATA[nom]['nb']}\nListe : {', '.join(DATA[nom]['membres'])}")
    except Exception as e:
        await update.message.reply_text(f"Utilise : /rejoindre Famille Biram\nErreur : {e}")

async def liste(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        nom = context.args[0]
        if nom not in DATA:
            await update.message.reply_text(f"❌ Tontine {nom} n'existe pas.")
            return
        v = DATA[nom]
        txt = f"👥 Liste {nom}\nMembres : {len(v['membres'])}/{v['nb']}\nMontant : {v['montant']} FCFA\n\n"
        for i, m in enumerate(v["membres"], 1):
            txt += f"{i}. {m}\n"
        await update.message.reply_text(txt)
    except Exception as e:
        await update.message.reply_text(f"Utilise : /liste Famille\nErreur : {e}")

async def cotiser(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        nom, membre = context.args[0], context.args[1]
        if nom not in DATA:
            await update.message.reply_text(f"❌ Tontine {nom} n'existe pas.")
            return
        await update.message.reply_text(f"👍 {membre}, envoie maintenant ta capture Wave / Orange Money pour {nom}.")
    except Exception as e:
        await update.message.reply_text(f"Utilise : /cotiser Famille Biram\nErreur : {e}")

async def valider(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ Seul l'admin peut valider.")
        return
    try:
        nom, membre, montant = context.args[0], context.args[1], int(context.args[2])
        if nom not in DATA:
            await update.message.reply_text(f"❌ Tontine {nom} n'existe pas.")
            return
        DATA[nom]["cotisations"][membre] = DATA[nom]["cotisations"].get(membre, 0) + montant
        sauvegarder()
        await update.message.reply_text(f"✅ Paiement de {membre} validé et sauvegardé : {montant} FCFA pour {nom}")
    except Exception as e:
        await update.message.reply_text(f"Utilise : /valider Famille Biram 5000\nErreur : {e}")

async def solde(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        nom = context.args[0]
        if nom not in DATA:
            await update.message.reply_text(f"❌ Tontine {nom} n'existe pas.")
            return
        v = DATA[nom]
        txt = f"📊 Solde {nom}\nMontant : {v['montant']} FCFA\nMembres : {len(v['membres'])}/{v['nb']}\n\n"
        for m in v["membres"]:
            paye = v["cotisations"].get(m, 0)
            txt += f"- {m} : {paye} FCFA\n"
        await update.message.reply_text(txt)
    except Exception as e:
        await update.message.reply_text(f"Utilise : /solde Famille\nErreur : {e}")

async def on_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("📸 Capture reçue ✅\nEn attente de validation par l'admin.\nAdmin fait : /valider nom membre montant")

async def main():
    asyncio.create_task(keep_alive())
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("myid", myid))
    app.add_handler(CommandHandler("creer", creer))
    app.add_handler(CommandHandler("rejoindre", rejoindre))
    app.add_handler(CommandHandler("liste", liste))
    app.add_handler(CommandHandler("cotiser", cotiser))
    app.add_handler(CommandHandler("valider", valider))
    app.add_handler(CommandHandler("solde", solde))
    app.add_handler(MessageHandler(filters.PHOTO, on_photo))
    print("Bot lancé")
    await app.initialize()
    await app.start()
    await app.updater.start_polling()
    await asyncio.Event().wait()

if __name__ == "__main__":
    asyncio.run(main())