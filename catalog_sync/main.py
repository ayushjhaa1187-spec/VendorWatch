from fastapi import FastAPI, Depends, HTTPException, Security
from fastapi.security.api_key import APIKeyHeader
from sqlalchemy.orm import Session
from typing import List, Any
from .database import get_db, engine, Base
from .models import CanonicalProduct, Seller
from .orchestrator import Orchestrator
from .config import settings

# Ensure tables are created
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Catalog Sync Service")

API_KEY_NAME = "X-API-Key"
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)

async def get_api_key(api_key: str = Security(api_key_header)):
    if not api_key:
        raise HTTPException(status_code=403, detail="Could not validate credentials: API Key missing")
    if api_key != settings.API_KEY:
        raise HTTPException(status_code=403, detail="Could not validate credentials: API Key invalid")
    return api_key

@app.post("/sync/{seller_name}")
def sync_seller(seller_name: str, db: Session = Depends(get_db), api_key: str = Depends(get_api_key)):
    """
    Triggers a sync for a specific seller.
    """
    orchestrator = Orchestrator(db)
    # Check if seller exists or if it's our mock one
    if seller_name == "BearingsDirect":
        # Ensure it exists
        seller = db.query(Seller).filter(Seller.name == seller_name).first()
        if not seller:
            seller = Seller(name="BearingsDirect", base_url="https://bearingsdirect.mock")
            db.add(seller)
            db.commit()

    try:
        result = orchestrator.run_sync(seller_name)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/products", response_model=List[dict])
def get_products(db: Session = Depends(get_db)):
    """
    Returns the current canonical catalog.
    """
    products = db.query(CanonicalProduct).all()
    results = []
    for p in products:
        results.append({
            "id": p.id,
            "sku": p.sku,
            "name": p.name,
            "attributes": p.attributes,
            "price": p.price,
            "stock": p.stock_status,
            "last_updated": p.last_updated
        })
    return results

@app.get("/")
def read_root():
    return {"message": "Catalog Sync Service is running"}
