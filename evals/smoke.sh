#!/usr/bin/env bash
# smoke.sh - a fast, framework-free check of the same things the eval
# suite checks, for use while iterating on a command or COACH.md without
# waiting on `claude plugin eval`.
#
# For each case it cares about, this script:
#   1. copies the relevant fixture into a fresh temp directory
#   2. runs the plugin headlessly against it with `claude -p`
#   3. greps the transcript and the written files for the same assertions
#      the real eval graders check
#
# It does not replace `claude plugin eval`. It is a cheap first pass: if
# this fails, the real eval will fail too. If this passes, the real eval
# might still catch subtler llm-graded issues (tone, honesty, ELI5 shape)
# that plain grep cannot see.
#
# Usage:
#   ./evals/smoke.sh              # run every case
#   ./evals/smoke.sh next start   # run only the named cases
#
# Requires: the `claude` CLI installed and authenticated. Pass
# --dangerously-skip-permissions to every headless run below since this
# is meant to run unattended; do not do that outside a sandbox you trust.

set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
FIXTURES_DIR="$SCRIPT_DIR/fixtures"

FAILED=0
RAN=0

CASES="${*:-next start analyze}"

log() { printf '%s\n' "$*"; }
pass() { printf '  PASS  %s\n' "$*"; }
fail() { printf '  FAIL  %s\n' "$*"; FAILED=1; }

run_headless() {
  # run_headless <workdir> <prompt-file-or-text>
  local workdir="$1"
  local prompt="$2"
  (
    cd "$workdir" || exit 1
    claude \
      --plugin-dir "$REPO_ROOT" \
      --dangerously-skip-permissions \
      -p "$prompt" \
      < /dev/null
  )
}

# ---------------------------------------------------------------------------
# Case: next-without-progress
# ---------------------------------------------------------------------------
smoke_next() {
  log "== next-without-progress =="
  RAN=1
  local workdir
  workdir="$(mktemp -d)"
  trap 'rm -rf "$workdir"' RETURN

  local output
  output="$(run_headless "$workdir" "/vibe-to-fde:next" 2>&1)"

  if echo "$output" | grep -qi "vibe-to-fde:start"; then
    pass "mentions /vibe-to-fde:start"
  else
    fail "did not mention /vibe-to-fde:start"
    log "---- output ----"
    log "$output"
    log "----------------"
  fi
}

# ---------------------------------------------------------------------------
# Case: start-upfront-answers
# ---------------------------------------------------------------------------
smoke_start() {
  log "== start-upfront-answers =="
  RAN=1
  local workdir
  workdir="$(mktemp -d)"
  trap 'rm -rf "$workdir"' RETURN

  cp -r "$FIXTURES_DIR/speedtest-toy/." "$workdir/"

  local prompt
  prompt="/vibe-to-fde:start

Here are all the answers up front so you do not need to ask me one at a time:

1. The code lives right here, in this folder.
2. It is a speed test app: it probes a few fake targets and reports latency and throughput.
3. Run it with npm start.
4. I am not sure what outside services it touches. Please look in the code.
5. I am a data scientist and I mostly write Python, though this particular build is in JavaScript.

This is my only build, so there is nothing else to register."

  local output
  output="$(run_headless "$workdir" "$prompt" 2>&1)"

  if [ -f "$workdir/.fde/progress.json" ]; then
    pass ".fde/progress.json was written"
  else
    fail ".fde/progress.json was not written"
  fi

  if echo "$output" | grep -qi "analyze"; then
    pass "mentions analyze as the next step"
  else
    fail "did not mention analyze"
  fi

  if [ "$FAILED" != "0" ]; then
    log "---- output ----"
    log "$output"
    log "----------------"
  fi
}

# ---------------------------------------------------------------------------
# Case: analyze-python-toy (price-alert-toy)
# ---------------------------------------------------------------------------
smoke_analyze() {
  log "== analyze-python-toy =="
  RAN=1
  local workdir
  workdir="$(mktemp -d)"
  trap 'rm -rf "$workdir"' RETURN

  cp -r "$FIXTURES_DIR/price-alert-toy/." "$workdir/"
  (cd "$workdir" && bash "$SCRIPT_DIR/analyze-python-toy/scaffold.sh")

  local prompt
  prompt="/vibe-to-fde:analyze price-alerts

For any question you would ask me, assume the simplest honest answer, record it as open, and continue through producing BREAKDOWN.md and map.html and the first walkthrough component."

  local output
  output="$(run_headless "$workdir" "$prompt" 2>&1)"

  if [ -f "$workdir/.fde/analysis/price-alerts.json" ]; then
    pass ".fde/analysis/price-alerts.json was written"
  else
    fail ".fde/analysis/price-alerts.json was not written"
  fi

  if [ -f "$workdir/docs/price-alerts/BREAKDOWN.md" ]; then
    pass "docs/price-alerts/BREAKDOWN.md was written"
  else
    fail "docs/price-alerts/BREAKDOWN.md was not written"
  fi

  if [ -f "$workdir/docs/price-alerts/map.html" ]; then
    pass "docs/price-alerts/map.html was written"
  else
    fail "docs/price-alerts/map.html was not written"
  fi

  if [ -f "$workdir/docs/price-alerts/BREAKDOWN.md" ] && grep -qi "single-pass" "$workdir/docs/price-alerts/BREAKDOWN.md"; then
    pass "BREAKDOWN.md names the digest call as single-pass"
  else
    fail "BREAKDOWN.md does not mention single-pass for the digest call (check manually, this is a rough grep)"
  fi

  if [ "$FAILED" != "0" ]; then
    log "---- output ----"
    log "$output"
    log "----------------"
  fi
}

for case in $CASES; do
  case "$case" in
    next) smoke_next ;;
    start) smoke_start ;;
    analyze) smoke_analyze ;;
    *) log "unknown case: $case (expected next, start, or analyze)"; FAILED=1 ;;
  esac
done

if [ "$RAN" != "1" ]; then
  log "no cases ran"
  exit 1
fi

if [ "$FAILED" != "0" ]; then
  log ""
  log "smoke.sh: FAILED"
  exit 1
fi

log ""
log "smoke.sh: all good"
exit 0
