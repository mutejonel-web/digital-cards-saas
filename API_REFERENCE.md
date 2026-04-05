# 📚 API Reference

Complete API documentation for Digital Cards SaaS

## Base URL

```
Development: http://localhost:8000
Production: https://yourdomain.com
```

## Authentication

Currently uses Telegram user ID (from bot) or no auth (development). Production should implement JWT tokens.

## Response Format

All responses are JSON with this format:

```json
{
  "success": true,
  "data": { ... },
  "message": "Optional message",
  "errors": null
}
```

---

## 🎴 Card Endpoints

### Create Card
Create a new digital business card.

**Request:**
```http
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
  "bio": "Passionate developer"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Card created successfully",
  "card": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "username": "johndoe123a4",
    "url": "http://localhost:8000/card/johndoe123a4",
    "full_name": "John Doe",
    "job_title": "Software Engineer",
    "email": "john@example.com",
    "phone": "+1234567890",
    "website": "https://johndoe.com"
  }
}
```

**Status Codes:**
- `201 Created` - Card created successfully
- `400 Bad Request` - Invalid input
- `500 Internal Server Error` - Server error

---

### Get Card Data
Retrieve card data as JSON.

**Request:**
```http
GET /api/cards/{username}
```

**Example:**
```http
GET /api/cards/johndoe123a4
```

**Response:**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "username": "johndoe123a4",
  "full_name": "John Doe",
  "job_title": "Software Engineer",
  "phone": "+1234567890",
  "email": "john@example.com",
  "website": "https://johndoe.com",
  "company_name": "Tech Corp",
  "location": "San Francisco, CA",
  "bio": "Passionate developer",
  "profile_image": "http://localhost:8000/uploads/abc123.jpg",
  "qr_code": "http://localhost:8000/uploads/qr_abc.png",
  "visit_count": 42,
  "created_at": "2024-01-15T10:30:00"
}
```

**Status Codes:**
- `200 OK` - Card found
- `404 Not Found` - Card doesn't exist

---

### Get Card Page (HTML)
Render beautiful HTML card page.

**Request:**
```http
GET /card/{username}
```

**Example:**
```http
GET /card/johndoe123a4
```

**Response:**
- HTML page with glassmorphism design
- Displays all card information
- Interactive buttons (WhatsApp, website, download)
- Responsive design for mobile

**Status Codes:**
- `200 OK` - Page rendered
- `404 Not Found` - Card doesn't exist

---

### Update Card
Update card information.

**Request:**
```http
PUT /api/cards/{username}
Content-Type: application/json

{
  "full_name": "John Smith",
  "job_title": "Senior Engineer",
  "phone": "+9876543210",
  "bio": "Updated bio"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Card updated successfully",
  "card": { ... }
}
```

**Status Codes:**
- `200 OK` - Card updated
- `404 Not Found` - Card doesn't exist
- `400 Bad Request` - Invalid input
- `500 Internal Server Error` - Update failed

---

### Delete Card (Future)
Delete a card (soft delete - marks as inactive).

**Request:**
```http
DELETE /api/cards/{username}
Authorization: Bearer {token}
```

**Response:**
```json
{
  "success": true,
  "message": "Card deleted successfully"
}
```

---

## 📸 Image & Media Endpoints

### Upload Profile Image
Upload and process profile image for card.

**Request:**
```http
POST /api/cards/{card_id}/upload-image
Content-Type: multipart/form-data

