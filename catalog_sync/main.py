import logging
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Any
from .database import get_db, engine, Base
from .models import CanonicalProduct, Seller
from .orchestrator import Orchestrator

logger = logging.getLogger(__name__)

# Ensure tables are created
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Catalog Sync Service")

@app.post("/sync/{seller_name}")
def sync_seller(seller_name: str, db: Session = Depends(get_db)):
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
        logger.error(f"Error syncing seller {seller_name}: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="An internal server error occurred.")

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
