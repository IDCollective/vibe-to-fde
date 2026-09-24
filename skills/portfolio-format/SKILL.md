---
name: portfolio-format
description: What a credible FDE build write-up looks like, and how to draft one honestly (README, ARCHITECTURE.md, DECISIONS.md, EVALS.md, DEMO.md). Load for the portfolio phase and whenever a learner asks how to write up a build for a hiring manager.
user-invocable: false
---

# Portfolio format

This skill is the field guide for `/vibe-to-fde:portfolio` and the `portfolio-writer` subagent. It teaches what a Forward Deployed Engineer hiring manager is actually screening for when they open a candidate's repo, and how to write the five documents that answer it, without inflating a single sentence.

## What a hiring manager is screening for

ELI5: think of a hiring manager reading your repo the way a mechanic listens to an engine before a test drive. They are not admiring the paint job. They are listening for whether you know what is actually happening under the hood.

Concretely, they are checking four things, in this order:

1. **Can you explain the system?** Not recite the README, actually explain it, out loud, in your own words, at whatever depth they push you to.
2. **Can you defend your decisions?** Why this pattern and not a fancier one, why this model and not a bigger one, why you skipped something.
3. **Can you name the failure modes?** Every real system breaks somewhere. Naming where, before being asked, reads as competence, not weakness.
4. **Do you attach numbers to your claims?** "It works well" tells them nothing. "p95 latency is 1.1s and the golden set passes 42 of 50 cases" tells them you think in evals, not vibes.

Credit: the four answer rules behind this checklist (attach a number, name the trade-off, say how you would measure it, name the failure modes before being asked) are Bashiri Smith's, from baswe.ai. See `${CLAUDE_PLUGIN_ROOT}/skills/fde-coach/references/interview-readiness.md` for the full framing; the portfolio write-up is where those four rules get put down on paper instead of just said out loud.

## The standard package

Five documents. Each has one job. None of them repeat each other; if you find the same paragraph in two files, it belongs in only one.

### README

The front door. One paragraph on the problem, one on who it is for, one on what it does. Then: an architecture summary that includes the interview sentence (the one line the learner could say out loud to describe the whole system), how to run it, how it is tested or evaluated with real numbers, known limitations, what you would do next, and a link to the decision log. A reader who stops after the README should already know whether this is worth their next ten minutes.

For a RAG build specifically, "I built retrieval-augmented generation" is not an evidence-backed claim, it is a label. Name the things that actually separate a credible build from the single-document chatbot every bootcamp produces: what the hybrid search actually combines (BM25 and vector, fused how), how the chunk size was chosen and what changed when another size was tried, and how a citation gets checked before it ships. Each of those is a sentence with a number or a file behind it, not an adjective.

For a multi-agent build, the README should answer, with a number, why the split beat one agent with more tools, not just show an architecture diagram and assert that splitting the work was the sophisticated choice.

### ARCHITECTURE.md

The map. A Mermaid diagram of the actual components and how they connect, generated from the build's own analysis JSON, not drawn free-hand. Under the diagram, the component table in field terms (the same table shape as `templates/BREAKDOWN.md`'s components-at-a-glance table). Then the edges written out in prose, grouped by what they actually do: communicate, delegate, execute, share context. Then external services, each with how it handles credentials. Then a short, honest "why no LLM here" or "why this pattern" section: the one paragraph that answers the trade-off question before an interviewer has to ask it.

### DECISIONS.md

A lightweight decision log, not a novel. One entry per real decision: date, the decision itself, the alternatives considered, why this one won, and what would change your mind. Seed it from the gaps the learner actually fixed (a good decision log entry) and the ones they chose to skip and why (also a good decision log entry, per COACH.md Rule 4, a documented "not now" is a strength, not a gap in the write-up).

### EVALS.md

The numbers. What is measured, how it is measured, and the actual results. If there is a golden set, describe it (size, where the cases came from, what a pass looks like) and give the pass rate. If the build is deterministic with no model in the loop, this document is still real: it lists the tests, the health checks, and the observed reliability instead of model quality metrics. A number the learner has not measured yet gets written as "not yet measured," never invented.

