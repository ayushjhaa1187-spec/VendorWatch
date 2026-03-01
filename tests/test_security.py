from fastapi.testclient import TestClient
from app.main import app
import uuid

client = TestClient(app)

def test_missing_api_key_returns_403():
    # 1. Test get_risk_score
    response = client.get(f"/vendors/{uuid.uuid4()}/risk-score/")
    assert response.status_code == 403
    assert response.json()["detail"] == "Could not validate credentials"

    # 2. Test create_vendor
    response = client.post("/vendors/", json={"legal_name": "Test"})
    assert response.status_code == 403
    assert response.json()["detail"] == "Could not validate credentials"

    # 3. Test create_risk_event
    response = client.post(f"/vendors/{uuid.uuid4()}/signals/", json={
        "category": "SECURITY",
        "event_type": "BREACH",
        "severity": 5,
        "confidence_score": 1.0
    })
    assert response.status_code == 403
    assert response.json()["detail"] == "Could not validate credentials"

def test_invalid_api_key_returns_403():
    headers = {"X-API-Key": "invalid-key"}

    # 1. Test get_risk_score
    response = client.get(f"/vendors/{uuid.uuid4()}/risk-score/", headers=headers)
    assert response.status_code == 403
    assert response.json()["detail"] == "Could not validate credentials"

def test_valid_api_key_succeeds():
    headers = {"X-API-Key": "secure-api-key"}

    # Creating a vendor to ensure 200 OK
    response = client.post("/vendors/", json={"legal_name": "Test Vendor Security"}, headers=headers)
    assert response.status_code == 200
    vendor_id = response.json()["id"]

    # Test get_risk_score with valid key
    response = client.get(f"/vendors/{vendor_id}/risk-score/", headers=headers)
    assert response.status_code == 200

if __name__ == "__main__":
    test_missing_api_key_returns_403()
    test_invalid_api_key_returns_403()
    test_valid_api_key_succeeds()
    print("All security tests passed!")
