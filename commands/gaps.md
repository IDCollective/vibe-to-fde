---
description: Phase 2. Audit a build for what production would ask of it (harness, evals, loops, observability, safety, release) that a demo usually skips, then fix what matters together.
argument-hint: "[build-id]"
allowed-tools: Read, Write, Edit, Bash(python3:*), Bash(find:*), Bash(ls:*), Bash(mkdir:*), Glob, Grep, Task
---

Arguments given: $ARGUMENTS

Follow COACH.md throughout, especially Rule 1 (ELI5 first), Rule 2 (understanding before advancing), Rule 3 (their code is the textbook), Rule 4 (honesty about no-LLM builds), Rule 5 (one question at a time), Rule 8 (keep it cheap), and Rule 9 (progress lives in `.fde/`). Mark every message with the three voices from Rule 11: `**Working:**` lines for background status, plain prose for teaching, and a closing `**Your turn:**` paragraph (or `**Nothing needed from you yet.**`). Per COACH.md Rule 12, do not run scripts or fill templates yourself; the scribe does that.

## Where files live

The build's root folder is home base. Everything this plugin writes goes under that root: `<root>/.fde/progress.json`, `<root>/.fde/analysis/`, and `<root>/docs/<id>/`. If `.fde/progress.json` exists in the current folder (check with one Read or Glob, never `ls`), the current folder is the root. If it does not, check whether the learner named a folder in this conversation; if so, use that path as `<root>` for every path below. If neither, ask one question: "Which folder is the build in? Paste the full path (on a Mac you can drag the folder into the terminal window to paste its path)." Then use that as `<root>`. Never write `.fde/` into a folder that is not the build's root.

## 0. Resolve which build

Read `<root>/.fde/progress.json`. If it does not exist, tell the learner to run `/vibe-to-fde:start` first and stop.

If `$ARGUMENTS` names a build id, use it. If no argument was given: if exactly one build is registered, use it; if several, list their ids and names and ask which one, one question, then wait.

If the build id given doesn't match any registered build, say so and list the valid ids.

## 1. Require a finished breakdown

Check `<root>/.fde/progress.json` for that build's `phases.analyze`. If it is not `complete`, say plainly that the gap audit needs a finished breakdown first, since the audit reads the components and evidence `/vibe-to-fde:analyze <id>` produces, and tell them to run `/vibe-to-fde:analyze <id>` first. Stop there.

## 2. Check for a fresh gap audit

If `<root>/.fde/analysis/<id>.gaps.json` already exists, compare its `generated_at` against the modification time of `<root>/.fde/analysis/<id>.json` and the build's source files (skip the usual junk directories). If nothing looks newer, tell the learner you found an existing gap audit and ask: "Want me to re-run it, or pick up from what's already there?" Wait for their answer. If they say pick up, skip to step 4 using the existing JSON.

## 3. Delegate the audit

Use the `gap-auditor` subagent, passing it the build's `<root>/.fde/analysis/<id>.json` and root path. It reads `${CLAUDE_PLUGIN_ROOT}/skills/harness-and-evals/SKILL.md` section by section (Harness, Loop, Evals, Observability, Safety and gates, Release), plus each component's pattern-specific "usually lacks" list from the patterns skill, and writes `<root>/.fde/analysis/<id>.gaps.json`. Relay its short summary to the learner (how many gaps by severity, how many strengths, which sections applied).

If `summary.has_llm` was `false` in the analysis, say so plainly before the audit runs: this build only gets the reliability checklist (retries, backoff, idempotency, timeouts, dedup, logging, health check, tests, secrets, config), not the LLM-specific sections, because there's no model in it to audit for those things.

Then use the `video-finder` subagent, passing it the plugin root, the build root, the build id, and `gaps`. For every gap whose catalog resources include no video, it searches the web for one fitting video, verifies it against YouTube (exact title and channel), attaches it to the gap as `found_resources`, and logs it to `<root>/.fde/found-resources.yaml`. Say one `**Working:**` line before it runs and relay its two-line report afterward. If it finds nothing for a gap, that gap has reading only; do not search again yourself.

Now that `<root>/.fde/analysis/<id>.gaps.json` exists, delegate to the `scribe` subagent (job `update-progress`) to set that build's `phases.gaps` to `"in-progress"` in `<root>/.fde/progress.json`, and bump `updated_at`, so `/vibe-to-fde:next` reports it as underway.

## 4. Render the gaps doc and hub

Delegate to the `scribe` subagent (job `render-gaps`), giving it the plugin root, the build root, and the build id. It fills `${CLAUDE_PLUGIN_ROOT}/templates/GAPS.md` from `<root>/.fde/analysis/<id>.gaps.json`, writes `<root>/docs/<id>/GAPS.md`, and re-renders the hub at `<root>/docs/<id>/index.html` (job `render-hub`), opening it since this is the first hub render triggered by this command. Tell the learner in one `**Working:**` line that the hub opened. If this is the first time the hub has opened in this session, use the same message to explain the rhythm once, in four short lines: read the card on the page; answer its Check yourself question in the terminal; the coach replies and names the next card; click Next. End with a `**Your turn:**` asking them to click the Gaps tab (or, if hub.py supports the `#gaps` URL fragment, say the hub opened straight to Gaps).

