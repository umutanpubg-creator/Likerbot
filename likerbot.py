import telegram
from telegram import Update, ForceReply
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters
import logging

# Loglama ayarlarını yapın
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# --- YAPILANDIRMA AYARLARI ---
# 1. BOT TOKEN'INIZI BURAYA YAZIN
BOT_TOKEN = "8110701838:AAFax90395B6DzoH7u539TBTnM0-0gyOxsY" 

# 2. SADECE SİZİN ERIŞIMINIZ İÇİN KULLANICI ID'NİZİ BURAYA YAZIN.
ADMIN_USER_ID = 7279061074 # Örnek ID, bunu kendi ID'nizle DEĞİŞTİRİN!
# -----------------------------


# --- 1. KOMUT İŞLEYİCİLERİ ---

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Bot başlatıldığında çalışır."""
    user = update.effective_user
    await update.message.reply_html(
        f"Merhaba {user.mention_html()}! Yönetici paneli için /panel yazın.",
        reply_markup=ForceReply(selective=True),
    )

async def admin_panel_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Sadece Admin'in erişebileceği paneli gösterir."""
    
    user_id = update.effective_user.id
    
    # Kısıtlama kontrolü
    if user_id != ADMIN_USER_ID:
        await update.message.reply_text("⛔️ Üzgünüm, bu komuta sadece bot yöneticisi erişebilir.")
        return

    # Önceki komut adımlarını temizle
    context.user_data.clear() 

    # Yönetici Paneli Menüsü
    keyboard = [
        ["✅ Kanal ID'si Ayarla"],
        ["👍 Otomatik Tepki Emojilerini Ayarla"],
        ["⚙️ Ayarları Göster"],
    ]
    
    reply_markup = telegram.ReplyKeyboardMarkup(
        keyboard, 
        resize_keyboard=True, 
        one_time_keyboard=True
    )
    
    await update.message.reply_text(
        "🔑 Yönetici Paneli\n\nLütfen bir işlem seçin:",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )

