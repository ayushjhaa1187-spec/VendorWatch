# Multi-MVP Repository

This repository contains two MVPs:
1. **Real-Time Catalog Sync**
2. **Vendor Risk Monitoring System**

---

# Real-Time Catalog Sync (MVP)

A "Catalog Sync as a Service" MVP focusing on Industrial Bearings.

## Features
- **Scraper Orchestrator**: Manages mock scraper for "BearingsDirect".
- **Diff Engine**: Detects Price, Spec, and Stock changes.
- **Normalization Layer**: Normalizes bearing attributes (ID, OD, Width, etc.).
- **Canonical Catalog**: Stores clean, normalized data.
- **API**: Exposes sync trigger and catalog retrieval.

## Setup
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the server:
   ```bash
   uvicorn catalog_sync.main:app --reload
   ```

## Usage
1. Trigger Sync:
   ```bash
   curl -X POST http://127.0.0.1:8000/sync/BearingsDirect
   ```

2. View Products:
   ```bash
   curl http://127.0.0.1:8000/products
   ```

## Testing
Run the integration test:
```bash
python3 tests/test_integration.py
```

---

# Vendor Risk Monitoring System

This is an MVP implementation of the "Compliance & Risk Monitoring from the Open Web" system.

## Project Structure

- `schema.sql`: The PostgreSQL schema defining the Vendor Risk Ontology.
- `app/`: The Python application code (FastAPI + SQLAlchemy).
  - `models.py`: SQLAlchemy models reflecting the schema.
  - `risk_engine.py`: Logic for calculating risk scores based on events.
  - `main.py`: API endpoints for managing vendors and signals.
  - `schemas.py`: Pydantic models for data validation.
- `demo.py`: A demonstration script that simulates the workflow.

## Running the Demo

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the demo script:
   ```bash
   python demo.py
   ```

## API Endpoints

- `POST /vendors/`: Create a new vendor to monitor.
- `POST /vendors/{vendor_id}/signals/`: Ingest a risk signal (e.g., Data Breach, Policy Change).
- `GET /vendors/{vendor_id}/risk-score/`: Retrieve the current risk score and component breakdown.

## Ontology

The system tracks:
- **Security Risk**: Data breaches, vulnerabilities.
- **Operational Risk**: Outages, performance issues.
- **Compliance Risk**: Certification changes (SOC2, ISO).
- **Legal Risk**: Lawsuits, regulatory fines.
- **Governance Risk**: Policy changes (ToS, Privacy Policy).

Each event contributes to the risk score based on its severity (1-5).
