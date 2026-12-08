import os
import logging
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

logging.basicConfig(
    format="%(asctime)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "سلام! به سامانه هوشمند قوانین و مقررات ایران خوش آمدید.\n\n"
        "یکی از گزینه‌ها را انتخاب کنید:\n"
        "📚 قوانین و مقررات\n"
        "⚖️ پرسش حقوقی\n"
        "📩 ارتباط با مدیر\n"
        "راهنما: /help"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "پرسش خود را به صورت پیام متنی ارسال کنید.\n"
        "برای ارتباط با مدیر از دستور /contact استفاده کنید."
    )

async def contact(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "پیام خود را بنویسید تا برای مدیر ارسال شود."
    )
    context.user_data["waiting_for_admin"] = True

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message
    if not message:
        return

    if context.user_data.get("waiting_for_admin"):
        if ADMIN_ID:
            user = message.from_user
            await context.bot.send_message(
                chat_id=ADMIN_ID,
                text=f"پیام جدید از {user.full_name} (@{user.username}):\n"
                     f"{message.text or '[پیام غیرمتنی]'}"
            )
            await message.reply_text("پیام شما برای مدیر ارسال شد.")
        else:
            await message.reply_text(
                "بخش ارتباط با مدیر هنوز راه‌اندازی نشده است."
            )
        context.user_data["waiting_for_admin"] = False
        return

    await message.reply_text(
        "پرسش شما دریافت شد. بخش پاسخ‌گویی هوشمند و بانک قوانین "
        "در مرحله بعدی به سامانه متصل می‌شود."
    )

async def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN تنظیم نشده است.")

    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("contact", contact))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
    )
    await app.initialize()
    await app.start()
    await app.updater.start_polling()
    await app.updater.idle()

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
