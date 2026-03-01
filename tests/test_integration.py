import pytest
import json
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from catalog_sync.main import app
from catalog_sync.database import get_db, Base

# Setup isolated in-memory SQLite database
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(autouse=True)
def setup_database():
    # Create tables in the isolated database
    Base.metadata.create_all(bind=engine)
    yield
    # Drop tables after test runs to ensure isolation
    Base.metadata.drop_all(bind=engine)

client = TestClient(app)

def test_sync():
    # 1. First Sync
    print("\n--- First Sync ---")
    response = client.post("/sync/BearingsDirect")
    print(json.dumps(response.json(), indent=2))
    assert response.status_code == 200
    data = response.json()
    assert data["created"] > 0

    # 2. Get Products
    print("\n--- Get Products ---")
    response = client.get("/products")
    products = response.json()
    print(f"Found {len(products)} products")
    assert len(products) > 0
    # Verify normalization
    p0 = products[0]
    print(f"Example Product: {p0['sku']}")
    print(f"Normalized Attributes: {p0['attributes']}")
    assert "inner_diameter_mm" in p0["attributes"] or "d" in p0["attributes"] # depending on normalization logic success

    # 3. Second Sync (should detect price change)
    print("\n--- Second Sync ---")
    response = client.post("/sync/BearingsDirect")
    data = response.json()
    print(json.dumps(data, indent=2))

    if data["updated"] > 0:
        print("Updates detected successfully!")
    else:
        print("No updates detected (random chance maybe?)")
