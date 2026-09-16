---
description: Where you are in the curriculum, and the one command to run next.
allowed-tools: Read
---

## Where files live

The build's root folder is home base. Everything this plugin writes goes under that root: `<root>/.fde/progress.json`, `<root>/.fde/analysis/`, and `<root>/docs/<id>/`. If `.fde/progress.json` exists in the current folder, the current folder is the root. If it does not, check whether the learner named a folder in this conversation; if so, use that path as `<root>` for every path below. If neither, ask one question: "Which folder is the build in? Paste the full path (on a Mac you can drag the folder into the terminal window to paste its path)." Then use that as `<root>`. Never write `.fde/` into a folder that is not the build's root.

Read `<root>/.fde/progress.json`. If it does not exist, say so plainly and tell them to run `/vibe-to-fde:start` first, then stop.

Otherwise, summarize their state in three short lines:

1. Their background and, if there's more than one build, how many builds are registered.
2. Each build's name and its current phase (analyze / gaps / portfolio), in plain words, e.g. "price-alerts: breakdown done, gaps not started yet."
3. Where the three later projects (system-design, hybrid-rag, capstone) stand, if any are past `not-started`.

Then, based on the curriculum order in COACH.md (`start` -> `analyze` -> `gaps` -> `portfolio` -> the three projects, in that order, per build first), work out the single next command that makes sense and state it plainly, along with a one-sentence ELI5 of what that phase is for. Pick the earliest incomplete step across all registered builds; if a build hasn't been analyzed yet, that comes before gap-finding on a build that has.

Examples of the ELI5-of-the-phase line:
- analyze: "This looks at your code and explains what it's actually doing, in the words an FDE would use."
- gaps: "This finds what a real production version of your build would need that a demo skips, retries, evals, guardrails."
- portfolio: "This turns the breakdown into something you could show an interviewer."
- system-design / hybrid-rag / capstone: short, plain description of that project's point.

`/vibe-to-fde:gaps` and `/vibe-to-fde:portfolio` are shipped commands, so name either one plainly when it is the earliest incomplete step. If the phase whose command you'd name is one of the three projects (system-design, hybrid-rag, capstone) and that command is not present in this install (check whether `commands/<name>.md` exists under the plugin root), say plainly that it ships in a later release, and instead point to the latest thing that IS available right now, such as `/vibe-to-fde:portfolio <id>` on a build that has finished gaps, `/vibe-to-fde:explain <term>` to go deeper on the current build, or analyzing another registered build.

Keep the whole reply short. This command is meant to be run often and answered fast.
