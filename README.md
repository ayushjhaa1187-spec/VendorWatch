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
