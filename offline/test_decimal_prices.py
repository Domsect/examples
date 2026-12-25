"""Run with python -m unittest discover -s offline."""

import unittest
from decimal import Decimal

from decimal_prices import parse_price


class DecimalPriceTests(unittest.TestCase):
    def test_sum_preserves_cents(self):
        total = parse_price("0.10") + parse_price("0.20")
        self.assertEqual(str(total), "0.30")

    def test_preserves_digits_beyond_float_precision(self):
        price = "9007199254740993.01"
        self.assertEqual(parse_price(price), Decimal(price))

    def test_rejects_non_strings_and_ambiguous_prices(self):
        for value in (None, 0.1, "", "$1.20", "1,20", "NaN", "Infinity", "1e2"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                parse_price(value)
