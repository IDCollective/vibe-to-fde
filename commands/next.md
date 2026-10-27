---
description: Where you are in the curriculum, and the one command to run next.
allowed-tools: Read
---

Mark the reply per COACH.md Rule 11: plain prose for teaching, and end with a `**Your turn:**` paragraph (or `**Nothing needed from you yet.**`).

## Where files live

The build's root folder is home base. Everything this plugin writes goes under that root: `<root>/.fde/progress.json`, `<root>/.fde/analysis/`, and `<root>/docs/<id>/`. If `.fde/progress.json` exists in the current folder (check with one Read or Glob, never `ls`), the current folder is the root. If it does not, check whether the learner named a folder in this conversation; if so, use that path as `<root>` for every path below. If neither, ask one question: "Which folder is the build in? Paste the full path (on a Mac you can drag the folder into the terminal window to paste its path)." Then use that as `<root>`. Never write `.fde/` into a folder that is not the build's root.

If the current folder has `.fde/project.json` (a guided project folder), read its `progress_file` path and use that file as `<root>/.fde/progress.json` below; also, if `BUILD_PLAN.md` is here and the recorded `steps_done` looks behind what is built, say in one line that the coach has steps to catch up on and name `/vibe-to-fde:project <track>` as the next command.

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
- system-design / hybrid-rag / capstone: short, plain description of that project's point (designing how pieces of a system fit together, building a hybrid search-and-answer system with real evals, or a capstone of their own choosing).

`/vibe-to-fde:gaps`, `/vibe-to-fde:portfolio`, and `/vibe-to-fde:project <track>` are all shipped commands, so name whichever one is the earliest incomplete step, including a project stage. Once every registered build has `phases.portfolio` complete, recommend the three project tracks in order (`/vibe-to-fde:project system-design`, then `hybrid-rag`, then `capstone`), picking up at whichever track's `projects.<track>.status` is not `"complete"` yet and naming its recorded `stage` if it's `in-progress`. Skipping ahead to any track out of order is allowed; if the learner asks for a specific track, name that one instead of the recommended order.

If a build has a hub already (`<root>/docs/<id>/index.html`), mention its path as the place to reopen when they come back to that build, with a one-line reminder that double-clicking it works.

If `progress.json` has a `reviews` array, add one line naming the most recent review's shape and its top change, and that `/vibe-to-fde:review` from that folder resumes the conversation. If `progress.json` has an `interviews` array, add one line: when the last session was and what it said to revisit. Mention once that `/vibe-to-fde:interview` runs anytime.

Keep the whole reply short. This command is meant to be run often and answered fast.
