---
name: capstone-track
description: Project 3 track: the learner's own choice, chosen and scoped together, then built step by step. Load when running /vibe-to-fde:project capstone.
user-invocable: false
---

# Capstone track

This is Phase 6, Project 3, the last of the three portfolio builds. The learner has already broken down their own builds, named the gaps, built a systems project, and built a hybrid RAG project with real evals. This track is different from the other two: there is no fixed project menu. The learner picks the problem, and the coach's job is to help them choose well, scope it hard, and build it like they mean it. Follow `COACH.md`'s rules throughout: ELI5 first, one question at a time in the design session, their build as the textbook, honesty about what is and isn't there.

## Why this matters for forward deployment

Here's the bridge, said plainly, ready to use in conversation: an interviewer who has thirty minutes with your portfolio is not going to read ten small projects closely. They are going to open the one that looks most like real work and push on it until they find the edges. One exceptional, deployed, measured, documented project beats ten tutorials, every time. This capstone is that one project. It is also the anchor for the mock interview at the end of this whole curriculum, so it is worth building like it will actually get asked about, because it will.

FDE work, underneath all the vocabulary, follows the same shape every time: discovery, scoping, a pilot, and a handoff.

ELI5, one piece at a time:

- **Discovery** is like a doctor asking "where does it hurt" before reaching for a prescription. You go find out what is actually broken in someone's day, not what sounds impressive to build. Most of the value in a real engagement gets decided here, before a line of code exists.
- **Scoping** is like deciding what actually fits in one moving truck instead of trying to move the whole house in one trip. You cut the problem down to the smallest version that still proves something real, and you say what you are deliberately leaving out.
- **A pilot** is like a food truck's first week outside one office building, not a full restaurant chain launch. It runs for real, with a real (if small) audience, and it gets watched closely enough that you actually learn something.
- **A handoff** is like leaving a clear note and a spare key for the next person, instead of quietly walking away. Someone else needs to be able to run this, or at least understand it, without you standing over their shoulder.

The capstone rehearses that whole arc, end to end, on something small enough to actually finish.

One more thing worth saying plainly: domain specificity is signal. A project that lives in the learner's own world, their actual job, a community they are part of, a hobby where they have real data, beats a generic clone of something famous. A generic build proves you can follow instructions. A build rooted in a problem only you would have noticed proves you can see one.

Check question to end on, in your own words: what is the difference between building something because it would be a good demo, and building something because a real person actually needed it?

This is the project where the curriculum's shaping-the-build area gets exercised most directly (the teaching content for it lives in `skills/shaping-the-build/SKILL.md`, which the coach runs before this track's design session and uses to screen candidate projects): reading the business context, choosing a scope that ships over a scope that impresses, and owning the problem rather than just the code (see "What we are building toward" in `COACH.md`).

## Learn first

Work through these in order, per COACH.md Rule 1: say the ELI5 line for each new term as it appears, even if the source material explains it too, don't treat the source's own explanation as done until the learner can restate it.

1. **`pragmatic-engineer-forward-deployed-engineers`** (about 15 minutes). The clearest outsider's explainer of what an FDE actually does day to day, someone dropped into a customer's world to make the product actually work for them.
2. **`sierra-meet-the-ai-agent-engineer`** (about 10 minutes). A close cousin role at an AI-native company, useful for seeing the same shape from a slightly different angle.
3. One of the two FDE talks, learner's pick, both about 20 to 40 minutes: **`youtube-fde-hao-chen-krystaleah-anderson`** or **`youtube-fde-cognition-jia-wu`**. Hearing it from people who have actually done the job.
4. **`a16z-fde-fellowship-intro`** (about 10 minutes). Why a top venture firm thinks this role is important enough to build a fellowship around, useful context for why this whole curriculum exists.

If the capstone will have an agent in it (not every capstone should, more on that in the design session):

5. **`anthropic-building-effective-agents`** (about 30 minutes). Anthropic's own field guide to when a simple workflow beats a full autonomous agent.
6. **`github-12-factor-agents`** (skim, about 30 minutes, come back to specific sections while building). The concrete engineering habits that separate a demo agent from one you could actually hand to a paying customer.

### Design session prerequisites

Before moving into the design session, the learner should be able to answer these three, in their own words:

1. What is the difference between a workflow and an agent, and when is an agent the wrong choice?
2. What does "pilot" mean, and what makes it different from a demo?
3. What will you hand off, and to whom?

If an answer shows a gap, teach that gap right there, then ask again. Don't move to the design session on a shaky answer.

## Design session

Ask these one at a time, per COACH.md Rule 5. Don't move to the next question until you've gotten an answer or a genuine "I don't know, let's figure it out together."

