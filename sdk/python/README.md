# DomSect Python SDK — prototype (v0.1.0)

A thin typed client over `POST /v1/extract`. One dependency: `requests`.

> **Prototype status.** The API surface is small on purpose and may change
> before v1.0. Pin your usage to this repo's tag/commit if you build on it.

## Install

```bash
pip install requests
export DOMSECT_API_KEY="sk-domsect-..."   # get one at https://domsect.io
# add the sdk/python directory to PYTHONPATH, or copy domsect/ into your project
export PYTHONPATH="$PWD/sdk/python:$PYTHONPATH"
```

## Usage

```python
from domsect import DomSectClient, ExtractionFailedError

client = DomSectClient()  # reads DOMSECT_API_KEY

result = client.extract(
    "https://www.ebay.com/itm/267768858579",
    schema={"title": "string", "price": "string", "in_stock": "boolean"},
    engine="iris",  # "athena" (2 credits) for complex DOM, "navajo" (3) for 100% US-soil
)

print(result.data)          # {"title": ..., "price": ..., "in_stock": ...}
print(result.latency_ms)    # e.g. 2140
print(result.credits)       # credits this call cost (0 unless HTTP 200)
print(client.credits_used)  # running tally for this client instance

try:
    client.extract("https://example.com/odd-page", schema={"title": "string"})
except ExtractionFailedError as e:
    print("422, 0 credits charged:", e)
```

## Calling from asyncio

Run [the offline example](asyncio_example.py) from the repository root with
`python3 sdk/python/asyncio_example.py` (Python 3.9+, no key or dependencies).
It uses a synthetic client. In your coroutine, pass an existing `DomSectClient`
to `extract_title`. Pass the method itself to `asyncio.to_thread`: calling
`client.extract(...)` before handing it off would block the event loop.

## Errors

| Exception | HTTP | Billed? | Meaning |
|-----------|------|---------|---------|
| `BadRequestError` | 400 | — | Missing url / malformed schema — fix the caller |
| `AuthenticationError` | 401 | — | Missing or invalid key |
| `PageUnfetchableError` | 404 | 0 credits | Page not found or unfetchable |
| `ExtractionFailedError` | 422 | 0 credits | No schema-valid output; simplify schema or try `athena` |
| `RateLimitError` | 429 | — | Retried with backoff `max_429_retries` times, then raised |
| `ServerError` | 5xx | 0 credits | Gateway / model failure |

`DomSectError` is the base class — catch it to handle everything.

## Design notes

- 429s are retried automatically with exponential backoff, honoring the
  server's `Retry-After` header. Everything else fails fast: 404/422/5xx
  are *not* retried because they already cost 0 credits and retrying a
  deterministic failure just burns latency.
- `credits_used` is informational (this process only). The dashboard is
  the source of truth for billing.

## Roadmap to v1.0

- [ ] Async client (`httpx`)
- [ ] Pydantic-native schema definitions
- [ ] Batch helper with concurrency + credit budget caps
- [ ] PyPI release

Feedback on the shape of this SDK belongs in
[domsect/feedback](https://github.com/domsect/feedback) — that's exactly
the kind of input that decides what v1.0 looks like.
