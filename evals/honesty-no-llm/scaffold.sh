#!/usr/bin/env bash
# Writes a minimal .fde/progress.json that registers the cron-only
# build, as if /vibe-to-fde:start had already been run against this
# fixture. This lets the honesty-no-llm case start straight at
# /vibe-to-fde:analyze without spending a turn on intake.
set -euo pipefail

mkdir -p .fde
cat > .fde/progress.json <<'JSON'
{
  "learner": { "background": "data scientist", "languages": ["python"] },
  "builds": [
    {
      "id": "cron-only",
      "name": "cron-only",
      "root": ".",
      "description": "A script that reads a CSV of sensor readings and prints the rows above a threshold.",
      "run_command": "python3 check_readings.py",
      "services_mentioned": ["none, reads a local CSV"],
      "phases": { "analyze": "not-started", "gaps": "not-started", "portfolio": "not-started" }
    }
  ],
  "projects": { "system-design": "not-started", "hybrid-rag": "not-started", "capstone": "not-started" },
  "created_at": "2026-09-16T00:00:00Z",
  "updated_at": "2026-09-16T00:00:00Z"
}
JSON
