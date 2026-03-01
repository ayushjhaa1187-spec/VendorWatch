import unittest
from catalog_sync.diff_engine import DiffEngine

class TestDiffEngine(unittest.TestCase):
    def setUp(self):
        self.engine = DiffEngine()

    def test_hash_obj_stability_dict(self):
        # Dictionary with same content but different insertion order
        dict1 = {"b": 2, "a": 1, "c": 3}
        dict2 = {"a": 1, "c": 3, "b": 2}
        self.assertEqual(self.engine._hash_obj(dict1), self.engine._hash_obj(dict2))

    def test_hash_obj_none(self):
        # Should handle None gracefully
        self.assertIsInstance(self.engine._hash_obj(None), str)

    def test_hash_obj_string(self):
        # Should hash a string
        self.assertIsInstance(self.engine._hash_obj("test string"), str)
        self.assertEqual(self.engine._hash_obj("test string"), self.engine._hash_obj("test string"))
        self.assertNotEqual(self.engine._hash_obj("test string"), self.engine._hash_obj("other string"))

    def test_compute_hashes_all_fields(self):
        product_data = {
            "specs": {"color": "red", "size": "M"},
            "price": 19.99,
            "stock": 100
        }
        hashes = self.engine.compute_hashes(product_data)
        self.assertEqual(len(hashes), 3)
        self.assertIsInstance(hashes[0], str) # specs
        self.assertIsInstance(hashes[1], str) # price
        self.assertIsInstance(hashes[2], str) # stock

    def test_compute_hashes_missing_fields(self):
        product_data = {
            "specs": {"color": "red"}
            # Missing price and stock
        }
        hashes = self.engine.compute_hashes(product_data)
        self.assertEqual(len(hashes), 3)

        # They shouldn't fail, but should return a stable hash for None
        none_hash = self.engine._hash_obj(None)
        self.assertEqual(hashes[1], none_hash) # price
        self.assertEqual(hashes[2], none_hash) # stock

    def test_compare_no_changes(self):
        old_hashes = ("hash1", "hash2", "hash3")
        new_hashes = ("hash1", "hash2", "hash3")
        changes = self.engine.compare(old_hashes, new_hashes)
        self.assertEqual(changes, [])

    def test_compare_spec_updated(self):
        old_hashes = ("hash1", "hash2", "hash3")
        new_hashes = ("hash1_changed", "hash2", "hash3")
        changes = self.engine.compare(old_hashes, new_hashes)
        self.assertEqual(changes, ["SPEC_UPDATED"])

    def test_compare_price_updated(self):
        old_hashes = ("hash1", "hash2", "hash3")
        new_hashes = ("hash1", "hash2_changed", "hash3")
        changes = self.engine.compare(old_hashes, new_hashes)
        self.assertEqual(changes, ["PRICE_UPDATED"])

    def test_compare_stock_updated(self):
        old_hashes = ("hash1", "hash2", "hash3")
        new_hashes = ("hash1", "hash2", "hash3_changed")
        changes = self.engine.compare(old_hashes, new_hashes)
        self.assertEqual(changes, ["STOCK_UPDATED"])

    def test_compare_multiple_updates(self):
        old_hashes = ("hash1", "hash2", "hash3")
        new_hashes = ("hash1_changed", "hash2_changed", "hash3_changed")
        changes = self.engine.compare(old_hashes, new_hashes)
        self.assertCountEqual(changes, ["SPEC_UPDATED", "PRICE_UPDATED", "STOCK_UPDATED"])

if __name__ == "__main__":
    unittest.main()
