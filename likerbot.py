from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

TOKEN = "8434611602:AAGh-BF2anG2lLHcL7wM_MnoUd5B16-VySs"
ADMIN_ID = 8359722718

# chat_id bazlı sistem (username yerine daha sağlam)
user_map = {}         # chat_id -> True
pending_target = {}   # admin_id -> target_chat_id


# Kullanıcı botu açınca kaydet
async def register_user(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat.id
    user_map[chat_id] = True


# /send komutu
async def start_send(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id != ADMIN_ID:
        await update.message.reply_text("Yetkin yok!")
        return

    if len(context.args) != 1:
        await update.message.reply_text("Kullanım: /send <chat_id>")
        return

    try:
        target_chat_id = int(context.args[0])
    except:
        await update.message.reply_text("Geçersiz chat_id!")
        return

    if target_chat_id not in user_map:
        await update.message.reply_text("Bu kullanıcı botu başlatmamış.")
        return

    pending_target[ADMIN_ID] = target_chat_id
    await update.message.reply_text("Mesaj / foto / video gönderebilirsin.")


# Admin içerik gönderme
async def handle_content(update: Update, context: ContextTypes.DEFAULT_TYPE):
    admin_id = update.message.from_user.id

    if admin_id != ADMIN_ID:
        return

    if admin_id not in pending_target:
        return

    chat_id = pending_target[admin_id]

    # TEXT
    if update.message.text:
        await context.bot.send_message(chat_id=chat_id, text=update.message.text)

    # PHOTO
    elif update.message.photo:
        photo = update.message.photo[-1].file_id
        await context.bot.send_photo(chat_id=chat_id, photo=photo)

    # VIDEO
    elif update.message.video:
        video = update.message.video.file_id
        await context.bot.send_video(chat_id=chat_id, video=video)

    await update.message.reply_text("Gönderildi ✅")
    del pending_target[admin_id]


# TEST
async def test(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Bot çalışıyor ✅")


def main():
    app = ApplicationBuilder().token(TOKEN).build()

    # Komutlar
    app.add_handler(CommandHandler("send", start_send))
    app.add_handler(CommandHandler("test", test))

    # Önce admin content handler
    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, handle_content))

    # sonra user register
    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, register_user))

    print("Bot çalışıyor...")
    app.run_polling()


if __name__ == "__main__":
    main()
