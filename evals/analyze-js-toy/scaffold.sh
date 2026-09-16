#!/usr/bin/env bash
# Writes a minimal .fde/progress.json that registers the speed-test
# build, as if /vibe-to-fde:start had already been run against this
# fixture. This lets the analyze-js-toy case start straight at
# /vibe-to-fde:analyze without spending a turn on intake.
set -euo pipefail

mkdir -p .fde
cat > .fde/progress.json <<'JSON'
{
  "learner": { "background": "data scientist", "languages": ["javascript", "python"] },
  "builds": [
    {
      "id": "speed-test",
      "name": "speedtest-toy",
      "root": ".",
      "description": "A fake offline internet speed test that probes a few local targets, prints stats, and writes a report.",
      "run_command": "node src/index.js",
      "services_mentioned": ["none known, will look in the code"],
      "phases": { "analyze": "not-started", "gaps": "not-started", "portfolio": "not-started" }
    }
  ],
  "projects": { "system-design": "not-started", "hybrid-rag": "not-started", "capstone": "not-started" },
  "created_at": "2026-09-16T00:00:00Z",
  "updated_at": "2026-09-16T00:00:00Z"
}
JSON
