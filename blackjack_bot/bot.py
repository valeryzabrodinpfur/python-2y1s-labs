import logging
import os
from telegram.ext import Application, CommandHandler, ConversationHandler, CallbackQueryHandler
from config import Config
from handlers.commands import start, help_command, stats
from handlers.game import start_game, place_bet, game_action, play_again, cancel, BETTING, PLAYING

# Setup logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

def main():
    # Validate config
    Config.validate()
    
    # Create application
    application = Application.builder().token(Config.BOT_TOKEN).build()
    
    # Setup conversation handler
    game_handler = ConversationHandler(
        entry_points=[
            CommandHandler('play', start_game),
            CallbackQueryHandler(play_again, pattern='^play_again$')
        ],
        states={
            BETTING: [
                CallbackQueryHandler(place_bet, pattern='^bet_')
            ],
            PLAYING: [
                CallbackQueryHandler(game_action, pattern='^(hit|stand)$')
            ]
        },
        fallbacks=[CommandHandler('cancel', cancel)],
        per_message=False
    )
    
    # Register handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("stats", stats))
    application.add_handler(game_handler)
    
    # Add separate handler for stats button in game over screen if it's not handled by conversation
    # (Since play_again returns END, the conversation is over, so we need a global handler for stats button if it persists)
    # Actually, play_again handler above only handles 'play_again' pattern. 
    # We need a handler for 'stats' callback outside conversation.
    application.add_handler(CallbackQueryHandler(play_again, pattern='^stats$'))

    # Run bot
    print("Bot started...")
    application.run_polling()

if __name__ == "__main__":
    main()