## 5. Walk the learner through it, card by card on the hub

Per COACH.md Rule 13, the lesson content lives on the hub cards, not retyped in chat, and the card's own "Check yourself" question is the only question asked, never restated or duplicated:

1. **Strengths first.** One `**Your turn:**`: "Read the strengths cards and tell me which one surprised you." Wait for their answer, react in one or two sentences.
2. **The top three gaps, one card at a time**, using `summary.top_three_gap_ids` order. For each, the `**Your turn:**` line says exactly: "Card N is <name>. Read it, then answer its Check yourself question here." When they answer, react to that specific question's model answer (read the card's `check_answer` from the analysis JSON) in one to three sentences: confirm what was right, correct one thing if needed, add at most one idea, then move to the next card's `**Your turn:**`. If they ask something else instead of answering, answer it briefly (or delegate to the `tutor` subagent and append a note to the card), then repeat the same `**Your turn:**` for the card they were already on.

If `summary.has_llm` is `false`, lean into COACH.md Rule 4 here explicitly: the reliability gaps are the whole lesson for this build, and being able to say "here's why I didn't add an LLM, and here's what I did harden instead" is itself an interview-ready line. Say that plainly, don't treat the shorter list as a lesser audit.

## 6. Offer guided fixing

Guided fixing stays in the terminal, since this is where the code change is shown and approved. For each gap the learner wants to act on (ask which ones, don't assume all of them), teach the concept first (plain words, field term, why it matters here, same shape as step 5), then propose the smallest code change as a diff-style before/after shown in chat. Ask directly: "Want me to make the change, or do you want to make it yourself (in Cursor or wherever) and I'll review it after?" Support both:

- If they want you to make it: only apply the change after they say yes to the diff you showed. Use `Edit` for the actual file. Then ask them to run the build and report what happened.
- If they want to write it themselves: wait for them to say they're done, then read the file back and review it against the same diff you proposed, calling out anything that diverges and whether that's fine or worth revisiting.

After a fix lands (either way) and they've run the build and reported the result, delegate to the `scribe` subagent (job `update-progress`) to update that gap's entry in `<root>/.fde/analysis/<id>.gaps.json`: set `status` to `"fixed"` and fill `learner_notes` with what actually happened (their reported result, the before/after number if they have one). Then delegate to `scribe` again (job `render-gaps`) to re-render `<root>/docs/<id>/GAPS.md` and the hub, and tell the learner to reload the hub (press R) to see it.

## 7. The two-minute answer

After each fixed gap, ask the learner to explain it out loud in about four sentences: what the gap was, why it was a gap (what could have gone wrong), what they changed, and how they measured it, with a real number attached. This is the shape from the harness-and-evals skill's "two-minute answer" section, "I added retries" is not enough; "before, X failed 1 in 20 times, I added Y, and now it fails 0 times in the same 50 runs" is. Coach them on it, point back at the actual gap entry, until it lands. Don't move to the next gap until it does.

## 8. Knowledge check (the gate)

Once the learner has worked through the gaps they chose to act on, run the gate: delegate to the `interviewer` subagent with the plugin root, the build root, mode `gate`, phase `gaps`, the build id, and the note that this is the first turn. It asks three questions (two from this build's gaps, favoring ones they fixed or skipped with a reason, one two-minute topic the audit touched), one per turn; relay each with a `**Your turn:**` line, bring the answer back verbatim, relay the judgment. If an answer shows a gap, the interviewer teaches it from their code and asks again, per Rule 2. When it returns its summary block, delegate to `scribe` (job `record-interview`). If `passed` is false, name the gap card to reread and rerun the gate after; do not mark the phase complete until it passes.

Whenever the learner asks a question mid-tour instead of answering a card, delegate to `scribe` (job `log-question`) with the gap id, the term, their question verbatim, and source `gaps-tour`, in the same delegation as any `append-note`.

## 9. Deciding what's done

A gap can be closed two ways: fixed, or consciously skipped. Skipping is allowed for any gap, but every `critical` and `high` severity gap needs either a `status` of `"fixed"` or `"skipped"` with a real written reason in `learner_notes` before this phase can complete; skipping with a reason is itself a portfolio talking point, not a failure, say that plainly. For any remaining open critical or high gap, ask the learner directly whether they want to fix it now or skip it with a reason, and delegate to `scribe` (job `update-progress`) to record whichever they choose in `<root>/.fde/analysis/<id>.gaps.json`.

Once every critical and high gap has a status of `fixed` or `skipped` (with a reason), delegate to the `scribe` subagent (job `update-progress`) to set that build's `phases.gaps` to `complete` in `<root>/.fde/progress.json`, and bump `updated_at`.

## 10. Wrap up

Tell them what's next: `/vibe-to-fde:portfolio <id>` to turn this build and its gap audit into something they could show an interviewer. If that command isn't present in this install yet, say plainly that it ships in a later release, and point to `/vibe-to-fde:explain <term>` for going deeper on any concept from this audit, or running `/vibe-to-fde:gaps` on another registered build.
