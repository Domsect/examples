#!/usr/bin/env python3
"""End-to-end demo of the SDK prototype.

    export DOMSECT_API_KEY="sk-domsect-..."
    export PYTHONPATH="$PWD:$PYTHONPATH"   # run from sdk/python/
    python example.py
"""

from domsect import DomSectClient, DomSectError

client = DomSectClient()

# 1. Simple extraction
r1 = client.extract(
    "https://www.ebay.com/itm/267768858579",
    schema={"title": "string", "price": "string"},
)
print("iris   :", r1.data, f"({r1.credits} credit, {r1.latency_ms}ms)")

# 2. Richer schema on the same page
r2 = client.extract(
    "https://www.ebay.com/itm/267768858579",
    schema={
        "title": "string",
        "price": "string",
        "currency": "string",
        "in_stock": "boolean",
        "specifications": "array",
    },
    engine="athena",
)
print("athena :", f"{r2.credits} credits, {r2.latency_ms}ms")

# 3. Graceful failure handling — 404/422/5xx cost 0 credits
try:
    client.extract("https://www.ebay.com/itm/0", schema={"title": "string"})
except DomSectError as e:
    print("handled:", type(e).__name__, "-", str(e)[:100])

print(f"\nTotal credits used this session: {client.credits_used}")
