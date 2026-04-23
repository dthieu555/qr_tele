from telegram import InlineKeyboardMarkup, Update, InlineKeyboardButton
from telegram.ext import (
    CallbackContext,
    ConversationHandler,
    CallbackQueryHandler,
    CommandHandler,
    MessageHandler,
    Filters,
)

ASK_NAME, CREATE_QR, SAVE_QR, VIEW_QR, RENAME_QR = range(5)

import telegram_ui_handlers
from services.create_qr import create_qr_handler, ask_qr_name_handler, ask_content_handler, save_qr_handler
from services.view_qr import send_selected_qr, view_qr_handler
from services.qr_db import get_qr_by_user, rename_qr, qr_name_exists
from services.menu_markup import menu_reply_markup

def get_qr_menu(update: Update, context: CallbackContext):
    menu_keyboard = [
        InlineKeyboardButton("Create QR", callback_data="create_qr"),
        InlineKeyboardButton("View QR", callback_data="view_qr"),
    ]

    return menu_keyboard

def menu_handler(update: Update, context: CallbackContext, message=None):
    query = update.callback_query
    query.answer()

    query.data = "menu"

    keyboard = [
        get_qr_menu(update, context),
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    query.edit_message_text("Menu:", reply_markup=reply_markup)


def rename_qr_handler(update: Update, context: CallbackContext):
    new_name = update.message.text.strip()
    user_id = str(update.message.chat.id)

    index = context.user_data.get("rename_index")

    chat_qr = get_qr_by_user(user_id)
    item = chat_qr[index]

    # check trùng
    if qr_name_exists(user_id, new_name):
        update.message.reply_text("⚠️ Tên đã tồn tại. Vui lòng nhập lại tên mới:")
        return RENAME_QR

    rename_qr(user_id, item["name"], new_name)

    update.message.reply_text(
        f"✅ Đã đổi tên thành '{new_name}'", reply_markup=menu_reply_markup
    )

    return ConversationHandler.END


def cancel_handler(update: Update, context: CallbackContext, message=None):
    query = update.callback_query
    query.answer()

    query.edit_message_text("Đã hủy bỏ thao tác.")
    return ConversationHandler.END


def get_conversation_handler():
    callback_query_handler = telegram_ui_handlers.CallbackQueryHandler()
    callback_query_handler.add("menu", menu_handler)
    callback_query_handler.add("create_qr", ask_content_handler)
    callback_query_handler.add("yes", ask_qr_name_handler)
    callback_query_handler.add("no", ask_qr_name_handler)
    callback_query_handler.add("view_qr", view_qr_handler)
    callback_query_handler.add("cancel", cancel_handler)
    callback_query_handler.add("rename_qr", rename_qr_handler)

    conv_handler = ConversationHandler(
        entry_points=[
            CallbackQueryHandler(callback_query_handler, pattern="^menu|^view_qr|^create_qr$"),
        ],
        states={
            CREATE_QR: [
                MessageHandler(Filters.text, create_qr_handler),
                CallbackQueryHandler(callback_query_handler),
            ],
            ASK_NAME: [
                MessageHandler(Filters.text, ask_qr_name_handler),
                CallbackQueryHandler(callback_query_handler),
            ],
            SAVE_QR: [
                MessageHandler(Filters.text, save_qr_handler),
                CallbackQueryHandler(callback_query_handler),
            ],
            VIEW_QR: [
                CallbackQueryHandler(send_selected_qr),
                CallbackQueryHandler(callback_query_handler),
            ],
            RENAME_QR: [
                MessageHandler(Filters.text, rename_qr_handler),
                CallbackQueryHandler(callback_query_handler),
            ],
        },
        fallbacks=[CommandHandler("cancel", cancel_handler)],
    )

    return conv_handler
