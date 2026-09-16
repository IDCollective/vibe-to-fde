#!/usr/bin/env node
// speedtest-toy - a fake, fully offline internet speed test.
// runs a handful of local fake "servers", times a bunch of requests
// against each, prints a table, and writes a report. that's it.

const path = require("path");
const fs = require("fs");
const { probeTarget } = require("./probe");
const { summarize } = require("./stats");
const { writeReport } = require("./report");
const { summarizeRun } = require("./summarize");

const CONFIG_PATH = path.join(__dirname, "..", "config.json");

function loadConfig() {
  const raw = fs.readFileSync(CONFIG_PATH, "utf8");
  return JSON.parse(raw);
}

function printTable(run) {
  console.log("");
  console.log("target        mean(ms)  median(ms)  p95(ms)  jitter(ms)  mbps    status");
  console.log("------        --------  ----------  -------  ----------  ----    ------");
  for (const t of run.targets) {
    const s = t.stats;
    const status = s.mean > run.slowThresholdMs ? "SLOW" : "ok";
    console.log(
      t.name.padEnd(14) +
        s.mean.toFixed(1).padStart(8) +
        s.median.toFixed(1).padStart(12) +
        s.p95.toFixed(1).padStart(9) +
        s.jitter.toFixed(1).padStart(12) +
        s.throughputMbps.toFixed(2).padStart(8) +
        "    " +
        status
    );
  }
  console.log("");
}

// runs every target one after another (no concurrency - a real speed test
// would probably want to at least think about parallel connections, this
// one just doesn't) and builds the run object that gets reported.
async function runOnce(config) {
  const targets = [];

  for (const target of config.targets) {
    const samples = await probeTarget(target, config.attempts);
    const stats = summarize(samples);
    targets.push({ name: target.name, stats });
  }

  const run = {
    ranAt: new Date().toISOString(),
    attempts: config.attempts,
    slowThresholdMs: config.slowThresholdMs,
    targets,
  };

  const { text, source } = await summarizeRun(run);
  run.summary = text;
  run.summarySource = source;

  return run;
}

async function main() {
  const args = process.argv.slice(2);
  const watch = args.includes("--watch");

  const config = loadConfig();

  const run = await runOnce(config);
  printTable(run);
  console.log(run.summary);
  console.log(`(summary source: ${run.summarySource})`);
  writeReport(run);

  if (watch) {
    console.log("\n--watch enabled, rerunning every 10 seconds. ctrl-c to stop.");
    // classic vibe-coded scheduler: fire and forget, no way to await the
    // in-flight run before the next tick fires, no drift correction, no
    // clearInterval anywhere. known gap, see README.
    setInterval(async () => {
      const nextRun = await runOnce(config);
      printTable(nextRun);
      console.log(nextRun.summary);
      console.log(`(summary source: ${nextRun.summarySource})`);
      writeReport(nextRun);
    }, 10000);
  }
}

main().catch((err) => {
  console.error("speedtest-toy crashed:", err);
  process.exit(1);
});
