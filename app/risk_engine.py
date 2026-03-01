from sqlalchemy.orm import Session
from .models import RiskEvent, RiskScore
from datetime import datetime

# Severity Impact Score Constants
CRITICAL_IMPACT_SCORE = 50
HIGH_IMPACT_SCORE = 30
MEDIUM_IMPACT_SCORE = 15
LOW_IMPACT_SCORE = 5

def calculate_risk_score(vendor_id: str, db: Session):
    events = db.query(RiskEvent).filter(RiskEvent.vendor_id == vendor_id).all()

    total_score = 0
    security_score = 0
    operational_score = 0
    compliance_score = 0
    legal_score = 0
    governance_score = 0

    for event in events:
        impact = 0
        if event.severity == 5:
            impact = CRITICAL_IMPACT_SCORE
        elif event.severity == 4:
            impact = HIGH_IMPACT_SCORE
        elif event.severity == 3:
            impact = MEDIUM_IMPACT_SCORE
        elif event.severity <= 2:
            impact = LOW_IMPACT_SCORE

        # Simple Logic: Add impact to total score
        # Ideally we would apply time decay here
        total_score += impact

        # Component scores
        if event.category == 'SECURITY':
            security_score += impact
        elif event.category == 'OPERATIONAL':
            operational_score += impact
        elif event.category == 'COMPLIANCE':
            compliance_score += impact
        elif event.category == 'LEGAL':
            legal_score += impact
        elif event.category == 'GOVERNANCE':
            governance_score += impact

    # Cap score at 100
    final_score = min(total_score, 100)

    component_scores = {
        "security": min(security_score, 100),
        "operational": min(operational_score, 100),
        "compliance": min(compliance_score, 100),
        "legal": min(legal_score, 100),
        "governance": min(governance_score, 100)
    }

    # Store the calculation (optional, or just return it)
    # We will return it for now, the caller can save it if needed

    return {
        "score": final_score,
        "component_scores": component_scores,
        "calculated_at": datetime.now()
    }
