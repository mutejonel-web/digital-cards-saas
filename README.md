# 🎴 Digital Cards SaaS - Professional Business Cards Made Easy

A production-ready platform that allows users to create stunning digital business cards via Telegram bot, automatically generate hosted web pages, and optionally integrate mobile payments.

## ✨ Features

### Core Features
- 🤖 **Telegram Bot Integration** - User-friendly conversational flow
- 📇 **Digital Card Generation** - Beautiful, responsive card pages
- 🌐 **Web Hosting** - Unique URLs for easy sharing (e.g., `/card/john123`)
- 💳 **User Data Collection** - Name, title, phone, email, website, profile photo
- 🎨 **Modern UI** - Glassmorphism design with gradient backgrounds
- 📱 **Mobile Responsive** - Works seamlessly on all devices

### Advanced Features
- 🔗 **vCard Download** - Export as `.vcf` format
- 📊 **Analytics** - Track card views and downloads
- 💬 **WhatsApp Integration** - Direct WhatsApp links
- 🎯 **QR Code** - Auto-generated QR codes for easy sharing
- 💰 **Payment Integration** - Mock payment system (easily upgradeable)
- 📸 **Image Processing** - Automatic profile photo resizing
- 🔒 **Admin Dashboard** - View all cards and analytics

## 🛠 Tech Stack

- **Backend**: FastAPI (Python)
- **Bot**: python-telegram-bot
- **Database**: SQLite (SQLAlchemy ORM)
- **Image Processing**: Pillow
- **QR Codes**: qrcode library
- **Server**: Uvicorn
- **Frontend**: HTML, CSS (Glassmorphism)

## 📁 Project Structure

```
digital-cards-saas/
├── app/
│   ├── __init__.py
│   ├── config.py              # Configuration and settings
│   ├── database.py            # Database setup and session
│   ├── models.py              # SQLAlchemy models
│   ├── validators.py          # Input validation
│   ├── utils.py               # Utility functions (QR, vCard, images)
│   ├── telegram_bot.py        # Telegram bot logic
│   └── main.py                # FastAPI application
├── static/
│   └── styles.css             # Styling
├── uploads/                   # User uploaded files
├── templates/                 # HTML templates (optional)
├── run_bot.py                 # Bot entry point
├── run_server.py              # API server entry point
├── requirements.txt           # Python dependencies
├── .env                       # Environment variables
├── .env.example               # Example environment file
└── README.md                  # This file
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Telegram Bot Token (get from @BotFather)
- pip package manager

### Installation

1. **Clone and navigate to project**
```bash
cd digital-cards-saas
```

2. **Create virtual environment**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment variables**
```bash
# Copy example file
cp .env.example .env

# Edit .env and add your Telegram bot token
# TELEGRAM_BOT_TOKEN=your_actual_token_here
```

5. **Get Telegram Bot Token**
   - Message [@BotFather](https://t.me/botfather) on Telegram
   - Use `/newbot` command
   - Follow the prompts to get your token
   - Update `.env` file with your token

### Running the Application

**Option 1: Run both bot and server in separate terminals**

Terminal 1 - Start the API server:
```bash
python run_server.py
```

Terminal 2 - Start the Telegram bot:
```bash
python run_bot.py
```

**Option 2: Using make (if available)**
```bash
make run-server
make run-bot
```

## 📖 API Documentation

Once the server is running, visit:
- **Interactive Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Key Endpoints

#### Create Card (API)
```bash
POST /api/cards
Content-Type: application/json

{
  "full_name": "John Doe",
  "job_title": "Software Engineer",
  "phone": "+1234567890",
  "email": "john@example.com",
  "website": "https://johndoe.com",
  "company_name": "Tech Corp",
  "location": "San Francisco, CA",
  "bio": "Passionate about building great software"
}
```

#### Get Card
```bash
GET /card/{username}
# Returns HTML page with beautiful card design

GET /api/cards/{username}
# Returns JSON card data
```

#### Upload Profile Image
```bash
POST /api/cards/{card_id}/upload-image
Content-Type: multipart/form-data

file: <image_file>
```

#### Download vCard
```bash
GET /card/{username}/download
# Returns .vcf file

# Or access via WhatsApp
GET /card/{username}?action=download_vcf
```

#### Get QR Code
```bash
GET /card/{username}/qr
# Returns PNG image
```

#### Update Card
```bash
PUT /api/cards/{username}
Content-Type: application/json

{
  "full_name": "Updated Name",
  "job_title": "Senior Engineer"
}
```

#### Admin - List All Cards
```bash
GET /admin/cards
```

#### Admin - Analytics
```bash
GET /admin/analytics
```

## 🤖 Telegram Bot Flow

1. User starts bot with `/start`
2. Bot asks for information sequentially:
   - Full Name
   - Job Title
   - Phone Number
   - Email Address
   - Website (optional)
   - Profile Photo
3. Bot generates unique card URL
4. User receives share links (WhatsApp, copy, etc.)
5. User can view card with `/mycard`

## 💰 Payment Integration

The system includes a mock payment system that's ready to be upgraded:

```python
# In telegram_bot.py - payment handling
if settings.PAYMENT_ENABLED:
    # Show payment options
    # Implement real payment API (Flutterwave, Stripe, MTN MoMo, etc.)
    pass
