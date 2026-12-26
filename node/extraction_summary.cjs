// Run offline with Node 18+: node node/extraction_summary.cjs
function formatSummary({ data, latency_ms, usage }) {
  return [
    `Title: ${data?.title ?? "Untitled"}`,
    `Price: ${data?.price ?? "Not listed"}`,
    `Latency: ${latency_ms == null ? "Unknown" : `${latency_ms} ms`}`,
    `Credits: ${usage?.credits ?? "Unknown"}`,
  ].join("\n");
}

if (require.main === module) {
  const sample = {
    data: { title: "Sample notebook" },
    latency_ms: 0,
    usage: { credits: 1 },
  };
  console.log(formatSummary(sample));
}

module.exports = { formatSummary };
