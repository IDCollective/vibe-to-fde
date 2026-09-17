<!-- This file documents the shape BREAKDOWN.md takes. It is not filled by hand:
visualizer/breakdown.py produces the real BREAKDOWN.md deterministically from
<root>/.fde/analysis/<id>.json. -->

# {{build_name}}: a breakdown in field terms

_Generated {{generated_at}} from `{{build_root}}`._

## What this is, in one sentence

{{one_sentence_eli5}}

## The sentence you could say in an interview

> {{interview_sentence}}

## Does this build use an LLM?

{{has_llm_statement}}

{{no_llm_note}}

## Components at a glance

| Component | Pattern | Confidence | Files |
| --- | --- | --- | --- |
{{components_table_rows}}

## The pieces, one at a time

{{components_sections}}

<!--
Repeat the following block for each component, in the natural order they run
(entry points first, then what they trigger, ending at stores/notifiers/outputs):

### {{component_name}}

**ELI5:** {{component_eli5}}

**Field definition:** {{component_field_definition}}

**In this code:** {{component_evidence_paths_and_lines}}

**Why FDEs care:** {{component_why_fde_cares}}

**Gaps spotted:** {{component_typical_gaps_present}}

**Resources:**
- {{resource_title}}, {{resource_why}}
-->

## How the pieces talk to each other

{{edges_in_prose}}

<!--
For each edge, write one plain sentence: who calls / delegates to / notifies /
reads from / writes to / shares context with whom, what actually travels
along that connection, and the evidence path:line. Group by relation in this
order: calls, delegates-to, triggers, reads, writes, shares-context-with,
gated-by, retrieves-from, notifies, returns-to.
-->

## Outside services this build touches

{{external_services_list}}

<!--
For each external service: name, kind, which components use it, and how it
handles credentials (env var / hard-coded, flag this plainly, never print
the actual secret / secrets manager / unknown).
-->

## Open questions

{{open_questions_list}}

<!-- Anything still unresolved after the interview: questions_for_learner that
were never answered, or things the mapper flagged as uncertain. If none, say
"None right now, every component was resolved during the walkthrough." -->

## Terms used in this document

<!--
Auto-filled: every field term that appears anywhere above, each with its
one-line ELI5-to-field-term definition, alphabetized. Only include terms that
were actually used in this document, not the whole glossary or pattern list.
-->

{{terms_glossary}}
