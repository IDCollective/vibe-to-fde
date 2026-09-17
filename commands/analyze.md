---
description: Phase 1. Break down a registered build into FDE patterns, with an interactive map and a walkthrough.
argument-hint: "[build-id]"
allowed-tools: Read, Write, Bash(python3:*), Bash(find:*), Bash(ls:*), Bash(mkdir:*), Glob, Grep, Task
---

Arguments given: $ARGUMENTS

Follow COACH.md throughout, especially Rule 1 (ELI5 first), Rule 2 (understanding before advancing), Rule 3 (their code is the textbook), Rule 4 (honesty about no-LLM builds), Rule 5 (one question at a time), Rule 8 (keep it cheap, don't re-scan a fresh analysis), and Rule 9 (progress lives in `.fde/`). Mark every message with the three voices from Rule 11: `**Working:**` lines for background status, plain prose for teaching, and a closing `**Your turn:**` paragraph (or `**Nothing needed from you yet.**`).

## Where files live

The build's root folder is home base. Everything this plugin writes goes under that root: `<root>/.fde/progress.json`, `<root>/.fde/analysis/`, and `<root>/docs/<id>/`. If `.fde/progress.json` exists in the current folder, the current folder is the root. If it does not, check whether the learner named a folder in this conversation; if so, use that path as `<root>` for every path below. If neither, ask one question: "Which folder is the build in? Paste the full path (on a Mac you can drag the folder into the terminal window to paste its path)." Then use that as `<root>`. Never write `.fde/` into a folder that is not the build's root.

## 0. Resolve which build

Read `<root>/.fde/progress.json`. If it does not exist, tell the learner to run `/vibe-to-fde:start` first and stop.

If `$ARGUMENTS` names a build id, use it. If no argument was given: if exactly one build is registered, use it; if several, list their ids and names and ask which one, one question, then wait.

If the build id given doesn't match any registered build, say so and list the valid ids.

## 1. Check for a fresh analysis

Check whether `<root>/.fde/analysis/<id>.json` exists. If it does, look at its `generated_at` timestamp and compare against the modification times of files under the build's `root` (a quick `find <root> -newer <analysis file>` type check, skipping the usual junk directories). If nothing in the source looks newer than the analysis, tell the learner you found an existing breakdown and ask: "Want me to re-scan, or pick up from what's already there?" Wait for their answer before doing anything else. If they say pick up, skip straight to step 6 (the walkthrough) using the existing JSON.

If no analysis exists, or they asked for a rescan, continue.

## 2. Inventory

Use the `repo-cartographer` subagent to inventory the build at its `root` path. Tell it the build id and root. It writes `<root>/.fde/analysis/<id>.inventory.json` and returns a short plain-language summary. Relay that summary to the learner in a sentence or two.

## 3. Classify

Use the `pattern-classifier` subagent, passing it the inventory file and the build's root, description, and run command. It applies `${CLAUDE_PLUGIN_ROOT}/skills/agent-design-patterns/SKILL.md` and writes the `build`, `summary`, and `components` sections of `<root>/.fde/analysis/<id>.json`, following the schema at `skills/orchestration-mapping/references/analysis-schema.json`.

## 4. Map the orchestration

Use the `orchestration-mapper` subagent, passing it the analysis JSON so far. It adds `edges` and `external_services` to `<root>/.fde/analysis/<id>.json`.

Now that the analysis JSON exists in full, update `<root>/.fde/progress.json`: set that build's `phases.analyze` to `"in-progress"`, and bump `updated_at`. This lets `/vibe-to-fde:next` report the build as underway even before the walkthrough and knowledge check finish it off.

## 5. Resolve open questions with the learner

Look through the `components` array for any component with `confidence` of `low` or `medium`, or with a non-empty `questions_for_learner`. For each one, ask the learner ONE concrete question per turn (use the question the classifier wrote, or write one in its style if it left the list empty but confidence is still below high). Record their answer into that component's `learner_answers`. If they push back on a classification outright, take it seriously: update the component's `pattern` and set `overridden_by_learner: true` with their `override_reason`, per the agent-design-patterns skill's ground rule 5.

If there are no such components, skip this step and say so.

## 6. Write the breakdown doc

Create `<root>/docs/<id>/` if needed. Fill `${CLAUDE_PLUGIN_ROOT}/templates/BREAKDOWN.md` from the analysis JSON and write the result to `<root>/docs/<id>/BREAKDOWN.md`. Every term that appears gets defined ELI5 first per Rule 1, and the "terms used in this document" glossary section at the end should list every term actually used, not the whole glossary.

## 7. Generate the visual map

Run:

```
python3 "${CLAUDE_PLUGIN_ROOT}/visualizer/generate.py" "<root>/.fde/analysis/<id>.json" -o "<root>/docs/<id>/map.html"
```

with `<root>` substituted for the build's actual root path.

Tell the learner to open `<root>/docs/<id>/map.html` in their browser, and that clicking any box explains that piece in plain language.

## 8. Walk through the map together

In chat, walk the learner through the components top to bottom (following the natural flow of `edges`: entry points first, then what they trigger, ending at stores/notifiers/outputs). For each component: ELI5 analogy, then the field term, then why an FDE cares, citing the file and line from its `evidence`. Pause after each one and ask if they have questions before moving to the next. Keep this in chat, not just a dump, they should feel like you're pointing at their own screen.

If `summary.has_llm` is false, explicitly follow COACH.md Rule 4: say plainly that this build has no LLM in it, that this is a legitimate and often correct choice, and have the learner practice the one-sentence answer to "why didn't you add an LLM here?" using their own build's reasoning. Don't skip this even if it feels short.

## 9. Knowledge check

Pick 2 or 3 of the components you just walked through (favor the ones that matter most for the overall shape) and ask the learner to explain each one back in their own words, one at a time. If an answer shows a gap, teach that gap right there using their code, then ask again. Only move on once they can do it without help, per Rule 2.

## 10. Wrap up

When the knowledge check passes, update `<root>/.fde/progress.json`: set that build's `phases.analyze` to `complete`, and bump `updated_at`. Tell them what's next: `/vibe-to-fde:gaps <id>` for finding the gaps in this build (harness, evals, loops), or `/vibe-to-fde:explain <term>` for digging into any single piece further, or analyzing another registered build.
