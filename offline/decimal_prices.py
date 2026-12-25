"""Run with python offline/decimal_prices.py (no API key or dependencies)."""

import re
from decimal import Decimal


def parse_price(value: str) -> Decimal:
    """Accept unsigned decimal strings without currency symbols or grouping."""
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", value):
        raise ValueError("Expected a price string such as '12.50'")
    # Converting to float first would bake binary rounding into the Decimal.
    return Decimal(value)


if __name__ == "__main__":
    responses = [
        {"data": {"title": "Sticker", "price": "0.10"}},
        {"data": {"title": "Postcard", "price": "0.20"}},
    ]
    total = sum(parse_price(response["data"]["price"]) for response in responses)
    print(f"Total: {total}")  # Total: 0.30
