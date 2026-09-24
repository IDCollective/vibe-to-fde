---
description: Phase 1. Break down a registered build into FDE patterns, with an interactive map and a walkthrough.
argument-hint: "[build-id]"
allowed-tools: Read, Write, Bash(python3:*), Bash(find:*), Bash(ls:*), Bash(mkdir:*), Glob, Grep, Task
---

Arguments given: $ARGUMENTS

Follow COACH.md throughout, especially Rule 1 (ELI5 first), Rule 2 (understanding before advancing), Rule 3 (their code is the textbook), Rule 4 (honesty about no-LLM builds), Rule 5 (one question at a time), Rule 8 (keep it cheap, don't re-scan a fresh analysis), and Rule 9 (progress lives in `.fde/`). Mark every message with the three voices from Rule 11: `**Working:**` lines for background status, plain prose for teaching, and a closing `**Your turn:**` paragraph (or `**Nothing needed from you yet.**`). Per COACH.md Rule 12, do not run scripts or fill templates yourself; the scribe does that.

## Where files live

The build's root folder is home base. Everything this plugin writes goes under that root: `<root>/.fde/progress.json`, `<root>/.fde/analysis/`, and `<root>/docs/<id>/`. If `.fde/progress.json` exists in the current folder (check with one Read or Glob, never `ls`), the current folder is the root. If it does not, check whether the learner named a folder in this conversation; if so, use that path as `<root>` for every path below. If neither, ask one question: "Which folder is the build in? Paste the full path (on a Mac you can drag the folder into the terminal window to paste its path)." Then use that as `<root>`. Never write `.fde/` into a folder that is not the build's root.

## 0. Resolve which build

Read `<root>/.fde/progress.json`. If it does not exist, tell the learner to run `/vibe-to-fde:start` first and stop.

If `$ARGUMENTS` names a build id, use it. If no argument was given: if exactly one build is registered, use it; if several, list their ids and names and ask which one, one question, then wait.

If the build id given doesn't match any registered build, say so and list the valid ids.

## 1. Check for a fresh analysis

Check whether `<root>/.fde/analysis/<id>.json` exists with one Glob call (no `ls`, no `find`, no scripts; Rule 12). If it exists, tell the learner you found an existing breakdown and ask: "Has the code changed since then? If not, want me to pick up from what's already there, or re-scan?" Wait for their answer before doing anything else. If they say pick up, skip straight to step 6 (the walkthrough) using the existing JSON.

If no analysis exists, or they asked for a rescan, continue.

## 2. Inventory

Use the `repo-cartographer` subagent to inventory the build at its `root` path. Tell it the build id and root. It writes `<root>/.fde/analysis/<id>.inventory.json` and returns a short plain-language summary. Relay that summary to the learner in a sentence or two.

## 3. Classify

Use the `pattern-classifier` subagent, passing it the inventory file and the build's root, description, and run command. It applies `${CLAUDE_PLUGIN_ROOT}/skills/agent-design-patterns/SKILL.md` and writes the `build`, `summary`, and `components` sections of `<root>/.fde/analysis/<id>.json`, following the schema at `skills/orchestration-mapping/references/analysis-schema.json`.

## 4. Map the orchestration

Use the `orchestration-mapper` subagent, passing it the analysis JSON so far. It adds `edges` and `external_services` to `<root>/.fde/analysis/<id>.json`.

## 4b. Find a video for any card that has none

Use the `video-finder` subagent, passing it the plugin root, the build root, the build id, and `components`. For every component whose catalog resources include no video, it searches the web for one fitting video, verifies it against YouTube (exact title and channel), attaches it to the component as `found_resources`, and logs it to `<root>/.fde/found-resources.yaml`. Say one `**Working:**` line before it runs ("looking for a short video for the cards the catalog does not cover, about a minute") and relay its two-line report afterward. If it finds nothing for a card, that card simply has reading only; do not search again yourself.

Now that the analysis JSON exists in full, delegate to the `scribe` subagent (job `update-progress`) to set that build's `phases.analyze` to `"in-progress"` in `<root>/.fde/progress.json`, and bump `updated_at`. This lets `/vibe-to-fde:next` report the build as underway even before the walkthrough and knowledge check finish it off.

## 5. Resolve open questions with the learner

Look through the `components` array for any component with `confidence` of `low` or `medium`, or with a non-empty `questions_for_learner`. For each one, ask the learner ONE concrete question per turn (use the question the classifier wrote, or write one in its style if it left the list empty but confidence is still below high). After the questions are done (not after each one), delegate once to the `scribe` subagent (job `record-answers`) with the list of component ids, the answers, and any overrides, so the JSON is updated in one folded step rather than a string of visible edits. If they push back on a classification outright, take it seriously: include in that same delegation an override for the component's `pattern` with `overridden_by_learner: true` and their `override_reason`, per the agent-design-patterns skill's ground rule 5.

If there are no such components, skip this step and say so.

## 6. Render the breakdown doc and hub

Delegate to the `scribe` subagent (job `render-breakdown`), giving it the plugin root, the build root, and the build id. It fills `${CLAUDE_PLUGIN_ROOT}/templates/BREAKDOWN.md` from the analysis JSON, writes `<root>/docs/<id>/BREAKDOWN.md`, generates `<root>/docs/<id>/map.html` (kept for the portfolio and for GitHub), and renders and opens the hub at `<root>/docs/<id>/index.html` (job `render-hub`, opening, since this is the first render of the session). Every term that appears in BREAKDOWN.md gets defined in plain words first per Rule 1, and its "terms used in this document" glossary section lists every term actually used, not the whole glossary.

Tell the learner, in one `**Working:**` line, that the hub just opened in a browser tab, on the Overview, and where the file lives in case it did not (`<root>/docs/<id>/index.html`, double-click to open). In the same message, explain the rhythm once, in four short lines: read the card on the page; answer its Check yourself question in the terminal; the coach replies and names the next card; click Next. End that message with a `**Your turn:**` asking them to read the Welcome page first, then read "The whole picture" on the Overview, then press "Start the tour" (this opens the map with a short intro), then press "Begin the cards", and say "ready" here in the terminal. Wait for that. Only after they say ready does the tour begin, in a new message. Never restart or repeat a tour section once you have started it; if you realize you left something out, add it after, in its own paragraph.

## 7. Walk the tour together, card by card

Read `<root>/.fde/analysis/<id>.json` once for `summary.tour_order` and each component's `lesson`. Per COACH.md Rule 13, the lesson itself lives on the hub card, not in your message, and the card's own "Check yourself" question is the only question that is asked; do not restate it or add a second one. For each card in `tour_order`, in order, the `**Your turn:**` line says exactly: "Card N is <name>. Read it, then answer its Check yourself question here." When they answer, react to that specific question's model answer (read the card's `check_answer` from the analysis JSON) in one to three sentences: confirm what was right, correct one thing if needed, add at most one idea, then give the next `**Your turn:**` for the next card. If they ask a question mid-tour instead of answering, answer it briefly yourself, or delegate it to the `tutor` subagent the way `/vibe-to-fde:explain` does and delegate to `scribe` (job `append-note`) with that card's component id and the tutor's answer, and in the same delegation job `log-question` with the component id, the term, their question verbatim, and source `analyze-tour` (tell the learner to reload the hub, press R, to see it, in the same short message), then repeat the same `**Your turn:**` for the card they were already on.

