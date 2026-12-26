import unittest

from sort_products_by_stock import sort_products_by_stock


class SortProductsByStockTests(unittest.TestCase):
    def test_descending_stock_preserves_ties_and_input_order(self):
        first = {"title": "Zine", "stock": 4}
        second = {"title": "Album", "stock": 4}
        high = {"title": "Pencil", "stock": 12}
        products = [first, high, second]

        self.assertEqual(sort_products_by_stock(products), [high, first, second])
        self.assertEqual(products, [first, high, second])

    def test_unknown_counts_stay_in_input_order_after_zero(self):
        unknowns = [
            {"title": "Missing"},
            {"title": "Null", "stock": None},
            {"title": "Text", "stock": "12"},
            {"title": "Boolean", "stock": True},
            {"title": "Negative", "stock": -1},
            {"title": "Decimal", "stock": 1.5},
        ]
        zero = {"title": "Out of stock", "stock": 0}
        products = [*unknowns[:2], zero, *unknowns[2:]]

        self.assertEqual(sort_products_by_stock(products), [zero, *unknowns])


if __name__ == "__main__":
    unittest.main()
