# {{project_name}}: build plan

_Spec: [`SPEC.md`](./SPEC.md). {{total_steps}} steps._

<!--
Repeat the following block once per step, numbered 1 through
{{total_steps}}. Every third step (3, 6, 9, ...) includes a Checkpoint
question; the others omit that line entirely rather than leaving it blank.
Steps should build a walking skeleton, something runnable end to end, by
around step 3, then deepen from there. One step, roughly the midpoint,
should stand up a benchmark or eval harness rather than adding a feature.
One step should deliberately introduce a failure (a bad input, a dropped
call, a flaky dependency) and recover from it. The final step produces the
actual numbers the spec promised to measure.
-->

## Step {{step_number}}: {{step_title}}

**Goal:** {{step_goal}}

**Concept:** {{step_concept_eli5}} This is what the field calls {{step_concept_term}}. An FDE cares because {{step_concept_why_fde_cares}}.

**Do this:**

{{step_do_this_numbered}}

<!-- Numbered, concrete steps describing what to build and why, not the
literal code to paste. The learner writes the code in their own tool. -->

**Verify:** {{step_verify}}

<!-- A command the coach can run, or a specific thing to read and check,
that proves the step actually works. -->

**Done when:** {{step_done_when}}

<!-- An observable condition, not a feeling. "The script prints a
similarity score for each of the 5 test queries" not "retrieval feels
right." -->

**Checkpoint:** {{step_checkpoint_question}}

<!-- Only on every third step: one line asking the learner to explain what
they just built and why, in their own words. -->

<!-- end step loop -->

## How to resume

Run `/vibe-to-fde:project {{track_id}}` again. It reads `progress.json`, picks up at `current_step`, and continues from there.
