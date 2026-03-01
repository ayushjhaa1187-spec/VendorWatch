from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def main():
    print("--- Vendor Risk Monitoring Demo ---")

    # 1. Create a Vendor
    print("\n1. Creating Vendor 'Acme Corp'...")
    vendor_data = {
        "legal_name": "Acme Corp",
        "industry": "SaaS",
        "country": "USA",
        "website": "https://acme.com"
    }
    response = client.post("/vendors/", json=vendor_data, headers={"X-API-Key": "secure-api-key"})
    if response.status_code == 200:
        vendor = response.json()
        print(f"   Success: Vendor created with ID: {vendor['id']}")
    else:
        print(f"   Error: {response.text}")
        return

    vendor_id = vendor['id']

    # 2. Check Initial Risk Score
    print("\n2. Checking Initial Risk Score...")
    response = client.get(f"/vendors/{vendor_id}/risk-score/", headers={"X-API-Key": "secure-api-key"})
    if response.status_code == 200:
        score_data = response.json()
        print(f"   Score: {score_data['score']} (Should be 0)")
        print(f"   Details: {score_data['component_scores']}")
    else:
        print(f"   Error: {response.text}")

    # 3. Ingest Data Breach (High Impact)
    print("\n3. Ingesting 'Data Breach' Signal...")
    event_data = {
        "category": "SECURITY",
        "event_type": "DATA_BREACH",
        "summary": "Customer database exposed due to misconfiguration",
        "severity": 5, # Critical
        "confidence_score": 0.95,
        "source_url": "https://news.ycombinator.com/item?id=12345"
    }
    response = client.post(f"/vendors/{vendor_id}/signals/", json=event_data, headers={"X-API-Key": "secure-api-key"})
    if response.status_code == 200:
        print("   Success: Signal recorded.")
    else:
        print(f"   Error: {response.text}")

    # 4. Check Risk Score (Should increase)
    print("\n4. Checking Risk Score (after breach)...")
    response = client.get(f"/vendors/{vendor_id}/risk-score/", headers={"X-API-Key": "secure-api-key"})
    if response.status_code == 200:
        score_data = response.json()
        print(f"   Score: {score_data['score']} (Should be ~50)")
        print(f"   Details: {score_data['component_scores']}")
    else:
        print(f"   Error: {response.text}")

    # 5. Ingest Policy Change (Medium Impact)
    print("\n5. Ingesting 'Policy Change' Signal...")
    event_data = {
        "category": "LEGAL",
        "event_type": "TOS_UPDATE",
        "summary": "Added binding arbitration clause",
        "severity": 2, # Low/Medium
        "confidence_score": 1.0,
        "source_url": "https://acme.com/tos-diff"
    }
    response = client.post(f"/vendors/{vendor_id}/signals/", json=event_data, headers={"X-API-Key": "secure-api-key"})
    if response.status_code == 200:
        print("   Success: Signal recorded.")
    else:
        print(f"   Error: {response.text}")

    # 6. Check Risk Score (Should increase further)
    print("\n6. Checking Risk Score (after policy change)...")
    response = client.get(f"/vendors/{vendor_id}/risk-score/", headers={"X-API-Key": "secure-api-key"})
    if response.status_code == 200:
        score_data = response.json()
        print(f"   Score: {score_data['score']} (Should be ~55)")
        print(f"   Details: {score_data['component_scores']}")
    else:
        print(f"   Error: {response.text}")

if __name__ == "__main__":
    main()
