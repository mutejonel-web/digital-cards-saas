# 🏗️ System Architecture

Complete technical architecture of Digital Cards SaaS.

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER CLIENTS                             │
├─────────────────────────────────────────────────────────────────┤
│  Telegram Bot Clients │ Web Browser │ Mobile Apps (Future)      │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                      API GATEWAY / LOAD BALANCER                 │
│                   (Nginx Reverse Proxy / CloudFlare)             │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                     FastAPI APPLICATION SERVER(S)               │
├─────────────────────────────────────────────────────────────────┤
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  REST API Endpoints (main.py)                            │   │
│  │  - POST /api/cards                                       │   │
│  │  - GET /api/cards/{username}                             │   │
│  │  - PUT /api/cards/{username}                             │   │
│  │  - GET /admin/cards                                      │   │
│  └──────────────────────────────────────────────────────────┘   │
│                              ↓                                   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  Business Logic Layer                                    │   │
│  │  - Card Creation & Management                           │   │
│  │  - Image Processing (Pillow)                            │   │
│  │  - QR Code Generation                                   │   │
│  │  - vCard Serialization                                  │   │
│  │  - Analytics Tracking                                   │   │
│  └──────────────────────────────────────────────────────────┘   │
│                              ↓                                   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  Data Validation Layer (validators.py)                  │   │
│  │  - Email validation                                     │   │
│  │  - Phone validation                                     │   │
│  │  - URL validation                                       │   │
│  │  - Input sanitization                                   │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
          ↓                                    ↓
┌─────────────────────────┐        ┌─────────────────────────┐
│   DATABASE LAYER        │        │  FILE STORAGE           │
├─────────────────────────┤        ├─────────────────────────┤
│  SQLAlchemy ORM         │        │  Local: /uploads        │
│  SQLite (Dev)           │        │  CDN: S3/CloudFront     │
│  PostgreSQL (Prod)      │        │  Files: Images, QR Codes│
│                         │        │                         │
│  Tables:                │        │  Optimization:          │
│  - cards                │        │  - Resize images        │
│  - user_sessions        │        │  - Cache TTL            │
│  - analytics            │        │  - Compression          │
└─────────────────────────┘        └─────────────────────────┘
          ↑
┌─────────────────────────────────────────────────────────────────┐
│                TELEGRAM BOT LAYER (telegram_bot.py)             │
├─────────────────────────────────────────────────────────────────┤
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  Conversation Handler (ConversationHandler)             │   │
│  │  States: NAME → TITLE → PHONE → EMAIL → WEBSITE → PHOTO│   │
│  └──────────────────────────────────────────────────────────┘   │
│                              ↓                                   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  Session Management                                      │   │
│  │  - Store user progress                                  │   │
│  │  - Handle timeouts                                      │   │
│  │  - Manage multi-step conversations                      │   │
│  └──────────────────────────────────────────────────────────┘   │
│                              ↓                                   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  Telegram API Integration                               │   │
│  │  - Message sending                                      │   │
│  │  - File uploads                                         │   │
│  │  - Keyboard markup                                      │   │
│  │  - Polling mode                                         │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. API Server (FastAPI)
**File**: `app/main.py`

**Responsibilities**:
- HTTP request/response handling
- Card CRUD operations
- User card page rendering
- File upload management
- Analytics recording
- Admin endpoints

**Key Endpoints**:
```
POST   /api/cards                    - Create card
GET    /api/cards/{username}         - Get card data (JSON)
PUT    /api/cards/{username}         - Update card
GET    /card/{username}              - Render card page (HTML)
GET    /card/{username}/download     - Download vCard
GET    /card/{username}/qr           - Get QR code image
GET    /admin/cards                  - List all cards
GET    /admin/analytics              - Analytics dashboard
```

### 2. Telegram Bot (python-telegram-bot)
**File**: `app/telegram_bot.py`

**Flow**:
```
/start
  ↓
State: NAME → collect name
  ↓
State: TITLE → collect job title
  ↓
State: PHONE → collect phone
  ↓
State: EMAIL → collect email
  ↓
State: WEBSITE → collect website (optional)
  ↓
State: PHOTO → collect profile photo
  ↓
[Optional] State: PAYMENT → payment processing
  ↓
Complete Card Creation
  ↓
Return card URL + share options
```

**Handler Methods**:
- `start()` - Entry point
- `get_name()` - First state
- `get_title()` - Second state
- ... (continue through states)
- `complete_card_creation()` - Save to DB
- `my_card()` - Show user's card
- `help_command()` - Help text
- `cancel()` - Abort conversation

### 3. Database Layer (SQLAlchemy)
**File**: `app/models.py`, `app/database.py`

