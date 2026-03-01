from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from . import models, schemas, database, risk_engine

models.Base.metadata.create_all(bind=database.engine)

app = FastAPI()

def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/vendors/", response_model=schemas.Vendor)
def create_vendor(vendor: schemas.VendorCreate, db: Session = Depends(get_db)):
    db_vendor = models.Vendor(**vendor.dict())
    db.add(db_vendor)
    db.commit()
    db.refresh(db_vendor)
    return db_vendor

@app.post("/vendors/{vendor_id}/signals/", response_model=schemas.RiskEvent)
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

@app.get("/vendors/{vendor_id}/risk-score/", response_model=schemas.RiskScoreResponse)
def get_risk_score(vendor_id: str, db: Session = Depends(get_db)):
    db_vendor = db.query(models.Vendor).filter(models.Vendor.id == vendor_id).first()
    if not db_vendor:
        raise HTTPException(status_code=404, detail="Vendor not found")

    # Calculate score dynamically
    calculation = risk_engine.calculate_risk_score(vendor_id, db)

    return {
        "vendor_id": vendor_id,
        "score": calculation['score'],
        "component_scores": calculation['component_scores'],
        "calculated_at": calculation['calculated_at']
    }
