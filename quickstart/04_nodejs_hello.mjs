// 04 — Hello world in Node.js (Node 18+).
//
//     export DOMSECT_API_KEY="sk-domsect-..."
//     node 04_nodejs_hello.mjs

const apiKey = process.env.DOMSECT_API_KEY;
if (!apiKey) {
  console.error("Set DOMSECT_API_KEY first: export DOMSECT_API_KEY='sk-domsect-...'");
  process.exit(1);
}

const res = await fetch("https://api.domsect.io/v1/extract", {
  method: "POST",
  signal: AbortSignal.timeout(60_000),
  headers: {
    Authorization: `Bearer ${apiKey}`,
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    url: "https://www.ebay.com/itm/267768858579",
    schema_definition: { title: "string", price: "string" },
    engine: "iris", // "athena" for complex DOM, "navajo" for 100% US-soil (3 credits/page)
    stealth: false,
  }),
});

if (!res.ok) {
  // 404/422/5xx cost 0 credits; 429 means back off and retry.
  console.error(`HTTP ${res.status}: ${(await res.text()).slice(0, 200)}`);
  process.exit(1);
}

const body = await res.json();
console.log("data:      ", body.data);
console.log("latency_ms:", body.latency_ms);
console.log("credits:   ", body.usage.credits);