```

To enable payments:
1. Set `PAYMENT_ENABLED=true` in `.env`
2. Implement payment provider API in `payment` section
3. Update payment intent message with real provider details

## 🌐 Deployment Guide

### Deploy Backend to Render

1. **Push to GitHub**
```bash
git init
git add .
git commit -m "Initial commit"
git push origin main
```

2. **Create Render Service**
   - Go to [render.com](https://render.com)
   - New → Web Service
   - Connect to your GitHub repo
   - Environment: Python 3.9
   - Build command: `pip install -r requirements.txt`
   - Start command: `python run_server.py`
   - Add environment variables from `.env`

3. **Deploy Bot**
   - Use the same Render service (or create another)
   - Remove `reload=True` from `run_server.py` for production
   - Run bot in separate container/process

### Deploy to Railway

1. **Connect Repository**
   - Go to [railway.app](https://railway.app)
   - Create new project
   - Deploy from GitHub

2. **Configure**
   - Add environment variables
   - Set start command: `python run_server.py`

### Deploy Frontend to Vercel

1. **Create static HTML page** (optional)
2. **Deploy via Vercel CLI**
```bash
npm i -g vercel
vercel deploy
```

Or connect GitHub repo directly to Vercel.

## 🔒 Security Best Practices

- ✅ Input validation on all endpoints
- ✅ Rate limiting (implement with FastAPI middleware)
- ✅ CORS enabled (configure for your domain)
- ✅ Environment variables for secrets
- ✅ File upload validation
- ✅ SQL injection prevention (SQLAlchemy ORM)
- ✅ HTTPS enforced in production

**Additional Security Steps**
```python
# Add to main.py
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from slowapi import Limiter

# Enable rate limiting and trusted hosts
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["yourdomain.com"])
```

## 📊 Database Schema

### Cards Table
- `id` - Unique card ID
- `telegram_user_id` - Telegram user reference
- `username` - Unique card URL identifier
- `full_name` - User's name
- `job_title` - Professional title
- `phone` - Contact number
- `email` - Email address
- `website` - Website URL
- `profile_image_path` - Uploaded image path
- `qr_code_path` - Generated QR code path
- `visit_count` - Analytics counter
- `payment_status` - Payment state (free/pending/completed)
- `created_at` - Timestamp
- `updated_at` - Last modified timestamp

### Analytics Table
- `id` - Analytics event ID
- `card_id` - Card reference
- `event_type` - view, download, qr_scan, whatsapp_click
- `ip_address` - User IP
- `user_agent` - Browser info
- `created_at` - Event timestamp

## 🧪 Testing

### Test via Telegram Bot
```
/start - Create new card
/mycard - View your card
/help - Show help
/cancel - Cancel operation
```

### Test API
```bash
# Health check
curl http://localhost:8000/health

# Create card via API
curl -X POST http://localhost:8000/api/cards \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "Test User",
    "job_title": "Test Engineer",
    "phone": "+1234567890",
    "email": "test@example.com"
  }'

# View card
curl http://localhost:8000/card/testuser1234

# Admin dashboard
curl http://localhost:8000/admin/cards
```

## 🐛 Troubleshooting

### Bot Not Responding
- Check if `TELEGRAM_BOT_TOKEN` is correct
- Ensure bot server is running (`python run_bot.py`)
- Check Python dependencies: `pip install -r requirements.txt --upgrade`

### Card Not Generating
- Check database connection: `Database initialized!` should appear in logs
- Verify uploads directory exists: `./uploads/`
- Check file permissions

### Image Upload Fails
- Verify MAX_FILE_SIZE in `.env` (default 5MB)
- Ensure `uploads/` directory is writable
- Check Pillow installation: `pip install Pillow --upgrade`

### QR Code Not Generating
- Install qrcode: `pip install qrcode[pil]`
- Verify image writing permissions

## 📈 Scaling Considerations

### Upgrade from SQLite to PostgreSQL
```python
# In config.py
DATABASE_URL = "postgresql://user:password@localhost/cards_db"
```

### Add Redis for Caching
```python
# Cache frequently viewed cards
from redis import Redis
redis = Redis(host='localhost', port=6379, db=0)
```

### Image Optimization
- Use CDN (Cloudflare, AWS CloudFront)
- Enable image compression
- Use WebP format

### Database Optimization
- Add indexes on `username`, `telegram_user_id`
- Archive old analytics data
- Implement pagination on admin endpoints

## 📝 License

MIT License - See LICENSE file

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📞 Support

- 📧 Email: support@digitalcards.com
- 🐛 Issues: GitHub Issues
- 💬 Telegram: @digitalcardsbot

## 🎯 Roadmap

- [ ] Mobile app integration
- [ ] Team/Organization cards
- [ ] Card analytics dashboard
- [ ] Advanced payment integration
- [ ] Card templates customization
- [ ] Bulk card import/export
- [ ] API rate limiting & OAuth
- [ ] Email notifications
- [ ] Dark mode
- [ ] Multi-language support

## 🙏 Acknowledgments

- [FastAPI](https://fastapi.tiangolo.com/)
- [python-telegram-bot](https://python-telegram-bot.org/)
- [SQLAlchemy](https://www.sqlalchemy.org/)
- [Pillow](https://python-pillow.org/)
- [qrcode](https://github.com/lincolnloop/python-qrcode)

---

Made with ❤️ by Digital Cards Team

**Happy card creating! 🎉**
