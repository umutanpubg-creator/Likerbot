import telegram
from telegram import Update, ForceReply
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters
import logging

# Loglama ayarları
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# --- YAPILANDIRMA AYARLARI ---
BOT_TOKEN = "7282225567:AAFYsfYU1ayZdCH_5GvKQRix984KKA37xLU"  # Bot token
ADMIN_USER_ID = 7279061074           # Sadece sizin erişiminiz
# -----------------------------

# --- KOMUT İŞLEYİCİLERİ ---
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    await update.message.reply_html(
        f"Merhaba {user.mention_html()}! Yönetici paneli için /panel yazın.",
        reply_markup=ForceReply(selective=True),
    )

async def admin_panel_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    if user_id != ADMIN_USER_ID:
        await update.message.reply_text("⛔️ Üzgünüm, bu komuta sadece bot yöneticisi erişebilir.")
        return

    context.user_data.clear()
    keyboard = [
        ["✅ Kanal ID'si Ayarla"],
        ["👍 Otomatik Tepki Emojilerini Ayarla"],
        ["⚙️ Ayarları Göster"],
    ]
    reply_markup = telegram.ReplyKeyboardMarkup(
        keyboard, resize_keyboard=True, one_time_keyboard=True
    )
    await update.message.reply_text(
        "🔑 Yönetici Paneli\n\nLütfen bir işlem seçin:",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )

# --- MESAJ İŞLEYİCİSİ ---
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    text = update.message.text
    if user_id != ADMIN_USER_ID:
        return

    state = context.user_data.get('state')

    # Kanal ID ayarlama
    if state == 'SET_CHANNEL':
        try:
            channel_id = int(text.strip())
            if str(channel_id)[0:4] != '-100':
                raise ValueError("Kanal ID'si -100... formatında olmalıdır.")
            context.application.bot_data['target_channel_id'] = channel_id
            context.user_data.clear()
            await update.message.reply_text(f"✅ Kanal ID başarıyla ayarlandı: {channel_id}", parse_mode='Markdown')
            return
        except ValueError as e:
            await update.message.reply_text(f"❌ Hata: {e} Lütfen tekrar girin.")
            return

    # Emoji listesi ayarlama
    elif state == 'SET_EMOJI':
        emojis_input = text.strip()
        emojis_list = [e.strip() for e in emojis_input.split(',') if e.strip()]
        if not emojis_list:
            context.user_data.clear()
            await update.message.reply_text("❌ Hata: En az bir geçerli emoji girin. Ayar iptal edildi.")
            return
        context.application.bot_data['reaction_emojis'] = emojis_list
        context.user_data.clear()
        emojis_display = " ".join(emojis_list)
        await update.message.reply_text(
            f"✅ Otomatik Tepki Emojileri ayarlandı: {emojis_display} ({len(emojis_list)} adet)",
            parse_mode='Markdown'
        )
        return

    # Menüler
    if text == "✅ Kanal ID'si Ayarla":
        context.user_data['state'] = 'SET_CHANNEL'
        current_id = context.application.bot_data.get('target_channel_id', 'AYARLANMADI')
        await update.message.reply_text(
            f"Mevcut ID: {current_id}\nLütfen kanal ID'sini girin (örn: -100123456789).",
            parse_mode='Markdown'
        )

    elif text == "👍 Otomatik Tepki Emojilerini Ayarla":
        context.user_data['state'] = 'SET_EMOJI'
        current_emojis = context.application.bot_data.get('reaction_emojis', ["👍"])
        emojis_display = ", ".join(current_emojis)
        await update.message.reply_text(
            f"Mevcut Emojiler: {emojis_display} ({len(current_emojis)} adet)\n"
            "Lütfen yeni emojileri virgülle ayırarak girin (örn: ❤️, 🔥, 🎉).",
            parse_mode='Markdown'
        )

    elif text == "⚙️ Ayarları Göster":
        current_id = context.application.bot_data.get('target_channel_id', 'AYARLANMADI')
        current_emojis = context.application.bot_data.get('reaction_emojis', ["👍"])
        emojis_display = ", ".join(current_emojis)
        message = (
            "⚙️ Mevcut Ayarlar\n"
            f"Kanala Otomatik Tepki: {'AÇIK' if current_id != 'AYARLANMADI' else 'KAPALI'}\n"
            f"Aktif Kanal ID: {current_id}\n"
            f"Otomatik Beğeni Emojileri ({len(current_emojis)} adet): {emojis_display}"
        )
        await update.message.reply_text(message, parse_mode='Markdown')

    else:
        await update.message.reply_text("Anlaşılmayan Komut. Lütfen panelden seçim yapın veya /panel yazın.")

# --- OTOMATİK TEPKİ FONKSİYONU ---
async def auto_react(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.effective_message
    if not message:
        return

    channel_id_from_settings = context.application.bot_data.get('target_channel_id')
    reaction_emojis = context.application.bot_data.get('reaction_emojis', ["👍"])

    if not channel_id_from_settings or message.chat.id != channel_id_from_settings:
        return

    try:
        message_id = message.message_id
        chat_id = message.chat.id
        for emoji in reaction_emojis:
            await context.bot.send_message(
                chat_id=chat_id,
                text=emoji,
                reply_to_message_id=message_id
            )
        logging.info(f"Kanal {chat_id} mesaj {message_id} için {len(reaction_emojis)} tepki gönderildi.")
    except Exception as e:
        error_msg = (
            "❌ OTOMATİK TEPKİ HATASI\n\n"
            f"Kanal: {message.chat.id}\nHata: {e}"
        )
        logging.error(f"Auto-react hatası: {e}")
        await context.bot.send_message(ADMIN_USER_ID, error_msg, parse_mode='Markdown')

# --- BOT BAŞLATMA ---
def main() -> None:
    application = Application.builder().token(BOT_TOKEN).build()
    application.bot_data['target_channel_id'] = None
    application.bot_data['reaction_emojis'] = ["👍"]

    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("panel", admin_panel_command))
    application.add_handler(MessageHandler(filters.ChatType.CHANNEL, auto_react))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("Bot başlatılıyor...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()


