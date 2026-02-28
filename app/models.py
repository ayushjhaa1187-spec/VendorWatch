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
    certifications = relationship("Certification", back_populates="vendor")
    regulatory_actions = relationship("RegulatoryAction", back_populates="vendor")
    litigation_cases = relationship("LitigationCase", back_populates="vendor")

    # Relationships for Vendor Graph
    # parent_id = Column(String, ForeignKey("vendors.id"), nullable=True)
    # parent = relationship("Vendor", remote_side=[id], backref="subsidiaries")

class VendorDomain(Base):
    __tablename__ = "vendor_domains"

    id = Column(String, primary_key=True, default=generate_uuid)
    vendor_id = Column(String, ForeignKey("vendors.id"))
    domain = Column(String, unique=True, index=True)
    is_primary = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    vendor = relationship("Vendor", back_populates="domains")

class VendorRelationship(Base):
    __tablename__ = "vendor_relationships"

    id = Column(String, primary_key=True, default=generate_uuid)
    parent_vendor_id = Column(String, ForeignKey("vendors.id"))
    child_vendor_id = Column(String, ForeignKey("vendors.id"))
    relationship_type = Column(String) # SUBPROCESSOR, SUBSIDIARY
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class RiskEvent(Base):
    __tablename__ = "risk_events"

    id = Column(String, primary_key=True, default=generate_uuid)
    vendor_id = Column(String, ForeignKey("vendors.id"))
    category = Column(String, nullable=False) # SECURITY, OPERATIONAL, COMPLIANCE, LEGAL, GOVERNANCE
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

class EventSource(Base):
    __tablename__ = "event_sources"

    id = Column(String, primary_key=True, default=generate_uuid)
    event_id = Column(String, ForeignKey("risk_events.id"))
    source_type = Column(String) # STATUS_PAGE, NEWS, REGULATOR
    url = Column(String)
    scraped_at = Column(DateTime(timezone=True), server_default=func.now())

class EventClassification(Base):
    __tablename__ = "event_classifications"

    id = Column(String, primary_key=True, default=generate_uuid)
    event_id = Column(String, ForeignKey("risk_events.id"))
    risk_factor = Column(String) # CONFIDENTIALITY, AVAILABILITY, INTEGRITY, REGULATORY, LEGAL, FINANCIAL
    weight = Column(Float)

class Policy(Base):
    __tablename__ = "policies"

    id = Column(String, primary_key=True, default=generate_uuid)
    vendor_id = Column(String, ForeignKey("vendors.id"))
    policy_type = Column(String, nullable=False) # PRIVACY, TOS, DPA, SUBPROCESSOR_LIST
    url = Column(String)
    last_checked = Column(DateTime(timezone=True))
    current_hash = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    vendor = relationship("Vendor", back_populates="policies")
    versions = relationship("PolicyVersion", back_populates="policy")
    diffs = relationship("PolicyDiff", back_populates="policy")

class PolicyVersion(Base):
    __tablename__ = "policy_versions"

    id = Column(String, primary_key=True, default=generate_uuid)
    policy_id = Column(String, ForeignKey("policies.id"))
    content_text = Column(Text)
    content_hash = Column(String)
    captured_at = Column(DateTime(timezone=True), server_default=func.now())

    policy = relationship("Policy", back_populates="versions")

class PolicyDiff(Base):
    __tablename__ = "policy_diffs"

    id = Column(String, primary_key=True, default=generate_uuid)
    policy_id = Column(String, ForeignKey("policies.id"))
    previous_version_id = Column(String, ForeignKey("policy_versions.id"))
    new_version_id = Column(String, ForeignKey("policy_versions.id"))
    change_category = Column(String) # JURISDICTION_CHANGE, DATA_USAGE_EXPANSION
    materiality_score = Column(Integer)
    diff_summary = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    policy = relationship("Policy", back_populates="diffs")

class Certification(Base):
    __tablename__ = "certifications"

    id = Column(String, primary_key=True, default=generate_uuid)
    vendor_id = Column(String, ForeignKey("vendors.id"))
    certification_type = Column(String) # SOC2, ISO27001, HIPAA
    status = Column(String) # ACTIVE, CLAIMED, REMOVED
    last_verified = Column(DateTime(timezone=True))
    verification_source = Column(String)

    vendor = relationship("Vendor", back_populates="certifications")

class RegulatoryAction(Base):
    __tablename__ = "regulatory_actions"

    id = Column(String, primary_key=True, default=generate_uuid)
    vendor_id = Column(String, ForeignKey("vendors.id"))
    regulator_name = Column(String)
    jurisdiction = Column(String)
    action_type = Column(String)
    penalty_amount = Column(Float)
    status = Column(String)

    vendor = relationship("Vendor", back_populates="regulatory_actions")

class LitigationCase(Base):
    __tablename__ = "litigation_cases"

    id = Column(String, primary_key=True, default=generate_uuid)
    vendor_id = Column(String, ForeignKey("vendors.id"))
    case_type = Column(String)
    court_jurisdiction = Column(String)
    case_status = Column(String)
    materiality_estimate = Column(String)

    vendor = relationship("Vendor", back_populates="litigation_cases")

class RiskScore(Base):
    __tablename__ = "risk_scores"

    id = Column(String, primary_key=True, default=generate_uuid)
    vendor_id = Column(String, ForeignKey("vendors.id"))
    score = Column(Float) # 0-100, float to support precise calculations
    component_scores = Column(JSON)
    calculated_at = Column(DateTime(timezone=True), server_default=func.now())

    vendor = relationship("Vendor", back_populates="risk_scores")
