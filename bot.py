# bot.py - ربات تلگرام برای دریافت اطلاعات فرم

import json
import logging
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton, WebAppInfo
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# تنظیم لاگینگ برای رفع اشکال
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# 🔑 توکن ربات را در اینجا قرار بده (از BotFather دریافت کرده‌ای)
BOT_TOKEN = "8837001467:AAGwyVUlpXSsP8G_kjf9kC2PQnm05yZCG6g"

# آدرس مینی‌اپ (بعداً که روی هاست آپلود کردی، اینجا قرار می‌دهی)
WEB_APP_URL = "https://poorya921-oss.github.io/fluency-form/"  # بعداً تغییرش بده

# ============================================
# دستور /start
# ============================================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """ارسال دکمه برای باز کردن مینی‌اپ"""
    user = update.effective_user
    welcome_text = f"""
سلام {user.first_name} عزیز! 👋

به دوره ثبت‌نام زبان خوش آمدی.

برای ثبت‌نام، روی دکمه زیر کلیک کن و فرم را تکمیل کن.
"""
    
    # ساخت دکمه با WebApp
    keyboard = [
        [KeyboardButton("📝 فرم ثبت‌نام", web_app=WebAppInfo(url=WEB_APP_URL))]
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    
    await update.message.reply_text(welcome_text, reply_markup=reply_markup)


# ============================================
# دریافت داده‌های Web App
# ============================================
async def handle_web_app_data(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """پردازش داده‌های ارسال‌شده از مینی‌اپ"""
    
    # دریافت داده از Web App
    web_app_data = update.message.web_app_data
    if not web_app_data:
        await update.message.reply_text("❌ داده‌ای دریافت نشد!")
        return
    
    try:
        # تبدیل داده JSON به دیکشنری
        data = json.loads(web_app_data.data)
        
        # =========================================
        # نمایش اطلاعات در چت ربات (برای شما)
        # =========================================
        message = f"""
✅ **ثبت‌نام جدید**

👤 **نام و نام خانوادگی:** {data.get('name', 'نامشخص')}
📧 **ایمیل:** {data.get('email', 'وارد نشده')}
📱 **شماره تماس:** {data.get('phone', 'وارد نشده')}
🎯 **هدف از یادگیری:** {data.get('goal', 'نامشخص')}
📊 **سطح زبان:** {data.get('level', 'نامشخص')}
📝 **توضیحات:** {data.get('message', 'ندارد')}

👤 **اطلاعات کاربر تلگرام:**
└─ شناسه: {data.get('user', {}).get('id', 'نامشخص')}
└─ یوزرنیم: @{data.get('user', {}).get('username', 'ندارد')}
└─ نام: {data.get('user', {}).get('first_name', 'ندارد')}
"""
        
        # ارسال اطلاعات به چت (برای شما)
        await update.message.reply_text(message, parse_mode='Markdown')
        
        # =========================================
        # (اختیاری) ارسال پیام تایید به کاربر
        # =========================================
        await update.message.reply_text(
            "✅ ثبت‌نام شما با موفقیت انجام شد!\n"
            "به زودی با شما تماس می‌گیریم. 🙏"
        )
        
        # =========================================
        # (اختیاری) ذخیره اطلاعات در فایل JSON
        # =========================================
        # می‌توانی اطلاعات را در یک فایل ذخیره کنی
        # با open('registrations.json', 'a', encoding='utf-8') as f:
        #     json.dump(data, f, ensure_ascii=False)
        #     f.write('\n')
        
    except json.JSONDecodeError:
        await update.message.reply_text("❌ خطا در پردازش داده‌ها! فرمت اطلاعات صحیح نیست.")
        logger.error(f"خطا در JSON: {web_app_data.data}")
    except Exception as e:
        await update.message.reply_text(f"❌ خطایی رخ داد: {str(e)}")
        logger.error(f"خطای کلی: {e}")


# ============================================
# راه‌اندازی ربات
# ============================================
def main():
    """تابع اصلی برای اجرای ربات"""
    
    # ساخت اپلیکیشن
    app = Application.builder().token(BOT_TOKEN).build()
    
    # اضافه کردن هندلرها
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.StatusUpdate.WEB_APP_DATA, handle_web_app_data))
    
    # شروع دریافت پیام‌ها (Polling)
    logger.info("ربات شروع به کار کرد...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()