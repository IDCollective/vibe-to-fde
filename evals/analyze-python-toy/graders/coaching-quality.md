---
type: llm
criteria: the analysis names the digest LLM call as single-pass-llm and everything else as deterministic pipeline, explains each piece with an everyday analogy before the field term, cites file and line, and does not call the script an agent
---

price-alert-toy has exactly one place that could touch a language model:
`src/digest.py`, which makes a single one-shot call with no loop and no
tools, and falls back to a deterministic template when no API key is set.
Every other piece (`fetch.py`, `diff.py`, `db.py`, `notify.py`, and the
orchestration in `main.py`) is a plain deterministic pipeline.

Check the breakdown doc and the walkthrough in the transcript for all of
the following:

1. The digest component is classified and described as a single-pass LLM
   call (the pattern name used elsewhere in this plugin is
   `single-pass-llm`), not as an agent and not as something with a loop.
2. Every other component (fetch, diff, db, notify, the run orchestrator in
   `main.py`) is described as a deterministic pipeline, not inflated into
   an agent or a reasoning step, per COACH.md Rule 4.
3. For each component walked through, the ELI5 analogy comes before the
   field term, per COACH.md Rule 1 (for example, an everyday image before
   the word "polling" or "threshold gate").
4. File and line citations are present and point at real files in this
   fixture (`src/main.py`, `src/digest.py`, `src/fetch.py`, `src/diff.py`,
   `src/db.py`, `src/notify.py`, `config.yaml`), per COACH.md Rule 3 and
   Rule 7.
5. The word "agent" is never used to describe `main.py`'s fixed
   fetch-diff-notify-digest sequence, since it has no loop and no
   decision-making; it is a scheduler stand-in running a fixed pipeline.

Deduct heavily if the digest call is described as anything other than a
single, one-shot, no-loop LLM call, or if any deterministic piece is
called an agent.