# --- 2. AYAR İŞLEYİCİLERİ (handle_message) ---

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Admin panelinden gelen mesajları işler ve ayarları kaydeder."""
    
    user_id = update.effective_user.id
    text = update.message.text
    
    # Sadece adminin mesajlarını işleme al
    if user_id != ADMIN_USER_ID:
        return 
        
    state = context.user_data.get('state') # Admin'in hangi ayarı yapmaya çalıştığı bilgisi

    # --- KANAL ID'Sİ GİRİŞİ ---
    if state == 'SET_CHANNEL':
        try:
            channel_id = text.strip()
            # Basit format kontrolü: -100 ile başlamalı ve sayı olmalı.
            if not (channel_id.startswith('-100') and channel_id[1:].replace('-', '').isdigit()):
                 raise ValueError("Kanal ID'si -100... formatında olmalıdır. Lütfen ID'yi doğru girdiğinizden emin olun.")
            
            # Global Ayarı kaydet
            context.application.bot_data['target_channel_id'] = channel_id
            context.user_data.clear()
            await update.message.reply_text(f"✅ Kanal ID başarıyla ayarlandı: {channel_id}", parse_mode='Markdown')
            return
        except ValueError as e:
            await update.message.reply_text(f"❌ Hata: {e} Lütfen tekrar girin.")
            return

    # --- EMOJİ LİSTESİ GİRİŞİ ---
    elif state == 'SET_EMOJI':
        emojis_input = text.strip()
        
        # Virgülle ayrılmış metni al, boşlukları temizle ve boş girdileri filtrele
        emojis_list = [e.strip() for e in emojis_input.split(',') if e.strip()]
        
        if not emojis_list:
            context.user_data.clear() 
            await update.message.reply_text("❌ Hata: Otomatik atılacak en az bir geçerli emoji girmelisiniz. Ayar iptal edildi.")
            return

        # Global Ayarı kaydet
        context.application.bot_data['reaction_emojis'] = emojis_list
        context.user_data.clear()

        emojis_display = " ".join(emojis_list)
        await update.message.reply_text(
            f"✅ Otomatik Tepki Emojileri başarıyla ayarlandı: {emojis_display} ({len(emojis_list)} adet emoji)\n\n"
            "Not: Telegram aynı emojiden birden fazla atmaya izin vermez.", 
            parse_mode='Markdown'
        )
        return


    # --- MENÜ TUŞU TIKLAMALARI ---
    
    if text == "✅ Kanal ID'si Ayarla":
        context.user_data['state'] = 'SET_CHANNEL'
        current_id = context.application.bot_data.get('target_channel_id', 'AYARLANMADI')
        await update.message.reply_text(
            f"Mevcut ID: {current_id}\nLütfen beğeni atılacak kanalın ID'sini (örn: -100123456789) girin.",
            parse_mode='Markdown'
        )
    
    elif text == "👍 Otomatik Tepki Emojilerini Ayarla":
        context.user_data['state'] = 'SET_EMOJI'
        current_emojis = context.application.bot_data.get('reaction_emojis', ["👍"])
        emojis_display = ", ".join(current_emojis)
        
        await update.message.reply_text(
            f"Mevcut Emojiler: {emojis_display} ({len(current_emojis)} adet)\n"
            "Lütfen otomatik olarak atılacak emojileri virgülle ayırarak girin (Örn: ❤️, 🔥, 🎉).",
            parse_mode='Markdown'
        )
        
    elif text == "⚙️ Ayarları Göster":
        current_id = context.application.bot_data.get('target_channel_id', 'AYARLANMADI')
        current_emojis = context.application.bot_data.get('reaction_emojis', ["👍"])
        emojis_display = ", ".join(current_emojis)
        
        message = (
            "⚙️ Mevcut Ayarlar\n"
            f"Kanala Otomatik Tepki: {'AÇIK' if current_id else 'KAPALI (ID ayarlanmadı)'}\n"
            f"Aktif Kanal ID: {current_id}\n"
            f"Otomatik Beğeni Emojileri ({len(current_emojis)} adet): {emojis_display}"
        )
        await update.message.reply_text(message, parse_mode='Markdown')
        
    else:
        # Ne bir menü tuşu ne de beklenen bir girdi
        await update.message.reply_text("Anlaşılmayan Komut/Giriş. Lütfen Yönetici Paneli'nden bir işlem seçin veya /panel yazın.")


# --- 3. OTOMATİK TEPKİ İŞLEYİCİSİ ---

async def auto_react(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Belirlenen kanala gelen her yeni mesaja otomatik olarak tepki ekler."""
    
    # Ayarlanan ID ve Emojileri global verilerden al
    channel_id_from_settings = context.application.bot_data.get('target_channel_id')
    reaction_emojis = context.application.bot_data.get('reaction_emojis')
    
    if not update.channel_post:
        return # Sadece kanal gönderilerini işle

    chat_id_from_update = str(update.effective_chat.id)
    
    # Ayarlanan kanal ID'si ile gelen kanal ID'si eşleşiyor ve emoji listesi ayarlıysa devam et
    if chat_id_from_update == str(channel_id_from_settings) and reaction_emojis:
        try:
            message_id = update.channel_post.message_id
            
            # Emoji listesini Telegram'ın ReactionTypeEmoji formatına dönüştür
            reaction_types = [telegram.ReactionTypeEmoji(emoji) for emoji in reaction_emojis]
            
            # Tüm tepkileri tek bir API çağrısı ile ekle
            await context.bot.set_message_reaction(
                chat_id=chat_id_from_update,
                message_id=message_id,
                reaction=reaction_types
            )
            logging.info(f"Kanal {chat_id_from_update} içindeki {message_id} ID'li gönderiye {len(reaction_emojis)} adet tepki eklendi.")
            
        except Exception as e:
            # Hata oluşursa admin'e bilgilendirme gönder
            error_msg = (
                "❌ OTOMATİK TEPKİ HATASI\n\n"
                f"Kanal: {chat_id_from_update}\n"
                f"Hata: Tepki eklenemedi. Botun ilgili kanalda YÖNETİCİ olduğundan ve mesajlara tepki atma izninin bulunduğundan emin olun."
            )
            logging.error(f"Auto-react hatası: {e}")
            await context.bot.send_message(ADMIN_USER_ID, error_msg, parse_mode='Markdown')

# --- 4. BOT BAŞLATMA FONKSİYONU ---

def main() -> None:
    """Botu başlatır ve işleyicileri ayarlar."""
    application = Application.builder().token(BOT_TOKEN).build()

    # Global ayarların başlangıç değerlerini bot_data'da tutuyoruz
    application.bot_data['target_channel_id'] = None
    application.bot_data['reaction_emojis'] = ["👍"] # Varsayılan olarak 1 adet emoji
    
    # Komut işleyicileri
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("panel", admin_panel_command))

    # YENİ GÖNDERİ İŞLEYİCİSİ
    application.add_handler(MessageHandler(filters.ChatType.CHANNEL & filters.ALL, auto_react))

    # Mesaj işleyicisi (admin panelindeki tuşlar ve girdi için)
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Botu başlat
    print("Bot başlatılıyor ve dinleniyor...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()