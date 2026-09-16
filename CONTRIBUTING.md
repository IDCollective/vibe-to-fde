# Contributing to vibe-to-fde

Thanks for wanting to help. This document explains how the plugin is laid out, the bar every contribution is held to, how to run it locally before opening a pull request, and how to propose a new pattern for the taxonomy.

## How the plugin is laid out

- `commands/`, the six slash commands (`start`, `analyze`, `explain`, `next`, `gaps`, `portfolio`, plus the `project` track command). Each command file is the step-by-step procedure Claude Code follows; it delegates the heavy lifting to subagents and reads and writes `.fde/progress.json` in the learner's own project.
- `agents/`, the subagents each command delegates to (`repo-cartographer`, `pattern-classifier`, `orchestration-mapper`, `gap-auditor`, `portfolio-writer`, `project-coach`, `tutor`). These do one job each and cite evidence for every claim.
- `skills/`, the reference material commands and agents load: `agent-design-patterns` (the pattern taxonomy), `fde-field-glossary`, `harness-and-evals`, `orchestration-mapping`, `portfolio-format`, `learning-resources` (the vetted `resources.yaml`), and the three project tracks (`system-design-track`, `hybrid-rag-track`, `capstone-track`).
- `templates/`, the Markdown templates the commands fill in from the analysis JSON (`BREAKDOWN.md`, `GAPS.md`, `ARCHITECTURE.md`, `DECISIONS.md`, `EVALS.md`, `DEMO.md`, `PORTFOLIO_README.md`, `PROJECT_SPEC.md`, `BUILD_PLAN.md`).
- `visualizer/`, `generate.py` (the self-contained clickable map, standard library only) and `mermaid.py` (the Mermaid flowchart GitHub renders on its own).
- `evals/`, the fixtures and eval cases that exercise all of the above. `evals/fixtures/` holds small toy projects; `evals/<case-name>/` holds a `case.yaml`, a `prompt.md`, and graders for one end-to-end scenario; `evals/smoke.sh` is the fast, framework-free first pass described below.
- `examples/`, the two worked toy builds referenced from the README (`price-alert-toy`, `speedtest-toy`), each with a ready-made analysis under `.fde/analysis/` so you can see output without running anything.
- `COACH.md`, the ten coaching rules injected into every session. Read this before touching anything else; it is the bar below.

## The bar: COACH.md

Every command, agent, skill, and template in this repo follows the ten rules in `COACH.md`. The three that matter most when reviewing a contribution:

1. **ELI5 first.** Any new technical term gets an everyday analogy before it gets used as if already known, in the shape: analogy, then field term, then why an FDE cares.
2. **Evidence, always.** A classification, a gap, or a claim about the learner's own code cites `path:line`. If confidence is not high, the right move is a concrete question to the learner, not a guess.
3. **Honesty over impressiveness.** A deterministic script is never inflated into an "agent." A missing eval is never invented to fill in a template. If something has not been measured, the templates say so plainly rather than making up a number.

If a pull request adds a new explanation, gap, or template section, check it against these three before anything else.

## House style

No em dashes anywhere in this repo's prose, in Markdown or JSON. Use a comma, a period, or "and" instead. This applies to every file: commands, skills, templates, README, this file, everything. A quick way to check before you open a pull request:

```bash
grep -rn "$(printf '\xe2\x80\x94')" --include="*.md" --include="*.json" .   # finds the em dash character (U+2014)
```

That should return nothing.

## Running things locally

**The smoke test** is a fast, framework-free first pass, meant for iterating on a command or `COACH.md` without waiting on the full eval suite. It needs the `claude` CLI installed and authenticated: for each case it copies the relevant fixture into a fresh temp directory, runs the plugin headlessly against it with `claude -p`, and greps the transcript and the written files for the same things the real eval graders check. Run it before anything else:

```bash
bash evals/smoke.sh              # runs every case
bash evals/smoke.sh next start   # runs only the named cases
```

If the smoke test fails, the real eval suite will fail too. If it passes, the real eval suite can still catch subtler, model-graded issues (tone, honesty, whether the ELI5 shape actually landed) that a plain grep cannot see, so passing the smoke test is a good sign, not a substitute for the eval suite below.

**The toy fixtures** under `evals/fixtures/` and `examples/` are small, real, runnable projects used as test material, not mocks. `examples/price-alert-toy` and `examples/speedtest-toy` both run with no API key and no network access needed; read each one's own README for how to run it directly.

**The eval suite** drives real Claude Code sessions against the fixtures and grades the transcripts, so it does spend tokens and takes longer. Run it once the smoke test passes:

```bash
claude plugin eval . --eval-dir evals
```

Add a new eval case as a new folder under `evals/` with its own `case.yaml`, `prompt.md`, and `graders/`, following the shape of the existing cases (for example `evals/analyze-python-toy/`).

## resources.yaml: verified URLs only

`skills/learning-resources/resources.yaml` is the plugin's only source of recommended videos, repos, and articles; nothing gets recommended in a command or agent that is not in this file (or found live and cited in the moment). Every entry needs:

- a `url` you have actually verified resolves, by fetching it or searching for its exact title and confirming the match (for YouTube, the oEmbed endpoint is a reliable way to confirm a video ID's real title and channel)
- a `checked` date (`YYYY-MM-DD`) for the day you verified it
- every field the schema comment at the top of the file lists (`id`, `title`, `url`, `type`, `source`, `tags`, `why`, `level`, `checked`)

If you cannot verify a URL with confidence, do not add it; a comment noting what you looked for and could not confirm is more useful than a guess. Run `bash evals/smoke.sh` after editing this file; it checks every entry has the required fields.

## Proposing a new pattern for the taxonomy

`skills/agent-design-patterns/SKILL.md` is the taxonomy the `pattern-classifier` and `tutor` agents use to name what a build is doing. A new pattern (or a new modifier on an existing one) needs all five parts the skill already uses for every pattern:

1. **ELI5**, the everyday analogy said before the field term.
2. **Field definition**, the words an FDE actually uses for it.
3. **Signatures**, the code shapes that let a classifier recognize it in a real, messy, vibe-coded repo (SDK calls, loop shapes, file or module names).
4. **Usually lacks**, the gaps that typically show up in Phase 2 (`/vibe-to-fde:gaps`) for a build using this pattern.
5. **Confidence rule**, when the signatures alone are enough to classify at `high` confidence, and when the classifier should ask the learner instead of guessing.

Add the new pattern in the same shape as the existing P0 through P10 entries, and add a matching entry to `skills/orchestration-mapping/references/analysis-schema.json` if it introduces a new field. Then add a small fixture under `evals/fixtures/` (or extend an existing one) whose code actually exercises the new pattern, so a `pattern-classifier` run against it has real signatures to detect and a real gap to find, and add or extend an eval case under `evals/` that runs `/vibe-to-fde:analyze` against it and grades whether the new pattern gets classified correctly.

## Opening a pull request

Run `bash evals/smoke.sh`, and the em dash grep above, before opening a pull request. Describe what you changed and why in plain terms, the same tone the plugin itself uses: direct, specific, no hype words.
