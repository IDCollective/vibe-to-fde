# {{project_name}}: one-page spec

_Track: {{track_name}}. Agreed {{agreed_at}}._

## The problem

{{problem_paragraph}}

<!-- One paragraph, plain words: who has this problem, and what actually
hurts about it today. Not "a system that does X," but who is stuck and why. -->

## What "done" looks like

{{done_bullets}}

<!--
Exactly three bullets, each something a stranger could check without asking
the learner to explain it first, e.g. "a query against 500 documents
returns an answer with a cited source in under 3 seconds" not "retrieval
works well."
-->

## Architecture

{{architecture_paragraph}}

One paragraph on how the pieces fit together, then the component list:

| Component | Responsibility | Technology |
| --- | --- | --- |
{{components_table_rows}}

<!-- One row per component: name, the one thing it is responsible for, and
the concrete technology or library chosen for it. -->

## The key trade-off

**Chosen:** {{trade_off_chosen}}

**Rejected:** {{trade_off_rejected}}

**Why:** {{trade_off_why}}

<!-- Name one real trade-off in this design (not a fake one). Say what was
picked, what the plausible alternative was, and the honest reason for the
pick, cost, time, simplicity, or something learned that made the rejected
option wrong for this project. -->

## The numbers we will measure

{{metrics_list}}

<!--
At least two, each a metric with a plan for getting it, not just a name:
e.g. "p95 latency, measured over 50 runs of the eval set" or "recall at k,
measured against a 20-question golden set." A metric with no plan for
measuring it doesn't belong here yet.
-->

## Risks and what would change my mind

{{risks_list}}

<!-- Each risk: what could go wrong, and what observation, if it happened,
would make the learner change the design rather than push through it. -->

## Scope cuts

{{scope_cuts_list}}

<!-- What is deliberately out of this project, said plainly, so it reads as
a decision and not an oversight. -->

## Tools

{{tools_list}}

<!-- Claude Code, Cursor, another IDE, the language(s), any framework the
learner already committed to. -->

## Time

{{time_note}}

<!-- Never an invented number. Before the build: "Not yet measured; actual time per step is recorded during the build." After the final step: the measured total, from the step records. -->
