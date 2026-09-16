# {{build_name}}

_Written by {{learner_name}}. Last updated {{updated_at}}._

## The problem

{{problem_paragraph}}

## Who this is for

{{who_its_for_paragraph}}

## What it does

{{what_it_does_paragraph}}

## Architecture, in one breath

> {{interview_sentence}}

{{architecture_summary_paragraph}}

See [`ARCHITECTURE.md`](./ARCHITECTURE.md) for the full map, the component table, and the "why this pattern" section.

## How to run it

```
{{run_command}}
```

{{run_notes}}

<!--
If setup needs more than one command (env vars, a seed step, installing
dependencies), list each step in order here instead of cramming it into
the code block above.
-->

## How this is tested and evaluated

{{evals_summary_paragraph}}

| What is measured | How | Result |
| --- | --- | --- |
{{evals_summary_table_rows}}

<!--
Repeat one row per measured thing:
| {{metric_name}} | {{how_measured}} | {{result_or_not_yet_measured}} |
Pull the real numbers from EVALS.md; never invent one here that isn't there.
-->

Full detail, including the golden set if there is one, is in [`EVALS.md`](./EVALS.md).

## Known limitations

{{limitations_list}}

<!--
One bullet per limitation, specific and honest. "No retry on the price
fetcher, so a flaky data source fails the whole run" beats "some error
handling could be improved."
-->

## What I'd do next

{{what_i_would_do_next_list}}

<!--
One bullet per next step, each with the reason it's next rather than
already done. Cite a gap that was found but deliberately not fixed yet
where that applies; per COACH.md Rule 4, naming a gap you chose to skip
and why is a strength, not an admission.
-->

## Decisions

The reasoning behind the choices in this build, including the ones I didn't take, is in [`DECISIONS.md`](./DECISIONS.md).

## Credibility checklist

{{credibility_checklist_status}}

<!--
One line per item from the portfolio-format skill's credibility checklist,
each marked done, in progress, or not yet, in the learner's own words.
-->