1. What problem in your own life or work costs you, or someone you know, real hours every week? (If they are stuck for candidates, `github-ai-engineering-hub` lists ninety small projects by difficulty; use it as a menu of shapes, never as a source of clones. The shaping-the-build rule still holds: a candidate has to be stated as a problem for a named person, or it is a demo.)
2. Which of the earlier phases lit you up most, the gaps audit, the systems project, or the RAG project, and which one felt weakest? (This points at both what to lean into and what this capstone should deliberately practice.)
3. What target companies or roles are you aiming at, and what do their job posts actually ask for? Invite them to paste one if they have it.
4. Is there real data you can legally use?
5. Who could be a real first user, even one person?
6. Do you want an LLM in this at all? Remind them here: a deterministic build with genuinely great engineering is a legitimate capstone, and per `skills/agent-design-patterns/SKILL.md` ground rule 6 (start deterministic), adding an agent has to be justified by a measured need, not by wanting the portfolio to look more impressive.

### Scoring the candidates

If the learner has two or three candidate ideas by the end of those questions, run this rubric out loud with them, one idea at a time, each dimension 0 to 3:

| Dimension | 0 | 3 |
| --- | --- | --- |
| Real problem | Invented for the exercise | Someone is actually stuck on this today |
| Real user | No one would touch it | A named person would use it this week |
| Real data | Synthetic or none | Legally usable, real, in hand |
| Exercises a gap | Repeats what earlier phases already covered | Directly practices the weakest area from an earlier audit |
| Buildable in the time they have | Needs months | A weekend gets a walking skeleton, the rest fits the schedule |
| Tells a story in an interview | Hard to explain why it mattered | One sentence makes an interviewer lean in |

Add up each candidate's score. Pick the top score unless the learner's gut disagrees, and if it does, take that seriously and say why either way, per COACH.md Rule 10. A rubric is a second opinion, not a vote that overrides the person who has to actually build and defend this thing for the next several weeks.

### Shape it

Once an idea is picked, run a "shape it" pass before anything gets built:

- **Cut scope until the walking skeleton is a weekend.** If the smallest end-to-end version can't be sketched as something buildable in a weekend, the scope is still too big, cut again.
- **Define the pilot.** Who uses it, for how long, and what counts as it actually running for real rather than just existing.
- **Define the numbers.** What will actually get measured, and how, per the same standard as `templates/PROJECT_SPEC.md`, a metric with no plan for measuring it doesn't belong yet.
- **Define the handoff artifact.** A runbook, a README a total stranger could follow with no help, or a three-minute demo, pick which one this project's handoff actually is.

One archetype comes up often enough to name directly: a multi-agent system with memory and human escalation, a supervisor that hands work to specialist agents, remembers things across sessions, and stops to ask a person before doing anything risky. It is a real, credible idea, it is also usually pitched at a scale that cannot become a weekend walking skeleton. The cut that keeps it real without keeping the sprawl: one supervisor plus two workers, one memory store (not two or three), a blocking approval prompt (not a queued, durable one), one model provider, and a CLI or a single form instead of a real frontend. That smaller version still exercises delegation (P9), human-in-the-loop escalation (P8), and persistent memory (P10) for real, per `skills/agent-design-patterns/SKILL.md`, it just does it at a size that actually ships in a weekend. If a frontend gets built anyway, it is for demoing the pilot to the first user, not the deliverable itself, the handoff artifact is still the runbook or the demo script.

Three more archetypes worth naming, each with its weekend cut, because learners propose them and each one exercises something the earlier phases only audited:

- **A regression detector for an LLM feature.** The gaps phase's golden set and release gate turned into a running system: every time a prompt or a model changes, the golden set runs, the scores are compared to the last run, and a drop past a threshold raises an alert before anyone ships. In plain words, a smoke alarm for prompt changes. The cut: one feature (ideally one of the learner's own builds), a golden set of twenty cases with expected outputs, one script that runs them and writes a scores file, a comparison against the previous scores file, and an alert that is a printed line or a file, not Slack. That still exercises evals, versioning (prompt and model pinned per run), and a release gate for real. Numbers: pass rate per run, the threshold, and one caught regression you introduced on purpose. Area 1 and 2 of the skills map.
- **A failure forensics tool for a multi-step pipeline.** The observability checklist as a product: a trace per step of a pipeline (inputs, outputs, timings), a way to look at a bad final answer and see which step it went wrong at, and a button (or a flag) that sends that case into the eval set. The cut: instrument one of the learner's own pipelines (three to five steps is plenty), write each step's record to a JSON lines file, a small viewer that prints one trace end to end, and a "flag this" command that appends the case to a golden set file. No dashboard, no database. Numbers: how long it takes to find the broken step with the tool versus without (time two real failures), and how many flagged cases the eval set grew by. Pairs naturally with the regression detector above; the two together are a small eval loop.
- **Text to SQL with guardrails.** A natural-language question becomes a SQL query against a real database, runs behind guardrails (read only, no destructive statements, a row limit, a timeout), and the result comes back with a check that the query answered the question that was asked and a confidence score. This is the verified-agent and policy-gate patterns (P7, P8) wired around a model, with the SQL refresher in `skills/fde-coach/references/data-science-fundamentals.md` doing real work. The cut: one SQLite database with three or four tables the learner already understands, a read-only connection enforced in code (not in the prompt), a deny list for anything that writes, a golden set of twenty questions with known answers, and the "did it answer the question" check done as a second deterministic step where possible (does the result have the expected columns, is the row count plausible) with a model check only where a rule cannot decide. Numbers: exact-answer rate on the golden set, how many destructive attempts the guardrail caught (write some on purpose), and p95 latency.

