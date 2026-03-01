from fastapi.testclient import TestClient
from app.main import app, API_KEY
import uuid

client = TestClient(app)

def test_risk_event_auth_missing():
    # Should get a 403 because we did not supply an API key
    dummy_vendor_id = str(uuid.uuid4())
    payload = {
        "category": "SECURITY",
        "event_type": "DATA_BREACH",
        "severity": 5,
        "confidence_score": 0.9
    }
    response = client.post(f"/vendors/{dummy_vendor_id}/signals/", json=payload)
    assert response.status_code in [401, 403]

def test_risk_event_auth_invalid():
    dummy_vendor_id = str(uuid.uuid4())
    payload = {
        "category": "SECURITY",
        "event_type": "DATA_BREACH",
        "severity": 5,
        "confidence_score": 0.9
    }
    headers = {"X-API-Key": "wrong-key"}
    response = client.post(f"/vendors/{dummy_vendor_id}/signals/", json=payload, headers=headers)
    assert response.status_code in [401, 403]

def test_risk_event_auth_valid():
    # Create vendor first so we don't hit 404
    vendor_payload = {
        "legal_name": "Test Vendor",
    }
    vendor_res = client.post("/vendors/", json=vendor_payload)
    assert vendor_res.status_code == 200
    vendor_id = vendor_res.json()["id"]

    # Now create risk event with valid auth
    payload = {
        "category": "SECURITY",
        "event_type": "DATA_BREACH",
        "severity": 5,
        "confidence_score": 0.9
    }
    headers = {"X-API-Key": API_KEY}
    response = client.post(f"/vendors/{vendor_id}/signals/", json=payload, headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["vendor_id"] == vendor_id
    assert data["severity"] == 5
