import json
import os
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

TOKEN = "8132737205:AAF8n7Znkee7YySWJYziT86kxCEDgUMKI88"

DATA_FILE = "referrals.json"
ADMINS = [1347238262,6036443192 ]  # <-- Впиши сюда реальные user_id админов

# Загружаем базу данных из файла (если есть)
if os.path.exists(DATA_FILE):
    with open(DATA_FILE, "r") as f:
        referrals = json.load(f)
else:
    referrals = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)
    user_name = update.effective_user.full_name
    args = context.args

    # Если пользователя нет — создаём запись с именем
    if user_id not in referrals:
        referrals[user_id] = {"invited_by": None, "invites": 0, "name": user_name}
    else:
        # Обновляем имя, если изменилось
        referrals[user_id]["name"] = user_name

    # Если есть аргумент (приглашатель), и пользователь ещё не привязан к пригласителю
    if args:
        inviter_id = args[0]
        if inviter_id != user_id and referrals[user_id]["invited_by"] is None:
            referrals[user_id]["invited_by"] = inviter_id
            # Добавляем пригласителя в базу, если его нет
            referrals.setdefault(inviter_id, {"invited_by": None, "invites": 0, "name": "Неизвестно"})
            referrals[inviter_id]["invites"] += 1

    save_data()

    await update.message.reply_text("Привет! Используй /ref, чтобы получить свою уникальную ссылку для приглашений.")



async def ref_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)
    bot_username = (await context.bot.get_me()).username
    link = f"https://t.me/{bot_username}?start={user_id}"
    await update.message.reply_text(f"Твоя уникальная ссылка для приглашений:\n{link}")

async def stats_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)
    invites = referrals.get(user_id, {}).get("invites", 0)
    await update.message.reply_text(f"Ты пригласил {invites} человек.")

async def adminstats_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id not in ADMINS:
        await update.message.reply_text("🚫 У тебя нет доступа к этой команде.")
        return

    if not referrals:
        await update.message.reply_text("Статистика пока пуста.")
        return

    sorted_refs = sorted(referrals.items(), key=lambda x: x[1].get("invites", 0), reverse=True)

    stats_text = "📊 Топ приглашений:\n"
    for user_id_str, data in sorted_refs:
        name = data.get("name", "Неизвестно")
        invites = data.get("invites", 0)
        stats_text += f"{name} ({user_id_str}): {invites} приглашений\n"

    await update.message.reply_text(stats_text)

    

    
def save_data():
    with open(DATA_FILE, "w") as f:
        json.dump(referrals, f)

def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("ref", ref_cmd))
    app.add_handler(CommandHandler("stats", stats_cmd))
    app.add_handler(CommandHandler("adminstats", adminstats_cmd))
    app.run_polling()

if __name__ == "__main__":
    main()