**Entity-Relationship Diagram**:
```
┌─────────────────────┐
│      CARDS          │
├─────────────────────┤
│ id (PK)             │
│ telegram_user_id    │ ──┐
│ username            │   │
│ full_name           │   │
│ job_title           │   │
│ phone               │   │
│ email               │   │
│ website             │   │
│ profile_image_path  │   │
│ qr_code_path        │   │
│ visit_count         │ ──┐
│ payment_status      │   │
│ created_at          │   │
│ updated_at          │   │
│ is_active           │   │
└─────────────────────┘   │
        ↑                 │
        │                 │
    ┌───┴──────────────┐  │
    │                  │  │
┌───┴────────────────┐ │  │
│ USER_SESSIONS      │ │  │
├────────────────────┤ │  │
│ id (PK)            │ │  │
│ telegram_user_id   │─┘  │
│ current_step       │    │
│ temp_data (JSON)   │    │
│ created_at         │    │
│ updated_at         │    │
└────────────────────┘    │
                          │
    ┌─────────────────────┤
    │                     │
┌───┴────────────────────┐│
│    ANALYTICS           ││
├────────────────────────┤│
│ id (PK)                ││
│ card_id (FK)───────────┼┘
│ event_type             │
│ ip_address             │
│ user_agent             │
│ created_at             │
└────────────────────────┘
```

**Indexes**:
- `cards.username` (UNIQUE)
- `cards.telegram_user_id` (UNIQUE)
- `user_sessions.telegram_user_id` (UNIQUE)
- `analytics.card_id`

### 4. File Storage
**Structure**:
```
uploads/
├── [uuid].jpg          # Profile images
├── qr_[card_id].png    # QR codes
└── [uuid].png          # Other uploads
```

**Processing Pipeline**:
```
Upload
  ↓
Validate (size, type)
  ↓
Save to disk
  ↓
Resize (Pillow)
  ↓
Update database path
  ↓
Generate public URL
```

### 5. Request Flow Examples

#### Create Card via Bot:
```
User: /start
  ↓
Bot: Ask for name
  ↓
User: Send name
  ↓
Validator: validate_name()
  ↓
Save to UserSession (temp_data)
  ↓
Bot: Ask for title
  ↓
... (repeat for all fields)
  ↓
User: Upload photo
  ↓
Handler: get_photo()
  - Download from Telegram
  - Save image locally
  - Resize
  - Generate QR code
  - Create Card in database
  - Return card URL
  ↓
User: Receives card link
```

#### Create Card via API:
```
POST /api/cards
  ↓
FastAPI: Parse JSON body
  ↓
Validators: validate_email(), validate_phone(), etc.
  ↓
Business Logic: generate_username(), create_card()
  ↓
Database: Insert into cards table
  ↓
Response: Return card data + URL
```

#### View Card:
```
GET /card/{username}
  ↓
FastAPI: Lookup card in database
  ↓
Check is_active == True
  ↓
Track visit: CREATE analytics entry
  ↓
Increment: visit_count += 1
  ↓
Render: render_card_html()
  ↓
Template: Replace placeholders with data
  ↓
Response: Return HTML page
```

### 6. Security Architecture

```
┌──────────────────────────────────────────┐
│         INPUT VALIDATION                 │
├──────────────────────────────────────────┤
│ - Email format validation                │
│ - Phone format validation                │
│ - URL validation                         │
│ - Name length validation                 │
│ - File size validation                   │
│ - MIME type validation                   │
└──────────────────────────────────────────┘
              ↓
┌──────────────────────────────────────────┐
│     SQL INJECTION PREVENTION             │
├──────────────────────────────────────────┤
│ - SQLAlchemy ORM (parameterized queries) │
│ - No raw SQL execution                   │
│ - Type hints enforcement                 │
└──────────────────────────────────────────┘
              ↓
┌──────────────────────────────────────────┐
│      AUTHENTICATION & AUTHORIZATION      │
├──────────────────────────────────────────┤
│ - Telegram user ID verification          │
│ - JWT tokens (future)                    │
│ - Admin credentials                      │
│ - Role-based access control              │
└──────────────────────────────────────────┘
              ↓
┌──────────────────────────────────────────┐
│         DATA PROTECTION                  │
├──────────────────────────────────────────┤
│ - HTTPS/TLS encryption                   │
│ - Environment variables (secrets)        │
│ - Database backups                       │
│ - Rate limiting (future)                 │
└──────────────────────────────────────────┘
```

### 7. Scalability Architecture

