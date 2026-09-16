// writes the results of a run to disk. results/latest.json is always
// overwritten, results/history.jsonl just keeps growing - see README for
// why that's left as-is.

const fs = require("fs");
const path = require("path");

const RESULTS_DIR = path.join(__dirname, "..", "results");
const LATEST_PATH = path.join(RESULTS_DIR, "latest.json");
const HISTORY_PATH = path.join(RESULTS_DIR, "history.jsonl");

function ensureResultsDir() {
  if (!fs.existsSync(RESULTS_DIR)) {
    fs.mkdirSync(RESULTS_DIR, { recursive: true });
  }
}

function writeReport(run) {
  ensureResultsDir();

  fs.writeFileSync(LATEST_PATH, JSON.stringify(run, null, 2));

  // append-only log of every run ever done. nothing ever trims or rotates
  // this file. known gap, see README.
  fs.appendFileSync(HISTORY_PATH, JSON.stringify(run) + "\n");
}

module.exports = { writeReport, RESULTS_DIR, LATEST_PATH, HISTORY_PATH };
