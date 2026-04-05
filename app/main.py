from fastapi import FastAPI, Depends, HTTPException, File, UploadFile, Request
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel
from typing import Optional
import os
import json
import base64
from pathlib import Path

from app.config import settings
from app.database import init_db, get_db
from app.models import Card, Analytics
from app.validators import validate_email, validate_phone, validate_name, validate_job_title, validate_url
from app.utils import (
    generate_username, save_uploaded_image, generate_qr_code, 
    generate_vcard, resize_image, get_public_upload_url
)

# Initialize FastAPI
app = FastAPI(
    title="Digital Cards SaaS",
    description="Professional digital business cards platform",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

# Pydantic models
class CreateCardRequest(BaseModel):
    full_name: str
    job_title: str
    phone: str
    email: str
    website: Optional[str] = None
    company_name: Optional[str] = None
    location: Optional[str] = None
    bio: Optional[str] = None

class UpdateCardRequest(BaseModel):
    full_name: Optional[str] = None
    job_title: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    website: Optional[str] = None
    company_name: Optional[str] = None
    location: Optional[str] = None
    bio: Optional[str] = None

class CardResponse(BaseModel):
    id: str
    username: str
    full_name: str
    job_title: str
    phone: str
    email: str
    website: Optional[str]
    profile_image_path: Optional[str]
    qr_code_path: Optional[str]
    visit_count: int
    created_at: str
    
    class Config:
        from_attributes = True

# Database initialization
@app.on_event("startup")
async def startup_event():
    init_db()
    print("Database initialized!")

# Health check
@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": "1.0.0"}

# Create card via API
@app.post("/api/cards", response_model=dict)
async def create_card(
    request: CreateCardRequest,
    db: Session = Depends(get_db)
):
    """Create a new digital card via API"""
    
    # Validate inputs
    is_valid, error = validate_name(request.full_name)
    if not is_valid:
        raise HTTPException(status_code=400, detail=error)
    
    is_valid, error = validate_job_title(request.job_title)
    if not is_valid:
        raise HTTPException(status_code=400, detail=error)
    
    is_valid, error = validate_phone(request.phone)
    if not is_valid:
        raise HTTPException(status_code=400, detail=error)
    
    is_valid, error = validate_email(request.email)
    if not is_valid:
        raise HTTPException(status_code=400, detail=error)
    
    if request.website:
        is_valid, error = validate_url(request.website)
        if not is_valid:
            raise HTTPException(status_code=400, detail=error)
    
    try:
        # Generate username
        username = generate_username(request.full_name)
        
        # Check if username exists
        existing = db.query(Card).filter(Card.username == username).first()
        if existing:
            username = f"{username}_{os.urandom(2).hex()}"
        
        # Create card
        card = Card(
            username=username,
            full_name=request.full_name,
            job_title=request.job_title,
            phone=request.phone,
            email=request.email,
            website=request.website,
            company_name=request.company_name,
            location=request.location,
            bio=request.bio,
            payment_status="completed"
        )
        
        db.add(card)
        db.commit()
        db.refresh(card)
        
        card_url = f"{settings.API_BASE_URL}/card/{username}"
        
        return {
            "success": True,
            "message": "Card created successfully",
            "card": {
                "id": card.id,
                "username": card.username,
                "url": card_url,
                "full_name": card.full_name,
                "job_title": card.job_title,
                "email": card.email,
                "phone": card.phone,
                "website": card.website
            }
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error creating card: {str(e)}")

# Upload profile image
@app.post("/api/cards/{card_id}/upload-image")
async def upload_image(
    card_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload profile image for a card"""
    
    card = db.query(Card).filter(Card.id == card_id).first()
    if not card:
        raise HTTPException(status_code=404, detail="Card not found")
    
    try:
        contents = await file.read()
        
        # Check file size
        if len(contents) > settings.MAX_FILE_SIZE:
            raise HTTPException(status_code=400, detail="File too large")
        
        # Save image
        image_path = save_uploaded_image(contents, file.filename)
        
        # Resize image
        resize_image(image_path, size=(400, 400))
        
        # Update card
        card.profile_image_path = image_path
        
        # Generate QR code if not exists
        if not card.qr_code_path:
            card_url = f"{settings.API_BASE_URL}/card/{card.username}"
            qr_path = generate_qr_code(card_url, card.id)
            card.qr_code_path = qr_path
        
        db.commit()
        
        return {
            "success": True,
            "message": "Image uploaded successfully",
            "image_url": get_public_upload_url(image_path),
            "qr_code_url": get_public_upload_url(card.qr_code_path) if card.qr_code_path else None
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error uploading image: {str(e)}")

# Get card by username
@app.get("/card/{username}", response_class=HTMLResponse)
async def get_card(username: str, request: Request, db: Session = Depends(get_db)):
    """Get card page"""
    
    card = db.query(Card).filter(Card.username == username).first()
    if not card or not card.is_active:
        raise HTTPException(status_code=404, detail="Card not found")
    
    # Track visit
    try:
        analytics = Analytics(
            card_id=card.id,
            event_type="view",
            ip_address=request.client.host,
            user_agent=request.headers.get("user-agent", "")
        )
        card.visit_count += 1
        db.add(analytics)
        db.commit()
    except:
        pass
    
    # Generate HTML
    html = render_card_html(card)
    return html

# API endpoint to get card data
@app.get("/api/cards/{username}", response_model=dict)
async def get_card_data(username: str, db: Session = Depends(get_db)):
    """Get card data as JSON"""
    
    card = db.query(Card).filter(Card.username == username).first()
    if not card or not card.is_active:
        raise HTTPException(status_code=404, detail="Card not found")
    
    return {
        "id": card.id,
        "username": card.username,
        "full_name": card.full_name,
        "job_title": card.job_title,
        "phone": card.phone,
        "email": card.email,
        "website": card.website,
        "company_name": card.company_name,
        "location": card.location,
        "bio": card.bio,
        "profile_image": get_public_upload_url(card.profile_image_path) if card.profile_image_path else None,
        "qr_code": get_public_upload_url(card.qr_code_path) if card.qr_code_path else None,
        "visit_count": card.visit_count,
        "created_at": card.created_at.isoformat() if card.created_at else None
    }

# Download vCard
@app.get("/card/{username}/download")
async def download_vcard(username: str, db: Session = Depends(get_db)):
    """Download card as vCard"""
    
    card = db.query(Card).filter(Card.username == username).first()
    if not card:
        raise HTTPException(status_code=404, detail="Card not found")
    
    # Track event
    try:
        analytics = Analytics(
            card_id=card.id,
            event_type="download",
        )
        db.add(analytics)
        db.commit()
    except:
        pass
    
    card_data = {
        'full_name': card.full_name,
        'job_title': card.job_title,
        'phone': card.phone,
        'email': card.email,
        'website': card.website,
        'company_name': card.company_name,
        'location': card.location
    }
    
    vcard_content = generate_vcard(card_data)
    
    return {
        "content": vcard_content,
        "filename": f"{card.username}.vcf"
    }

# QR Code endpoint
@app.get("/card/{username}/qr")
async def get_qr_code(username: str, db: Session = Depends(get_db)):
    """Get QR code for card"""
    
    card = db.query(Card).filter(Card.username == username).first()
    if not card or not card.qr_code_path:
        raise HTTPException(status_code=404, detail="QR code not found")
    
    # Track event
    try:
        analytics = Analytics(
            card_id=card.id,
            event_type="qr_scan"
        )
        db.add(analytics)
        db.commit()
    except:
        pass
    
    if os.path.exists(card.qr_code_path):
        return FileResponse(card.qr_code_path, media_type="image/png")
    
    raise HTTPException(status_code=404, detail="QR code file not found")

# Update card
@app.put("/api/cards/{username}")
async def update_card(
    username: str,
    request: UpdateCardRequest,
    db: Session = Depends(get_db)
):
    """Update card details"""
    
    card = db.query(Card).filter(Card.username == username).first()
    if not card:
        raise HTTPException(status_code=404, detail="Card not found")
    
    try:
        if request.full_name:
            is_valid, error = validate_name(request.full_name)
            if not is_valid:
                raise HTTPException(status_code=400, detail=error)
            card.full_name = request.full_name
        
        if request.job_title:
            is_valid, error = validate_job_title(request.job_title)
            if not is_valid:
                raise HTTPException(status_code=400, detail=error)
            card.job_title = request.job_title
        
        if request.phone:
            is_valid, error = validate_phone(request.phone)
            if not is_valid:
                raise HTTPException(status_code=400, detail=error)
            card.phone = request.phone
        
        if request.email:
            is_valid, error = validate_email(request.email)
            if not is_valid:
                raise HTTPException(status_code=400, detail=error)
            card.email = request.email
        
        if request.website:
            is_valid, error = validate_url(request.website)
            if not is_valid:
                raise HTTPException(status_code=400, detail=error)
            card.website = request.website
        
        if request.company_name is not None:
            card.company_name = request.company_name
        
        if request.location is not None:
            card.location = request.location
        
        if request.bio is not None:
            card.bio = request.bio
        
        db.commit()
        
        return {
            "success": True,
            "message": "Card updated successfully",
            "card": get_card_data.__wrapped__(username, db) if hasattr(get_card_data, '__wrapped__') else None
        }
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error updating card: {str(e)}")

# Admin endpoints
@app.get("/admin/cards")
async def admin_cards(db: Session = Depends(get_db)):
    """List all cards (admin)"""
    
    cards = db.query(Card).filter(Card.is_active == True).all()
    
    card_list = []
    for card in cards:
        card_list.append({
            "id": card.id,
            "username": card.username,
            "full_name": card.full_name,
            "email": card.email,
            "created_at": card.created_at.isoformat() if card.created_at else None,
            "visit_count": card.visit_count,
            "payment_status": card.payment_status
        })
    
    return {
        "total": len(card_list),
        "cards": card_list
    }

@app.get("/admin/analytics")
async def admin_analytics(db: Session = Depends(get_db)):
    """Get analytics (admin)"""
    
    total_cards = db.query(func.count(Card.id)).scalar()
    total_views = db.query(func.count(Analytics.id)).filter(Analytics.event_type == "view").scalar()
    total_downloads = db.query(func.count(Analytics.id)).filter(Analytics.event_type == "download").scalar()
    
    return {
        "total_cards": total_cards,
        "total_views": total_views,
        "total_downloads": total_downloads,
        "premium_cards": db.query(func.count(Card.id)).filter(Card.payment_status == "completed").scalar()
    }

# Root endpoint
@app.get("/", response_class=HTMLResponse)
async def root():
    """Root page"""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Digital Cards SaaS</title>
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }
            .container { max-width: 1200px; margin: 0 auto; padding: 20px; }
            h1 { color: #333; margin-bottom: 20px; }
            .info { background: #f0f4f8; padding: 20px; border-radius: 8px; margin-bottom: 20px; }
            code { background: #f4f4f4; padding: 2px 6px; border-radius: 4px; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🎴 Digital Cards SaaS API</h1>
            <div class="info">
                <h2>Welcome!</h2>
                <p>This is the backend API for Digital Business Cards platform.</p>
                <p><strong>Telegram Bot:</strong> Start with /start command</p>
                <p><strong>API Documentation:</strong> <a href="/docs">/docs</a></p>
                <p><strong>Health Check:</strong> <a href="/health">/health</a></p>
            </div>
        </div>
    </body>
    </html>
    """

def render_card_html(card: Card) -> str:
    """Render card as HTML"""
    
    profile_image = get_public_upload_url(card.profile_image_path) if card.profile_image_path else "https://via.placeholder.com/300"
    qr_code_img = get_public_upload_url(card.qr_code_path) if card.qr_code_path else ""
    whatsapp_link = f"https://wa.me/{card.phone.replace('+', '').replace('-', '').replace(' ', '')}"
    
    html = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>{card.full_name} - Digital Card</title>
        <style>
            * {{
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }}
            
            body {{
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                display: flex;
                justify-content: center;
                align-items: center;
                padding: 20px;
            }}
            
            .container {{
                width: 100%;
                max-width: 500px;
            }}
            
            .card {{
                background: rgba(255, 255, 255, 0.95);
                backdrop-filter: blur(10px);
                border-radius: 20px;
                padding: 40px 30px;
                box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
                animation: slideIn 0.6s ease-out;
            }}
            
            @keyframes slideIn {{
                from {{
                    opacity: 0;
                    transform: translateY(20px);
                }}
                to {{
                    opacity: 1;
                    transform: translateY(0);
                }}
            }}
            
            .profile-image {{
                width: 150px;
                height: 150px;
                border-radius: 50%;
                margin: 0 auto 20px;
                border: 4px solid #667eea;
                overflow: hidden;
                background: #f0f0f0;
            }}
            
            .profile-image img {{
                width: 100%;
                height: 100%;
                object-fit: cover;
            }}
            
            .info {{
                text-align: center;
                margin-bottom: 30px;
            }}
            
            .name {{
                font-size: 28px;
                font-weight: 700;
                color: #333;
                margin-bottom: 8px;
            }}
            
            .title {{
                font-size: 16px;
                color: #667eea;
                font-weight: 600;
                margin-bottom: 15px;
            }}
            
            .company {{
                font-size: 14px;
                color: #666;
                margin-bottom: 10px;
            }}
            
            .location {{
                font-size: 13px;
                color: #999;
                margin-bottom: 15px;
            }}
            
            .bio {{
                font-size: 14px;
                color: #555;
                line-height: 1.6;
                margin-bottom: 20px;
                padding: 15px;
                background: #f8f9fa;
                border-radius: 10px;
            }}
            
            .contact-info {{
                display: flex;
                flex-direction: column;
                gap: 10px;
                margin-bottom: 25px;
                padding-bottom: 25px;
                border-bottom: 2px solid #f0f0f0;
            }}
            
            .contact-item {{
                display: flex;
                align-items: center;
                gap: 12px;
                font-size: 14px;
                color: #333;
                word-break: break-all;
            }}
            
            .contact-icon {{
                font-size: 20px;
                min-width: 24px;
            }}
            
            .buttons {{
                display: flex;
                flex-direction: column;
                gap: 10px;
                margin-bottom: 15px;
            }}
            
            .btn {{
                padding: 12px 20px;
                border: none;
                border-radius: 12px;
                font-size: 14px;
                font-weight: 600;
                cursor: pointer;
                transition: all 0.3s ease;
                text-decoration: none;
                display: flex;
                justify-content: center;
                align-items: center;
                gap: 8px;
            }}
            
            .btn-primary {{
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
            }}
            
            .btn-primary:hover {{
                transform: translateY(-2px);
                box-shadow: 0 10px 20px rgba(102, 126, 234, 0.3);
            }}
            
            .btn-secondary {{
                background: #f0f0f0;
                color: #333;
                border: 2px solid #667eea;
            }}
            
            .btn-secondary:hover {{
                background: #667eea;
                color: white;
            }}
            
            .btn-whatsapp {{
                background: #25D366;
                color: white;
            }}
            
            .btn-whatsapp:hover {{
                background: #20ba5a;
                transform: translateY(-2px);
            }}
            
            .qr-section {{
                text-align: center;
                margin-top: 20px;
                padding-top: 20px;
                border-top: 2px solid #f0f0f0;
            }}
            
            .qr-code {{
                width: 150px;
                height: 150px;
                margin: 15px auto;
                padding: 10px;
                background: white;
                border-radius: 10px;
                border: 2px solid #f0f0f0;
            }}
            
            .qr-code img {{
                width: 100%;
                height: 100%;
            }}
            
            .qr-label {{
                font-size: 12px;
                color: #999;
                margin-bottom: 10px;
            }}
            
            .footer {{
                text-align: center;
                font-size: 12px;
                color: #999;
                margin-top: 20px;
            }}
            
            .stats {{
                display: flex;
                justify-content: space-around;
                text-align: center;
                padding: 15px 0;
                border-top: 1px solid #f0f0f0;
                border-bottom: 1px solid #f0f0f0;
                margin-bottom: 20px;
            }}
            
            .stat {{
                flex: 1;
            }}
            
            .stat-number {{
                font-size: 20px;
                font-weight: 700;
                color: #667eea;
            }}
            
            .stat-label {{
                font-size: 12px;
                color: #999;
                margin-top: 4px;
            }}
            
            @media (max-width: 480px) {{
                .card {{
                    padding: 30px 20px;
                }}
                
                .name {{
                    font-size: 24px;
                }}
                
                .buttons {{
                    flex-direction: column;
                }}
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="card">
                <div class="profile-image">
                    <img src="{profile_image}" alt="{card.full_name}">
                </div>
                
                <div class="info">
                    <div class="name">{card.full_name}</div>
                    <div class="title">{card.job_title}</div>
                    {"<div class='company'>" + card.company_name + "</div>" if card.company_name else ""}
                    {"<div class='location'>" + card.location + "</div>" if card.location else ""}
                </div>
                
                {"<div class='bio'>" + card.bio + "</div>" if card.bio else ""}
                
                <div class="stats">
                    <div class="stat">
                        <div class="stat-number">{card.visit_count}</div>
                        <div class="stat-label">Views</div>
                    </div>
                    <div class="stat">
                        <div class="stat-number">∞</div>
                        <div class="stat-label">Shares</div>
                    </div>
                </div>
                
                <div class="contact-info">
                    <div class="contact-item">
                        <span class="contact-icon">📧</span>
                        <a href="mailto:{card.email}" style="color: #667eea; text-decoration: none;">{card.email}</a>
                    </div>
                    <div class="contact-item">
                        <span class="contact-icon">📱</span>
                        <a href="tel:{card.phone}" style="color: #667eea; text-decoration: none;">{card.phone}</a>
                    </div>
                    {"<div class='contact-item'><span class='contact-icon'>🌐</span><a href='" + card.website + "' target='_blank' style='color: #667eea; text-decoration: none;'>" + card.website.replace('https://', '').replace('http://', '') + "</a></div>" if card.website else ""}
                </div>
                
                <div class="buttons">
                    {"<a href='" + card.website + "' target='_blank' class='btn btn-primary'>🌍 Visit Website</a>" if card.website else ""}
                    <a href="{whatsapp_link}" target="_blank" class="btn btn-whatsapp">💬 WhatsApp</a>
                    <a href="/card/{card.username}/download" class="btn btn-secondary" download="{card.username}.vcf">📥 Download vCard</a>
                </div>
                
                {"<div class='qr-section'><div class='qr-label'>Scan to View Card</div><div class='qr-code'><img src='" + qr_code_img + "' alt='QR Code'></div></div>" if qr_code_img else ""}
                
                <div class="footer">
                    Created with Digital Cards SaaS
                </div>
            </div>
        </div>
    </body>
    </html>
    """
    
    return html
