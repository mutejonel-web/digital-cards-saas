import logging
import asyncio
from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import (
    Application, CommandHandler, MessageHandler, filters,
    ConversationHandler, ContextTypes
)
from sqlalchemy.orm import Session
from app.config import settings
from app.database import SessionLocal
from app.models import Card, UserSession
from app.validators import (
    validate_name, validate_email, validate_phone, validate_url, validate_job_title
)
from app.utils import generate_username

# Logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Conversation states
NAME, TITLE, PHONE, EMAIL, WEBSITE, PHOTO, PAYMENT = range(7)

class CardBot:
    def __init__(self, token: str):
        self.token = token
        self.application = Application.builder().token(token).build()
        self.setup_handlers()
    
    def setup_handlers(self):
        """Setup conversation handler"""
        conv_handler = ConversationHandler(
            entry_points=[CommandHandler("start", self.start)],
            states={
                NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, self.get_name)],
                TITLE: [MessageHandler(filters.TEXT & ~filters.COMMAND, self.get_title)],
                PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND, self.get_phone)],
                EMAIL: [MessageHandler(filters.TEXT & ~filters.COMMAND, self.get_email)],
                WEBSITE: [MessageHandler(filters.TEXT & ~filters.COMMAND, self.get_website)],
                PHOTO: [MessageHandler(filters.PHOTO, self.get_photo)],
                PAYMENT: [MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_payment)],
            },
            fallbacks=[CommandHandler("cancel", self.cancel)],
        )
        
        self.application.add_handler(conv_handler)
        self.application.add_handler(CommandHandler("mycard", self.my_card))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("edit", self.edit_card))
    
    async def safe_reply(self, update: Update, text: str, reply_markup=None, max_retries: int = 3) -> bool:
        """Send reply with automatic retry on connection failure"""
        import asyncio
        for attempt in range(max_retries):
            try:
                await update.message.reply_text(text, reply_markup=reply_markup)
                return True
            except Exception as e:
                if attempt < max_retries - 1:
                    wait_time = 2 ** attempt  # Exponential backoff: 1s, 2s, 4s
                    logger.warning(f"Reply failed (attempt {attempt + 1}/{max_retries}), retrying in {wait_time}s: {e}")
                    await asyncio.sleep(wait_time)
                else:
                    logger.error(f"Reply failed after {max_retries} attempts: {e}")
                    return False
        return False
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Start conversation"""
        user_id = str(update.effective_user.id)
        db = SessionLocal()
        
        try:
            # Check if user already has a card
            existing_card = db.query(Card).filter(Card.telegram_user_id == user_id).first()
            if existing_card:
                keyboard = [
                    ['View My Card', 'Edit Card'],
                    ['Create New Card', 'Help']
                ]
                reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True)
                await self.safe_reply(update,
                    f"Welcome back! You already have a card at:\n\n"
                    f"{settings.API_BASE_URL}/card/{existing_card.username}",
                    reply_markup=reply_markup
                )
                return ConversationHandler.END
            
            # Delete existing session if any, then create new one
            existing_session = db.query(UserSession).filter(UserSession.telegram_user_id == user_id).first()
            if existing_session:
                db.delete(existing_session)
                db.commit()
            
            # Create new session
            user_session = UserSession(telegram_user_id=user_id, current_step="name", temp_data="{}")
            db.add(user_session)
            db.commit()
            
            message = (
                "👋 Welcome to Digital Cards SaaS!\n\n"
                "I'll help you create a stunning digital business card in just a few steps.\n\n"
                "Let's start! Please enter your full name:"
            )
            await self.safe_reply(update, message)
            return NAME
        except Exception as e:
            logger.error(f"Error in start: {e}")
            await self.safe_reply(update, "⚠️ An error occurred. Please try /start again.")
            return ConversationHandler.END
        finally:
            db.close()
    
    async def get_name(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Get user's name"""
        try:
            name = update.message.text.strip()
            is_valid, error = validate_name(name)
            
            if not is_valid:
                await self.safe_reply(update, f"❌ {error}\n\nPlease enter a valid name:")
                return NAME
            
            context.user_data['full_name'] = name
            await self.safe_reply(update, f"Great! 👍 Now, what's your job title?\n\n(e.g., Software Engineer, Product Manager, Designer)")
            return TITLE
        except Exception as e:
            logger.error(f"Error in get_name: {e}")
            await self.safe_reply(update, "⚠️ Connection issue. Please try again.")
            return NAME
    
    async def get_title(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Get user's job title"""
        try:
            title = update.message.text.strip()
            is_valid, error = validate_job_title(title)
            
            if not is_valid:
                await self.safe_reply(update, f"❌ {error}\n\nPlease enter a valid job title:")
                return TITLE
            
            context.user_data['job_title'] = title
            await self.safe_reply(update, "Perfect! 💼 Now enter your phone number:\n\n(e.g., +1234567890 or 123-456-7890)")
            return PHONE
        except Exception as e:
            logger.error(f"Error in get_title: {e}")
            await self.safe_reply(update, "⚠️ Connection issue. Please try again.")
            return TITLE
    
    async def get_phone(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Get user's phone"""
        try:
            phone = update.message.text.strip()
            is_valid, error = validate_phone(phone)
            
            if not is_valid:
                await self.safe_reply(update, f"❌ {error}\n\nPlease enter a valid phone number:")
                return PHONE
            
            context.user_data['phone'] = phone
            await self.safe_reply(update, "Excellent! 📱 Now enter your email address:\n\n(e.g., yourname@example.com)")
            return EMAIL
        except Exception as e:
            logger.error(f"Error in get_phone: {e}")
            await self.safe_reply(update, "⚠️ Connection issue. Please try again.")
            return PHONE
    
    async def get_email(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Get user's email"""
        try:
            email = update.message.text.strip()
            is_valid, error = validate_email(email)
            
            if not is_valid:
                await self.safe_reply(update, f"❌ {error}\n\nPlease enter a valid email:")
                return EMAIL
            
            context.user_data['email'] = email
            await self.safe_reply(update,
                "Great! ✏️ Now enter your website (optional):\n\n"
                "Type 'skip' to skip this step, or enter your URL (e.g., https://yourwebsite.com)"
            )
            return WEBSITE
        except Exception as e:
            logger.error(f"Error in get_email: {e}")
            await self.safe_reply(update, "⚠️ Connection issue. Please try again.")
            return EMAIL
    
    async def get_website(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Get user's website"""
        try:
            website = update.message.text.strip()
            
            if website.lower() != 'skip':
                is_valid, error = validate_url(website)
                if not is_valid:
                    await self.safe_reply(update, f"❌ {error}\n\nPlease try again or type 'skip':")
                    return WEBSITE
                context.user_data['website'] = website
            else:
                context.user_data['website'] = None
            
            await self.safe_reply(update,
                "Perfect! 📸 Now please upload your profile photo:\n\n"
                "This will be displayed on your digital card."
            )
            return PHOTO
        except Exception as e:
            logger.error(f"Error in get_website: {e}")
            await self.safe_reply(update, "⚠️ Connection issue. Please try again.")
            return WEBSITE
    
    async def get_photo(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Get user's profile photo"""
        try:
            photo_file = await update.message.photo[-1].get_file()
            context.user_data['photo_file'] = photo_file
            
            # Check for payment requirement
            if settings.PAYMENT_ENABLED:
                keyboard = [['Pay $2.99', 'Skip Payment']]
                reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True)
                await self.safe_reply(update,
                    "Your card is ready! 🎉\n\n"
                    "Would you like to enable premium features (QR code, analytics)?\n"
                    "Just $2.99 one-time",
                    reply_markup=reply_markup
                )
                return PAYMENT
            else:
                return await self.complete_card_creation(update, context)
        except Exception as e:
            logger.error(f"Error in get_photo: {e}")
            await self.safe_reply(update, "⚠️ Connection issue or invalid photo. Please try again.")
            return PHOTO
    
    async def handle_payment(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Handle payment"""
        try:
            choice = update.message.text.strip()
            
            if choice == "Pay $2.99":
                context.user_data['payment_status'] = "completed"
                await self.safe_reply(update, "✅ Payment successful! (Mock payment)\n\nCreating your card...")
            else:
                context.user_data['payment_status'] = "free"
                await self.safe_reply(update, "No problem! Creating your free card...")
            
            return await self.complete_card_creation(update, context)
        except Exception as e:
            logger.error(f"Error in handle_payment: {e}")
            await self.safe_reply(update, "⚠️ Connection issue. Please try again.")
            return PAYMENT
    
    async def complete_card_creation(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Complete card creation"""
        user_id = str(update.effective_user.id)
        db = SessionLocal()
        
        try:
            # Generate username and QR code
            username = generate_username(context.user_data['full_name'])
            
            # Save card to database
            card = Card(
                telegram_user_id=user_id,
                username=username,
                full_name=context.user_data['full_name'],
                job_title=context.user_data['job_title'],
                phone=context.user_data['phone'],
                email=context.user_data['email'],
                website=context.user_data.get('website'),
                payment_status=context.user_data.get('payment_status', 'free')
            )
            
            db.add(card)
            db.commit()
            
            # Clean up session
            user_session = db.query(UserSession).filter(UserSession.telegram_user_id == user_id).first()
            if user_session:
                db.delete(user_session)
                db.commit()
            
            card_url = f"{settings.API_BASE_URL}/card/{username}"
            
            message = (
                f"🎉 Your digital card is ready!\n\n"
                f"📍 Visit your card:\n{card_url}\n\n"
                f"💡 Share this link with anyone to show your professional profile!\n\n"
                f"Commands:\n"
                f"/mycard - View your card\n"
                f"/edit - Edit your card\n"
                f"/help - Show help"
            )
            
            keyboard = [
                ['View My Card'],
                ['Share with WhatsApp', 'Copy Link'],
                ['Edit Card', 'Help']
            ]
            reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True)
            await self.safe_reply(update, message, reply_markup=reply_markup)
            
            return ConversationHandler.END
        except Exception as e:
            logger.error(f"Error creating card: {e}")
            await self.safe_reply(update, "Error creating card. Please try again later.")
            return ConversationHandler.END
        finally:
            db.close()
    
    async def my_card(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Show user's card"""
        user_id = str(update.effective_user.id)
        db = SessionLocal()
        
        try:
            card = db.query(Card).filter(Card.telegram_user_id == user_id).first()
            if card:
                card_url = f"{settings.API_BASE_URL}/card/{card.username}"
                await self.safe_reply(update,
                    f"Your digital card:\n{card_url}\n\n"
                    f"Views: {card.visit_count}"
                )
            else:
                await self.safe_reply(update,
                    "You don't have a card yet. Use /start to create one!"
                )
        finally:
            db.close()
    
    async def edit_card(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Edit card (simplified)"""
        user_id = str(update.effective_user.id)
        db = SessionLocal()
        
        try:
            card = db.query(Card).filter(Card.telegram_user_id == user_id).first()
            if card:
                await self.safe_reply(update,
                    f"Under construction! For now, you can:\n"
                    f"1. Create a new card with /start\n"
                    f"2. Email us for manual edits"
                )
            else:
                await self.safe_reply(update,
                    "You don't have a card yet. Use /start to create one!"
                )
        finally:
            db.close()
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Show help"""
        help_text = """
🤖 Digital Cards Bot Help

Commands:
/start - Create a new digital card
/mycard - View your card
/edit - Edit your card (coming soon)
/help - Show this help message
/cancel - Cancel current operation

Features:
✅ Create professional digital business cards
✅ Share via unique URL
✅ Download as vCard
✅ QR code generation (premium)
✅ Analytics & visit tracking (premium)

Questions? Contact us!
        """
        await self.safe_reply(update, help_text)
    
    async def cancel(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Cancel conversation"""
        user_id = str(update.effective_user.id)
        db = SessionLocal()
        
        try:
            user_session = db.query(UserSession).filter(UserSession.telegram_user_id == user_id).first()
            if user_session:
                db.delete(user_session)
                db.commit()
        finally:
            db.close()
        
        await self.safe_reply(update, "❌ Cancelled. Use /start to begin again.", reply_markup=ReplyKeyboardRemove())
        return ConversationHandler.END
    
    def run(self):
        """Run the bot"""
        self.application.run_polling()
    
    async def run_async(self):
        """Run bot asynchronously"""
        async with self.application:
            await self.application.start()
            await self.application.updater.start_polling()
            await self.application.updater.stop()
            await self.application.stop()

def create_bot(token: str) -> CardBot:
    """Factory function to create bot"""
    return CardBot(token)
