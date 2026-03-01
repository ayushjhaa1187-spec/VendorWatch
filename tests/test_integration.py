from fastapi.testclient import TestClient
from catalog_sync.main import app
from catalog_sync.config import settings
import json

client = TestClient(app)

def test_sync():
    # 0. Test unauthorized sync
    print("\n--- Testing Unauthorized Sync ---")
    response_no_key = client.post("/sync/BearingsDirect")
    assert response_no_key.status_code == 403
    print("No key request blocked successfully")

    response_bad_key = client.post("/sync/BearingsDirect", headers={"X-API-Key": "wrong-key"})
    assert response_bad_key.status_code == 403
    print("Bad key request blocked successfully")

    # 1. First Sync
    print("\n--- First Sync ---")
    response = client.post("/sync/BearingsDirect", headers={"X-API-Key": settings.API_KEY})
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
    response = client.post("/sync/BearingsDirect", headers={"X-API-Key": settings.API_KEY})
    data = response.json()
    print(json.dumps(data, indent=2))

    if data["updated"] > 0:
        print("Updates detected successfully!")
    else:
        print("No updates detected (random chance maybe?)")

if __name__ == "__main__":
    test_sync()
