from sqlalchemy.orm import Session
from .models import RiskEvent, RiskScore
from datetime import datetime

def calculate_risk_score(vendor_id: str, db: Session):
    events = db.query(RiskEvent).filter(RiskEvent.vendor_id == vendor_id).all()

    total_score = 0
    component_scores = {
        "security": 0,
        "operational": 0,
        "compliance": 0,
        "legal": 0,
        "governance": 0
    }

    for event in events:
        impact = 0
        if event.severity == 5:
            impact = 50
        elif event.severity == 4:
            impact = 30
        elif event.severity == 3:
            impact = 15
        elif event.severity <= 2:
            impact = 5

        # Simple Logic: Add impact to total score
        # Ideally we would apply time decay here
        total_score += impact

        # Component scores
        if event.category:
            category_lower = event.category.lower()
            if category_lower in component_scores:
                component_scores[category_lower] += impact

    # Cap score at 100
    final_score = min(total_score, 100)

    for category in component_scores:
        component_scores[category] = min(component_scores[category], 100)

    # Store the calculation (optional, or just return it)
    # We will return it for now, the caller can save it if needed

    return {
        "score": final_score,
        "component_scores": component_scores,
        "calculated_at": datetime.now()
    }
