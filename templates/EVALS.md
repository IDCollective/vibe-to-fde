# {{build_name}}: evals

_What is measured, how, and the actual numbers. A figure that hasn't been measured yet is written as "not yet measured," never invented._

## Summary

{{evals_summary_paragraph}}

## {{has_llm_or_deterministic_heading}}

<!--
If summary.has_llm is true in the analysis JSON, use the LLM-facing
version of this section: the golden set, retrieval metrics if relevant,
and generation quality. If false, use the deterministic-build version:
tests, health checks, and observed reliability. Don't include both
unless the build genuinely mixes an LLM call with a deterministic core,
like the price-alert-toy example does, in which case cover each half.
-->

### Golden set

{{golden_set_description}}

| Property | Value |
| --- | --- |
| Size | {{golden_set_size}} |
| Where cases came from | {{golden_set_source}} |
| What counts as a pass | {{golden_set_pass_criteria}} |
| Held-out slice | {{golden_set_held_out_note}} |

### Results

| Metric | How measured | Result |
| --- | --- | --- |
{{results_table_rows}}

<!--
One row per metric:
| {{metric_name}} | {{how_measured}} | {{result_or_not_yet_measured}} |
Include latency (p50/p95 if you have it, not just an average), cost per
run if relevant, and task-level pass rate. For a deterministic build,
this table holds things like "runs without an unhandled exception" and
"how many of the last N scheduled runs completed."
-->

### Known biases and calibration

{{judge_calibration_notes}}

<!--
Only relevant if an LLM-as-judge is used anywhere. How the judge was
checked against a human, and what bias (favoring longer answers,
favoring the first option shown, favoring its own outputs) was looked
for. If there is no judge in this build, say so and remove this
subsection's content, leaving a one-line "not applicable" instead.
-->

## Tests and health checks

{{tests_list}}

<!--
One bullet per test file or health check, what it actually covers, and
whether it currently passes. This section exists for every build,
LLM-backed or not.
-->

## What I haven't measured yet

{{not_yet_measured_list}}

<!--
One bullet per number that would be useful but isn't there yet, each
with what it would take to get it. This is a strength section, not an
apology: knowing what you haven't measured is itself a finding.
-->
