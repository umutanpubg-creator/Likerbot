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

user_map = {}      # "@username": chat_id
pending_target = {}  # admin_id: target username


# Kullanıcı botla mesaj atarsa kaydet
async def register_user(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    chat_id = update.message.chat.id

    if user.username:
        user_map[f"@{user.username}"] = chat_id


# Admin komutu: /send @username
async def start_send(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id != ADMIN_ID:
        await update.message.reply_text("Yetkin yok!")
        return

    if len(context.args) != 1:
        await update.message.reply_text("Kullanım: /send @username")
        return

    target = context.args[0]

    if target not in user_map:
        await update.message.reply_text("Kullanıcı bulunamadı veya botu başlatmamış.")
        return

    pending_target[update.message.from_user.id] = target
    await update.message.reply_text(
        f"{target} için mesaj/foto/video gönder. Şimdi gönder:"
    )


# Admin içerik gönderirse hedefe ilet
async def handle_content(update: Update, context: ContextTypes.DEFAULT_TYPE):
    admin_id = update.message.from_user.id

    if admin_id != ADMIN_ID or admin_id not in pending_target:
        return

    target = pending_target[admin_id]
    chat_id = user_map.get(target)

    if not chat_id:
        await update.message.reply_text("Hedef kullanıcı bulunamadı.")
        return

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

    await update.message.reply_text("İçerik gönderildi ✅")
    del pending_target[admin_id]


def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("send", start_send))

    app.add_handler(MessageHandler(
        filters.ALL & ~filters.COMMAND,
        handle_content
    ))

    app.add_handler(MessageHandler(
        filters.ALL,
        register_user
    ))

    app.run_polling()


if __name__ == "__main__":
    main()
