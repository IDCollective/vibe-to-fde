---
description: Phase 0 intake. Register your build(s) and get oriented before the coaching starts.
allowed-tools: Read, Write, Bash(git clone:*), Glob
---

If `.fde/progress.json` already exists in the current project, read it first. Summarize it back to the learner in three short lines (background, how many builds registered and their names, which phase each is in), then ask: "Want to add another build, or keep going with `/vibe-to-fde:next`?" Stop there; do not re-run intake on an existing project unless they ask to add a build.

Otherwise, this is a fresh start. Follow COACH.md rules 1, 2, 5, 6, 7, 9, 10, 11 (mark status as `**Working:**`, and end every message with `**Your turn:**` or `**Nothing needed from you yet.**`) for tone and pacing throughout. One question per turn, no exceptions.

## Where files live

The build's root folder is home base. Everything this plugin writes goes under that root: `<root>/.fde/progress.json`, `<root>/.fde/analysis/`, and `<root>/docs/<id>/`. If `.fde/progress.json` exists in the current folder (check with one Read or Glob, never `ls`), the current folder is the root. If it does not, check whether the learner named a folder in this conversation; if so, use that path as `<root>` for every path below. If neither, ask one question: "Which folder is the build in? Paste the full path (on a Mac you can drag the folder into the terminal window to paste its path)." Then use that as `<root>`. Never write `.fde/` into a folder that is not the build's root. For this command specifically, the folder path the learner gives in question 1 below becomes `<root>`.

## Opening

Say, in one short paragraph and plain words, what is about to happen: you're going to look at something they built, help them describe it in the vocabulary a Forward Deployed Engineer uses, find the gaps, and eventually turn it into portfolio pieces. Tell them the only thing you actually need to get started is where the code lives, everything else, they can skip and you'll go look for it yourself.

## Questions, one per turn

Ask these one at a time, waiting for an answer before moving to the next. For every question except the first, say "if you're not sure, say so and I'll look in the code" or the closest natural phrasing.

If the learner gives several answers at once in one message (for example, "the code is in ~/projects/speedtest, it's a speed test app, run with npm start"), accept every answer they gave. Confirm back what you understood in one short line, then ask only the questions still unanswered, one at a time as usual.

1. **Where does the code live?** A folder path on this machine, or a GitHub URL. If they give a URL, offer to `git clone` it into the current directory and ask if that's okay before running it.
2. **What does it do, in your own words?** No jargon required. Whatever they'd tell a friend.
3. **How do you run it?** The actual command, or "I don't remember" is fine.
4. **What outside services does it touch?** Give examples so the question isn't abstract: something like a weather API, a database, sending an email, posting to Slack, reading a spreadsheet. If they're not sure, say you'll look for these in the code.
5. **A little about you**: do you have a data science background, and which languages do you write in most? This helps pick the right analogies later.

After the services question, if they named a URL and agreed to a clone, run `git clone <url>` in the current directory now, and use the resulting local path as `root`.

## Multiple builds

After collecting one build's answers, ask: "Do you have another build you want on the record?" If yes, repeat questions 1 through 4 for it (skip the background question, it only needs asking once). Keep looping until they say no.

## Writing progress

Once done, write `<root>/.fde/progress.json` (creating the `.fde` directory if needed) with this shape:

```json
{
  "learner": { "background": "...", "languages": ["..."] },
  "builds": [
    {
      "id": "price-alerts",
      "name": "...",
      "root": "...",
      "description": "...",
      "run_command": "...",
      "services_mentioned": ["..."],
      "phases": { "analyze": "not-started", "gaps": "not-started", "portfolio": "not-started" }
    }
  ],
  "projects": { "system-design": "not-started", "hybrid-rag": "not-started", "capstone": "not-started" },
  "created_at": "<ISO timestamp>",
  "updated_at": "<ISO timestamp>"
}
```

Derive each build's `id` as a short kebab-case slug from its name (ask the learner to confirm if it's ambiguous). Use the actual current timestamp for `created_at` and `updated_at`.

## Closing

Tell them exactly what to run next: `/vibe-to-fde:analyze <build-id>` for the first build they registered, and say in one sentence what that command does (looks at the code and explains what it's actually doing, in field terms, starting from ELI5).

If the root they gave is not the folder Claude Code is currently open in, tell them in plain words that next time the easiest thing is to open a terminal inside that folder and type `claude`. The first time "terminal" or "cd" comes up, explain each in one sentence: a terminal is a plain text window where you type commands instead of clicking icons, and it's how Claude Code gets access to a folder's files. `cd` (short for "change directory") is the command that moves the terminal into a specific folder, the typed version of double-clicking into a folder in a file browser. Show them the exact two lines:

```
cd "<root>"
claude
```

One more thing before they start: say plainly that the terminal is where they talk to the coach, and that after the first analysis a learning page will open in their browser where the lessons themselves live; they'll go back and forth between the two.
