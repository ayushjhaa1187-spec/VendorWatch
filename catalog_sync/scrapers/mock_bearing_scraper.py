import random
from typing import List, Dict, Any

class MockBearingScraper:
    """
    Simulates scraping a bearing seller website.
    """

    def __init__(self, seller_id: str = "bearings_direct"):
        self.seller_id = seller_id

    def scrape(self) -> List[Dict[str, Any]]:
        """
        Returns a list of raw product data.
        Each item contains: url, specs, price, stock, raw_html (simulated).
        """
        base_products = [
            {
                "url": "https://bearingsdirect.mock/6205-2RS",
                "name": "6205-2RS Deep Groove Ball Bearing",
                "specs": {
                    "Model": "6205-2RS",
                    "ID": "25mm",
                    "OD": "52mm",
                    "Width": "15mm",
                    "Material": "Chrome Steel",
                    "Seal": "2RS"
                },
                "price": 12.50,
                "stock": "In Stock"
            },
            {
                "url": "https://bearingsdirect.mock/608-ZZ",
                "name": "608-ZZ Miniature Ball Bearing",
                "specs": {
                    "Model": "608-ZZ",
                    "d": "8mm",
                    "D": "22mm",
                    "B": "7mm",
                    "Material": "Carbon Steel",
                    "Shield": "ZZ"
                },
                "price": 0.95,
                "stock": "In Stock"
            },
            {
                "url": "https://bearingsdirect.mock/unavail-123",
                "name": "Rare Bearing 123",
                "specs": {
                    "Bore": "100mm",
                    "Outer": "200mm"
                },
                "price": 500.00,
                "stock": "Out of Stock"
            }
        ]

        # Simulate randomness
        # 1. Change price of 6205-2RS
        base_products[0]["price"] = round(12.50 + random.choice([-0.5, 0.0, 0.5, 1.0]), 2)

        # 2. Toggle stock of 608-ZZ
        if random.random() > 0.8:
            base_products[1]["stock"] = "Out of Stock"

        return base_products
