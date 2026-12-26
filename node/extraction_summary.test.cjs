const assert = require("node:assert/strict");
const test = require("node:test");
const { formatSummary } = require("./extraction_summary.cjs");

test("missing sections and null fields get readable defaults", () => {
  const expected = "Title: Untitled\nPrice: Not listed\nLatency: Unknown\nCredits: Unknown";
  assert.equal(formatSummary({}), expected);
  assert.equal(formatSummary({ data: { price: null }, latency_ms: null, usage: {} }), expected);
});

test("zero values are displayed rather than replaced", () => {
  const result = { data: { title: "Free guide", price: 0 }, latency_ms: 0, usage: { credits: 0 } };
  assert.equal(formatSummary(result), "Title: Free guide\nPrice: 0\nLatency: 0 ms\nCredits: 0");
});
