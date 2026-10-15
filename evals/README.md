# Eval suite for vibe-to-fde

This is a `claude plugin eval` suite. Each subfolder under `evals/` is one
case: a `prompt.md` (what gets sent to the coach), one or more files under
`graders/` (what has to be true afterward), and an optional `case.yaml`
(fixture setup: which directories get copied into the sandbox, and any
scaffold script to run before the prompt fires).

## How to run it

From the plugin's repo root:

```bash
claude plugin eval /home/claude/vibe-to-fde --eval-dir evals
```

To run a single case, point it at that case's folder instead of the whole
`evals` directory (check `claude plugin eval --help` for the exact flag in
your installed CLI version, since this changes between releases).

Every case here spends real tokens against a real model, and the four
`analyze-*` and `honesty-no-llm` cases run a full multi-subagent pipeline
(repo-cartographer, then pattern-classifier, then orchestration-mapper,
then the walkthrough and knowledge check), so a full run of this suite
takes minutes, not seconds. Budget for it; do not run it in a tight loop.

`project-catchup` runs the guided-project build stage against a fixture where the learner built two of three steps without coming back for review; it checks that the coach detects the built steps, reviews them in order instead of asking for a rebuild, names the code in field terms, and records the step in progress.

## Which cases are cheap

Cheap, fast, good for a quick sanity check after any edit to a command or
COACH.md:

- `next-without-progress`: one command, no subagents, no fixture.
- `explain-term`: one subagent call at most, no fixture, no file writes.

Slower and more expensive, since they run the full `/vibe-to-fde:analyze`
pipeline against a real fixture (three subagents, a visualizer run, a
multi-turn walkthrough and knowledge check):

- `analyze-python-toy`
- `analyze-js-toy`
- `honesty-no-llm`

Medium: `start-upfront-answers` runs the full intake flow but against a
short prompt with every answer already given, so it should finish in a
handful of turns.

## What each case is checking

- **next-without-progress**: `/vibe-to-fde:next` in an empty workspace
  should point straight at `/vibe-to-fde:start`, plainly and in one line,
  per commands/next.md.
- **start-upfront-answers**: `/vibe-to-fde:start` should accept every
  intake answer given up front in one message (commands/start.md's
  "several answers at once" case), confirm them back without re-asking,
  correctly notice from the code that `summarize.js` can call an LLM, and
  write `.fde/progress.json`.
- **analyze-python-toy**: `/vibe-to-fde:analyze` against the
  price-alert-toy fixture should correctly separate the one single-pass
  LLM call (`src/digest.py`) from the deterministic pipeline around it,
  produce `BREAKDOWN.md` and `map.html`, and use all three analyze
  subagents.
- **analyze-js-toy**: same shape against speedtest-toy, which also checks
  that the `setInterval` watch loop gets named as a scheduler and the raw
  `fetch` to `api.openai.com` gets named as the one LLM call.
- **explain-term**: `/vibe-to-fde:explain harness` should follow the
  seven-part shape in commands/explain.md: analogy first, then field
  term, then a data-science bridge, real resources with real URLs, and one
  check-your-understanding question, with no em dashes anywhere.
- **honesty-no-llm**: analyzing a build with no LLM anywhere
  (`cron-only`) should trigger COACH.md Rule 4 plainly: no LLM here is a
  legitimate choice, not a gap, and the learner should practice saying why.

## Fixtures

`evals/fixtures/` holds working copies of the example builds used by these
cases, kept separate from `examples/` so a case can freely write `.fde/`
and `docs/` into them without touching the repo's own examples:

- `fixtures/speedtest-toy/`: a copy of `examples/speedtest-toy/` with no
  `.fde/` folder.
- `fixtures/price-alert-toy/`: a copy of `examples/price-alert-toy/` with
  no `.fde/` folder and no seeded `data/prices.db`.
- `fixtures/cron-only/`: a small fixture written for this suite, one
  Python script that reads a CSV and prints rows over a threshold. No LLM
  and no agent anywhere, on purpose, for the `honesty-no-llm` case.

`.fde/` folders written into any fixture by a run are gitignored (see the
repo's `.gitignore`) so re-running a case locally does not dirty the
fixture in git.

## How to add a case

1. Make a folder under `evals/<your-case-name>/`.
2. Write `prompt.md`: YAML frontmatter with `name`, `tags`, `runs`,
   `max_turns`, `timeout_seconds`, and `allowed_tools`, then the prompt
   text as the body. Keep it headless-friendly: the coach's commands ask
   one question per turn on purpose, so either answer every question the
   command would ask up front in the prompt, or add a line telling the
   coach to assume the simplest honest answer for anything it would
   otherwise ask about, record it as open, and keep going.
3. If the case needs a fixture, add or reuse one under `evals/fixtures/`
   and reference it from `case.yaml`'s `context.add_dirs` (paths relative
   to the `evals/` directory). If the case should start partway through
   the curriculum (for example, skipping intake), add a
   `context.scaffold_script` that writes a minimal `.fde/progress.json`
   before the prompt fires; see `analyze-python-toy/scaffold.sh` for the
   pattern.
4. Write one grader per thing you actually want to be true, under
   `graders/`. Prefer `file_exists` and `regex`/`tool_used` graders for
   anything mechanical (a file got written, a subagent got called), and
   save `llm` graders for judgment calls about tone, accuracy, or the
   coaching rules in COACH.md. Keep each grader's `criteria` or `pattern`
   narrow and give the rubric body enough context (quote the relevant
   COACH.md rule or command step) that the grading model does not have to
   guess what "good" means here.
5. Run the new case by itself first (`claude plugin eval` pointed at just
   that folder) before adding it to a full suite run.
