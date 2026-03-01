from fastapi import FastAPI, Depends, HTTPException, Security
from fastapi.security.api_key import APIKeyHeader
import os
import secrets
from sqlalchemy.orm import Session
from typing import List

from . import models, schemas, database, risk_engine

models.Base.metadata.create_all(bind=database.engine)

app = FastAPI()


API_KEY_NAME = "X-API-Key"
API_KEY = os.getenv("API_KEY")
if not API_KEY:
    raise RuntimeError("API_KEY environment variable is not set")

api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)

async def get_api_key(api_key_header: str = Security(api_key_header)):
    if api_key_header and secrets.compare_digest(api_key_header, API_KEY):
        return api_key_header
    else:
        raise HTTPException(
            status_code=403, detail="Could not validate credentials"
        )

def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/vendors/", response_model=schemas.Vendor)
def create_vendor(vendor: schemas.VendorCreate, db: Session = Depends(get_db), api_key: str = Security(get_api_key)):
    db_vendor = models.Vendor(**vendor.dict())
    db.add(db_vendor)
    db.commit()
    db.refresh(db_vendor)
    return db_vendor

@app.post("/vendors/{vendor_id}/signals/", response_model=schemas.RiskEvent)
def create_risk_event(vendor_id: str, event: schemas.RiskEventCreate, db: Session = Depends(get_db), api_key: str = Security(get_api_key)):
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
def get_risk_score(vendor_id: str, db: Session = Depends(get_db), api_key: str = Security(get_api_key)):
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
