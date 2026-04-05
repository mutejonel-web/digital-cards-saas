# 🚀 Deploy to Render - Step by Step Guide

## Prerequisites
- GitHub account with your repository pushed
- Render account (sign up at render.com)
- Your Telegram bot token: `8673897711:AAFvnnuMOL3RkZSLwGVWA-nxGByg6eUU3XQ`

---

## Step 1: Push Code to GitHub

Open terminal in your project folder and run:

```bash
cd "c:\Users\Cp9-30\Desktop\New folder (2)\digital-cards-saas"
git init
git add .
git commit -m "Initial: Digital Cards SaaS - Production Ready"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/digital-cards-saas.git
git push -u origin main
```

Replace `YOUR_USERNAME` with your GitHub username.

---

## Step 2: Create Render Web Service (API Server)

1. Go to **https://render.com**
2. Sign in / Create account
3. Click **"New +"** → **"Web Service"**
4. Select **"Build and deploy from a Git repository"**
5. Click **"Connect"** → Authorize GitHub
6. Select your **digital-cards-saas** repository

### Configure Web Service Settings:

| Field | Value |
|-------|-------|
| **Name** | `digital-cards-api` |
| **Region** | `US East (Ohio)` or closest to you |
| **Branch** | `main` |
| **Runtime** | `Python 3` |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `python run_server.py` |
| **Free Plan** | Yes ✓ |

7. Click **"Create Web Service"**

### Add Environment Variables:

In the Render dashboard for your service:
- Scroll to **"Environment"** section
- Click **"Add Environment Variable"** for each:

```
TELEGRAM_BOT_TOKEN = 8673897711:AAFvnnuMOL3RkZSLwGVWA-nxGByg6eUU3XQ

API_BASE_URL = https://digital-cards-api.onrender.com

SECRET_KEY = (generate-a-strong-random-string-32-chars)

DATABASE_URL = sqlite:///./cards.db

ENVIRONMENT = production

DEBUG = false

PAYMENT_ENABLED = false
```

**Save** - Render will auto-redeploy!

---

## Step 3: Create Render Background Service (Telegram Bot)

1. Go back to Render dashboard
2. Click **"New +"** → **"Background Worker"**
3. Select your **digital-cards-saas** repository again

### Configure Background Worker Settings:

| Field | Value |
|-------|-------|
| **Name** | `digital-cards-bot` |
| **Region** | Same as API service |
| **Branch** | `main` |
| **Runtime** | `Python 3` |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `python run_bot.py` |
| **Free Plan** | Yes ✓ |

4. Click **"Create Background Worker"**

### Add Environment Variables:

same as Web Service above - copy the exact same variables.

---

## Step 4: Verify Deployment

Once both services are deployed (green status in Render dashboard):

```bash
# Test API is running
curl https://digital-cards-api.onrender.com/health

# Check API documentation
https://digital-cards-api.onrender.com/docs

# Test bot is listening
# (Check Render logs - should show "Bot is running!")
```

---

## Step 5: Update Telegram Bot Webhook (Optional)

If you want webhooks instead of polling on Render:

```bash
curl -X POST https://api.telegram.org/bot8673897711:AAFvnnuMOL3RkZSLwGVWA-nxGByg6eUU3XQ/setWebhook \
  -d "url=https://digital-cards-api.onrender.com/webhook"
```

Then update `run_bot.py` to use webhook mode instead of polling.

---

## Step 6: Share Your Digital Card Service!

Your service is now live at:
- **API**: https://digital-cards-api.onrender.com
- **Create Card**: Send `/start` to your Telegram bot
- **View Card**: https://digital-cards-api.onrender.com/card/{username}

---

## Troubleshooting

### Service won't start
- Check **Logs** in Render dashboard
- Verify all environment variables are set
- Ensure `requirements.txt` has all dependencies

### Bot not responding
- Check bot is running in Render
- Verify `TELEGRAM_BOT_TOKEN` is correct
- Bot needs continuous polling (Background Worker is good for this)

### Database errors
- SQLite works on Render but data resets on redeploy
- For persistence, upgrade to PostgreSQL database in Render

---

## Next Steps

1. **Custom Domain**: Go to Service Settings → Custom Domain
2. **Database**: Create PostgreSQL Database in Render
3. **SSL Certificate**: Automatically included with Render
4. **Monitoring**: Check Logs and Metrics in Render dashboard

---

**Congratulations!** Your Digital Cards SaaS is now live on Render! 🎉
