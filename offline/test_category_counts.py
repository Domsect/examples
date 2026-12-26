import unittest

from category_counts import count_products_by_category


class CategoryCountTests(unittest.TestCase):
    def test_repeated_id_counts_once_within_category(self):
        rows = [
            {"category": "Books", "product_id": "A"},
            {"category": "Books", "product_id": "B"},
            {"category": "Books", "product_id": "A"},
        ]
        self.assertEqual(count_products_by_category(rows), {"Books": 2})

    def test_same_id_counts_in_each_category(self):
        rows = [
            {"category": "Books", "product_id": "A"},
            {"category": "Gifts", "product_id": "A"},
        ]
        self.assertEqual(count_products_by_category(rows), {"Books": 1, "Gifts": 1})

    def test_empty_input(self):
        self.assertEqual(count_products_by_category([]), {})
