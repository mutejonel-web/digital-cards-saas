# Test suite for Digital Cards SaaS
# Run with: pytest tests/ -v

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.validators import (
    validate_email, validate_phone, validate_name, 
    validate_job_title, validate_url
)

# Test Client
client = TestClient(app)

# ============= Health Check Tests =============

class TestHealth:
    def test_health_check(self):
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["version"] == "1.0.0"


# ============= Validation Tests =============

class TestValidators:
    def test_valid_email(self):
        valid, msg = validate_email("test@example.com")
        assert valid is True
        assert msg == ""
    
    def test_invalid_email(self):
        valid, msg = validate_email("notanemail")
        assert valid is False
        assert "Invalid email" in msg
    
    def test_valid_phone(self):
        valid, msg = validate_phone("+1234567890")
        assert valid is True
        assert msg == ""
    
    def test_short_phone(self):
        valid, msg = validate_phone("123")
        assert valid is False
        assert "minimum 10 digits" in msg
    
    def test_valid_name(self):
        valid, msg = validate_name("John Doe")
        assert valid is True
        assert msg == ""
    
    def test_short_name(self):
        valid, msg = validate_name("J")
        assert valid is False
        assert "at least 2 characters" in msg
    
    def test_valid_job_title(self):
        valid, msg = validate_job_title("Software Engineer")
        assert valid is True
        assert msg == ""
    
    def test_valid_url(self):
        valid, msg = validate_url("https://example.com")
        assert valid is True
        assert msg == ""
    
    def test_invalid_url(self):
        valid, msg = validate_url("notaurl")
        assert valid is False
        assert "Invalid URL" in msg
    
    def test_optional_url(self):
        valid, msg = validate_url("")
        assert valid is True  # Empty is optional


# ============= API Endpoint Tests =============

class TestCardAPI:
    
    def test_create_card_success(self):
        response = client.post(
            "/api/cards",
            json={
                "full_name": "John Doe",
                "job_title": "Software Engineer",
                "phone": "+1234567890",
                "email": "john@example.com",
                "website": "https://johndoe.com"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "card" in data
        assert data["card"]["full_name"] == "John Doe"
        assert data["card"]["job_title"] == "Software Engineer"
    
    def test_create_card_missing_required_fields(self):
        response = client.post(
            "/api/cards",
            json={
                "full_name": "John Doe",
                # Missing job_title, phone, email
            }
        )
        assert response.status_code in [400, 422]
    
    def test_create_card_invalid_email(self):
        response = client.post(
            "/api/cards",
            json={
                "full_name": "John Doe",
                "job_title": "Engineer",
                "phone": "+1234567890",
                "email": "notanemail",
            }
        )
        assert response.status_code == 400
    
    def test_create_card_invalid_phone(self):
        response = client.post(
            "/api/cards",
            json={
                "full_name": "John Doe",
                "job_title": "Engineer",
                "phone": "123",  # Too short
                "email": "john@example.com",
            }
        )
        assert response.status_code == 400


class TestCardRetrieval:
    
    @pytest.fixture
    def created_card(self):
        response = client.post(
            "/api/cards",
            json={
                "full_name": "Test User",
                "job_title": "Tester",
                "phone": "+1234567890",
                "email": "test@example.com",
            }
        )
        return response.json()["card"]
    
    def test_get_card_as_json(self, created_card):
        response = client.get(f"/api/cards/{created_card['username']}")
        assert response.status_code == 200
        data = response.json()
        assert data["full_name"] == "Test User"
        assert data["email"] == "test@example.com"
    
    def test_get_card_as_html(self, created_card):
        response = client.get(f"/card/{created_card['username']}")
        assert response.status_code == 200
        assert "text/html" in response.headers.get("content-type", "")
        assert created_card["full_name"] in response.text or "Test User" in response.text
    
    def test_get_nonexistent_card(self):
        response = client.get("/api/cards/nonexistent123")
        assert response.status_code == 404


class TestCardUpdate:
    
    @pytest.fixture
    def created_card(self):
        response = client.post(
            "/api/cards",
            json={
                "full_name": "Test User",
                "job_title": "Tester",
                "phone": "+1234567890",
                "email": "test@example.com",
            }
        )
        return response.json()["card"]
    
    def test_update_card(self, created_card):
        response = client.put(
            f"/api/cards/{created_card['username']}",
            json={
                "full_name": "Updated Name",
                "job_title": "Senior Tester"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True


class TestAdmin:
    
    def test_list_cards(self):
        response = client.get("/admin/cards")
        assert response.status_code == 200
        data = response.json()
        assert "total" in data
        assert "cards" in data
        assert data["total"] >= 0
    
    def test_analytics(self):
        response = client.get("/admin/analytics")
        assert response.status_code == 200
        data = response.json()
        assert "total_cards" in data
        assert "total_views" in data
        assert "total_downloads" in data


# ============= Root Endpoint Tests =============

class TestRootEndpoint:
    
    def test_root_page(self):
        response = client.get("/")
        assert response.status_code == 200
        assert "text/html" in response.headers.get("content-type", "")
        assert "Digital Cards" in response.text


# ============= Integration Tests =============

class TestFullFlow:
    
    def test_complete_card_creation_flow(self):
        # Step 1: Create card
        response = client.post(
            "/api/cards",
            json={
                "full_name": "Alice Johnson",
                "job_title": "Product Manager",
                "phone": "+19876543210",
                "email": "alice@example.com",
                "website": "https://alice.dev",
                "company_name": "Tech Startup",
                "location": "New York, NY",
                "bio": "Building great products"
            }
        )
        assert response.status_code == 200
        card = response.json()["card"]
        username = card["username"]
        
        # Step 2: Retrieve card
        response = client.get(f"/api/cards/{username}")
        assert response.status_code == 200
        assert response.json()["email"] == "alice@example.com"
        
        # Step 3: View as HTML page
        response = client.get(f"/card/{username}")
        assert response.status_code == 200
        assert "Alice Johnson" in response.text or "Product Manager" in response.text
        
        # Step 4: Check admin sees it
        response = client.get("/admin/cards")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