file: <binary_image_data>
```

**Response:**
```json
{
  "success": true,
  "message": "Image uploaded successfully",
  "image_url": "http://localhost:8000/uploads/550e8400-.jpg",
  "qr_code_url": "http://localhost:8000/uploads/qr_550e8400-.png"
}
```

**Supported Formats:**
- JPEG (.jpg, .jpeg)
- PNG (.png)
- WebP (.webp)
- GIF (.gif)

**Size Limits:**
- Max: 5MB (configurable)

**Status Codes:**
- `200 OK` - Image uploaded
- `400 Bad Request` - Invalid file
- `413 Payload Too Large` - File too big
- `404 Not Found` - Card doesn't exist

---

### Get QR Code
Retrieve QR code for card.

**Request:**
```http
GET /card/{username}/qr
```

**Response:**
- PNG image file
- Binary data (image/png)
- Scans to card URL

**Status Codes:**
- `200 OK` - QR code returned
- `404 Not Found` - QR code not found

---

### Download vCard
Export card as vCard format (.vcf).

**Request:**
```http
GET /card/{username}/download
```

**Response:**
```
BEGIN:VCARD
VERSION:3.0
FN:John Doe
TITLE:Software Engineer
TEL:+1234567890
EMAIL:john@example.com
URL:https://johndoe.com
ORG:Tech Corp
ADR:;;San Francisco, CA
END:VCARD
```

**Headers:**
```
Content-Type: text/vcard
Content-Disposition: attachment; filename="johndoe.vcf"
```

**Status Codes:**
- `200 OK` - vCard returned
- `404 Not Found` - Card doesn't exist

---

## 📊 Admin Endpoints

### List All Cards
Get list of all active cards (admin only).

**Request:**
```http
GET /admin/cards
Authorization: Bearer {admin_token}
```

**Response:**
```json
{
  "total": 156,
  "cards": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "username": "johndoe123a4",
      "full_name": "John Doe",
      "email": "john@example.com",
      "created_at": "2024-01-15T10:30:00",
      "visit_count": 42,
      "payment_status": "completed"
    },
    { ... }
  ]
}
```

**Query Parameters:**
- `limit=10` - Results per page (default: 100)
- `offset=0` - Pagination offset (default: 0)
- `sort=created_at` - Sort field (default: created_at)
- `order=desc` - Sort order: asc|desc (default: desc)

**Status Codes:**
- `200 OK` - List returned
- `401 Unauthorized` - Not authenticated
- `403 Forbidden` - Not admin

---

### Get Analytics
Get platform analytics dashboard.

**Request:**
```http
GET /admin/analytics
Authorization: Bearer {admin_token}
```

**Response:**
```json
{
  "total_cards": 156,
  "total_views": 3421,
  "total_downloads": 287,
  "premium_cards": 45,
  "active_cards": 152,
  "avg_visit_count": 21.9,
  "this_month": {
    "new_cards": 23,
    "views": 892,
    "downloads": 67
  },
  "top_cards": [
    {
      "username": "johndoe123a4",
      "visit_count": 145,
      "download_count": 12
    }
  ]
}
```

**Status Codes:**
- `200 OK` - Analytics returned
- `401 Unauthorized` - Not authenticated
- `403 Forbidden` - Not admin

---

### Export Analytics
Export analytics data as CSV.

**Request:**
```http
GET /admin/analytics/export?format=csv&period=month
Authorization: Bearer {admin_token}
```

**Response:**
- CSV file
- All analytics events with timestamps

**Parameters:**
- `format=csv|json` - Export format (default: csv)
- `period=day|week|month|year|all` - Time period (default: month)
- `from=2024-01-01` - Start date (optional)
- `to=2024-01-31` - End date (optional)

---

## 🏥 Health & Status Endpoints

### Health Check
Check if API is running.

**Request:**
```http
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2024-01-15T10:30:00",
  "database": "connected"
}
```

**Status Codes:**
- `200 OK` - Healthy
- `503 Service Unavailable` - Unhealthy

---

### System Status
Get detailed system status.

**Request:**
```http
GET /status
```

**Response:**
```json
{
  "status": "operational",
  "services": {
    "api": "operational",
    "database": "operational",
    "file_storage": "operational",
    "telegram_bot": "operational"
  },
  "uptime": 86400,
  "requests_per_minute": 145,
  "database_size": "245 MB"
}
```

---

## 🤖 Telegram Bot Endpoints (Webhook Mode)

### Webhook Handler (Optional)
Receive Telegram updates via webhook instead of polling.

**Request:**
```http
POST /webhook
Content-Type: application/json

{
  "update_id": 123456789,
  "message": {
    "message_id": 1,
    "from": {
      "id": 123456789,
      "is_bot": false,
      "first_name": "John"
    },
    "chat": {
      "id": 123456789,
      "type": "private"
    },
    "date": 1234567890,
    "text": "/start",
    "entities": [
      {
        "offset": 0,
        "length": 6,
        "type": "bot_command"
      }
    ]
  }
}
```

**Response:**
```json
{
  "ok": true
}
```

---

## 🔄 Event Webhooks (Future)

Subscribe to events via webhooks.

**Request:**
```http
POST /webhooks/subscribe
Content-Type: application/json
Authorization: Bearer {api_key}

