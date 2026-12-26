"""Count unique products in mock extraction data: python offline/category_counts.py"""

from collections import defaultdict


def count_products_by_category(rows):
    """Count each product ID once in every category where it appears."""
    product_ids = defaultdict(set)
    for row in rows:
        product_ids[row["category"]].add(row["product_id"])
    return {category: len(ids) for category, ids in product_ids.items()}


if __name__ == "__main__":
    rows = [
        {"category": "Stationery", "product_id": "pen-01"},
        {"category": "Gifts", "product_id": "pen-01"},
        {"category": "Stationery", "product_id": "pad-02"},
        {"category": "Stationery", "product_id": "pen-01"},
    ]
    for category, count in count_products_by_category(rows).items():
        print(f"{category}: {count}")
