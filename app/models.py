from sqlalchemy import Boolean, Column, ForeignKey, Integer, String, DateTime, Text, Float, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid

from .database import Base

def generate_uuid():
    return str(uuid.uuid4())

class Vendor(Base):
    __tablename__ = "vendors"

    id = Column(String, primary_key=True, default=generate_uuid)
    legal_name = Column(String, nullable=False)
    industry = Column(String)
    country = Column(String)
    website = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    domains = relationship("VendorDomain", back_populates="vendor")
    risk_events = relationship("RiskEvent", back_populates="vendor")
    policies = relationship("Policy", back_populates="vendor")
    risk_scores = relationship("RiskScore", back_populates="vendor")

class VendorDomain(Base):
    __tablename__ = "vendor_domains"

    id = Column(String, primary_key=True, default=generate_uuid)
    vendor_id = Column(String, ForeignKey("vendors.id"))
    domain = Column(String, unique=True, index=True)
    is_primary = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    vendor = relationship("Vendor", back_populates="domains")

class RiskEvent(Base):
    __tablename__ = "risk_events"

    id = Column(String, primary_key=True, default=generate_uuid)
    vendor_id = Column(String, ForeignKey("vendors.id"))
    category = Column(String, nullable=False) # SECURITY, OPERATIONAL, etc.
    event_type = Column(String, nullable=False) # DATA_BREACH, OUTAGE, etc.
    summary = Column(Text)
    description = Column(Text)
    severity = Column(Integer) # 1-5
    confidence_score = Column(Float) # 0.0-1.0
    occurrence_date = Column(DateTime(timezone=True))
    detection_date = Column(DateTime(timezone=True), server_default=func.now())
    source_url = Column(String)
    event_metadata = Column(JSON) # JSONB in Postgres, JSON in SQLite/SQLAlchemy generic

    vendor = relationship("Vendor", back_populates="risk_events")

class Policy(Base):
    __tablename__ = "policies"

    id = Column(String, primary_key=True, default=generate_uuid)
    vendor_id = Column(String, ForeignKey("vendors.id"))
    policy_type = Column(String, nullable=False) # PRIVACY, TOS, etc.
    url = Column(String)
    last_checked = Column(DateTime(timezone=True))
    current_hash = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    vendor = relationship("Vendor", back_populates="policies")
    versions = relationship("PolicyVersion", back_populates="policy")

class PolicyVersion(Base):
    __tablename__ = "policy_versions"

    id = Column(String, primary_key=True, default=generate_uuid)
    policy_id = Column(String, ForeignKey("policies.id"))
    content_text = Column(Text)
    content_hash = Column(String)
    diff_summary = Column(Text)
    change_magnitude = Column(Integer)
    captured_at = Column(DateTime(timezone=True), server_default=func.now())

    policy = relationship("Policy", back_populates="versions")

class RiskScore(Base):
    __tablename__ = "risk_scores"

    id = Column(String, primary_key=True, default=generate_uuid)
    vendor_id = Column(String, ForeignKey("vendors.id"))
    score = Column(Integer) # 0-100
    component_scores = Column(JSON)
    calculated_at = Column(DateTime(timezone=True), server_default=func.now())

    vendor = relationship("Vendor", back_populates="risk_scores")
