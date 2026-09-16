// turns the per-target stats into a one-paragraph summary. if
// OPENAI_API_KEY is set, it asks an actual model to write the paragraph
// with a single one-shot fetch call. otherwise it falls back to a
// deterministic template so the whole app still works with no key and no
// network.

function buildPrompt(run) {
  const lines = run.targets.map((t) => {
    return `${t.name}: mean ${t.stats.mean.toFixed(1)}ms, p95 ${t.stats.p95.toFixed(
      1
    )}ms, throughput ${t.stats.throughputMbps.toFixed(2)} Mbps, jitter ${t.stats.jitter.toFixed(
      1
    )}ms`;
  });
  return (
    "You are summarizing a home internet speed test run in one short paragraph, " +
    "plain english, for someone non-technical. Here are the per-target results:\n\n" +
    lines.join("\n") +
    `\n\nSlow threshold is ${run.slowThresholdMs}ms mean latency. Mention which targets, if any, are slow.`
  );
}

// deterministic fallback - no LLM, no network, always the same shape of
// output for the same input. this is what runs in the fixture by default.
function templateSummary(run) {
  const slow = run.targets.filter((t) => t.stats.mean > run.slowThresholdMs);
  const fastest = [...run.targets].sort((a, b) => a.stats.mean - b.stats.mean)[0];

  let text = `Ran ${run.targets.length} speed test targets. `;
  text += `${fastest.name} was fastest at ${fastest.stats.mean.toFixed(1)}ms mean latency. `;

  if (slow.length === 0) {
    text += "Nothing crossed the slow threshold this run.";
  } else {
    const names = slow.map((t) => t.name).join(", ");
    text += `${names} came in above the ${run.slowThresholdMs}ms slow threshold.`;
  }

  return text;
}

// one and only LLM call in this whole project. no loop, no tools, no
// retry - if the request fails for any reason this throws and the caller
// falls back to the template. no timeout is set on this fetch call, so a
// hung request would hang the whole run. known gap, see README.
async function llmSummary(run, apiKey) {
  const prompt = buildPrompt(run);

  const res = await fetch("https://api.openai.com/v1/chat/completions", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${apiKey}`,
    },
    body: JSON.stringify({
      model: "gpt-4o-mini",
      messages: [{ role: "user", content: prompt }],
      temperature: 0.3,
    }),
  });

  if (!res.ok) {
    throw new Error(`openai request failed with status ${res.status}`);
  }

  const data = await res.json();
  return data.choices[0].message.content.trim();
}

async function summarizeRun(run) {
  const apiKey = process.env.OPENAI_API_KEY;

  if (!apiKey) {
    return { text: templateSummary(run), source: "template" };
  }

  try {
    const text = await llmSummary(run, apiKey);
    return { text, source: "llm" };
  } catch (err) {
    // silently fall back - the user never finds out the LLM call failed
    // unless they're reading stderr. known gap, see README.
    console.error("LLM summary failed, falling back to template:", err.message);
    return { text: templateSummary(run), source: "template" };
  }
}

module.exports = { summarizeRun, templateSummary, buildPrompt };
