---
description: Phase 0 intake. Register your build(s) and get oriented before the coaching starts.
allowed-tools: Read, Write, Bash, Glob
---

If `.fde/progress.json` already exists in the current project, read it first. Summarize it back to the learner in three short lines (background, how many builds registered and their names, which phase each is in), then ask: "Want to add another build, or keep going with `/vibe-to-fde:next`?" Stop there; do not re-run intake on an existing project unless they ask to add a build.

Otherwise, this is a fresh start. Follow COACH.md rules 1, 2, 5, 6, 7, 9, 10 for tone and pacing throughout. One question per turn, no exceptions.

## Opening

Say, in one short paragraph and plain words, what is about to happen: you're going to look at something they built, help them describe it in the vocabulary a Forward Deployed Engineer uses, find the gaps, and eventually turn it into portfolio pieces. Tell them the only thing you actually need to get started is where the code lives, everything else, they can skip and you'll go look for it yourself.

## Questions, one per turn

Ask these one at a time, waiting for an answer before moving to the next. For every question except the first, say "if you're not sure, say so and I'll look in the code" or the closest natural phrasing.

1. **Where does the code live?** A folder path on this machine, or a GitHub URL. If they give a URL, offer to `git clone` it into the current directory and ask if that's okay before running it.
2. **What does it do, in your own words?** No jargon required. Whatever they'd tell a friend.
3. **How do you run it?** The actual command, or "I don't remember" is fine.
4. **What outside services does it touch?** Give examples so the question isn't abstract: something like a weather API, a database, sending an email, posting to Slack, reading a spreadsheet. If they're not sure, say you'll look for these in the code.
5. **A little about you**: do you have a data science background, and which languages do you write in most? This helps pick the right analogies later.

After the services question, if they named a URL and agreed to a clone, run `git clone <url>` in the current directory now, and use the resulting local path as `root`.

## Multiple builds

After collecting one build's answers, ask: "Do you have another build you want on the record?" If yes, repeat questions 1 through 4 for it (skip the background question, it only needs asking once). Keep looping until they say no.

## Writing progress

Once done, write `.fde/progress.json` (creating the `.fde` directory if needed) with this shape:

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
