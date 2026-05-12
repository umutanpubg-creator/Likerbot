from telegram import Update, InputMediaPhoto, InputMediaVideo
from telegram.ext import Updater, CommandHandler, MessageHandler, Filters, CallbackContext

TOKEN = "8434611602:AAGh-BF2anG2lLHcL7wM_MnoUd5B16-VySs"
ADMIN_ID = 8359722718  # Senin Telegram ID'n
user_map = {}  # "@username": chat_id
pending_target = {}  # admin_id: hedef kullanıcı

updater = Updater(TOKEN)
dp = updater.dispatcher

# Kullanıcı botla mesaj atarsa kaydet
def register_user(update: Update, context: CallbackContext):
    username = update.message.from_user.username
    chat_id = update.message.chat.id
    if username:
        user_map[f"@{username}"] = chat_id

# Admin komutu: /send @username
def start_send(update: Update, context: CallbackContext):
    if update.message.from_user.id != ADMIN_ID:
        update.message.reply_text("Yetkin yok!")
        return
    if len(context.args) != 1:
        update.message.reply_text("Kullanım: /send @username")
        return
    target = context.args[0]
    if target not in user_map:
        update.message.reply_text("Kullanıcı bulunamadı veya botu başlatmamış.")
        return
    pending_target[update.message.from_user.id] = target
    update.message.reply_text(f"{target} için mesaj/foto/video gönderebilirsiniz. Lütfen gönderin.")

# Admin herhangi mesaj/foto/video gönderdiğinde hedefe ilet
def handle_content(update: Update, context: CallbackContext):
    admin_id = update.message.from_user.id
    if admin_id != ADMIN_ID or admin_id not in pending_target:
        return
    
    target = pending_target[admin_id]
    chat_id = user_map.get(target)
    if not chat_id:
        update.message.reply_text("Hedef kullanıcı artık geçerli değil.")
        return
    
    # Mesaj
    if update.message.text:
        context.bot.send_message(chat_id=chat_id, text=update.message.text)
    # Fotoğraf
    if update.message.photo:
        photo = update.message.photo[-1].file_id
        context.bot.send_photo(chat_id=chat_id, photo=photo)
    # Video
    if update.message.video:
        video = update.message.video.file_id
        context.bot.send_video(chat_id=chat_id, video=video)
    
    update.message.reply_text("İçerik gönderildi ✅")
    del pending_target[admin_id]

dp.add_handler(CommandHandler("send", start_send))
dp.add_handler(MessageHandler(Filters.all & ~Filters.command, handle_content))
dp.add_handler(MessageHandler(Filters.all, register_user))

updater.start_polling()
updater.idle()
