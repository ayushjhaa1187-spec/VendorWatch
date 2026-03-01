from sqlalchemy.orm import Session
from sqlalchemy import func
from .models import Seller, ProductSnapshot, CanonicalProduct
from .scrapers.mock_bearing_scraper import MockBearingScraper
from .diff_engine import DiffEngine
from .normalization import BearingNormalizer
import json

class Orchestrator:
    def __init__(self, db: Session):
        self.db = db
        self.diff_engine = DiffEngine()
        self.normalizer = BearingNormalizer()

    def run_sync(self, seller_name: str) -> dict:
        # 1. Get Seller
        seller = self.db.query(Seller).filter(Seller.name == seller_name).first()
        if not seller:
            if seller_name == "BearingsDirect":
                seller = Seller(name="BearingsDirect", base_url="https://bearingsdirect.mock")
                self.db.add(seller)
                self.db.commit()
            else:
                return {"error": f"Seller {seller_name} not found"}

        # 2. Scrape
        scraper = MockBearingScraper()
        raw_products = scraper.scrape()

        stats = {
            "scraped": len(raw_products),
            "created": 0,
            "updated": 0,
            "unchanged": 0,
            "events": []
        }


        # Pre-fetch latest snapshots for all URLs to avoid N+1 queries
        urls = list(set(raw['url'] for raw in raw_products))
        latest_snapshots = {}

        if urls:
            # SQLite limits variables in IN clause to 999
            chunk_size = 900
            for i in range(0, len(urls), chunk_size):
                chunk = urls[i:i + chunk_size]

                # Subquery to find the max id (latest snapshot) per url
                subq = self.db.query(
                    func.max(ProductSnapshot.id).label('max_id')
                ).filter(
                    ProductSnapshot.seller_id == seller.id,
                    ProductSnapshot.url.in_(chunk)
                ).group_by(ProductSnapshot.url).subquery()

                # Main query to fetch the full snapshot objects based on max_id
                snapshots = self.db.query(ProductSnapshot).join(
                    subq, ProductSnapshot.id == subq.c.max_id
                ).all()

                for snap in snapshots:
                    latest_snapshots[snap.url] = snap

        # 3. Process
        for raw in raw_products:
            url = raw['url']

            # Determine SKU
            specs = raw.get('specs', {})
            sku = specs.get('Model') or raw.get('name')

            # Compute hashes
            hash_specs, hash_price, hash_stock = self.diff_engine.compute_hashes({
                'specs': specs,
                'price': raw.get('price'),
                'stock': raw.get('stock')
            })

            # Find latest snapshot
            last_snapshot = latest_snapshots.get(url)

            changes = []
            is_new = False

            if not last_snapshot:
                is_new = True
                changes.append("NEW_PRODUCT")
            else:
                # Compare
                old_hashes = (last_snapshot.hash_specs, last_snapshot.hash_price, last_snapshot.hash_stock)
                new_hashes = (hash_specs, hash_price, hash_stock)
                changes = self.diff_engine.compare(old_hashes, new_hashes)

            if is_new or changes:
                # Save new snapshot
                snapshot = ProductSnapshot(
                    seller_id=seller.id,
                    url=url,
                    hash_specs=hash_specs,
                    hash_price=hash_price,
                    hash_stock=hash_stock,
                    raw_data=raw
                )
                self.db.add(snapshot)
                self.db.commit()

                # Normalize
                normalized_attrs = self.normalizer.normalize(specs)

                # Update Canonical Product
                canonical = self.db.query(CanonicalProduct).filter(
                    CanonicalProduct.seller_id == seller.id,
                    CanonicalProduct.sku == sku
                ).first()

                if not canonical:
                    canonical = CanonicalProduct(
                        seller_id=seller.id,
                        original_snapshot_id=snapshot.id,
                        sku=sku,
                        name=raw.get('name'),
                        attributes=normalized_attrs,
                        price=raw.get('price'),
                        stock_status=raw.get('stock')
                    )
                    self.db.add(canonical)
                    stats["created"] += 1
                else:
                    canonical.original_snapshot_id = snapshot.id
                    canonical.attributes = normalized_attrs
                    canonical.price = raw.get('price')
                    canonical.stock_status = raw.get('stock')
                    stats["updated"] += 1

                # Commit canonical changes
                self.db.commit()

                # Update latest_snapshots to prevent duplicate inserts if URL appears multiple times
                latest_snapshots[url] = snapshot

                stats["events"].append({
                    "sku": sku,
                    "changes": changes,
                    "price": raw.get('price')
                })

            else:
                stats["unchanged"] += 1

        return stats