**Horizontal Scaling**:
```
┌────────────────────────────────────┐
│        Load Balancer (Nginx)        │
└────────────────────────────────────┘
         ↙          ↓          ↖
    ┌────────┐ ┌────────┐ ┌────────┐
    │API-1   │ │API-2   │ │API-3   │
    │:8000   │ │:8001   │ │:8002   │
    └────────┘ └────────┘ └────────┘
         ↙          ↓          ↖
    ┌────────────────────────────────┐
    │    PostgreSQL (Shared DB)       │
    │    (Read Replicas Optional)     │
    └────────────────────────────────┘
```

**Caching Layer**:
```
┌────────────────────────────────────┐
│        Redis Cache                  │
├────────────────────────────────────┤
│ - Card data (TTL: 1 hour)          │
│ - QR code cache                     │
│ - Session data                      │
│ - Rate limiting buckets             │
└────────────────────────────────────┘
```

**CDN for Static Assets**:
```
┌──────────────────────────────────┐
│    CloudFlare / Cloudfront / BunnyCDN
├──────────────────────────────────┤
│ - Profile images                  │
│ - QR codes                        │
│ - Static CSS/JS                   │
└──────────────────────────────────┘
```

## Data Flow Diagrams

### Card Creation Flow:
```
Telegram Bot / API Request
         ↓
Validation Layer
    ├─ validate_email()
    ├─ validate_phone()
    ├─ validate_name()
    └─ validate_url()
         ↓
Business Logic
    ├─ generate_username()
    ├─ save_uploaded_image()
    ├─ resize_image()
    ├─ generate_qr_code()
    └─ create_card_record()
         ↓
Database Transaction
    ├─ INSERT into cards table
    ├─ INSERT into analytics table
    └─ COMMIT
         ↓
Response
    ├─ Card URL
    ├─ QR code path
    └─ vCard URL
```

### Analytics Flow:
```
User visits /card/{username}
         ↓
Route handler: get_card()
    ├─ Find card in database
    └─ Check is_active
         ↓
Analytics tracking
    ├─ Create Analytics record
    │  ├─ card_id
    │  ├─ event_type: "view"
    │  ├─ ip_address
    │  └─ user_agent
    ├─ Increment visit_count
    └─ COMMIT
         ↓
Render response
    └─ Return HTML with updated count
```

## Performance Considerations

### Query Optimization:
```python
# ✅ Good - Efficient query
card = db.query(Card).filter(Card.username == username).first()

# ❌ Bad - Multiple queries
cards = db.query(Card).all()
target = [c for c in cards if c.username == username][0]
```

### Database Cleanup:
```python
# Archive old analytics (monthly)
db.query(Analytics).filter(
    Analytics.created_at < datetime.now() - timedelta(days=90)
).delete()

# Soft delete inactive cards (6 months)
db.query(Card).filter(
    Card.updated_at < datetime.now() - timedelta(days=180)
).update({Card.is_active: False})
```

### Image Optimization:
```
Original Upload (5MB)
    ↓
Size Check (< 5MB) ✓
    ↓
Save to Disk
    ↓
Resize to 400x400px
    ↓
Compress (JPG 85% quality)
    ↓
Final: ~50-100 KB
```

## Technology Choices

| Component | Technology | Reason |
|-----------|-----------|--------|
| Framework | FastAPI | Fast, async, auto-documentation |
| Bot | python-telegram-bot | Mature, well-documented |
| Database | SQLAlchemy + SQLite/PostgreSQL | ORM, type-safe, easy migration |
| Images | Pillow | Lightweight, reliable |
| QR Codes | qrcode | Simple, no dependencies |
| Server | Uvicorn | ASGI, production-ready |
| Hosting | Render/Railway | Simple deployment, free tier |

## Monitoring & Logging

```
Application Logs
    ├─ API requests/responses
    ├─ Database queries
    ├─ Bot message handling
    └─ Error tracebacks
         ↓
Aggregation (ELK / Datadog)
         ↓
Alerts (Slack / Email)
    ├─ Error rates > 5%
    ├─ Response time > 1s
    ├─ Database connection issues
    └─ Bot disconnection
         ↓
Dashboard (Grafana)
    ├─ Request metrics
    ├─ Database stats
    ├─ Bot activity
    └─ User analytics
```

## Disaster Recovery

```
Daily Backups
    ├─ Database export
    ├─ User files backup
    └─ Configuration backup
         ↓
Incremental Backups (4 hours)
         ↓
Storage: S3 / Cloud Storage
         ↓
Recovery Time Objective: 4 hours
Recovery Point Objective: 1 hour
         ↓
Test Recovery: Monthly
```

---

This architecture is designed to be:
- ✅ **Scalable** - Easily handle 10k+ users
- ✅ **Maintainable** - Clean separation of concerns
- ✅ **Secure** - Multiple validation layers
- ✅ **Performant** - Caching and optimization
- ✅ **Reliable** - Error handling and backups
