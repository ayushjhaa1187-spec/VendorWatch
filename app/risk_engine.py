import math
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from .models import RiskEvent, RiskScore

# Decay constant, lambda = ln(2) / half-life
# We'll set an arbitrary baseline where a severe event halves in impact every 6 months (approx 180 days)
# You can customize decay per category if needed
HALF_LIFE_DAYS = 180.0
DECAY_LAMBDA = math.log(2) / HALF_LIFE_DAYS

# Base impact values for severities 1-5
SEVERITY_IMPACT = {
    5: 50.0,
    4: 30.0,
    3: 15.0,
    2: 5.0,
    1: 2.0
}

# Default Category Weights
CATEGORY_WEIGHTS = {
    "SECURITY": 0.40,
    "OPERATIONAL": 0.20,
    "COMPLIANCE": 0.20,
    "LEGAL": 0.10,
    "GOVERNANCE": 0.10
}

def calculate_time_decay(base_impact: float, occurrence_date: datetime, current_date: datetime) -> float:
    if occurrence_date is None:
        return base_impact

    delta = current_date - occurrence_date
    days_elapsed = delta.total_seconds() / (24 * 3600)

    if days_elapsed < 0:
        return base_impact # Event in future? Don't decay

    # Adjusted_Impact = Base_Severity * e^(-lambda * time_elapsed)
    adjusted_impact = base_impact * math.exp(-DECAY_LAMBDA * days_elapsed)
    return adjusted_impact

def calculate_risk_score(vendor_id: str, db: Session, custom_weights: dict = None):
    weights = custom_weights if custom_weights else CATEGORY_WEIGHTS

    events = db.query(RiskEvent).filter(RiskEvent.vendor_id == vendor_id).all()

    now = datetime.now(timezone.utc)

    component_raw_scores = {
        "SECURITY": 0.0,
        "OPERATIONAL": 0.0,
        "COMPLIANCE": 0.0,
        "LEGAL": 0.0,
        "GOVERNANCE": 0.0
    }

    for event in events:
        base_impact = SEVERITY_IMPACT.get(event.severity, 0.0)

        # Consider confidence score
        confidence = event.confidence_score if event.confidence_score is not None else 1.0
        base_impact *= confidence

        event_date = event.occurrence_date or event.detection_date
        if event_date and event_date.tzinfo is None:
            event_date = event_date.replace(tzinfo=timezone.utc)

        adjusted_impact = calculate_time_decay(base_impact, event_date, now)

        category = event.category.upper() if event.category else ""
        if category in component_raw_scores:
            component_raw_scores[category] += adjusted_impact

    # Cap component scores at 100
    component_scores = {
        "security": min(component_raw_scores["SECURITY"], 100.0),
        "operational": min(component_raw_scores["OPERATIONAL"], 100.0),
        "compliance": min(component_raw_scores["COMPLIANCE"], 100.0),
        "legal": min(component_raw_scores["LEGAL"], 100.0),
        "governance": min(component_raw_scores["GOVERNANCE"], 100.0)
    }

    # Calculate final weighted score
    final_score = (
        component_scores["security"] * weights.get("SECURITY", 0.40) +
        component_scores["operational"] * weights.get("OPERATIONAL", 0.20) +
        component_scores["compliance"] * weights.get("COMPLIANCE", 0.20) +
        component_scores["legal"] * weights.get("LEGAL", 0.10) +
        component_scores["governance"] * weights.get("GOVERNANCE", 0.10)
    )

    final_score = min(final_score, 100.0)

    return {
        "score": round(final_score, 2),
        "component_scores": {k: round(v, 2) for k, v in component_scores.items()},
        "calculated_at": now
    }
