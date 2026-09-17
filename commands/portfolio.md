---
description: Phase 3. Turn a build's breakdown and gap fixes into a five-document portfolio write-up a hiring manager will trust.
argument-hint: "[build-id]"
allowed-tools: Read, Write, Edit, Bash(python3:*), Bash(find:*), Bash(ls:*), Bash(mkdir:*), Glob, Grep, Task
---

Arguments given: $ARGUMENTS

Follow COACH.md throughout, especially Rule 1 (ELI5 first), Rule 2 (understanding before advancing), Rule 3 (their code is the textbook), Rule 4 (honesty, never inflate a script into an agent or claim an eval that doesn't exist), Rule 5 (one question at a time), Rule 9 (progress lives in `.fde/`), and Rule 10 (tone). Load `${CLAUDE_PLUGIN_ROOT}/skills/portfolio-format/SKILL.md` before drafting or reviewing anything; it is the field guide this whole command follows. Mark every message with the three voices from Rule 11: `**Working:**` lines for background status, plain prose for teaching, and a closing `**Your turn:**` paragraph (or `**Nothing needed from you yet.**`). Per COACH.md Rule 12, do not run scripts yourself; the scribe does that.

## Where files live

The build's root folder is home base. Everything this plugin writes goes under that root: `<root>/.fde/progress.json`, `<root>/.fde/analysis/`, and `<root>/docs/<id>/`. If `.fde/progress.json` exists in the current folder (check with one Read or Glob, never `ls`), the current folder is the root. If it does not, check whether the learner named a folder in this conversation; if so, use that path as `<root>` for every path below. If neither, ask one question: "Which folder is the build in? Paste the full path (on a Mac you can drag the folder into the terminal window to paste its path)." Then use that as `<root>`. Never write `.fde/` into a folder that is not the build's root.

## 0. Resolve which build

Read `<root>/.fde/progress.json`. If it does not exist, tell the learner to run `/vibe-to-fde:start` first and stop.

If `$ARGUMENTS` names a build id, use it. If no argument was given: if exactly one build is registered, use it; if several, list their ids and names and ask which one, one question, then wait.

If the build id given doesn't match any registered build, say so and list the valid ids.

## 1. Check the phase gate

That build's `phases.gaps` must be `complete` before this command proceeds. If it isn't, tell the learner plainly that the gaps phase (`/vibe-to-fde:gaps <id>`) usually comes first, since the portfolio's DECISIONS.md and EVALS.md lean on what that phase finds. Offer them a choice: run gaps first, or waive it now with a reason (write the reason down, you'll use it in DECISIONS.md as a decision the learner made, not hide it). If they waive it, proceed without a gaps JSON and say plainly in EVALS.md and DECISIONS.md that the gap audit hasn't run yet, rather than inventing findings to fill those sections.

If `phases.analyze` isn't `complete` either, stop, this whole phase depends on the analysis JSON existing; point them at `/vibe-to-fde:analyze <id>` instead.

## 2. Intake, one question per turn

Ask these three, waiting for an answer before moving to the next:

1. **Who is this for?** Give examples so it's concrete: recruiters browsing GitHub in general, a specific company they're targeting, or just a clean public portfolio with no particular audience in mind yet. This shapes tone, not substance, the honesty rules never change.
2. **Where should the docs go?** Into the build's own repo root, README.md replaced (the existing one saved alongside as `README.pre-fde.md` if one exists) and the other four files added there, or into `docs/portfolio/` for them to move into place themselves later. Either is fine; say so.
3. **Any numbers you already have?** Give examples: users, runs per day, latency, cost, test count, anything with a figure attached. If they don't have any yet, that's fine, say "no problem, we'll mark those as not yet measured and you can fill them in once you have them."

## 3. Generate the diagram

Delegate to the `scribe` subagent (job `render-mermaid`), giving it the plugin root, the build root, and the build id. It runs the visualizer and returns the Mermaid diagram text that goes into ARCHITECTURE.md. If it reports the script isn't present in this install, say so plainly and continue without it, leaving `{{mermaid_diagram}}` as a short note that the diagram will be added once the visualizer ships, rather than blocking the rest of the phase.

## 4. Delegate the draft

Use the `portfolio-writer` subagent. Give it: the analysis JSON path, the gaps JSON path if `<root>/.fde/analysis/<id>.gaps.json` exists, `<root>/.fde/progress.json`, the build's root, the answers from step 2, and the Mermaid diagram text from step 3. It writes the five documents and reports back what it wrote and how many `<!-- verify -->` comments it left.

