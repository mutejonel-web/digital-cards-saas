import os
import uuid
from pathlib import Path
import qrcode
from PIL import Image
from app.config import settings

def generate_username(full_name: str) -> str:
    """Generate a unique username from full name"""
    base_username = full_name.lower().replace(" ", "")
    base_username = "".join(c for c in base_username if c.isalnum())
    
    # Add random suffix to ensure uniqueness
    unique_suffix = str(uuid.uuid4())[:4]
    return f"{base_username}{unique_suffix}"

def save_uploaded_image(file_content: bytes, file_name: str) -> str:
    """Save uploaded image and return path"""
    try:
        # Create unique filename
        ext = Path(file_name).suffix
        unique_filename = f"{uuid.uuid4()}{ext}"
        file_path = os.path.join(settings.UPLOAD_DIR, unique_filename)
        
        # Save file
        with open(file_path, 'wb') as f:
            f.write(file_content)
        
        return file_path
    except Exception as e:
        raise Exception(f"Error saving image: {str(e)}")

def generate_qr_code(card_url: str, card_id: str) -> str:
    """Generate QR code for card"""
    try:
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(card_url)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Save QR code
        qr_filename = f"qr_{card_id}.png"
        qr_path = os.path.join(settings.UPLOAD_DIR, qr_filename)
        img.save(qr_path)
        
        return qr_path
    except Exception as e:
        raise Exception(f"Error generating QR code: {str(e)}")

def generate_vcard(card_data: dict) -> str:
    """Generate vCard format for download"""
    vcard = f"""BEGIN:VCARD
VERSION:3.0
FN:{card_data.get('full_name', '')}
TITLE:{card_data.get('job_title', '')}
TEL:{card_data.get('phone', '')}
EMAIL:{card_data.get('email', '')}
"""
    
    if card_data.get('website'):
        vcard += f"URL:{card_data.get('website')}\n"
    
    if card_data.get('company_name'):
        vcard += f"ORG:{card_data.get('company_name')}\n"
    
    if card_data.get('location'):
        vcard += f"ADR:;;{card_data.get('location')}\n"
    
    vcard += "END:VCARD"
    
    return vcard

def resize_image(image_path: str, size: tuple = (300, 300)) -> str:
    """Resize image to specified dimensions"""
    try:
        img = Image.open(image_path)
        img.thumbnail(size, Image.Resampling.LANCZOS)
        img.save(image_path)
        return image_path
    except Exception as e:
        raise Exception(f"Error resizing image: {str(e)}")

def get_public_upload_url(file_path: str) -> str:
    """Convert file path to public URL"""
    relative_path = file_path.replace("\\", "/")
    if relative_path.startswith("./"):
        relative_path = relative_path[2:]
    return f"{settings.API_BASE_URL}/{relative_path}"
