-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Vendors table
CREATE TABLE vendors (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    legal_name VARCHAR(255) NOT NULL,
    industry VARCHAR(100),
    country VARCHAR(100),
    website VARCHAR(255),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Vendor Domains (for scraping targets)
CREATE TABLE vendor_domains (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    vendor_id UUID REFERENCES vendors(id) ON DELETE CASCADE,
    domain VARCHAR(255) NOT NULL UNIQUE,
    is_primary BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Risk Event Categories (Security, Operational, Compliance, Legal, Governance)
CREATE TYPE risk_category AS ENUM (
    'SECURITY',
    'OPERATIONAL',
    'COMPLIANCE',
    'LEGAL',
    'GOVERNANCE'
);

-- Risk Events Table (The core signal storage)
CREATE TABLE risk_events (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    vendor_id UUID REFERENCES vendors(id) ON DELETE CASCADE,
    category risk_category NOT NULL,
    event_type VARCHAR(100) NOT NULL, -- e.g., 'DATA_BREACH', 'OUTAGE', 'FINE', 'POLICY_CHANGE'
    summary TEXT,
    description TEXT,
    severity INTEGER CHECK (severity BETWEEN 1 AND 5), -- 1=Low, 5=Critical
    confidence_score DECIMAL(3, 2) CHECK (confidence_score BETWEEN 0 AND 1), -- 0.0 to 1.0
    occurrence_date TIMESTAMP WITH TIME ZONE,
    detection_date TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    source_url VARCHAR(1024),
    event_metadata JSONB -- Flexible storage for specific attributes (e.g., CVE ID, outage duration)
);

-- Policies Table (To track ToS, Privacy Policy, etc.)
CREATE TABLE policies (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    vendor_id UUID REFERENCES vendors(id) ON DELETE CASCADE,
    policy_type VARCHAR(50) NOT NULL, -- 'PRIVACY', 'TOS', 'DPA', 'SUBPROCESSORS'
    url VARCHAR(1024),
    last_checked TIMESTAMP WITH TIME ZONE,
    current_hash VARCHAR(64), -- SHA256 of content
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(vendor_id, policy_type)
);

-- Policy Versions (History of changes)
CREATE TABLE policy_versions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    policy_id UUID REFERENCES policies(id) ON DELETE CASCADE,
    content_text TEXT, -- Or link to object storage
    content_hash VARCHAR(64) NOT NULL,
    diff_summary TEXT, -- Generated summary of what changed
    change_magnitude INTEGER CHECK (change_magnitude BETWEEN 1 AND 10), -- Estimated impact
    captured_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Certifications (Compliance status)
CREATE TABLE certifications (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    vendor_id UUID REFERENCES vendors(id) ON DELETE CASCADE,
    cert_type VARCHAR(50) NOT NULL, -- 'SOC2', 'ISO27001', 'PCI-DSS'
    status VARCHAR(20) CHECK (status IN ('ACTIVE', 'EXPIRED', 'REVOKED', 'CLAIMED')),
    valid_until TIMESTAMP WITH TIME ZONE,
    last_verified TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Risk Scores (Historical snapshot)
CREATE TABLE risk_scores (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    vendor_id UUID REFERENCES vendors(id) ON DELETE CASCADE,
    score INTEGER CHECK (score BETWEEN 0 AND 100), -- 0=Low Risk, 100=High Risk
    component_scores JSONB, -- Breakdown: { "security": 40, "legal": 10 ... }
    calculated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for performance
CREATE INDEX idx_risk_events_vendor ON risk_events(vendor_id);
CREATE INDEX idx_risk_events_date ON risk_events(occurrence_date);
CREATE INDEX idx_risk_scores_vendor ON risk_scores(vendor_id);
CREATE INDEX idx_policies_vendor ON policies(vendor_id);
