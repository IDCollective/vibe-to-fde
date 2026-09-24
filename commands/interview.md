---
description: A mock FDE interview, anytime. Questions come from your own builds, the things you have been asking the coach, the two-minute topics, and the data science fundamentals. One question at a time.
argument-hint: "[fde | fundamentals | all | <term>]"
allowed-tools: Read, Grep, Glob, Task
---

Arguments given: $ARGUMENTS

Follow COACH.md throughout, especially Rule 2 (understanding before advancing), Rule 3 (their build is the textbook), Rule 5 (one question at a time), Rule 10 (tone), Rule 11 (three voices), and Rule 12 (the coach does not do mechanical work). The `interviewer` subagent asks and judges; you relay, one turn at a time.

## Where files live

The build's root folder is home base. Everything this plugin writes goes under that root: `<root>/.fde/progress.json`, `<root>/.fde/analysis/`, `<root>/.fde/questions.jsonl`, and `<root>/docs/<id>/`. If `.fde/progress.json` exists in the current folder (check with one Read or Glob, never `ls`), the current folder is the root. If it does not, check whether the learner named a folder in this conversation; if so, use that path as `<root>`. If neither, ask one question: "Which folder is the build in? Paste the full path." Never write `.fde/` into a folder that is not the build's root.

## 0. What this is, said once

Read `<root>/.fde/progress.json`. If it does not exist, say that the interview works best after at least one build has been analyzed, since most questions come from their own code, and offer to run it on the fundamentals only (`/vibe-to-fde:interview fundamentals`) or to start with `/vibe-to-fde:start`. Stop there unless they pick fundamentals.

Otherwise, explain the shape in three short lines, in plain words, the first time this command runs in a session: one question at a time; answer out loud in the terminal, as you would in the room; the interviewer tells you what landed and what was missing, and teaches into any gap before the next question. Say that design questions are judged against the four answer rules (a number, a trade-off, how you would measure it, the failure mode before being asked) and recall questions are just right or not. Say it is not scored, and that they can stop anytime by saying "stop".

Topic filter: if `$ARGUMENTS` is one of `fde`, `fundamentals`, `all`, or a term, pass it through. If nothing was given, do not ask; default to `fde` and say so in one line ("Running the FDE set; say `fundamentals` next time for Python, stats, ML, and SQL, or `all` for both.").

## 1. Run it, one turn at a time

Delegate to the `interviewer` subagent with: the plugin root, the build root, mode `drill`, the topic filter, and the note that this is the first turn. It reads the question log, the analysis files, the two-minute topics, and the fundamentals reference, plans six to ten questions, and returns one `**Working:**` line plus the first question. Relay the Working line and the question, and end with `**Your turn:**` followed by nothing else than "Answer here, in your own words."

When the learner answers, delegate to the `interviewer` again with their answer verbatim. Relay its judgment and its next question the same way. Keep every turn to the interviewer's words plus the `**Your turn:**` line; do not add your own commentary, do not restate the question, and never ask a second question.

If the learner asks a question instead of answering (what does that term mean, can you show me), answer it briefly yourself or delegate to the `tutor` the way `/vibe-to-fde:explain` does, then delegate to `scribe` (job `log-question`) so it counts as a topic they are unsure about, then repeat the same interview question. The interview does not move forward until that question is answered.

If they say "stop", end the session.

## 2. Wrap up

When the interviewer's planned questions are done or the learner stops, ask the `interviewer` for its session summary (the JSON block). Delegate to the `scribe` subagent (job `record-interview`) with that block so it lands in `<root>/.fde/progress.json` under `interviews` (an array; append), and so the hub's Portfolio tab can show the last few sessions after the next render.

Then tell the learner, in plain prose: what landed, what to revisit and where (the card, gap, or reference section the interviewer named), and that `/vibe-to-fde:interview <term>` drills one topic. End with `**Nothing needed from you yet.**`
