from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_create_risk_event_non_existent_vendor():
    # Attempt to create a risk event for a vendor ID that does not exist
    invalid_vendor_id = "non-existent-vendor-id-12345"

    payload = {
        "category": "Security",
        "event_type": "Data Breach",
        "severity": 8,
        "confidence_score": 0.9,
        "summary": "Data breach detected",
        "description": "A significant data breach occurred recently."
    }

    response = client.post(f"/vendors/{invalid_vendor_id}/signals/", json=payload)

    assert response.status_code == 404
    assert response.json() == {"detail": "Vendor not found"}
