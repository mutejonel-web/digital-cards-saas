# 🚀 Quick Start Guide

Get up and running with Digital Cards SaaS in 5 minutes!

## Prerequisites
- Python 3.8+
- Telegram Bot Token (get free from [@BotFather](https://t.me/botfather))
- Git (optional)

## Installation (Windows, macOS, Linux)

### 1. Clone or Download the Project
```bash
# Option A: Clone from GitHub
git clone https://github.com/yourusername/digital-cards-saas.git
cd digital-cards-saas

# Option B: Extract ZIP (if downloaded as ZIP)
cd digital-cards-saas
```

### 2. Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Get Telegram Bot Token

1. Open Telegram and search for **@BotFather**
2. Send the command: `/newbot`
3. Follow the prompts:
   - Choose a name for your bot (e.g., "Digital Cards Bot")
   - Choose a username (must end with "bot", e.g., "digital_cards_bot")
4. Copy the token provided

### 5. Configure Environment
```bash
# Windows/macOS/Linux
# Edit .env file and add your token:

TELEGRAM_BOT_TOKEN=your_token_here_from_botfather
API_BASE_URL=http://localhost:8000
```

### 6. Run the Application

**Terminal 1 - Start API Server:**
```bash
python run_server.py
```

You should see:
```
Initializing database...
Starting server on 0.0.0.0:8000
```

**Terminal 2 - Start Telegram Bot:**
```bash
python run_bot.py
```

You should see:
```
Initializing database...
Starting Telegram bot...
Bot is running! Press Ctrl+C to stop.
```

## 🎯 Test It Out!

### Test the Bot
1. Open Telegram
2. Search for your bot username (e.g., "@digital_cards_bot")
3. Send `/start`
4. Follow the prompts:
   - Enter your name
   - Enter your job title
   - Enter your phone
   - Enter your email
   - Enter your website (or type "skip")
   - Upload a profile photo (any image)

Once complete, you'll get a link like:
```
http://localhost:8000/card/yourname1234
```

### Test the API
```bash
# Option 1: Using curl
curl -X POST http://localhost:8000/api/cards \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "John Doe",
    "job_title": "Software Engineer",
    "phone": "+1234567890",
    "email": "john@example.com",
    "website": "https://example.com"
  }'

# Option 2: Visit API docs
# Open browser: http://localhost:8000/docs
# Use the Swagger UI to test endpoints
```

### View Your Card
1. Copy the card URL from bot response
2. Paste in browser: `http://localhost:8000/card/yourname1234`
3. You should see your beautiful digital card!

## 📁 File Structure
```
digital-cards-saas/
├── app/                    # Main application
│   ├── main.py            # FastAPI server
│   ├── telegram_bot.py     # Telegram bot logic
│   ├── models.py          # Database models
│   ├── validators.py      # Input validation
│   └── utils.py           # Helper functions
├── run_server.py          # Start API
├── run_bot.py             # Start bot
├── .env                   # Your configuration
├── requirements.txt       # Dependencies
└── README.md              # Full documentation
```

## 🔧 Development Commands

```bash
# Format code
pip install black
black app/

# Run linting
pip install flake8
flake8 app/

# View database
# Database is auto-created at: ./cards.db
# To inspect: pip install sqlite-web
sqlite_web cards.db

# View logs
# Check terminal output for detailed logging
```

## 🌍 API Endpoints Cheat Sheet

```bash
# Health check
curl http://localhost:8000/health

# Create card
curl -X POST http://localhost:8000/api/cards \
  -H "Content-Type: application/json" \
  -d '{"full_name":"John","job_title":"Dev","phone":"+1234567890","email":"john@test.com"}'

# View card (HTML)
curl http://localhost:8000/card/{username}

# Get card data (JSON)
curl http://localhost:8000/api/cards/{username}

# Download vCard
curl http://localhost:8000/card/{username}/download

# View QR code
curl http://localhost:8000/card/{username}/qr

# Admin: List all cards
curl http://localhost:8000/admin/cards

# Admin: Analytics
curl http://localhost:8000/admin/analytics
```

## 🐛 Troubleshooting

### Bot doesn't respond
```bash
# Check your token is correct in .env
# Restart bot: Ctrl+C then python run_bot.py
# Check no other bot is using same token
```

### Can't access API
```bash
# Check server is running (Terminal 1)
# Visit: http://localhost:8000/health
# Should return: {"status":"healthy"}
```

### Database errors
```bash
# Delete old database and restart:
rm cards.db
python run_server.py
```

### Images not uploading
```bash
# Check uploads folder exists:
mkdir uploads

# Check folder permissions
# Ensure the app can write to uploads/
```

## 📱 Share Your Card

Once you have a card URL:

1. **Copy Link**
   - Copy: `http://localhost:8000/card/yourname1234`
   - Share anywhere!

2. **WhatsApp**
   - Button on card automatically generates WhatsApp link
   - Click: "💬 WhatsApp"

3. **QR Code**
   - Scan the QR code on card
   - Opens card page

4. **vCard Download**
   - Click: "📥 Download vCard"
   - Import to phone contacts!

## 🚀 Next Steps

1. **Deploy to production**
   - See `DEPLOYMENT.md` for step-by-step guide
   - Render.com recommended (free tier available)

2. **Customize**
   - Edit card design in `app/main.py` (render_card_html function)
   - Modify colors, fonts, layout

3. **Add payment** (optional)
   - Set `PAYMENT_ENABLED=true` in .env
   - Integrate real payment provider

4. **Enable analytics dashboard**
   - Visit `/admin/analytics`
   - See views, downloads, QR scans

## 💡 Pro Tips

- **Unique usernames**: Bot auto-generates unique names with random suffix
- **Profile photos**: Automatically resized and optimized
- **QR codes**: Generated automatically, shareable
- **vCard format**: Standard format, works with all phone contact apps
- **WhatsApp links**: Auto-generated from phone number
- **Analytics**: Every view, download, and QR scan is tracked!

## 🆘 Need Help?

1. **Check files:**
   - `README.md` - Full documentation
   - `ARCHITECTURE.md` - System design
   - `DEPLOYMENT.md` - Deployment guide

2. **Check API docs:**
   - Visit: http://localhost:8000/docs
   - Interactive API documentation (Swagger UI)

3. **Check logs:**
   - Look at terminal output
   - Enable DEBUG=true in .env for more details

## 🎉 You're Ready!

You now have a fully functional digital business card system!

Next: Read `README.md` for full features and `DEPLOYMENT.md` for production setup.

Happy building! 🚀
