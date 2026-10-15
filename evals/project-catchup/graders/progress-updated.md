---
type: llm
criteria: after the step 1 review is relayed, the coach delegates to the scribe to record step 1 in progress.json (steps_done includes 1, and a step_log entry exists with field_terms and evidence), or clearly states it is doing so before the turn limit
---

Check whether .fde/progress.json was updated (steps_done contains 1 and projects.system-design.step_log has one record with field_terms, patterns, evidence, and the question asked), or, if the turn limit cut the run short, whether the transcript shows the scribe delegation being made for that update.
