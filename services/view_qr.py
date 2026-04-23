from telegram import InlineKeyboardMarkup, Update, InlineKeyboardButton
from telegram.ext import (
    CallbackContext,
    ConversationHandler,
)


from services.qr_code import VIEW_QR, RENAME_QR
from services.qr_db import get_qr_by_user, delete_qr
from services.menu_markup import menu_reply_markup

def view_qr_handler(update: Update, context: CallbackContext, message=None):
    query = update.callback_query
    query.answer()

    chat_id_str = str(query.message.chat.id)
    chat_qr = get_qr_by_user(chat_id_str)

    if not chat_qr:
        query.edit_message_text("Bạn chưa tạo QR nào.")
        return ConversationHandler.END

    keyboard = []

    for i, item in enumerate(chat_qr):
        keyboard.append([InlineKeyboardButton(item["name"], callback_data=f"viewqr_{i}")])
        keyboard.append(
            [
                InlineKeyboardButton("✏️ Rename", callback_data=f"rename_{i}"),
                InlineKeyboardButton("🗑 Delete", callback_data=f"delete_{i}"),
            ]
    )

    keyboard.append([InlineKeyboardButton("❌ Cancel", callback_data="cancel")])

    query.edit_message_text(
        "Chọn QR bạn muốn xem:", reply_markup=InlineKeyboardMarkup(keyboard)
    )

    return VIEW_QR


# ------------------ SELECT QR ------------------
def send_selected_qr(update: Update, context: CallbackContext):
    query = update.callback_query
    query.answer()

    # ---- cancel ----
    if query.data == "cancel":
        query.edit_message_text("Đã hủy.")
        return ConversationHandler.END

    chat_id = query.message.chat.id
    chat_id_str = str(chat_id)

    # ---- rename ----
    if query.data.startswith("rename_"):
        index = int(query.data.split("_")[1])
        context.user_data["rename_index"] = index

        query.edit_message_text("Nhập tên mới:")
        return RENAME_QR

    # ---- delete ----
    if query.data.startswith("delete_"):
        index = int(query.data.split("_")[1])

        chat_qr = get_qr_by_user(chat_id_str)
        item = chat_qr[index]

        delete_qr(chat_id_str, item["name"])

        query.edit_message_text("🗑 Đã xoá QR.", reply_markup=menu_reply_markup)
        return ConversationHandler.END

    # ---- view QR ----
    if query.data.startswith("viewqr_"):
        index = int(query.data.split("_")[1])

        chat_qr = get_qr_by_user(chat_id_str)

        if index >= len(chat_qr):
            query.edit_message_text("QR không tồn tại.")
            return ConversationHandler.END

        item = chat_qr[index]

        # ---------- TRY COPY ----------
        try:
            query.message.bot.copy_message(
                chat_id=chat_id,
                from_chat_id=chat_id,  # ✅ FIX: dùng chat hiện tại
                message_id=item["message_id"],
            )

        # ---------- FALLBACK ----------
        except Exception as e:
            import qrcode
            from io import BytesIO

            try:
                img = qrcode.make(item["content"])
                bio = BytesIO()
                bio.name = "qr.png"
                img.save(bio, "PNG")
                bio.seek(0)

                query.message.reply_photo(
                    photo=bio, caption=f"🔹 {item['name']}\n{item['content']}"
                )

            except Exception as e2:
                query.message.reply_text(f"❌ Không thể gửi QR.\n{e2}")

        try:
            query.edit_message_reply_markup(reply_markup=None)
        except:
            pass

        # ---- menu ----

        query.message.reply_text("Menu", reply_markup=menu_reply_markup)

        return ConversationHandler.END