If `summary.has_llm` is false, explicitly follow COACH.md Rule 4: say plainly that this build has no LLM in it, that this is a legitimate and often correct choice, and have the learner practice the one-sentence answer to "why didn't you add an LLM here?" using their own build's reasoning. Don't skip this even if it feels short.

## 8. Knowledge check (the gate)

The knowledge check is a short interview. Say so in one line ("Three questions, the way an interviewer would ask them; answer in your own words"), then delegate to the `interviewer` subagent with the plugin root, the build root, mode `gate`, phase `analyze`, the build id, and the note that this is the first turn. It picks three questions (two from this build's cards, one two-minute topic the tour touched) and returns them one at a time; relay each with a `**Your turn:**` line, bring the answer back verbatim, relay the judgment. If an answer shows a gap, the interviewer teaches it from their code and asks again, per Rule 2. When the interviewer returns its summary block, delegate to `scribe` (job `record-interview`). If `passed` is false, name the card to reread and rerun the gate after; do not mark the phase complete until it passes.

## 9. Wrap up

When the knowledge check passes, delegate to the `scribe` subagent (job `update-progress`) to set that build's `phases.analyze` to `complete` in `<root>/.fde/progress.json`, and bump `updated_at`. Tell them what's next: `/vibe-to-fde:gaps <id>` for finding the gaps in this build (harness, evals, loops), or `/vibe-to-fde:explain <term>` for digging into any single piece further, or analyzing another registered build.
