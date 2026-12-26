"""Sort synthetic extracted products offline by available inventory."""

import json


def sort_products_by_stock(products):
    """Return a new list sorted by descending stock, with unknowns last."""
    def stock_key(product):
        stock = product.get("stock")
        # A boolean is an int in Python, but isn't an inventory count.
        if type(stock) is int and stock >= 0:
            return (0, -stock)
        return (1, 0)

    return sorted(products, key=stock_key)


if __name__ == "__main__":
    extracted_products = [
        {"title": "Bookmark", "stock": None},
        {"title": "Notebook", "stock": 4},
        {"title": "Pencil", "stock": 12},
        {"title": "Sketchpad", "stock": 0},
        {"title": "Eraser", "stock": 4},
        {"title": "Folder"},
    ]
    print(json.dumps(sort_products_by_stock(extracted_products), indent=2))
