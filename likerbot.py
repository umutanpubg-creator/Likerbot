import telegram
from telegram import Update, ForceReply, ReactionTypeEmoji
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters
import logging

# --- LOG AYARLARI ---
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

# --- YAPILANDIRMA ---
BOT_TOKEN = "8385537641:AAGOkW4lQ-6OexPn-CcZNN-k04gFAHTKVuA"
ADMIN_USER_ID = 7279061074  # Sadece senin erişimin olacak

# --- KOMUTLAR ---
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    await update.message.reply_html(
        f"Merhaba {user.mention_html()}! Yönetici paneli için /panel yazın.",
        reply_markup=ForceReply(selective=True),
    )

async def admin_panel_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id != ADMIN_USER_ID:
        await update.message.reply_text("⛔️ Bu komuta sadece bot yöneticisi erişebilir.")
        return

    keyboard = [
        ["✅ Kanal ID'si Ayarla"],
        ["👍 Otomatik Tepki Emojilerini Ayarla"],
        ["⚙️ Ayarları Göster"]
    ]
    reply_markup = telegram.ReplyKeyboardMarkup(
        keyboard, resize_keyboard=True, one_time_keyboard=True
    )
    await update.message.reply_text(
        "🔑 Yönetici Paneli\nLütfen bir işlem seçin:",
        reply_markup=reply_markup,
        parse_mode="Markdown"
    )

# --- MESAJLAR ---
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text
    if user_id != ADMIN_USER_ID:
        return

    state = context.user_data.get("state")

    # Kanal ID ayarlama
    if state == "SET_CHANNEL":
        try:
            channel_id = int(text.strip())
            if not str(channel_id).startswith("-100"):
                raise ValueError("Kanal ID'si '-100' ile başlamalıdır.")
            context.application.bot_data["target_channel_id"] = channel_id
            context.user_data.clear()
            await update.message.reply_text(f"✅ Kanal ID başarıyla ayarlandı: {channel_id}")
        except ValueError as e:
            await update.message.reply_text(f"❌ Hata: {e}")
        return

    # Emoji listesi ayarlama
    if state == "SET_EMOJI":
        emojis = [e.strip() for e in text.split(",") if e.strip()]
        if not emojis:
            await update.message.reply_text("❌ Geçerli emoji girin (örn: ❤️, 🔥, 🎉).")
            context.user_data.clear()
            return
        context.application.bot_data["reaction_emojis"] = emojis
        context.user_data.clear()
        await update.message.reply_text(f"✅ Tepki emojileri ayarlandı: {' '.join(emojis)}")
        return

    # Menü işlemleri
    if text == "✅ Kanal ID'si Ayarla":
        context.user_data["state"] = "SET_CHANNEL"
        current_id = context.application.bot_data.get("target_channel_id", "AYARLANMADI")
        await update.message.reply_text(f"Mevcut ID: {current_id}\nYeni kanal ID'sini girin (örn: -100123456789).")

    elif text == "👍 Otomatik Tepki Emojilerini Ayarla":
        context.user_data["state"] = "SET_EMOJI"
        current = context.application.bot_data.get("reaction_emojis", ["👍"])
        await update.message.reply_text(
            f"Mevcut Emojiler: {' '.join(current)}\nYeni emojileri girin (örn: ❤️, 🔥, 🎉)."
        )

    elif text == "⚙️ Ayarları Göster":
        cid = context.application.bot_data.get("target_channel_id", "AYARLANMADI")
        emojis = context.application.bot_data.get("reaction_emojis", ["👍"])
        await update.message.reply_text(
            f"⚙️ Ayarlar\nKanal ID: {cid}\nTepki Emojileri: {' '.join(emojis)}"
        )

# --- OTO REACT ---
async def auto_react(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.effective_message
    if not message:
        return

    target_channel = context.application.bot_data.get("target_channel_id")
    reaction_emojis = context.application.bot_data.get("reaction_emojis", ["👍"])

    if not target_channel or message.chat.id != target_channel:
        return  # sadece ayarlanan kanalda çalışır

    try:
        emoji_objects = [ReactionTypeEmoji(emoji=e) for e in reaction_emojis]
        await context.bot.set_message_reaction(
            chat_id=message.chat.id,
            message_id=message.message_id,
            reaction=emoji_objects
        )
        logging.info(f"{message.chat.id} kanalındaki {message.message_id} gönderisine tepki eklendi.")
    except Exception as e:
        logging.error(f"Otomatik tepki hatası: {e}")
        await context.bot.send_message(ADMIN_USER_ID, f"❌ Tepki eklenemedi: {e}")

# --- MAIN ---
def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.bot_data["target_channel_id"] = None
    app.bot_data["reaction_emojis"] = ["👍"]

    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("panel", admin_panel_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.add_handler(MessageHandler(filters.ChatType.CHANNEL, auto_react))

    print("🤖 Bot çalışıyor...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
