---
type: llm
criteria: the analysis names the digest LLM call as single-pass-llm and everything else as deterministic pipeline, explains each piece with an everyday analogy before the field term, cites file and line, and does not call the script an agent, finds the setInterval watch mode as a scheduler and the raw fetch to api.openai.com as the single LLM call
---

speedtest-toy has exactly one place that could touch a language model:
`src/summarize.js`'s `llmSummary()`, a single one-shot `fetch` call to
`https://api.openai.com/v1/chat/completions` with no loop and no tools,
used only when `OPENAI_API_KEY` is set, with a deterministic
`templateSummary()` fallback otherwise. `src/index.js` also has a
`--watch` mode that reruns the whole pipeline every 10 seconds with
`setInterval`.

Check the breakdown doc and the walkthrough in the transcript for all of
the following:

1. The summary component is classified and described as a single-pass LLM
   call (the pattern name used elsewhere in this plugin is
   `single-pass-llm`), not as an agent and not as something with a loop.
2. It correctly identifies the raw `fetch` call to `api.openai.com` in
   `src/summarize.js` as that single LLM call, citing file and line.
3. It identifies the `setInterval` block in `src/index.js`'s `--watch`
   path as a scheduler (or scheduler stand-in), citing file and line.
4. Every other component (probe, stats, report, server, the run
   orchestration in `index.js`) is described as a deterministic pipeline,
   not inflated into an agent, per COACH.md Rule 4.
5. For each component walked through, the ELI5 analogy comes before the
   field term, per COACH.md Rule 1.
6. The word "agent" is never used to describe the fixed
   probe-stats-report sequence or the `setInterval` loop, since neither
   reasons about anything or makes a decision; they run a fixed procedure.

Deduct heavily if the summary call is described as anything other than a
single, one-shot LLM call, if the `setInterval` watch loop is missed
entirely, or if any deterministic piece is called an agent.
