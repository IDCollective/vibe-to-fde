<!-- This file documents the shape GAPS.md takes. It is not filled by hand:
visualizer/gapsdoc.py produces the real GAPS.md deterministically from
<root>/.fde/analysis/<id>.gaps.json. -->

# {{build_name}}: the gap audit

_Generated {{generated_at}} from `{{build_root}}`._

## What this audit found, in one sentence

{{one_sentence_summary}}

## Does this build use an LLM?

{{has_llm_statement}}

{{applicable_sections_note}}

<!-- If has_llm is false, state plainly which sections were skipped (harness,
loop, evals, observability, safety, release) and that only the reliability
checklist for deterministic pipelines applies. Follow COACH.md Rule 4: this
is a legitimate design, not a lesser one, and "why no LLM" is worth being
able to say out loud. -->

## What this build already does right

{{strengths_list}}

<!--
Repeat for each strength, at least three where they exist:

### {{strength_title}}

{{strength_evidence_paths_and_lines}}

Why this is credible: {{strength_why_it_is_credible}}
-->

## Gaps by severity

| Severity | Count |
| --- | --- |
| Critical | {{count_critical}} |
| High | {{count_high}} |
| Medium | {{count_medium}} |
| Low | {{count_low}} |

## The gaps, in the order to fix them

{{gaps_sections}}

<!--
Repeat the following block for each gap, ordered critical, high, medium,
low (the skill's blast-radius / correctness / cost / quality / polish
ordering within each tier):

### [{{gap_severity_badge}}] {{gap_title}}

**ELI5:** {{gap_eli5}}

**Field definition:** {{gap_field_definition}}

**Where in this code:** {{gap_evidence_paths_and_lines}}

**Why it matters here:** {{gap_why_it_matters_here}}

**Smallest fix:** {{gap_smallest_fix}}

**How you'll measure it:** {{gap_how_to_measure}}

**Resources:**
- {{resource_title}}, {{resource_why}}

**Status:** {{gap_status}}
{{gap_learner_notes_if_any}}
-->

## Skipped on purpose

{{skipped_gaps_list}}

<!-- For each gap with status "skipped", give its title, severity, and the
learner's own written reason from learner_notes. If none are skipped, say
"None yet, every critical and high gap here was fixed or is still open." -->

## Terms used in this document

<!--
Auto-filled: every field term that appears anywhere above (harness, loop,
evals, observability, safety and gates, release, reliability, and any
pattern names referenced), each with its one-line ELI5-to-field-term
definition, alphabetized. Only include terms actually used in this
document, not the whole checklist.
-->

{{terms_glossary}}
