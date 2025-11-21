from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler
from database import DatabaseManager
from game_logic import BlackjackGame
from keyboards import get_bet_keyboard, get_game_keyboard, get_play_again_keyboard

# States
BETTING, PLAYING = range(2)

db = DatabaseManager()

async def start_game(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user = db.get_user(user_id)
    
    if not user:
        if update.callback_query:
             await update.callback_query.message.reply_text("Please /start first!")
        else:
             await update.message.reply_text("Please /start first!")
        return ConversationHandler.END
        
    if user['balance'] <= 0:
        msg = "You are out of chips! 😱\nHere's 100 on the house."
        if update.callback_query:
            await update.callback_query.message.reply_text(msg)
        else:
            await update.message.reply_text(msg)
        db.update_balance(user_id, 100)

    text = f"Current Balance: {user['balance']}\nPlace your bet:"
    if update.callback_query:
        await update.callback_query.edit_message_text(text, reply_markup=get_bet_keyboard())
    else:
        await update.message.reply_text(text, reply_markup=get_bet_keyboard())
    return BETTING

async def place_bet(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    user = db.get_user(user_id)
    
    bet_data = query.data
    if bet_data == "bet_max":
        bet = user['balance']
    else:
        bet = int(bet_data.split('_')[1])
        
    if bet > user['balance']:
        await query.edit_message_text(f"Insufficient funds! Balance: {user['balance']}\nPlace your bet:", reply_markup=get_bet_keyboard())
        return BETTING

    # Initialize game
    game = BlackjackGame()
    game.start_game()
    
    # Store game state in context
    context.user_data['game'] = game
    context.user_data['bet'] = bet
    
    # Update DB
    db.update_balance(user_id, -bet)
    
    await query.edit_message_text(
        f"Bet accepted: {bet} 💰\n\n"
        f"Dealer's Card: {game.dealer_hand.cards[0]} [?]\n"
        f"Your Hand: {game.player_hand} ({game.player_hand.value})\n\n"
        "What would you like to do?",
        reply_markup=get_game_keyboard()
    )
    return PLAYING

async def game_action(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    action = query.data
    game: BlackjackGame = context.user_data['game']
    bet = context.user_data['bet']
    user_id = query.from_user.id
    
    if action == "hit":
        busted = game.hit()
        if busted:
            db.update_stats(user_id, 'loss', bet)
            await query.edit_message_text(
                f"💥 BUST! 💥\n\n"
                f"Dealer's Hand: {game.dealer_hand} ({game.dealer_hand.value})\n"
                f"Your Hand: {game.player_hand} ({game.player_hand.value})\n\n"
                f"You lost {bet} chips.",
                reply_markup=get_play_again_keyboard()
            )
            return ConversationHandler.END
        else:
            await query.edit_message_text(
                f"Dealer's Card: {game.dealer_hand.cards[0]} [?]\n"
                f"Your Hand: {game.player_hand} ({game.player_hand.value})\n\n"
                "What would you like to do?",
                reply_markup=get_game_keyboard()
            )
            return PLAYING
            
    elif action == "stand":
        game.dealer_play()
        result = game.get_result()
        
        p_val = game.player_hand.value
        d_val = game.dealer_hand.value
        
        msg = f"Dealer's Hand: {game.dealer_hand} ({d_val})\nYour Hand: {game.player_hand} ({p_val})\n\n"
        
        if result == "win":
            winnings = bet * 2
            db.update_balance(user_id, winnings)
            db.update_stats(user_id, 'win', bet)
            msg += f"🎉 YOU WIN! 🎉\nYou won {winnings} chips!"
        elif result == "loss":
            db.update_stats(user_id, 'loss', bet)
            msg += f"💀 YOU LOSE! 💀\nYou lost {bet} chips."
        else:
            db.update_balance(user_id, bet)
            db.update_stats(user_id, 'draw', bet)
            msg += f"🤝 PUSH! 🤝\nBet returned."
            
        await query.edit_message_text(msg, reply_markup=get_play_again_keyboard())
        return ConversationHandler.END

async def play_again(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    if query.data == "play_again":
        return await start_game(update, context) # Reuse start_game logic but need to handle update type
    
    # If stats button pressed
    if query.data == "stats":
        # We can't easily call the command handler from here with the same update object type
        # So we'll just send the stats manually or redirect
        user_data = db.get_user(query.from_user.id)
        await query.edit_message_text(
             f"📊 *Statistics for {user_data['first_name']}*:\n\n"
            f"💰 Balance: {user_data['balance']}\n"
            f"🎮 Games Played: {user_data['games_played']}\n"
            f"🏆 Wins: {user_data['wins']}\n"
            f"💀 Losses: {user_data['losses']}\n\n"
            "Use /play to start again.",
            parse_mode='Markdown'
        )
        return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Game cancelled.")
    return ConversationHandler.END
