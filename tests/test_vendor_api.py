from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import sessionmaker

from app.main import app, get_db
from app.database import Base

# Set up in-memory SQLite database for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

def setup_module(module):
    Base.metadata.create_all(bind=engine)

def teardown_module(module):
    Base.metadata.drop_all(bind=engine)

def test_create_vendor():
    print("\n--- Testing POST /vendors/ ---")
    response = client.post(
        "/vendors/",
        json={"legal_name": "Test Vendor Corp", "industry": "Software", "country": "US"}
    )
    assert response.status_code == 200, response.text
    data = response.json()
    print(f"Vendor created: {data['id']}")
    assert data["legal_name"] == "Test Vendor Corp"
    assert "id" in data

    return data["id"]

def test_create_risk_event(vendor_id: str):
    print("\n--- Testing POST /vendors/{vendor_id}/signals/ ---")

    # Happy Path
    response = client.post(
        f"/vendors/{vendor_id}/signals/",
        json={
            "category": "SECURITY",
            "event_type": "DATA_BREACH",
            "severity": 5,
            "confidence_score": 0.95
        }
    )
    assert response.status_code == 200, response.text
    data = response.json()
    print(f"Risk event created: {data['id']}")
    assert data["vendor_id"] == vendor_id
    assert data["severity"] == 5

    # Not Found
    response_404 = client.post(
        f"/vendors/non-existent-id/signals/",
        json={
            "category": "OPERATIONAL",
            "event_type": "OUTAGE",
            "severity": 3,
            "confidence_score": 0.8
        }
    )
    assert response_404.status_code == 404

def test_get_risk_score(vendor_id: str):
    print("\n--- Testing GET /vendors/{vendor_id}/risk-score/ ---")

    response = client.get(f"/vendors/{vendor_id}/risk-score/")
    assert response.status_code == 200, response.text
    data = response.json()
    print(f"Risk score: {data['score']}")

    assert data["vendor_id"] == vendor_id
    assert "score" in data
    assert "component_scores" in data
    # We added a severity 5 event which adds 50 impact
    # And there might be only one event, so score should be 50.
    assert data["score"] == 50
    assert data["component_scores"]["security"] == 50

    # Not Found
    response_404 = client.get("/vendors/non-existent-id/risk-score/")
    assert response_404.status_code == 404

if __name__ == "__main__":
    setup_module(None)
    vid = test_create_vendor()
    test_create_risk_event(vid)
    test_get_risk_score(vid)
    teardown_module(None)
    print("\nAll integration tests passed!")
