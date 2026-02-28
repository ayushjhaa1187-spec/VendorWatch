from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def main():
    print("--- Vendor Risk Monitoring Demo ---")

    # 1. Subscribe to a Vendor
    print("\n1. Subscribing to 'acme.com'...")
    vendor_data = {
        "domain": "acme.com",
        "legal_name": "Acme Corp"
    }
    response = client.post("/vendors/subscribe", json=vendor_data)
    if response.status_code == 200:
        vendor = response.json()
        print(f"   Success: Vendor created/found with ID: {vendor['id']}")
    else:
        print(f"   Error: {response.text}")
        return

    vendor_id = vendor['id']

    # 2. Check Initial Risk Score
    print("\n2. Checking Initial Risk Score...")
    response = client.get(f"/vendors/acme.com/risk-score")
    if response.status_code == 200:
        score_data = response.json()
        print(f"   Score: {score_data['score']} (Should be 0.0)")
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
    response = client.post(f"/vendors/{vendor_id}/events", json=event_data)
    if response.status_code == 200:
        print("   Success: Signal recorded.")
    else:
        print(f"   Error: {response.text}")

    # 4. Check Risk Score (Should increase)
    print("\n4. Checking Risk Score (after breach)...")
    response = client.get(f"/vendors/acme.com/risk-score")
    if response.status_code == 200:
        score_data = response.json()
        print(f"   Score: {score_data['score']}")
        print(f"   Details: {score_data['component_scores']}")
    else:
        print(f"   Error: {response.text}")

    # 5. Trigger Scrapers (Mocked)
    print("\n5. Triggering Scrapers for 'acme.com'...")
    response = client.post(f"/vendors/{vendor_id}/trigger-scrapers")
    if response.status_code == 200:
        print("   Success: Scrapers triggered.")
    else:
        print(f"   Error: {response.text}")

    # 6. Check Risk Score (Should increase further if scrapers found issues)
    print("\n6. Checking Risk Score (after scrapers)...")
    response = client.get(f"/vendors/acme.com/risk-score")
    if response.status_code == 200:
        score_data = response.json()
        print(f"   Score: {score_data['score']}")
        print(f"   Details: {score_data['component_scores']}")
    else:
        print(f"   Error: {response.text}")

    # 7. Check Events List
    print("\n7. Checking Events List...")
    response = client.get(f"/vendors/acme.com/events")
    if response.status_code == 200:
        events = response.json()
        print(f"   Count: {len(events)}")
        for e in events:
            print(f"   - {e['category']}: {e['event_type']} (Severity: {e['severity']})")
    else:
        print(f"   Error: {response.text}")


if __name__ == "__main__":
    main()
