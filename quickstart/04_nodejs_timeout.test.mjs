import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import test from "node:test";

test("a stalled extraction aborts at the 60-second deadline", () => {
  const result = spawnSync(process.execPath, ["--input-type=module", "-e", `
    const timeout = AbortSignal.timeout;
    AbortSignal.timeout = (ms) => {
      console.log(ms);
      return timeout(10);
    };
    globalThis.fetch = (_, { signal }) => new Promise((_, reject) => {
      // Keep the event loop alive like a socket awaiting headers.
      const socket = setInterval(() => {}, 1000);
      signal?.addEventListener("abort", () => {
        clearInterval(socket);
        reject(signal.reason);
      });
    });
    await import("./04_nodejs_hello.mjs");
  `], {
    cwd: new URL(".", import.meta.url),
    env: { DOMSECT_API_KEY: "offline" },
    encoding: "utf8",
    timeout: 5000,
  });

  assert.ifError(result.error);
  assert.equal(result.stdout.trim(), "60000");
  assert.equal(result.status, 1);
  assert.match(result.stderr, /TimeoutError/);
});
