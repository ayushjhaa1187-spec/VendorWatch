# B2B Operations Suite 🏭🛡️

![Build Status](https://img.shields.io/badge/build-passing-success)
![Python Version](https://img.shields.io/badge/python-3.8%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![FastAPI](https://img.shields.io/badge/FastAPI-0.95%2B-009688?style=flat&logo=fastapi&logoColor=white)

A dual-purpose operations suite providing a **Real-Time Catalog Sync** for B2B industrial markets and a **Vendor Risk Monitoring System** for continuous compliance tracking.

This monorepo houses two standalone Minimum Viable Products (MVPs), designed to power modern B2B marketplaces and procurement workflows by combining highly accurate catalog synchronization with proactive risk assessment.

---

## 🚀 Features

### Real-Time Catalog Sync
*   **Scraper Orchestrator**: Manages data ingestion pipelines for target suppliers (e.g., BearingsDirect).
*   **Diff Engine**: Detects intelligent changes for price (`PRICE_UPDATED`), specifications (`SPEC_UPDATED`), and stock levels (`STOCK_UPDATED`) using MD5 hashing.
*   **Normalization Layer**: Sanitizes and structures complex industrial attributes (ID, OD, Width) for consistent cataloging.
*   **Canonical Catalog**: A unified, normalized database of B2B products.

### Vendor Risk Monitoring System
*   **Vendor Risk Ontology**: A comprehensive PostgreSQL schema tracking 5 key risk dimensions: Security, Operational, Compliance, Legal, and Governance.
*   **Dynamic Risk Scoring**: A robust calculation engine (`risk_engine.py`) that applies category weighting and time-decay functions to past events.
*   **Signal Ingestion API**: API endpoints to dynamically ingest risk events (e.g., Data Breaches, Outages) from open-web sources.
*   **Simulation Environment**: Includes a demo script (`demo.py`) to simulate risk event workflows and score adjustments over time.

---

## 🛠️ Tech Stack

*   **Language**: Python 3.8+
*   **Framework**: FastAPI
*   **Database**: SQLite (Sync MVP) / PostgreSQL (Risk MVP) via SQLAlchemy ORM
*   **Data Validation**: Pydantic
*   **Scraping / Requests**: `requests`, `httpx`, `beautifulsoup4`

---

## 📂 Project Structure

```text
.
├── app/                      # Vendor Risk Monitoring System MVP
│   ├── database.py           # Database connection & setup
│   ├── main.py               # FastAPI endpoints for vendors and signals
│   ├── models.py             # SQLAlchemy models for the Risk Ontology
│   ├── risk_engine.py        # Risk score calculation & decay logic
│   └── schemas.py            # Pydantic models for data validation
├── catalog_sync/             # Real-Time Catalog Sync MVP
│   ├── api/                  # API routes for catalog sync
│   ├── config.py             # Configuration (e.g., DATABASE_URL)
│   ├── database.py           # Database setup and session management
│   ├── diff_engine.py        # Change detection logic via MD5
│   ├── main.py               # FastAPI entry point for the Sync API
│   ├── models.py             # SQLAlchemy models (CanonicalProduct, Seller, etc.)
│   ├── normalization.py      # Attribute normalization logic
│   ├── orchestrator.py       # Manages sync and scraping workflows
│   ├── scrapers/             # Mock and actual scraper implementations
│   └── services/             # Core business logic services
├── tests/                    # Integration and unit tests
│   ├── test_integration.py   # FastAPI integration tests
│   └── test_normalization.py # Unit tests for attribute normalization
├── demo.py                   # Simulation script for the Vendor Risk system
├── requirements.txt          # Python dependencies
├── schema.sql                # PostgreSQL schema for Vendor Risk
└── README.md                 # This file
```

---

## ⚙️ Prerequisites

*   Python 3.8 or higher
*   `pip` package manager
*   (Optional) PostgreSQL for the Vendor Risk MVP if not using the SQLite default.

---

## 💻 Installation & Setup

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/your-org/b2b-operations-suite.git
    cd b2b-operations-suite
    ```

2.  **Create a virtual environment (Recommended):**
    ```bash
    python3 -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

---

## 🏃 Usage & Demo Output

### Running the Real-Time Catalog Sync API

1.  Start the FastAPI server:
    ```bash
    uvicorn catalog_sync.main:app --reload
    ```
2.  Trigger a sync for a mock vendor:
    ```bash
    curl -X POST http://127.0.0.1:8000/sync/BearingsDirect
    ```
    **Expected Output:**
    ```json
    {
      "scraped": 3,
      "created": 0,
      "updated": 1,
      "unchanged": 2,
      "events": [
        {
          "sku": "6205-2RS",
          "changes": ["PRICE_UPDATED"],
          "price": 13.5
        }
      ]
    }
    ```
3.  View the populated canonical catalog:
    ```bash
    curl http://127.0.0.1:8000/products
    ```

### Running the Vendor Risk Monitoring System

1.  To run the full simulation demo:
    ```bash
    python demo.py
    ```
2.  *(Optional)* Start the API server for the Risk MVP:
    ```bash
    uvicorn app.main:app --reload --port 8001
    ```
3.  Fetch a dynamic risk score for a vendor:
    ```bash
    curl http://127.0.0.1:8001/vendors/{vendor_id}/risk-score/
    ```
    **Expected Output:**
    ```json
    {
      "vendor_id": "uuid-v4-string",
      "score": 68.5,
      "component_scores": {
        "security": 80.0,
        "operational": 45.0,
        "compliance": 0,
        "legal": 0,
        "governance": 0
      },
      "calculated_at": "2024-01-01T12:00:00Z"
    }
    ```

---

## 🔐 Environment Variables

The application can be configured via environment variables.

| Variable | Description | Default Value | Example |
| :--- | :--- | :--- | :--- |
| `DATABASE_URL` | The SQLAlchemy connection string for the database. | `sqlite:///./catalog.db` | `postgresql://user:pass@localhost/riskdb` |

---

## 📡 API Reference

### Real-Time Catalog Sync API (`/catalog_sync/main.py`)

| Endpoint | Method | Description | Parameters / Body | Returns |
| :--- | :---: | :--- | :--- | :--- |
| `/sync/{seller_name}` | `POST` | Triggers a scrape and sync operation for the specified seller. | `seller_name` (path): String name of the seller (e.g., "BearingsDirect") | JSON indicating success and sync statistics. |
| `/products` | `GET` | Retrieves the complete list of canonical products. | None | A JSON array of product objects with normalized attributes. |

### Vendor Risk API (`/app/main.py`)

| Endpoint | Method | Description | Parameters / Body | Returns |
| :--- | :---: | :--- | :--- | :--- |
| `/vendors/` | `POST` | Registers a new vendor for monitoring. | `VendorCreate` schema (JSON body) | The created `Vendor` object. |
| `/vendors/{vendor_id}/signals/` | `POST` | Ingests a new risk event for a specific vendor and recalculates the risk score. | `vendor_id` (path) <br> `RiskEventCreate` schema (JSON body) | The recorded `RiskEvent`. |
| `/vendors/{vendor_id}/risk-score/` | `GET` | Fetches the current, time-decay adjusted risk score for a vendor. | `vendor_id` (path) | JSON containing `score`, `component_scores`, and `calculated_at`. |

---

## 🤝 Contributing

We welcome contributions!

1.  **Fork** the project.
2.  **Create your Feature Branch** (`git checkout -b feature/AmazingFeature`).
3.  **Commit your Changes** (`git commit -m 'Add some AmazingFeature'`).
4.  **Run Tests** to ensure no regressions:
    ```bash
    python3 -m pytest tests/
    ```
5.  **Push to the Branch** (`git push origin feature/AmazingFeature`).
6.  **Open a Pull Request**.

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
