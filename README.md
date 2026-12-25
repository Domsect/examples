# DomSect Examples

Official code examples and a Python SDK prototype for the
[DomSect Extract API](https://domsect.io) — turn raw, noisy web pages
into clean, structured JSON, billed per successful page.

## Start here (5 minutes)

1. Get an API key: sign in at [domsect.io](https://domsect.io) — free trial
   includes credits, no card required. Keys look like `sk-domsect-...`.
2. Export it — **never hardcode or commit a key**:
   ```bash
   export DOMSECT_API_KEY="sk-domsect-..."
   ```
3. From the repository root, choose one hello-world example:

   **Python**
   ```bash
   pip install requests
   python quickstart/01_hello_world.py
   ```

   **Node.js** — [install Node.js](https://nodejs.org/en/download) (18 or newer).
   The script uses built-in `fetch`, so you don't need Python or any npm packages.

   ```bash
   node --version
   node quickstart/04_nodejs_hello.mjs
   ```

   The script reads `DOMSECT_API_KEY` from the shell you used in step 2.
   A successful run costs 1 credit with `iris` and prints the extracted title
   and price, latency in milliseconds, and credits used.

## What's in this repo

```
examples/
├── quickstart/            # Copy-paste runnable scripts, easiest first
│   ├── 01_hello_world.py  # One page → JSON. Start here.
│   ├── 02_schema_extraction.py  # Rich schema + engine picker (iris/athena/navajo)
│   ├── 03_batch_extract.py      # Many URLs, concurrency, per-URL error handling
│   └── 04_nodejs_hello.mjs      # Same hello-world in Node.js (needs Node 18+)
└── sdk/
    └── python/            # SDK prototype (v0.1.0): typed client + errors + retries
        ├── domsect/       #   pip-style package, single dependency (requests)
        ├── README.md      #   Usage guide
        └── example.py     #   End-to-end demo
```

## Engines & billing

| Engine | Credits/page | Use when |
|--------|--------------|----------|
| `iris` | 1 | Fast bulk extraction, standard pages (default) |
| `athena` | 2 | Complex DOM, heavy JavaScript rendering |
| `navajo` | 3 | 100% US-domestic compute, zero offshore failover |

You are billed **only for successful pages** (HTTP 200 with schema-valid JSON).
404s, timeouts, blocks, and failed extractions (HTTP 422) cost **0 credits** —
safe to retry aggressively. See [pricing](https://domsect.io/pricing).

## API contract (what the examples assume)

```
POST https://api.domsect.io/v1/extract
Authorization: Bearer <your-key>
Content-Type: application/json

{
  "url": "https://example.com/product/123",
  "schema_definition": { "title": "string", "price": "string" },
  "engine": "iris",
  "stealth": false
}
```

Success response:

```json
{
  "data": { "title": "...", "price": "..." },
  "latency_ms": 2140,
  "usage": { "credits": 1 }
}
```

Error codes: `400` bad request · `401` bad key · `404` unfetchable (0 credits) ·
`422` extraction failed (0 credits) · `429` rate limit — back off and retry ·
`5xx` gateway/model failure (0 credits). Full reference: [docs](https://domsect.io/docs).

## Found a bug or want a feature?

Head to [domsect/feedback](https://github.com/domsect/feedback) —
bug reports and feature requests live there, not here.

## Security

- Never post a real API key in an issue, discussion, or code sample.
  If one leaks, revoke it in the dashboard immediately.
- To report a vulnerability privately: `support@domsect.io`.

## License

MIT — see [LICENSE](LICENSE). Examples are provided as-is.
