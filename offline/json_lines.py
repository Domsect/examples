"""Stream mock extraction data offline: python offline/json_lines.py > products.jsonl"""

import json
import sys


def write_json_lines(records, output):
    """Write each extracted data object before requesting the next one."""
    for record in records:
        print(json.dumps(record, allow_nan=False), file=output, flush=True)


if __name__ == "__main__":
    products = [
        {"title": "Café mug", "price": "12.50"},
        {"title": "Tea\nSampler", "price": "8.00"},
    ]
    write_json_lines(products, sys.stdout)
