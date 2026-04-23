from telegram import InlineKeyboardMarkup, InlineKeyboardButton

keyboard = [
    [InlineKeyboardButton("Menu", callback_data="menu")],
]
menu_reply_markup = InlineKeyboardMarkup(keyboard)
