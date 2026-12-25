import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import test from "node:test";

// Run the real CLI in isolation so process.exit and fetch stay in the child.
function runExample(status, body) {
  const script = `
    globalThis.fetch = async () => new Response(process.argv[1], {
      status: Number(process.argv[2]),
    });
    await import("./04_nodejs_hello.mjs");
  `;
  const result = spawnSync(process.execPath, [
    "--input-type=module", "--eval", script, "--", body, String(status),
  ], {
    cwd: new URL(".", import.meta.url),
    env: { DOMSECT_API_KEY: "offline-test" },
    encoding: "utf8",
  });
  assert.ifError(result.error);
  return result;
}

test("prints extracted data, latency and credits on success", () => {
  const { status, stdout, stderr } = runExample(200, JSON.stringify({
    data: { title: "Notebook" },
    latency_ms: 2140,
    usage: { credits: 2 },
  }));

  assert.equal(status, 0, stderr);
  assert.equal(stderr, "");
  assert.match(stdout, /^data:\s+.*title.*Notebook/m);
  assert.match(stdout, /^latency_ms:\s+2140$/m);
  assert.match(stdout, /^credits:\s+2$/m);
});

test("reports a non-JSON HTTP error and limits its body to 200 characters", () => {
  const preview = "x".repeat(200);
  const { status, stdout, stderr } = runExample(502, preview + "omitted");

  assert.equal(status, 1);
  assert.equal(stdout, "");
  assert.equal(stderr.trimEnd(), `HTTP 502: ${preview}`);
});
