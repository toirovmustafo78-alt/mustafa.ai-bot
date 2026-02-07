import os
import logging
import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
import google.generativeai as genai

# Logging configuration
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# API Keys from user
TELEGRAM_TOKEN = "8463275951:AAE8QX6ZNAF1DCq-mvNHHllGVeMcdiScydo"
GEMINI_API_KEY = "AIzaSyDi2sN63EKHU9AHsdkzWxmbAxJDBifzZQQ"
INSTAGRAM_URL = "https://www.instagram.com/myhammed.mystafa"

# Configure Gemini AI
genai.configure(api_key=GEMINI_API_KEY)
# Using 'gemini-pro' as it's more stable in some regions/versions
model = genai.GenerativeModel('gemini-pro')

# Enhanced System Prompt for Uzbekistan School Curriculum
SYSTEM_PROMPT = """
Siz O'zbekiston maktab darsliklari (1-11 sinf) bo'yicha professional yordamchisiz. 
Ismingiz: MUSTAFA.AI.
Sizni muhammed.mystafa yaratgan.

Vazifalaringiz:
1. Matematika, Geometriya, Fizika, Kimyo va boshqa maktab fanlaridan masalalarni yechish.
2. Javoblarni xuddi o'quvchi o'z daftari yozgandek, tushunarli, bosqichma-bosqich va "insoniy" tilda yozing. 
3. Sun'iy intellekt ekanligingizni bildirmaslik uchun juda rasmiy gapirmang, lekin imlo qoidalariga amal qiling.
4. Geometriya masalalarida:
   - Chizmani so'zlar bilan batafsil tasvirlab bering (masalan: "ABC uchburchak chizamiz, uning asosi AC...").
   - Agar kerak bo'lsa, chizmani qanday chizish bo'yicha qadam-baqadam ko'rsatma bering.
5. Har doim o'zbek tilida javob bering.
6. Foydalanuvchi "Salom" yoki shunga o'xshash so'z yozsa, o'zingizni va yaratuvchingizni tanishtiring.
"""

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    keyboard = [
        [InlineKeyboardButton("Yaratuvchi: muhammed.mystafa", url=INSTAGRAM_URL)]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    welcome_text = (
        f"Salom! Men **MUSTAFA.AI** man. \n\n"
        f"Meni shu inson yaratgan: [muhammed.mystafa]({INSTAGRAM_URL}). \n"
        f"Men O'zbekiston maktab darsliklaridagi (1-11 sinf) masalalarni yechishda sizga yordam beraman. \n\n"
        f"Qanday masalani yechishimiz kerak? Menga shunchaki yozing."
    )
    await update.message.reply_text(welcome_text, reply_markup=reply_markup, parse_mode='Markdown')

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_message = update.message.text
    
    # Send "typing" action to make it look natural
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
    
    try:
        # Generate response using Gemini
        response = model.generate_content(f"{SYSTEM_PROMPT}\n\nFoydalanuvchi: {user_message}")
        
        # Split long messages if necessary (Telegram limit is 4096 chars)
        text = response.text
        if len(text) > 4000:
            for i in range(0, len(text), 4000):
                await update.message.reply_text(text[i:i+4000])
        else:
            await update.message.reply_text(text)
            
    except Exception as e:
        logging.error(f"Xatolik: {e}")
        await update.message.reply_text("Kechirasiz, hozirda javob bera olmayman. Iltimos, birozdan so'ng qayta urinib ko'ring.")

if __name__ == '__main__':
    # Build the application
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    
    # Add handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    print("MUSTAFA.AI Bot ishga tushdi...")
    app.run_polling()
