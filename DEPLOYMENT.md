# 🚀 Deployment Guide

Complete step-by-step guide to deploy Digital Cards SaaS to production.

## 📦 Deployment Options

### Option 1: Render (Recommended for beginners)

#### Step 1: Prepare Repository
```bash
git init
git add .
git commit -m "Initial commit: Digital Cards SaaS"
git branch -M main
git remote add origin https://github.com/your-username/digital-cards-saas.git
git push -u origin main
```

#### Step 2: Create Render Web Service

1. Go to [render.com](https://render.com)
2. Click "New +" → "Web Service"
3. Connect your GitHub repo
4. Fill in settings:
   - **Name**: `digital-cards-api`
   - **Region**: Choose closest to your users
   - **Branch**: `main`
   - **Runtime**: `Python 3.11`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python run_server.py`

#### Step 3: Add Environment Variables

In Render dashboard, add these variables:
```
TELEGRAM_BOT_TOKEN=your_token_here
API_BASE_URL=https://digital-cards-api.onrender.com
SECRET_KEY=your-random-secret-key
DATABASE_URL=sqlite:///./cards.db
ENVIRONMENT=production
DEBUG=false
PAYMENT_ENABLED=false
```

#### Step 4: Deploy Bot (Optional separate service)

Create another Web Service with start command: `python run_bot.py`

#### Step 5: Verify Deployment

```bash
# Check health
curl https://digital-cards-api.onrender.com/health

# Check API docs
https://digital-cards-api.onrender.com/docs
```

---

### Option 2: Railway

#### Step 1: Install Railway CLI
```bash
npm install -g @railway/cli
railway login
```

#### Step 2: Create Project
```bash
railway init
```

#### Step 3: Configure
In `railway.toml`:
```toml
[build]
builder = "nixpacks"

[deploy]
startCommand = "python run_server.py"
```

#### Step 4: Add Environment Variables
```bash
railway variables set TELEGRAM_BOT_TOKEN=your_token
railway variables set API_BASE_URL=https://yourdomain.railway.app
railway variables set SECRET_KEY=your-secret
```

#### Step 5: Deploy
```bash
railway up
```

---

### Option 3: Heroku (Requires paid tier)

#### Step 1: Install Heroku CLI
```bash
curl https://cli-assets.heroku.com/install.sh | sh
heroku login
```

#### Step 2: Create Application
```bash
heroku create digital-cards-api
```

#### Step 3: Create Procfile
```bash
echo "web: python run_server.py" > Procfile
git add Procfile
git commit -m "Add Procfile"
```

#### Step 4: Set Environment Variables
```bash
heroku config:set TELEGRAM_BOT_TOKEN=your_token
heroku config:set SECRET_KEY=your-secret
heroku config:set DEBUG=false
```

#### Step 5: Deploy
```bash
git push heroku main
heroku logs --tail
```

---

### Option 4: AWS (Elastic Beanstalk)

#### Step 1: Install EB CLI
```bash
pip install awsebcli
eb init -p python-3.11 digital-cards-api
```

#### Step 2: Create Environment
```bash
eb create digital-cards-api-prod
```

#### Step 3: Deploy
```bash
eb deploy
```

#### Step 4: Use AWS RDS for Database (optional upgrade)
```python
# In config.py
DATABASE_URL = "postgresql://user:pass@your-rds-instance.rds.amazonaws.com/cards_db"
```

---

### Option 5: Docker + Any Server (VPS)

#### Step 1: Build Docker Image
```bash
docker build -t digital-cards-saas:latest .
```

#### Step 2: Run with Docker Compose
```bash
# On your VPS
docker-compose up -d
```

#### Step 3: Configure Nginx Reverse Proxy
```nginx
server {
    listen 80;
    server_name yourdomain.com;
    
    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

#### Step 4: Enable HTTPS with Let's Encrypt
```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d yourdomain.com
```

---

## 🌍 Frontend Deployment

### Vercel (Recommended)

1. Create simple HTML landing page
2. Push to GitHub
3. Go to [vercel.com](https://vercel.com)
4. Import GitHub project
5. Set environment variables
6. Deploy!

### Netlify
```bash
npm install -g netlify-cli
netlify deploy --prod
```

---

## 🗄️ Database Migration to PostgreSQL (Production)

When moving to production, upgrade from SQLite to PostgreSQL:

### Step 1: Set up PostgreSQL
```bash
# On Render/Railway/AWS
Create PostgreSQL database from dashboard
```

### Step 2: Update Connection String
```bash
# .env
DATABASE_URL=postgresql://user:password@host:5432/cards_db
```

### Step 3: Migrate Data (if needed)
```python
# migration_script.py
from app.database import SessionLocal as OldDB, init_db
from sqlalchemy import create_engine

# Backup old SQLite
import shutil
shutil.copy('cards.db', 'cards.db.backup')

# Run migration
init_db()  # Creates new PostgreSQL tables
print("✓ Database migrated")
```

---

## 📊 Monitoring & Maintenance

### Add Datadog Monitoring
```python
# In main.py
from datadog import initialize, api

options = {
    'api_key': 'your_api_key',
    'app_key': 'your_app_key'
}
initialize(**options)
```

### Enable Application Insights (Azure)
```python
# For Azure deployments
from opencensus.ext.azure.log_exporter import AzureLogHandler

logging.basicConfig(level=logging.INFO)
logging.getLogger().addHandler(AzureLogHandler())
```

### CloudWatch Logs (AWS)
```python
# In config
import logging
logging.getLogger().addHandler(...)
```

---

## 🔐 Production Security Checklist

### Before Deployment
- [ ] Change `SECRET_KEY` to a strong random string
- [ ] Set `DEBUG=false`
- [ ] Set `ENVIRONMENT=production`
- [ ] Enable HTTPS/SSL
- [ ] Set up firewall rules
- [ ] Configure CORS for your domain only
- [ ] Enable database backups

### Ongoing
- [ ] Monitor logs regularly
- [ ] Set up error alerts (Sentry)
- [ ] Keep dependencies updated
- [ ] Regular security audits
- [ ] Database backups (daily)
- [ ] Monitor bot token usage

### Environment Variables Template
```env
# Deployment-specific
ENVIRONMENT=production
DEBUG=false

# Secrets
SECRET_KEY=your-super-secret-key-minimum-32-chars
TELEGRAM_BOT_TOKEN=your_bot_token
PAYMENT_API_KEY=your_payment_key

# URLs
API_BASE_URL=https://yourdomain.com
TELEGRAM_WEBHOOK_URL=https://yourdomain.com/webhook

# Database (PostgreSQL for production)
DATABASE_URL=postgresql://user:password@host:5432/db_name

# File Storage
UPLOAD_DIR=/var/www/uploads
MAX_FILE_SIZE=10485760

# Security
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
CORS_ORIGINS=yourdomain.com,www.yourdomain.com
```

---

## 🚨 Troubleshooting Deployment

### Bot Not Receiving Messages
```bash
# Check bot is running
curl https://api.telegram.org/botYOUR_TOKEN/getMe

# Verify webhook (if using webhook mode)
curl https://api.telegram.org/botYOUR_TOKEN/getWebhookInfo
```

### Database Connection Error
```bash
# Test connection
python -c "from app.database import engine; engine.connect()"

# Check DATABASE_URL format
# SQLite: sqlite:///./cards.db
# PostgreSQL: postgresql://user:pass@host:port/db
```

### Images Not Loading
- Check `UPLOAD_DIR` permissions
- Verify uploads directory exists
- Check reverse proxy headers

### Memory Issues
- Implement pagination on admin endpoints
- Archive old analytics data
- Use connection pooling for database

---

## 📈 Performance Optimization

### Enable Caching
```python
from fastapi_cache2 import FastAPICache2
from fastapi_cache2.backends.redis import RedisBackend

# In main.py
await FastAPICache2.init(RedisBackend(redis))
```

### Add Compression
```python
from fastapi.middleware.gzip import GZIPMiddleware
app.add_middleware(GZIPMiddleware, minimum_size=1000)
```

### Use CDN for Images
- Upload to S3/CloudFront/Bunny CDN
- Update `get_public_upload_url()` to use CDN URL

---

## 📱 Mobile App Bridge

To connect a mobile app in the future:

1. Keep API versioning: `/api/v1/cards`
2. Add CORS headers for mobile
3. Implement JWT tokens for auth
4. Use REST or GraphQL API endpoint

---

## 🎯 Next Steps After Deployment

1. ✅ Test bot on production
2. ✅ Create admin dashboard
3. ✅ Set up monitoring/alerts
4. ✅ Plan database backups
5. ✅ Create API rate limiting
6. ✅ Implement payment processing
7. ✅ Create mobile SDK

---

## 📞 Support

For deployment questions:
- Check Render/Railway/AWS documentation
- Review FastAPI deployment guide
- See troubleshooting sections above

Happy deploying! 🚀
