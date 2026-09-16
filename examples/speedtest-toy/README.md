# speedtest-toy

A small, deliberately vibe-coded-looking project used as a second test
fixture for the `vibe-to-fde` visualizer. It is real, runnable code, not a
mock - it just doesn't talk to the actual internet.

## What it does

"Measures" latency and throughput against three fake targets by spinning
up a local http server for each one, serving random-sized fixture payloads
back with a built-in artificial delay, and timing how long that round trip
takes. It prints a results table, prints a one-paragraph summary, and
writes a JSON report. If you set `OPENAI_API_KEY`, that summary paragraph
is written by a single LLM call instead of a canned template, but the
project works completely fine, and is graded/tested, with no key set at
all.

## Run it

```bash
cd examples/speedtest-toy
node src/index.js
```

No `npm install` needed - this is plain Node 22 with zero third-party
dependencies. No network calls are made unless you set `OPENAI_API_KEY`,
in which case exactly one call goes out, to the OpenAI chat completions
endpoint, for the summary paragraph.

Look in `results/` afterward for `latest.json` (this run only) and
`history.jsonl` (every run you've ever done, appended, never trimmed).

Pass `--watch` to rerun every 10 seconds instead of exiting after one run.

## How the pieces fit together

- `src/index.js` - the entry point. Loads `config.json`, then runs each
  target through probe -> stats -> table for the run, then reports it.
  Also owns the `--watch` flag.
- `src/server.js` - starts a tiny in-process http server per target that
  serves a random fixture from `fixtures/` back with an artificial delay,
  standing in for a real network endpoint.
- `src/probe.js` - fires `attempts` requests at one target's server, one
  at a time, and times each one.
- `src/stats.js` - mean, median, p95, and jitter over the timed samples,
  plus a throughput-in-mbps calculation.
- `src/report.js` - writes `results/latest.json` (overwritten each run)
  and appends a line to `results/history.jsonl` (never overwritten).
- `src/summarize.js` - the one and only place that could call a language
  model. It is a single, one-shot `fetch` call with no loop and no tools,
  and it falls back to a deterministic summary when there's no API key.
- `config.json` - targets, attempts, timeout, and the "slow" threshold in
  one flat file.
- `fixtures/*.bin` - random binary payloads of a few different sizes that
  `server.js` picks from at random when it answers a request.

## Known gaps, on purpose

This project is intentionally left rough in the ways a first vibe-coded
pass usually is, so the coaching plugin has real gaps to point at:

- No retry or backoff anywhere (`probe.js`).
- No timeout on the http request in `probe.js`, or on the `fetch` call in
  `summarize.js` - either one hanging would hang the whole run.
- Magic numbers scattered around (`config.json`'s delay and size values,
  the `0.5` jitter multiplier in `server.js`, the 10 second watch interval
  in `index.js`).
- No automated tests.
- `server.js` never wires up an error handler, and `probe.js` never closes
  the server if a request fails partway through - the process is left to
  either hang or crash instead of shutting down cleanly.
- `results/history.jsonl` grows forever. Nothing rotates or trims it.
- `--watch` mode fires a `setInterval` that doesn't wait for the previous
  run to finish, has no drift correction, and never calls `clearInterval`.

None of that is a bug for the purposes of this fixture - it's the point.
