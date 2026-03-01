import unittest
from unittest.mock import patch
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from catalog_sync.database import Base
from catalog_sync.models import Seller, CanonicalProduct, ProductSnapshot
from catalog_sync.orchestrator import Orchestrator

class TestOrchestrator(unittest.TestCase):
    def setUp(self):
        # Create an in-memory database for testing
        self.engine = create_engine('sqlite:///:memory:')
        Base.metadata.create_all(self.engine)
        SessionLocal = sessionmaker(bind=self.engine)
        self.db = SessionLocal()
        self.orchestrator = Orchestrator(self.db)

    def tearDown(self):
        self.db.close()
        Base.metadata.drop_all(self.engine)

    def test_orchestrator_unknown_seller(self):
        """Test run_sync with an unknown seller name returns an error."""
        result = self.orchestrator.run_sync("UnknownSeller")
        self.assertIn("error", result)
        self.assertEqual(result["error"], "Seller UnknownSeller not found")

        # Verify no seller was created in the DB
        seller = self.db.query(Seller).filter(Seller.name == "UnknownSeller").first()
        self.assertIsNone(seller)

    @patch('catalog_sync.orchestrator.MockBearingScraper.scrape')
    def test_orchestrator_sync_flow(self, mock_scrape):
        """Test the full sync flow including new product creation and product updates."""

        # 1. First Sync: Two new products
        mock_scrape.return_value = [
            {
                "url": "https://bearingsdirect.mock/1",
                "name": "Bearing 1",
                "specs": {"Model": "B1", "ID": "10mm", "OD": "20mm"},
                "price": 10.0,
                "stock": "In Stock"
            },
            {
                "url": "https://bearingsdirect.mock/2",
                "name": "Bearing 2",
                "specs": {"Model": "B2", "ID": "15mm", "OD": "30mm"},
                "price": 15.0,
                "stock": "In Stock"
            }
        ]

        # Run first sync
        result1 = self.orchestrator.run_sync("BearingsDirect")

        # Verify first sync results
        self.assertEqual(result1["scraped"], 2)
        self.assertEqual(result1["created"], 2)
        self.assertEqual(result1["updated"], 0)
        self.assertEqual(result1["unchanged"], 0)
        self.assertEqual(len(result1["events"]), 2)

        # Verify data in DB
        products = self.db.query(CanonicalProduct).all()
        self.assertEqual(len(products), 2)

        # Extract skus of the created products
        skus = {p.sku for p in products}
        self.assertIn("B1", skus)
        self.assertIn("B2", skus)

        b1_product = self.db.query(CanonicalProduct).filter(CanonicalProduct.sku == "B1").first()
        self.assertEqual(b1_product.price, 10.0)
        self.assertEqual(b1_product.stock_status, "In Stock")

        # 2. Second Sync: One unchanged, one price update, one new product
        mock_scrape.return_value = [
            {
                "url": "https://bearingsdirect.mock/1",
                "name": "Bearing 1",
                "specs": {"Model": "B1", "ID": "10mm", "OD": "20mm"},
                "price": 10.0,
                "stock": "In Stock"
            }, # Unchanged
            {
                "url": "https://bearingsdirect.mock/2",
                "name": "Bearing 2",
                "specs": {"Model": "B2", "ID": "15mm", "OD": "30mm"},
                "price": 18.0, # PRICE UPDATED
                "stock": "Out of Stock" # STOCK UPDATED
            },
            {
                "url": "https://bearingsdirect.mock/3",
                "name": "Bearing 3",
                "specs": {"Model": "B3", "ID": "20mm", "OD": "40mm"},
                "price": 25.0,
                "stock": "In Stock"
            } # NEW PRODUCT
        ]

        # Run second sync
        result2 = self.orchestrator.run_sync("BearingsDirect")

        # Verify second sync results
        self.assertEqual(result2["scraped"], 3)
        self.assertEqual(result2["created"], 1)
        self.assertEqual(result2["updated"], 1)
        self.assertEqual(result2["unchanged"], 1)
        self.assertEqual(len(result2["events"]), 2) # 1 new + 1 updated

        # Verify events contain expected changes
        event_skus = {e["sku"]: e["changes"] for e in result2["events"]}
        self.assertIn("B2", event_skus)
        self.assertIn("B3", event_skus)

        self.assertIn("PRICE_UPDATED", event_skus["B2"])
        self.assertIn("STOCK_UPDATED", event_skus["B2"])
        self.assertIn("NEW_PRODUCT", event_skus["B3"])

        # Verify database state after second sync
        products_after = self.db.query(CanonicalProduct).all()
        self.assertEqual(len(products_after), 3)

        # Check B2 update
        b2_product = self.db.query(CanonicalProduct).filter(CanonicalProduct.sku == "B2").first()
        self.assertEqual(b2_product.price, 18.0)
        self.assertEqual(b2_product.stock_status, "Out of Stock")

if __name__ == '__main__':
    unittest.main()
