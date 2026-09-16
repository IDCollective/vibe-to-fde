#!/usr/bin/env bash
# Writes a minimal .fde/progress.json that registers the price-alerts
# build, as if /vibe-to-fde:start had already been run against this
# fixture. This lets the analyze-python-toy case start straight at
# /vibe-to-fde:analyze without spending a turn on intake.
set -euo pipefail

mkdir -p .fde
cat > .fde/progress.json <<'JSON'
{
  "learner": { "background": "data scientist", "languages": ["python"] },
  "builds": [
    {
      "id": "price-alerts",
      "name": "price-alert-toy",
      "root": ".",
      "description": "Checks three fake retailers for price drops and writes an alert email plus a digest when something drops more than 5 percent.",
      "run_command": "python3 src/main.py",
      "services_mentioned": ["retailer feeds", "email (as a text file)"],
      "phases": { "analyze": "not-started", "gaps": "not-started", "portfolio": "not-started" }
    }
  ],
  "projects": { "system-design": "not-started", "hybrid-rag": "not-started", "capstone": "not-started" },
  "created_at": "2026-09-16T00:00:00Z",
  "updated_at": "2026-09-16T00:00:00Z"
}
JSON