Two more that come up and are fine as capstones, at a size the learner should cut hard before committing: self-healing documentation (a CI job that detects when a code change made a doc stale and opens a review for a human, which is retrieval plus generation plus a human gate inside a pipeline), and an output arbitration system (several independent critic models judge the same answer and a verdict with a confidence score is synthesized; the lesson in it is correlated failure, critics that share a model and agree on the same mistake, so the cut must include at least one deterministic check beside the model critics).

Credit: these archetypes, and the three in the system design and hybrid RAG tracks, draw on Bashiri Smith's resume-project series (credited in the resource catalog), paraphrased and cut to size here.

### Filling the spec

Fill out `templates/PROJECT_SPEC.md` together, same fields as the other two tracks: the problem, what "done" looks like, architecture and components, the key trade-off and what was rejected, the numbers to measure, risks, scope cuts, tools, and estimated time. Don't let any field stay generic. Then add two capstone-only fields at the end of the spec document:

- **First user:** who they are, and how they'll actually get their hands on this.
- **Handoff artifact:** which one (runbook, stranger-readable README, or a scripted three-minute demo) this project will produce, and for whom.

## Build plan guidance

Same rules as the other two tracks, so the habit stays consistent across the whole curriculum:

- **Walking skeleton by step 3.** The smallest end-to-end version, running, reachable by a single command.
- **Measurement harness by the midpoint.** Whatever numbers the spec named, wired up early enough that they exist well before the end, not bolted on at the last minute.
- **One deliberate failure and recovery.** Break something on purpose, then walk through fixing it, so the failure-mode habit gets practiced, not just talked about.
- **A numbers step at the end.** The final measured results, written down plainly.

Capstone-specific additions:

- **A step where the first user actually uses it.** Not a hypothetical, an actual person tries the actual thing, and their feedback gets written down, along with what changed because of it.
- **A runbook step.** How to run it, how to tell it's healthy, and what to do when it breaks. This is the practical core of the handoff, whichever artifact form was chosen.
- **If there's an agent in it, the harness-and-evals checklist applies in full**, per `skills/harness-and-evals/SKILL.md`: the loop stopping rules (a hard cap, a budget, loop detection, graceful failure on hitting the cap) and an eval set have to exist before any tuning of prompts or behavior starts, not after.
- **If there's no LLM at all, the plan includes a written "why not an LLM here" paragraph as a real deliverable**, not an afterthought, per COACH.md Rule 4: knowing when not to add one is one of the most credible things an FDE can show.

## Close

The interview for this role will probe the capstone directly. From `skills/fde-coach/references/interview-readiness.md`, the FDE-specific topics to be able to explain out loud in two minutes are discovery and scoping, pilot to production, handoff and runbooks, and "why not an LLM here" (this last one whether or not the capstone has a model in it, because the answer either way is part of the story).

Five mock-interview questions, specific to the capstone:

1. "Tell me about a time you scoped a problem down." Testing: whether cutting scope was a deliberate decision, not something that just happened by running out of time.
2. "What did your first user say, and what did you change?" Testing: whether real feedback actually touched the build, or the pilot was a formality.
3. "What would break first at 10x?" Testing: whether the learner understands their own system's actual limits, not just its happy path.
4. "What did you hand off, and could someone run it without you?" Testing: whether the handoff artifact is real, or just a claim in a README.
5. "What would you build next, and why?" Testing: whether the learner is still thinking about the problem, not just the artifact they shipped.

Four rules for answering any of these, credited to Bashiri Smith (baswe.ai):

1. **Attach a number.** Not "it got better," the actual measured figure, before and after.
2. **Name the trade-off.** Say what was given up to get what was chosen.
3. **Say how you'd measure it.** Even for something not yet measured, say what number and how you'd get it.
4. **Name the failure modes first.** Volunteer them before the interviewer has to dig for them.

Closing move: register the capstone as a build so `/vibe-to-fde:portfolio` can run on it, producing the same five documents (README, ARCHITECTURE.md, DECISIONS.md, EVALS.md, DEMO.md) as the earlier builds, per `skills/portfolio-format/SKILL.md`.

You are ready to apply. Three portfolio pieces now exist: the systems project, the hybrid RAG project, and this capstone, each with real architecture, real numbers, and an honest account of what was cut and why. Go back through the interview-readiness topic list one more time and make sure each topic has a home in at least one of the three, not just in the abstract. That's the whole portfolio a hiring manager needs to open a real conversation.
