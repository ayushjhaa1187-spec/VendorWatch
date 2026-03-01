import os
os.environ['API_KEY'] = 'test-api-key'
from fastapi.testclient import TestClient
from app.main import app
import os

client = TestClient(app)

def test_vendor_endpoints_without_api_key_returns_403():
    vendor_data = {
        "legal_name": "Test Vendor",
        "industry": "IT",
        "country": "UK",
        "website": "https://test.uk"
    }

    # Missing API Key
    response = client.post("/vendors/", json=vendor_data)
    assert response.status_code == 401
    assert response.json() == {"detail": "Not authenticated"}

def test_vendor_endpoints_with_invalid_api_key_returns_403():
    vendor_data = {
        "legal_name": "Test Vendor",
        "industry": "IT",
        "country": "UK",
        "website": "https://test.uk"
    }

    # Invalid API Key
    headers = {"X-API-Key": "invalid-key"}
    response = client.post("/vendors/", json=vendor_data, headers=headers)
    assert response.status_code == 403
    assert response.json() == {"detail": "Could not validate credentials"}

def test_vendor_endpoints_with_valid_api_key_returns_200():
    vendor_data = {
        "legal_name": "Test Vendor",
        "industry": "IT",
        "country": "UK",
        "website": "https://test.uk"
    }

    # Valid API Key
    valid_key = "test-api-key"
    headers = {"X-API-Key": valid_key}
    response = client.post("/vendors/", json=vendor_data, headers=headers)
    assert response.status_code == 200
    assert "id" in response.json()