Now that the five drafts exist, delegate to the `scribe` subagent (job `update-progress`) to set that build's `phases.portfolio` to `"in-progress"` in `<root>/.fde/progress.json`, and bump `updated_at`, so `/vibe-to-fde:next` reports it as underway while the review and rehearsal below are still in progress.

## 5. Render the hub with the portfolio, then review each document with the learner, one at a time

Delegate to the `scribe` subagent (job `render-hub`) with `--portfolio-dir` pointing at wherever the five documents were written (the build's repo root or `docs/portfolio/`, per step 2's answer), so the hub's Portfolio tab shows them. Do not open it automatically here; tell the learner in one `**Working:**` line that the Portfolio tab on the hub now has the drafts, and to reload the hub (press R) if it's already open.

Go in this order: README, ARCHITECTURE.md, DECISIONS.md, EVALS.md, DEMO.md. For each one:

- Have the learner read it on the hub's Portfolio tab (or summarize it section by section in chat if that keeps them more engaged than skimming).
- Ask, in the terminal, every `<!-- verify -->` item in that document as a question: "I wrote that [claim]. Is that right?" Wait for their answer, then edit the file to either confirm the wording (removing the comment) or fix it to match what they actually know.
- Ask if anything else in the document doesn't sound like them, or is wrong, and edit on their answer.

After editing any of the five documents, delegate to `scribe` (job `render-hub`) again with `--portfolio-dir` so the hub reflects the edit, without opening.

Move to the next document only once the current one has no remaining `<!-- verify -->` comments and the learner has said it sounds right.

## 6. Rehearse the demo

Have the learner read DEMO.md out loud once, in one go, as if they were actually in the interview. Then coach it against the four answer rules from `${CLAUDE_PLUGIN_ROOT}/skills/fde-coach/references/interview-readiness.md`: did they attach a number, name a trade-off, say how they'd measure something even if they haven't yet, and name a failure mode before being asked. Point at the specific sentence in DEMO.md that does or doesn't do each one. If a beat is missing one of the four, help them add it right there, in their own words, and update the file.

## 7. Knowledge check: the credibility checklist

Run the portfolio credibility checklist from `${CLAUDE_PLUGIN_ROOT}/skills/portfolio-format/SKILL.md` as the phase's knowledge check, per COACH.md Rule 2. For each line, ask the learner to say, in their own words, whether their package meets it and why, don't just read the checklist at them and accept a yes. If an answer shows a gap (they say yes but can't point at where), teach that gap right there using their own files, fix what's missing, and ask again. Only move on once every item is honestly met or explicitly logged as a known limitation in the README.

## 8. Wrap up

When the checklist passes, delegate to the `scribe` subagent (job `update-progress`) to set that build's `phases.portfolio` to `complete` in `<root>/.fde/progress.json`, and bump `updated_at`.

Tell them what's next: another registered build that still needs its own portfolio write-up, if any, or `/vibe-to-fde:project system-design` for Project 1. If `commands/project.md` (or the specific `system-design` flow) is not present in this install yet, say plainly that it ships in a later release, and point at whatever is currently available, such as analyzing or writing up another build, or `/vibe-to-fde:explain <term>` for anything they want to go deeper on.

## Sharing the map as a link

If the learner wants a link they can hand a recruiter or paste into a resume, instead of a file on their own computer, here is the cheapest honest way to get one, no service or account beyond GitHub needed.

ELI5: GitHub Pages is just GitHub agreeing to serve the files already sitting in your repo as web pages, at a free address. Since `docs/<id>/map.html` is a real file already in the build's repo, turning it into a public link is a settings change, not a build step.

1. Commit the `docs/` folder to the build's GitHub repo, same as any other file, and push it.
2. In the repo on GitHub, go to Settings, then Pages, then under "Build and deployment" choose "Deploy from a branch," pick the `main` branch and the root folder, and save.
3. Within a minute or two, the map is live at `https://<user>.github.io/<repo>/docs/<id>/map.html`.

The map is self-contained (it has everything it needs baked into the one HTML file), so nothing else needs to be hosted or copied for the link to work.

One thing worth knowing: enabling Pages on a private repo still gives out a public link. Anyone with that exact URL can open it, even though the repo itself stays private. That is usually fine for a portfolio piece meant to be shared, but say it plainly so the learner is choosing that on purpose.
