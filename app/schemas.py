from pydantic import BaseModel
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

class Vendor(VendorBase):
    id: str
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class RiskEventBase(BaseModel):
    category: str
    event_type: str
    summary: Optional[str] = None
    description: Optional[str] = None
    severity: int
    confidence_score: float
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

class RiskScoreResponse(BaseModel):
    vendor_id: str
    score: int
    component_scores: Dict[str, int]
    calculated_at: datetime

    class Config:
        from_attributes = True
