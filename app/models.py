from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
import uuid

Base = declarative_base()

class Card(Base):
    __tablename__ = "cards"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    telegram_user_id = Column(String, unique=True, index=True)
    username = Column(String, unique=True, index=True)
    full_name = Column(String)
    job_title = Column(String)
    phone = Column(String)
    email = Column(String)
    website = Column(String, nullable=True)
    profile_image_path = Column(String, nullable=True)
    qr_code_path = Column(String, nullable=True)
    
    # Business info
    company_name = Column(String, nullable=True)
    location = Column(String, nullable=True)
    bio = Column(Text, nullable=True)
    
    # Engagement
    visit_count = Column(Integer, default=0)
    
    # Payment
    payment_status = Column(String, default="free")  # free, pending, completed
    payment_id = Column(String, nullable=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = Column(Boolean, default=True)


class UserSession(Base):
    __tablename__ = "user_sessions"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    telegram_user_id = Column(String, unique=True, index=True)
    current_step = Column(String, default="name")  # name, title, phone, email, website, photo
    temp_data = Column(Text)  # JSON string of temporary data
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Analytics(Base):
    __tablename__ = "analytics"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    card_id = Column(String, index=True)
    event_type = Column(String)  # view, download, qr_scan, whatsapp_click
    ip_address = Column(String, nullable=True)
    user_agent = Column(String, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
