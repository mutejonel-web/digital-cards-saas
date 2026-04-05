import os
from dotenv import load_dotenv
from app.telegram_bot import create_bot
from app.database import init_db

load_dotenv()

def main():
    """Run the Telegram bot"""
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    
    if not token:
        raise ValueError("TELEGRAM_BOT_TOKEN not set in .env file")
    
    print("Initializing database...")
    init_db()
    
    print("Starting Telegram bot...")
    print("Bot is running! Press Ctrl+C to stop.")
    
    bot = create_bot(token)
    bot.run()

if __name__ == "__main__":
    main()
