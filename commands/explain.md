---
description: Explain a component or FDE term ELI5-first, with evidence from your own code where it applies.
argument-hint: "<component-id-or-term>"
allowed-tools: Read, Grep, Glob, Task
---

Term or component id requested: $ARGUMENTS

If nothing was given, ask the learner what they want explained (a component id from a breakdown, or any term they heard and don't know) and wait.

Mark the reply per COACH.md Rule 11: plain prose for teaching, and end with a `**Your turn:**` paragraph (or `**Nothing needed from you yet.**`).

## Where files live

The build's root folder is home base. Everything this plugin writes goes under that root: `<root>/.fde/progress.json`, `<root>/.fde/analysis/`, and `<root>/docs/<id>/`. If `.fde/progress.json` exists in the current folder (check with one Read or Glob, never `ls`), the current folder is the root. If it does not, check whether the learner named a folder in this conversation; if so, use that path as `<root>` for every path below. If neither, ask one question: "Which folder is the build in? Paste the full path (on a Mac you can drag the folder into the terminal window to paste its path)." Then use that as `<root>`. Never write `.fde/` into a folder that is not the build's root.

## Look it up

Search in this order, stopping at the first match:

1. **Their own analysis.** Grep `<root>/.fde/analysis/*.json` for a `component_id` or `name` matching the argument (case-insensitive, tolerate hyphens/underscores/spaces). If found, this is the primary source: it has file:line evidence, the pattern, and the build it belongs to.
2. **The field glossary.** Check `${CLAUDE_PLUGIN_ROOT}/skills/fde-field-glossary/SKILL.md` for the term.
3. **The pattern taxonomy.** Check `${CLAUDE_PLUGIN_ROOT}/skills/agent-design-patterns/SKILL.md` for the term (it may be a pattern name like "ReAct" or "orchestrator-workers", or a related word like "gate" or "reflection").
4. **The data science fundamentals.** Check `${CLAUDE_PLUGIN_ROOT}/skills/fde-coach/references/data-science-fundamentals.md` for Python, data analysis, classical ML, statistics, and SQL terms (a p-value, a window function, bagging). These are refreshers, so the tutor keeps them short and connects them to FDE work.
5. **The foundational papers.** Check `${CLAUDE_PLUGIN_ROOT}/skills/fde-coach/references/foundational-papers.md` for terms that come from a named paper (attention, RLHF, LoRA, DPO, chain of thought, RAG, ReAct, lost in the middle) and for questions about where a technique comes from. The tutor teaches from the matching entry and ends on its interview line.

Pass whatever you found (or didn't) to the `tutor` subagent, along with:
- the raw argument
- the matched component's full JSON entry, if step 1 matched
- which build it belongs to, so the tutor can reference the learner's actual files
- the learner's background and languages from `<root>/.fde/progress.json`, if that file exists

## What the tutor must produce

Tell the tutor to structure its answer as:

1. **ELI5 analogy**, everyday, no jargon.
2. **The field term**, what an FDE actually calls this.
3. **In your code**, `path:line`, only if this resolved to a component in one of the learner's builds. If it didn't (a general term with no match in their code), say plainly that this doesn't show up in their registered builds yet, rather than inventing an example.
4. **The data-science bridge**, connect it to something the learner already knows from data science (per COACH.md Rule 6).
5. **Why an FDE cares**, one or two sentences, concrete.
6. **Resources**, 2 to 3 entries from `${CLAUDE_PLUGIN_ROOT}/skills/learning-resources/resources.yaml`, matched by tag to the term, each with its one-line "why" from the file. Do not invent resources or URLs that aren't in that file.
7. **One check-your-understanding question**, something they can answer in a sentence, not a quiz.

If the term isn't found anywhere in the plugin's skills or the learner's analysis, the tutor may use WebSearch to look it up, and must say plainly when it is doing so and when it is guessing rather than citing a solid source. Never present a guess as settled fact.

Relay the tutor's answer to the learner as-is in the terminal; don't compress it. This is the one place a longer explanation in the terminal is fine, per COACH.md Rule 13.

## Log the question

Every explain request is a signal about what the learner is unsure of, and the interviewer uses that signal. After relaying the answer, delegate to the `scribe` subagent (job `log-question`) with the build id (or `none`), the matched component or gap id (or `none`), the term, the learner's request verbatim, and source `explain`. Fold this into the same scribe delegation as the hub note below when both apply, so it stays one folded step.

## Carry the answer onto the hub

After relaying the answer, if the matched term from step "Look it up" was a component id or a gap id (step 1 matched, or the argument matches an id in `<root>/.fde/analysis/<id>.gaps.json`), delegate to the `scribe` subagent (job `append-note`) with that build id, the component or gap id, and a short markdown version of the tutor's answer, so the hub carries it too. Do not open the hub for this; just mention in one line that it was added to that card, and reload (press R) will show it.
