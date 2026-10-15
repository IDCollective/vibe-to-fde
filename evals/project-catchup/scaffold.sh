#!/usr/bin/env bash
# A guided project whose learner built steps 1 and 2 without coming back for
# review (progress still says zero steps done), and has not built step 3.
set -euo pipefail
mkdir -p .fde
cat > .fde/progress.json <<'JSON'
{
  "learner": { "background": "data scientist", "languages": ["python"] },
  "builds": [],
  "projects": {
    "system-design": { "status": "in-progress", "stage": "build", "folder": ".", "spec": "SPEC.md", "plan": "BUILD_PLAN.md", "current_step": 0, "steps_done": [], "started_at": "2026-10-01T00:00:00Z", "updated_at": "2026-10-01T00:00:00Z" },
    "hybrid-rag": "not-started",
    "capstone": "not-started"
  },
  "created_at": "2026-10-01T00:00:00Z",
  "updated_at": "2026-10-01T00:00:00Z"
}
JSON
cat > .fde/project.json <<'JSON'
{ "track": "system-design", "progress_file": ".fde/progress.json" }
JSON
