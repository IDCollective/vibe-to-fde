# {{project_name}}: build plan

_Spec: [`SPEC.md`](./SPEC.md). {{total_steps}} steps._

## How to work this plan

One step at a time, with the coach in the loop. For each step: read it, direct your coding agent to build it (the "Direct your coding agent" line says how), check it yourself with the Verify command, then come back to the coach and say "done with step N". The coach reviews the code, names what you built in field terms, asks one question, and records the step. Every third step is a checkpoint where you explain what you built without looking. Do not run ahead through the whole plan alone; the review after each step is where the learning happens, and the coach cannot see what you built unless you come back. If you did run ahead, that is fine: run `/vibe-to-fde:project {{track_id}}` and the coach will work out which steps are already built and review them in order.

You write the code, with your coding agent, in your own tools. The coach plans, reviews, and verifies; it does not write the core logic for you.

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

**Direct your coding agent:** {{step_agent_direction}}

<!-- One or two sentences, per skills/coding-agents-well: plan first or let
it try (say which and why, by cost of being wrong), and the two or three
files or facts to put in front of the agent for this step. -->

**Verify:** {{step_verify}}

<!-- A command the coach can run, or a specific thing to read and check,
that proves the step actually works. -->

**Done when:** {{step_done_when}}

<!-- An observable condition, not a feeling. "The script prints a
similarity score for each of the 5 test queries" not "retrieval feels
right." -->

**Checkpoint:** {{step_checkpoint_question}}

**Shape so far:** {{step_shape_so_far}}

<!-- Both lines only on every third step. Checkpoint: one line asking the
learner to explain what they just built and why, in their own words.
Shape so far: one sentence naming, in field terms, what the system built
through this step now is (for example "a deterministic pipeline with one
router", "an orchestrator with two bounded workers and a blocking approval
gate"), using the pattern names from skills/agent-design-patterns, so the
learner hears the architecture named while it is being built. -->

<!-- end step loop -->

## How to resume

Run `/vibe-to-fde:project {{track_id}}` again, from this folder. It reads `progress.json`, checks which steps are already built (by their Verify commands and the git log), reviews any it has not seen, and continues from there.

No time estimate is written here on purpose. Record the actual time each step took in your commit messages or notes; the final step reports the real total.