{
  "url": "https://yourserver.com/alerts",
  "events": ["card.created", "card.visited", "payment.completed"],
  "active": true
}
```

**Response:**
```json
{
  "id": "webhook_123",
  "url": "https://yourserver.com/alerts",
  "events": ["card.created", "card.visited", "payment.completed"],
  "active": true,
  "created_at": "2024-01-15T10:30:00"
}
```

---

## 📝 Error Responses

All error responses follow this format:

```json
{
  "success": false,
  "message": "Error description",
  "errors": {
    "field_name": "Validation error message"
  },
  "code": "ERROR_CODE"
}
```

### Common Error Codes

| Code | Status | Description |
|------|--------|-------------|
| `INVALID_INPUT` | 400 | Input validation failed |
| `NOT_FOUND` | 404 | Resource not found |
| `UNAUTHORIZED` | 401 | Authentication required |
| `FORBIDDEN` | 403 | Access denied |
| `DUPLICATE` | 409 | Resource already exists |
| `SERVER_ERROR` | 500 | Internal server error |
| `SERVICE_UNAVAILABLE` | 503 | Service temporarily unavailable |

---

## 🔐 Rate Limiting

Rate limits are applied per IP address:

- **Unauthenticated:** 60 requests/minute
- **Authenticated:** 300 requests/minute
- **Admin:** Unlimited

Headers returned with each response:

```
X-RateLimit-Limit: 60
X-RateLimit-Remaining: 45
X-RateLimit-Reset: 1234567890
```

When limit exceeded:
```json
{
  "success": false,
  "message": "Rate limit exceeded",
  "retry_after": 30
}
```

---

## 📄 Pagination

List endpoints support pagination:

**Request:**
```http
GET /admin/cards?limit=10&offset=0
```

**Response:**
```json
{
  "data": [ ... ],
  "pagination": {
    "limit": 10,
    "offset": 0,
    "total": 156,
    "pages": 16,
    "current_page": 1,
    "has_next": true,
    "has_prev": false
  }
}
```

---

## 📊 Filtering & Sorting

### Filtering

```http
GET /admin/cards?payment_status=completed&created_after=2024-01-01
```

### Sorting

```http
GET /admin/cards?sort=visit_count&order=desc
```

Sortable fields:
- `created_at`
- `updated_at`
- `visit_count`
- `full_name`
- `payment_status`

---

## 🔄 Batch Operations (Future)

Create multiple cards at once:

```http
POST /api/cards/batch
Content-Type: application/json

{
  "cards": [
    { "full_name": "John", "job_title": "Dev", ... },
    { "full_name": "Jane", "job_title": "Designer", ... }
  ]
}
```

---

## 📱 Mobile API

The same API is used for mobile apps. Recommended:
- Use JSON responses
- Include `version` in request headers
- Support API versioning: `/api/v1/cards`
- Implement OAuth 2.0 for mobile auth

---

## 🔗 HATEOAS Links (Future)

Cards include hyperlinks to related resources:

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "username": "johndoe123a4",
  ...
  "links": {
    "self": "/api/cards/johndoe123a4",
    "update": "/api/cards/johndoe123a4",
    "delete": "/api/cards/johndoe123a4",
    "view": "/card/johndoe123a4",
    "qr": "/card/johndoe123a4/qr",
    "vcard": "/card/johndoe123a4/download"
  }
}
```

---

## 🧪 Testing API

### Using cURL
```bash
# Create card
curl -X POST http://localhost:8000/api/cards \
  -H "Content-Type: application/json" \
  -d '{"full_name":"John","job_title":"Dev","phone":"+1234567890","email":"john@test.com"}'

# Get card
curl http://localhost:8000/api/cards/johndoe123a4

# Update card
curl -X PUT http://localhost:8000/api/cards/johndoe123a4 \
  -H "Content-Type: application/json" \
  -d '{"full_name":"Jane"}'
```

### Using Python Requests
```python
import requests

# Create card
response = requests.post(
    'http://localhost:8000/api/cards',
    json={
        'full_name': 'John Doe',
        'job_title': 'Software Engineer',
        'phone': '+1234567890',
        'email': 'john@example.com'
    }
)
print(response.json())
```

### Using JavaScript
```javascript
// Create card
const response = await fetch('http://localhost:8000/api/cards', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    full_name: 'John Doe',
    job_title: 'Software Engineer',
    phone: '+1234567890',
    email: 'john@example.com'
  })
});
const data = await response.json();
console.log(data);
```

---

## 📚 OpenAPI/Swagger

Interactive API documentation available at:
- Swagger UI: `/docs`
- ReDoc: `/redoc`
- OpenAPI JSON: `/openapi.json`

---

## 🔄 Webhooks (Future)

Subscribe to events:

```http
POST /api/webhooks
Content-Type: application/json

{
  "url": "https://yourserver.com/events",
  "events": ["card.created", "payment.completed"],
  "secret": "your_webhook_secret"
}
```

Events sent as POST requests with signature verification.

---

**Last Updated:** January 2024
**API Version:** 1.0.0
