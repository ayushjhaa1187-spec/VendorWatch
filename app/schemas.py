from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime
from uuid import UUID

class VendorBase(BaseModel):
    legal_name: str
    industry: Optional[str] = None
    country: Optional[str] = None
    website: Optional[str] = None

class VendorCreate(VendorBase):
    pass

class VendorSubscribe(BaseModel):
    domain: str
    legal_name: Optional[str] = None

class Vendor(VendorBase):
    id: str
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class RiskEventBase(BaseModel):
    category: str # SECURITY, OPERATIONAL, COMPLIANCE, LEGAL, GOVERNANCE
    event_type: str # DATA_BREACH, OUTAGE, CVE, FINE, POLICY_UPDATE
    summary: Optional[str] = None
    description: Optional[str] = None
    severity: int = Field(..., ge=1, le=5)
    confidence_score: float = Field(..., ge=0.0, le=1.0)
    occurrence_date: Optional[datetime] = None
    source_url: Optional[str] = None
    event_metadata: Optional[Dict] = None

class RiskEventCreate(RiskEventBase):
    pass

class RiskEvent(RiskEventBase):
    id: str
    vendor_id: str
    detection_date: datetime

    class Config:
        from_attributes = True

class ComponentScores(BaseModel):
    security: float
    operational: float
    compliance: float
    legal: float
    governance: float

class RiskScoreResponse(BaseModel):
    vendor_id: str
    score: float
    component_scores: ComponentScores
    calculated_at: datetime

    class Config:
        from_attributes = True
