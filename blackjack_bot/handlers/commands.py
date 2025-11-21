from telegram import Update
from telegram.ext import ContextTypes
from database import DatabaseManager

db = DatabaseManager()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    db.create_user(user.id, user.username, user.first_name)
    
    await update.message.reply_text(
        f"Welcome to Blackjack, {user.first_name}! 🃏\n\n"
        "You have 1000 chips to start.\n"
        "Use /play to start a game.\n"
        "Use /stats to see your statistics.\n"
        "Use /help for more info."
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📚 *Blackjack Rules*:\n\n"
        "• Try to get closer to 21 than the dealer without going over.\n"
        "• Face cards are 10, Ace is 1 or 11.\n"
        "• Dealer must hit on soft 17.\n\n"
        "Commands:\n"
        "/play - Start a new game\n"
        "/stats - Check your balance and record\n"
        "/start - Register/Reset",
        parse_mode='Markdown'
    )

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_data = db.get_user(update.effective_user.id)
    if not user_data:
        await update.message.reply_text("Please use /start to register first!")
        return

    await update.message.reply_text(
        f"📊 *Statistics for {user_data['first_name']}*:\n\n"
        f"💰 Balance: {user_data['balance']}\n"
        f"🎮 Games Played: {user_data['games_played']}\n"
        f"🏆 Wins: {user_data['wins']}\n"
        f"💀 Losses: {user_data['losses']}",
        parse_mode='Markdown'
    )
