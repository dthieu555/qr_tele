import os

from telegram import InlineKeyboardButton, Update, InlineKeyboardMarkup
from telegram.ext import (
    Updater,
    CallbackContext,
    CommandHandler,
)

from env import load_env
from services import qr_code as qr_services
from services.qr_db import init_db

load_env(".env")


def start(update: Update, context: CallbackContext):
    keyboard = [
        [InlineKeyboardButton("QR Code", callback_data="menu")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    update.message.reply_text("Menu",reply_markup=reply_markup)


def main():
    init_db()

    updater = Updater(os.getenv("TELEGRAM_BOT_TOKEN"), use_context=True)
    dp = updater.dispatcher

    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(qr_services.get_conversation_handler())

    updater.bot.set_my_commands([("start", "Mở menu")])

    updater.start_polling()
    updater.idle()


if __name__ == "__main__":
    main()
