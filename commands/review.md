---
description: Bring back anything you built, anywhere, at any stage, and get a whole-project design review with the entire library applied at once. Then ask anything about it, in any words.
argument-hint: "[folder path, or 'describe' to review from a description]"
allowed-tools: Read, Write, Bash(python3:*), Bash(git log:*), Glob, Grep, Task
---

Arguments given: $ARGUMENTS

Follow COACH.md throughout, especially Rule 1 (plain words first), Rule 3 (their build is the textbook), Rule 4 (honesty), Rule 5 (one question at a time), Rule 10 (tone), Rule 11 (three voices), and Rule 12 (the coach delegates mechanical work). This command is the open door: the learner brings a whole project, often built at their day job with what the coach taught them, and gets a review of what they made and what to change, with every skill loaded at once. Nothing here is gated behind a keyword.

## Where files live

The project's folder is the root for this review: `<root>/.fde/`, `<root>/.fde/analysis/`, and `<root>/docs/<id>/`. If `$ARGUMENTS` is a folder path, that is `<root>`. If `.fde/progress.json` exists in the current folder, the current folder is `<root>`. If `$ARGUMENTS` is `describe` or empty and no folder is known, ask one question: "Which folder is the project in? Paste the full path, or say `describe` if you cannot share the code." Never write `.fde/` into a folder that is not the project's root.

## 0. The one thing to say about work code

Before reading anything, if the learner has not already been told this in this session, say it once in two sentences: whatever folder the coach reads is sent to Anthropic's API as part of the conversation, the same as any Claude Code session, so code from an employer is only fine if their policy allows it; if it does not, say `describe` and the review works from a written description plus any files they are allowed to share (a spec, a diagram, a sanitized copy), with every claim that depends on unseen code marked as such. Then continue.

## 1. Register it, quietly

If `<root>/.fde/progress.json` does not exist, create the minimal shape `/vibe-to-fde:start` writes, with one build whose `id` is a kebab-case slug of the folder name, `root` the folder, `description` from one question ("In a sentence, what is this for, and where does it stand right now?"), and `phases` all `not-started`. Delegate the write to `scribe` (job `update-progress`). If the project is a guided project with `.fde/project.json`, use that progress file. Do not run the intake interview; one question is the limit here.

In `describe` mode, ask the learner to paste or type the description (what it does, the pieces, what talks to what, what is stored where, what they are unsure about) and save it to `<root>/.fde/description.md` via the scribe, where `<root>` is whatever folder they are in. Skip steps 2 and 3 and go to step 4 with the description in place of the analysis JSON.

## 2. Inventory and classify, so the map exists

Run the same three subagents `/vibe-to-fde:analyze` uses, in order, with one `**Working:**` line each: `repo-cartographer` (inventory), `pattern-classifier` (components, patterns, lessons), `orchestration-mapper` (edges and services). If `<root>/.fde/analysis/<id>.json` already exists, ask once whether the code has changed since, and skip these if not. Then `video-finder` for the cards, as analyze does. Do not start the card tour; this command does not run it. Say in one line that the cards and map now exist on the hub for whenever they want the slow walk-through, and that this review is the fast one.

## 3. Render the map and hub

Delegate to `scribe` (job `render-breakdown`, which also renders the hub). Do not open it yet; the review opens it.

## 4. The review

Delegate to the `design-reviewer` subagent with the plugin root, the project root, the build id, the analysis JSON (or the description), the gaps JSON if it exists, what the learner said about the project, and their background. Say one `**Working:**` line: it is reading the whole project with the whole library loaded, which takes a few minutes. When it returns, delegate to `scribe` (job `record-review`) with its JSON block, and `render-hub` with `--review <root>/docs/<id>/REVIEW.md` and `open: true`.

Then, in the terminal, do not paste the review. Say where it is (the Review tab on the hub, and `docs/<id>/REVIEW.md`), give the one-line shape from the reviewer's JSON, and name the top three changes in one sentence each. End with a `**Your turn:**` asking them to read the review's first three sections on the hub and come back with anything, or say "questions" to answer the reviewer's questions one at a time.

## 5. The open conversation

From here on the conversation is open. Keep the review, the analysis JSON, and the project's code in reach, and answer whatever they ask about this project in whatever words they use: why a change is ranked where it is, how to do one of them, whether a different design would be better, what a term means, how to explain the system to someone, what they should build next. You already have the library the reviewer loaded; load any skill you need for an answer, do not wait for a keyword. When a question is worth more than a short answer, delegate it to `tutor` with the project context and relay the answer whole. Log every question through `scribe` (job `log-question`, source `review`) so the interviewer can come back to it. One question from you per turn, and only when you need something from them; otherwise end with `**Nothing needed from you yet.**`

If they say "questions," ask the reviewer's questions one per turn, and when they are all answered, delegate once to `scribe` to append the answers to the review's record in `progress.json` and to the Questions section of `REVIEW.md`.

## 6. Turning changes into work

When the learner picks one or more changes to make, offer to turn them into a short build plan: delegate to `project-coach` (Job 1) with the chosen changes as the scope, `REVIEW.md` as the spec, and the relevant track's "Build plan guidance" (hybrid RAG for retrieval changes, system design for the rest), capped at three to six steps, written to `<root>/docs/<id>/IMPROVEMENT_PLAN.md`. Then the per-step loop from `/vibe-to-fde:project` applies: they build a step with their agent, come back, the project-coach reviews it and names what they built, the scribe records it. Register it in `progress.json` under `projects.review-<id>` in the same object shape the tracks use, so `/vibe-to-fde:next` and the catch-up logic see it.

When they are done for the day, say in one line how to come back: run this command again from the same folder, and the coach will re-read the review and pick up where the conversation left off.
