#!/usr/bin/env python3
"""
02 — Schema-guided extraction with an engine picker.

Shows a richer schema (typed fields + arrays), how to choose an engine for
the job, and how to read latency / credit usage off the response.

Engine guide:
    iris    1 credit/page — default. Fast bulk extraction of standard pages.
    athena  2 credits/page — complex DOM / heavy JS rendering.
    navajo  3 credits/page — 100% US-domestic compute, zero offshore failover.

    export DOMSECT_API_KEY="sk-domsect-..."
    python 02_schema_extraction.py [iris|athena|navajo]
"""

import json
import os
import sys

import requests

# Describe the shape you want; the API returns data in exactly this shape
# on successful runs.
SCHEMA = {
    "title": "string",
    "price": "string",
    "currency": "string",
    "in_stock": "boolean",
    "specifications": "array",
}


def main():
    engine = sys.argv[1] if len(sys.argv) > 1 else "iris"
    if engine not in ("iris", "athena", "navajo"):
        sys.exit("engine must be one of: iris, athena, navajo")

    api_key = os.environ.get("DOMSECT_API_KEY")
    if not api_key:
        sys.exit("Set DOMSECT_API_KEY first: export DOMSECT_API_KEY='sk-domsect-...'")

    resp = requests.post(
        "https://api.domsect.io/v1/extract",
        headers={"Authorization": f"Bearer {api_key}"},
        json={
            "url": "https://www.ebay.com/itm/267768858579",
            "schema_definition": SCHEMA,
            "engine": engine,
            "stealth": False,
        },
        timeout=90,
    )

    if resp.status_code == 422:
        # Extraction failed to produce schema-valid output — costs 0 credits.
        # Typical fixes: simplify the schema, or step up to athena.
        sys.exit(f"422 extraction failed (0 credits charged): {resp.text[:200]}")
    resp.raise_for_status()

    body = resp.json()
    print(f"engine:      {engine}")
    print(f"latency_ms:  {body['latency_ms']}")
    print(f"credits:     {body['usage']['credits']}")
    print("data:")
    print(json.dumps(body["data"], indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
