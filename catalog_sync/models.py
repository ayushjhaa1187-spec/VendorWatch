from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, Float, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base

class Seller(Base):
    __tablename__ = "sellers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    base_url = Column(String)

    snapshots = relationship("ProductSnapshot", back_populates="seller")
    products = relationship("CanonicalProduct", back_populates="seller")

class ProductSnapshot(Base):
    __tablename__ = "product_snapshots"

    id = Column(Integer, primary_key=True, index=True)
    seller_id = Column(Integer, ForeignKey("sellers.id"))
    url = Column(String, index=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())

    # Hashes for change detection
    hash_specs = Column(String)
    hash_price = Column(String)
    hash_stock = Column(String)

    # Raw data
    raw_data = Column(JSON) # Storing parsed raw data instead of just HTML blob for easier processing

    seller = relationship("Seller", back_populates="snapshots")

class CanonicalProduct(Base):
    __tablename__ = "canonical_products"

    id = Column(Integer, primary_key=True, index=True)
    seller_id = Column(Integer, ForeignKey("sellers.id"))
    original_snapshot_id = Column(Integer, ForeignKey("product_snapshots.id"))

    sku = Column(String, index=True)
    name = Column(String)

    # Normalized Attributes
    attributes = Column(JSON) # inner_diameter_mm, etc.

    price = Column(Float)
    currency = Column(String, default="USD")
    stock_status = Column(String) # "In Stock", "Out of Stock"

    last_updated = Column(DateTime(timezone=True), onupdate=func.now())

    seller = relationship("Seller", back_populates="products")
    snapshot = relationship("ProductSnapshot")
