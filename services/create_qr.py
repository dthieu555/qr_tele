from telegram import InlineKeyboardMarkup, Update, InlineKeyboardButton
from telegram.ext import (
    CallbackContext,
    ConversationHandler,
)

import qrcode
from services.qr_code import ASK_NAME, CREATE_QR, SAVE_QR
from services.qr_db import insert_qr, qr_name_exists
from io import BytesIO
from services.menu_markup import menu_reply_markup

def ask_content_handler(update: Update, context: CallbackContext, message=None):
    query = update.callback_query
    query.answer()

    keyboard = [[InlineKeyboardButton("❌ Cancel", callback_data="cancel")]]
    reply_markup = InlineKeyboardMarkup(keyboard)

    msg = query.edit_message_text(
        "Bạn đã chọn Tạo QR.\nVui lòng nhập nội dung QR Code này:",
        reply_markup=reply_markup
    )
    context.user_data["last_cancel_message"] = msg

    return CREATE_QR


def create_qr_handler(update: Update, context: CallbackContext, message=None):
    content = update.message.text.strip()
    context.user_data["last_qr_content"] = content

    cancel_msg = context.user_data.get("last_cancel_message")
    context.bot.edit_message_reply_markup(
        chat_id=cancel_msg.chat.id,
        message_id=cancel_msg.message_id,
        reply_markup=None)
    

    img = qrcode.make(content)
    bio = BytesIO()
    bio.name = f"qr.png"
    img.save(bio, 'PNG')
    bio.seek(0)


    sent = update.message.reply_photo(
        photo=bio,
        caption=f"🔹Đã tạo QR Code\nNội dung: {content}",
    )
    context.user_data["last_qr_message"] = sent

    keyboard = [
        [InlineKeyboardButton("✅ Có", callback_data="yes")],
        [InlineKeyboardButton("❌ Không", callback_data="no")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    update.message.reply_text(
        f"Bạn có muốn lưu QR Code này lại không?\n",
        reply_markup=reply_markup,
        parse_mode="Markdown"
    )

    return ASK_NAME


def ask_qr_name_handler(update: Update, context: CallbackContext, message=None):
    query = update.callback_query
    query.answer()

    if query.data == "no":
        query.edit_message_text("Bạn đã chọn không lưu QR Code.")
        return ConversationHandler.END

    if query.data == "yes":
        keyboard = [
            [InlineKeyboardButton("❌ Cancel", callback_data="cancel")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        msg = query.edit_message_text(
            f"Vui lòng nhập tên QR Code:\n",
            reply_markup=reply_markup,
            parse_mode="Markdown"
        )
        context.user_data["last_cancel_message"] = msg

        return SAVE_QR


def save_qr_handler(update: Update, context: CallbackContext, message=None):
    user_id = str(update.message.from_user.id)
    qr_name = update.message.text.strip()

    if qr_name_exists(user_id, qr_name):
        update.message.reply_text("⚠️ Tên QR này đã tồn tại.\nVui lòng nhập tên khác.")
        return SAVE_QR

    # --- lấy dữ liệu ---
    qr_content = context.user_data.get("last_qr_content", "")
    sent = context.user_data.get("last_qr_message")

    if not sent:
        update.message.reply_text("❌ Lỗi: không tìm thấy QR message.")
        return ConversationHandler.END

    # --- lưu vào DB ---
    try:
        insert_qr(
            user_id=user_id,
            name=qr_name,
            content=qr_content,
            message_id=sent.message_id,
        )
    except Exception as e:
        update.message.reply_text(f"❌ Lỗi khi lưu QR: {e}")
        return ConversationHandler.END

    # --- trả về menu ---
    update.message.reply_text(
        f"✅ Đã lưu QR Code với tên '{qr_name}'.", reply_markup=menu_reply_markup
    )

    return ConversationHandler.END
