#!/usr/bin/env python3
"""
01 — Hello world.

Extracts a product title and price from a single page and prints the JSON.
Billing: 1 credit (iris engine). Failed pages cost 0 credits.

    export DOMSECT_API_KEY="sk-domsect-..."
    python 01_hello_world.py
"""

import os
import sys

import requests


def main():
    api_key = os.environ.get("DOMSECT_API_KEY")
    if not api_key:
        sys.exit("Set DOMSECT_API_KEY first: export DOMSECT_API_KEY='sk-domsect-...'")

    resp = requests.post(
        "https://api.domsect.io/v1/extract",
        headers={"Authorization": f"Bearer {api_key}"},
        json={
            "url": "https://www.ebay.com/itm/267768858579",
            "schema_definition": {"title": "string", "price": "string"},
            "engine": "iris",  # 1 credit/page. "athena" for complex DOM, "navajo" for 100% US-soil (3 credits/page)
            "stealth": False,
        },
        timeout=60,
    )
    resp.raise_for_status()

    body = resp.json()
    print("data:      ", body["data"])
    print("latency_ms:", body["latency_ms"])
    print("credits:   ", body["usage"]["credits"])


if __name__ == "__main__":
    main()
