import hashlib
import json
from typing import Dict, List, Tuple, Any, Optional

class DiffEngine:
    """
    Detects changes between product snapshots.
    """

    def compute_hashes(self, product_data: Dict[str, Any]) -> Tuple[str, str, str]:
        """
        Computes hashes for specs, price, and stock from raw product data.
        Returns (hash_specs, hash_price, hash_stock).
        """
        # Extract relevant sections
        # Assuming product_data has structure:
        # {
        #   'specs': {...},
        #   'price': ...,
        #   'stock': ...
        # }

        specs = product_data.get('specs', {})
        price = product_data.get('price')
        stock = product_data.get('stock')

        return (
            self._hash_obj(specs),
            self._hash_obj(price),
            self._hash_obj(stock)
        )

    def _hash_obj(self, obj: Any) -> str:
        """
        Create a stable hash of a python object (dict, string, etc.)
        """
        if obj is None:
            return hashlib.sha256(b"None").hexdigest()

        if isinstance(obj, dict):
            # Sort keys for stability
            s = json.dumps(obj, sort_keys=True)
        else:
            s = str(obj)

        return hashlib.sha256(s.encode('utf-8')).hexdigest()

    def compare(self, old_hashes: Tuple[str, str, str], new_hashes: Tuple[str, str, str]) -> List[str]:
        """
        Compares old hashes (specs, price, stock) with new hashes.
        Returns list of event types.
        """
        changes = []

        old_specs, old_price, old_stock = old_hashes
        new_specs, new_price, new_stock = new_hashes

        if old_specs != new_specs:
            changes.append("SPEC_UPDATED")

        if old_price != new_price:
            changes.append("PRICE_UPDATED")

        if old_stock != new_stock:
            changes.append("STOCK_UPDATED")

        return changes
