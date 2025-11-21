from telegram import InlineKeyboardButton, InlineKeyboardMarkup

def get_bet_keyboard():
    keyboard = [
        [
            InlineKeyboardButton("10", callback_data="bet_10"),
            InlineKeyboardButton("50", callback_data="bet_50"),
            InlineKeyboardButton("100", callback_data="bet_100"),
        ],
        [
            InlineKeyboardButton("Max", callback_data="bet_max"),
        ]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_game_keyboard():
    keyboard = [
        [
            InlineKeyboardButton("Hit 👊", callback_data="hit"),
            InlineKeyboardButton("Stand ✋", callback_data="stand"),
        ]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_play_again_keyboard():
    keyboard = [
        [
            InlineKeyboardButton("Play Again 🔄", callback_data="play_again"),
            InlineKeyboardButton("Stats 📊", callback_data="stats"),
        ]
    ]
    return InlineKeyboardMarkup(keyboard)
