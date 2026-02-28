from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from . import models, schemas, database, risk_engine, scrapers, diff_engine

models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="Vendor Risk Monitoring API")

def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/vendors/subscribe", response_model=schemas.Vendor)
def subscribe_vendor(subscription: schemas.VendorSubscribe, db: Session = Depends(get_db)):
    # Check if domain already registered
    existing_domain = db.query(models.VendorDomain).filter(models.VendorDomain.domain == subscription.domain).first()
    if existing_domain:
        # Return existing vendor
        vendor = db.query(models.Vendor).filter(models.Vendor.id == existing_domain.vendor_id).first()
        return vendor

    # Create new Vendor
    new_vendor = models.Vendor(
        legal_name=subscription.legal_name or subscription.domain,
        website=f"https://{subscription.domain}"
    )
    db.add(new_vendor)
    db.commit()
    db.refresh(new_vendor)

    # Register Domain
    vendor_domain = models.VendorDomain(
        vendor_id=new_vendor.id,
        domain=subscription.domain,
        is_primary=True
    )
    db.add(vendor_domain)
    db.commit()

    return new_vendor


@app.post("/vendors/{vendor_id}/events", response_model=schemas.RiskEvent)
def create_risk_event(vendor_id: str, event: schemas.RiskEventCreate, db: Session = Depends(get_db)):
    # Verify vendor exists
    db_vendor = db.query(models.Vendor).filter(models.Vendor.id == vendor_id).first()
    if not db_vendor:
        raise HTTPException(status_code=404, detail="Vendor not found")

    # Add event
    db_event = models.RiskEvent(**event.dict(), vendor_id=vendor_id)
    db.add(db_event)
    db.commit()
    db.refresh(db_event)

    # Recalculate Score and Save to History (Snapshot)
    calculation = risk_engine.calculate_risk_score(vendor_id, db)
    risk_score = models.RiskScore(
        vendor_id=vendor_id,
        score=calculation['score'],
        component_scores=calculation['component_scores']
    )
    db.add(risk_score)
    db.commit()

    return db_event


@app.get("/vendors/{domain}/risk-score", response_model=schemas.RiskScoreResponse)
def get_risk_score(domain: str, db: Session = Depends(get_db)):
    # Find vendor by domain
    db_domain = db.query(models.VendorDomain).filter(models.VendorDomain.domain == domain).first()
    if not db_domain:
        raise HTTPException(status_code=404, detail="Vendor domain not found")

    vendor_id = db_domain.vendor_id

    # Calculate score dynamically
    calculation = risk_engine.calculate_risk_score(vendor_id, db)

    return schemas.RiskScoreResponse(
        vendor_id=vendor_id,
        score=calculation['score'],
        component_scores=schemas.ComponentScores(**calculation['component_scores']),
        calculated_at=calculation['calculated_at']
    )

@app.get("/vendors/{domain}/events", response_model=List[schemas.RiskEvent])
def get_vendor_events(
    domain: str,
    limit: int = Query(10, le=100),
    offset: int = 0,
    category: Optional[str] = None,
    db: Session = Depends(get_db)
):
    # Find vendor by domain
    db_domain = db.query(models.VendorDomain).filter(models.VendorDomain.domain == domain).first()
    if not db_domain:
        raise HTTPException(status_code=404, detail="Vendor domain not found")

    vendor_id = db_domain.vendor_id

    query = db.query(models.RiskEvent).filter(models.RiskEvent.vendor_id == vendor_id)

    if category:
        query = query.filter(models.RiskEvent.category == category.upper())

    events = query.order_by(models.RiskEvent.detection_date.desc()).offset(offset).limit(limit).all()

    return events

from . import scrapers, diff_engine

@app.post("/vendors/{vendor_id}/trigger-scrapers")
def trigger_scrapers(vendor_id: str, db: Session = Depends(get_db)):
    # Find vendor domain
    db_domain = db.query(models.VendorDomain).filter(models.VendorDomain.vendor_id == vendor_id).first()
    if not db_domain:
        raise HTTPException(status_code=404, detail="Vendor domain not found")

    domain = db_domain.domain
    events_generated = []

    # 1. Scrape Status Page
    status_data = scrapers.scrape_status_page(domain)
    if status_data.get("status") != "operational":
        event = models.RiskEvent(
            vendor_id=vendor_id,
            category=status_data.get("category"),
            event_type=status_data.get("event_type"),
            summary=status_data.get("message"),
            severity=status_data.get("severity"),
            confidence_score=0.9
        )
        db.add(event)
        events_generated.append(event)

    # 2. Scrape Security Page
    security_data = scrapers.scrape_security_page(domain)
    if security_data.get("status") != "secure":
        event = models.RiskEvent(
            vendor_id=vendor_id,
            category=security_data.get("category"),
            event_type=security_data.get("event_type"),
            summary=security_data.get("message"),
            severity=security_data.get("severity"),
            confidence_score=0.85
        )
        db.add(event)
        events_generated.append(event)

    # 3. Scrape and Diff Policy
    policy_data = scrapers.scrape_policy_page(domain)
    new_text = policy_data.get("text")

    # Check if policy exists in db
    db_policy = db.query(models.Policy).filter(
        models.Policy.vendor_id == vendor_id,
        models.Policy.policy_type == "PRIVACY"
    ).first()

    old_text = ""
    if db_policy:
        # Get latest version text
        latest_version = db.query(models.PolicyVersion).filter(
            models.PolicyVersion.policy_id == db_policy.id
        ).order_by(models.PolicyVersion.captured_at.desc()).first()
        if latest_version:
            old_text = latest_version.content_text
    else:
        # Create policy record
        db_policy = models.Policy(
            vendor_id=vendor_id,
            policy_type="PRIVACY",
            url=policy_data.get("url")
        )
        db.add(db_policy)
        db.commit()
        db.refresh(db_policy)

    diff_result = diff_engine.compare_policies(old_text, new_text)

    if diff_result.get("changed"):
        # Save new version
        new_version = models.PolicyVersion(
            policy_id=db_policy.id,
            content_text=new_text,
            content_hash=diff_engine.calculate_hash(new_text)
        )
        db.add(new_version)
        db.commit()

        # Save diff if there was an old version
        if old_text:
            # We don't have previous_version_id easily available in this simplified logic,
            # so we'll just log the risk event. A full implementation would link PolicyDiff.

            event = models.RiskEvent(
                vendor_id=vendor_id,
                category="LEGAL",
                event_type="POLICY_UPDATED",
                summary=diff_result.get("diff_summary"),
                severity=diff_result.get("materiality_score"),
                confidence_score=1.0, # High confidence as it's a direct text diff
                event_metadata={"change_category": diff_result.get("change_category")}
            )
            db.add(event)
            events_generated.append(event)

    db.commit()

    # Recalculate Risk Score if events generated
    if events_generated:
        calculation = risk_engine.calculate_risk_score(vendor_id, db)
        risk_score = models.RiskScore(
            vendor_id=vendor_id,
            score=calculation['score'],
            component_scores=calculation['component_scores']
        )
        db.add(risk_score)
        db.commit()

    return {"message": f"Triggered scrapers. Generated {len(events_generated)} events."}
