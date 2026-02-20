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
