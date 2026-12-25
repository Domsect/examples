#!/usr/bin/env python3
"""
03 — Batch extraction.

Extracts the same schema from many URLs concurrently, handles per-URL
failures individually, and tallies the credit spend at the end.

Key billing facts this script relies on (see https://domsect.io/docs):
  - Only HTTP 200 with schema-valid JSON is billed.
  - 404 / timeout / blocked / 422 / 5xx all cost 0 credits.
  - So: retry 429s with backoff, log-and-continue everything else.

    export DOMSECT_API_KEY="sk-domsect-..."
    python 03_batch_extract.py
"""

import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests

API_KEY = os.environ.get("DOMSECT_API_KEY")
if not API_KEY:
    sys.exit("Set DOMSECT_API_KEY first: export DOMSECT_API_KEY='sk-domsect-...'")

URLS = [
    "https://www.ebay.com/itm/267768858579",
    # add your own target pages here
]

SCHEMA = {"title": "string", "price": "string", "in_stock": "boolean"}
ENGINE = "iris"
MAX_WORKERS = 4
MAX_429_RETRIES = 4


def extract_one(url):
    """Returns (url, ok, payload). Never raises."""
    payload = {
        "url": url,
        "schema_definition": SCHEMA,
        "engine": ENGINE,
        "stealth": False,
    }
    headers = {"Authorization": f"Bearer {API_KEY}"}
    for attempt in range(MAX_429_RETRIES + 1):
        try:
            r = requests.post(
                "https://api.domsect.io/v1/extract",
                headers=headers, json=payload, timeout=90,
            )
        except requests.RequestException as e:
            return url, False, f"network error: {e} (0 credits)"

        if r.status_code == 200:
            body = r.json()
            return url, True, body
        if r.status_code == 429:
            wait = int(r.headers.get("Retry-After", 2 ** attempt))
            time.sleep(wait)
            continue
        # 400/401/404/422/5xx: do NOT retry blindly — 404/422/5xx cost 0 credits,
        # 400/401 are caller bugs. Surface them and move on.
        return url, False, f"HTTP {r.status_code}: {r.text[:160]} (see docs; 404/422/5xx = 0 credits)"
    return url, False, "rate limited after retries"


def print_result(message):
    try:
        print(message)
    except UnicodeEncodeError:
        print(message.encode("ascii", errors="backslashreplace").decode("ascii"))


def main():
    results, credits_spent = [], 0
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        futures = {pool.submit(extract_one, u): u for u in URLS}
        for f in as_completed(futures):
            url, ok, payload = f.result()
            results.append((url, ok, payload))
            if ok:
                credits_spent += payload["usage"]["credits"]
                print_result(f"[OK]   {url}  ({payload['usage']['credits']} credits, {payload['latency_ms']}ms)")
            else:
                print_result(f"[FAIL] {url}  {payload}")

    ok_n = sum(1 for _, ok, _ in results if ok)
    print(f"\n{ok_n}/{len(results)} pages extracted, {credits_spent} credits spent.")

    with open("batch_results.json", "w", encoding="utf-8") as fh:
        json.dump(
            [{"url": u, "ok": ok, "data": p.get("data") if ok else None, "error": None if ok else p}
             for u, ok, p in results],
            fh, indent=2, ensure_ascii=False,
        )
    print("Saved to batch_results.json")


if __name__ == "__main__":
    main()