### DEMO.md

A three-minute walkthrough script the learner can rehearse out loud. Four beats: the hook (why anyone should care in one sentence), the problem (what breaks without this), the architecture in one breath (the interview sentence again, said conversationally), and one specific gap they found and fixed with the number attached. Close with what they would do next. This is a script to say, not a document to read from during the actual interview.

## The portfolio credibility checklist

Run this as the knowledge check at the end of `/vibe-to-fde:portfolio`. Each line gets an ELI5 first.

- **Deployed or runnable with one command.** ELI5: can a stranger actually turn the key, or do they just get to look at a picture of the car? Spot it: one command, from a clean checkout, that gets the build running.
- **Evidence-backed claims.** ELI5: every claim has a receipt. Spot it: each sentence in the README that makes a claim about behavior points at a file, a test, or a number, not just an adjective.
- **Numbers present.** ELI5: a specific number beats a good adjective every time. Spot it: EVALS.md has at least one real measured figure, or an honest "not yet measured."
- **Failure modes named.** ELI5: you tell the mechanic about the rattling noise before they ask. Spot it: ARCHITECTURE.md or the README names at least one concrete way this system breaks.
- **Honest scope.** ELI5: you say what this is not, as clearly as what it is. Spot it: a limitations section exists and is specific, not a throwaway line.
- **Decisions explained.** ELI5: you can say why, not just what. Spot it: DECISIONS.md has real entries with alternatives considered, not just a changelog of dates.
- **Clean repo hygiene.** ELI5: you would not be embarrassed if someone opened this folder right now. Spot it: a README, a `.gitignore`, no secrets committed, a license.
- **Commit history that tells a story.** ELI5: someone could read your commit log like a diary of how the build actually came together, not one giant "final version" commit. Spot it: more than one commit, with messages that describe what changed and why.
- **"What I'd do next" framed against the skills map.** ELI5: a hiring manager reading one paragraph should see the range of what you already know you're missing, not just the next feature. Spot it: the README's "what I'd do next" can be sorted against Andrew Ng's four skills-map areas (building and deploying AI applications, software engineering fundamentals, using coding agents well, shaping the build), so a reader sees which areas the next step would touch, not just a laundry list.

## Anti-patterns that hurt you

- **Agent-washing.** Calling a deterministic script an "agent" or a "multi-agent system" because that sounds more impressive. An interviewer who asks one follow-up question will find the seam immediately, and the write-up itself becomes evidence against the candidate, not for them.
- **Tutorial clones.** A build that is recognizably a copy of a well-known tutorial, presented with no changes and no reflection, teaches the reader nothing about how the candidate thinks.
- **No evals.** A build with real claims about quality or reliability and nothing measuring either. "It works" is not a finding.
- **Screenshots instead of runnable code.** A picture of a working app proves the app existed once, on one machine, on one day. It does not prove anyone else can run it.
- **Hiding the vibe-coded origin.** Pretending the build was hand-written from scratch when an AI assistant did most of the typing is both easy to spot and beside the point. The credible story is the upgrade: "I described what I wanted, iterated with an assistant, and then went back and added the harness, the evals, and the retry logic myself." Owning that arc is more impressive than hiding it, because it is the arc an FDE lives every day.

## Writing tone

First person. Plain words over impressive ones. Specific over vague. Past tense for what was actually done ("I added a retry with exponential backoff after a flaky network call failed about 1 in 20 runs"), present tense for what the system does now ("the notifier writes a plain-text file to `outbox/` for every drop that clears the threshold"). No em dashes, anywhere, in any of the five documents. No hype words. Every sentence should survive the question "how do you know that?"

If the build is mostly infrastructure with a thin AI-facing surface, a gateway, a queue, an observability layer, lead with the systems skill being demonstrated, then bring in the AI context second. "I built the rate-limiting and failover layer every multi-provider LLM app eventually needs" beats "I used AI to build infrastructure": the first names a real skill, the second buries it.

Credit: the project archetypes and framing lines in this file draw on Bashiri Smith's portfolio-project cards (credited in the resource catalog), paraphrased.
