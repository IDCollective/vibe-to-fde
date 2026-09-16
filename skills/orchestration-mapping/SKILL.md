---
name: orchestration-mapping
description: How to read a codebase and produce the edges of an orchestration map: who calls whom, who decides what runs next, where the work actually happens, and what each piece can see. Load whenever building or explaining the `edges` array of an analysis, or explaining how components in a build relate to each other.
user-invocable: false
---

# Orchestration mapping

This skill is the field guide the `mapper` agent uses to turn a list of components (produced by the `pattern-classifier`, using `skills/agent-design-patterns`) into the `edges` array of `.fde/analysis/<build>.json`. The schema those edges have to match is `references/analysis-schema.json`, read that file before writing any edges. This skill explains how to find the edges by reading code, and what each `relation` value actually means.

## The four things you're looking for

Every edge in the map is really an answer to one of four questions. Learn to ask all four every time you look at a piece of code, because a build can get communication right and delegation wrong (or the reverse), and the learner needs to see the difference.

### Communication: how do two pieces of code actually talk to each other?

ELI5: think of two people in different rooms. Communication is however the message physically gets from one room to the other, shouting through a wall, passing a note under the door, leaving a note on a shared table for whoever checks it next.

Field definition: the concrete mechanism by which one component's output becomes available to another, a direct function call, an HTTP request, a message on a queue, a write to a shared file, or a row written to (and later read from) a database.

In code, look for:
- **Function calls**: `price_differ(today, yesterday)`, same process, same language, direct.
- **HTTP**: `requests.post(url, json=payload)`, `fetch(url, { method: "POST" })`, separate services, network in between.
- **Queues**: `queue.push(job)`, `sqs.send_message(...)`, a Celery `.delay()` call, a Redis `LPUSH`, one side doesn't wait for the other.
- **Files**: one script writes a `.json` or `.csv`, another script (maybe run later, maybe by a different scheduler) reads it.
- **Shared DB rows**: component A writes a row with a status column; component B polls or is triggered when that row changes.
- **Message passing inside a framework**: LangGraph's state object passed between nodes, a Claude Agent SDK subagent's returned message, an AutoGen `GroupChat` message.

### Delegation: who decides what happens next?

ELI5: in a kitchen, the head chef decides which dish gets made next and who cooks it. The line cook doesn't get to decide that, they just cook what they're told. Delegation is about who's holding that decision.

Field definition: the locus of control, is the next step fixed by the code's author ahead of time (deterministic dispatch), or chosen at runtime by a model or a routing rule based on live input? Delegation is what separates a plain call chain from real orchestration (more on this below).

In code, look for:
- A hard-coded sequence (`step1(); step2(); step3()`) → no delegation happening, it's just order.
- An `if/elif`/`switch` on a value that came from a model → the model is delegating to a handler.
- A planner's output being iterated and dispatched (`for step in plan: dispatch(step)`) → the plan itself is doing the delegating.
- An orchestrator agent explicitly naming which sub-agent to invoke → that's delegation in the P9 sense.

### Execution: where does the actual work happen, and in what order?

ELI5: delegation is the manager pointing at who should do a task. Execution is the worker actually doing it, and it matters whether workers do their tasks one after another (like a single-lane road) or several at once (like lanes opening up at a toll plaza).

Field definition: which component performs the work for a given step, and whether that happens sequentially, in parallel, or asynchronously relative to other steps.

In code, look for: `await Promise.all([...])` or `asyncio.gather(...)` (parallel execution), a plain sequential `for` loop (serial execution), a worker pool or thread pool (concurrent execution), a queue consumer running in a separate process (asynchronous, decoupled in time from whoever enqueued the job).

### Context sharing: what can each piece actually see?

ELI5: imagine four people relaying a story. One heard the whole thing first-hand. One only got a one-paragraph summary from person one. One only has access to a sticky note with a single fact on it. One has nothing and has to ask. Context sharing is which of those four situations each component is in.

Field definition: what information is available to a component when it runs, the full conversation history, a summary of it, a single row of state, a document it can retrieve on demand, or nothing at all beyond its own input arguments.

In code, look for: a `messages` list passed whole into every call (full conversation) versus a `summarize()` call before it's passed on (summary) versus a `db.get(user_id)` returning one row (a database row) versus a component whose function signature takes no session/user identifier at all (nothing, stateless).

This maps directly to the schema's `payload` field on each edge: say, in plain words, which of these four things is actually traveling. "The full chat history" is very different from "one number."

## The `relation` values, with everyday analogies

These are the enum values allowed in `edges[].relation` in the schema. Use the one that matches what you actually observed; don't default to `calls` for everything.

- **`calls`**: like picking up the phone and asking someone to do something, then waiting for their answer before you continue. A direct function call or a synchronous request where the caller blocks on the result.
- **`delegates-to`**: like a manager assigning a whole task to someone else and stepping back, trusting them to figure out how. Use this specifically when the decision of *what to do* (not just *do this fixed thing*) is being handed off, a planner assigning a step, an orchestrator picking a worker.
- **`returns-to`**: like a subordinate walking back into the manager's office with the finished report. The result of a delegated or called task flowing back to whoever asked for it.
- **`reads`**: like checking a shared bulletin board for the latest notice. One component pulling state that another component (or a person, or a scheduled job) put there earlier, without directly asking that component for it.
- **`writes`**: like pinning a new notice to that same bulletin board. The mirror of `reads`; always give these as two separate edges (see the one-edge-per-direction rule below), never a single bidirectional one.
- **`triggers`**: like an alarm clock going off and waking someone up, with no payload beyond "it's time." A scheduler, webhook, or cron kicking off a run without carrying meaningful data along with it.
- **`notifies`**: like sending a text message to let someone know something happened, where they don't need to respond or act back through this same channel. An email, Slack message, SMS, or push notification going out.
- **`shares-context-with`**: like two coworkers in the same room who can both see the same whiteboard as they each do their own work. Use this when two components have access to the same state (a shared conversation, a shared memory store) rather than one handing something directly to the other.
- **`gated-by`**: like a bouncer at a door who has to nod before you're let through. An action that must pass a policy check, approval, or permission gate before it's allowed to proceed, this is the edge that represents P8 in the map.
- **`retrieves-from`**: like looking something up in a library instead of asking a person. A retrieval step pulling from a document store, vector database, or search index rather than from another agent or component's live state.

## Telling orchestration from a plain call chain

This distinction matters enough that the learner should be able to explain it unprompted. Both a plain call chain and real orchestration involve one piece of code invoking another. The difference is where the decision of "what happens next" lives.

A **plain call chain** (most of P0, P1, P2) has every step's identity and order fixed at the time the code was written. `step1()` always calls `step2()`. Reading the source top to bottom tells you the entire order of operations with certainty, regardless of what data flows through it. This is not orchestration, it's just a program.

**Orchestration** (P3 through P9) has at least one point where the next step is chosen at runtime based on something the code's author didn't hard-code the answer to, usually a model's output, sometimes a rule evaluated against live data. The test: could two different runs of this build, given different inputs, call a genuinely different set or order of components? If yes, you're looking at orchestration and the `delegates-to` relation probably belongs somewhere in the map. If the answer is always "no, same steps every time, just maybe different data," it's a call chain and `calls` is the right relation throughout.

A router (P3) with only two branches can still be real orchestration, even though it looks small, the test is about the *mechanism* (a runtime decision), not the *scale* of the decision.

## The one-edge-per-direction rule, and plain-language payloads

Two rules the schema enforces that are easy to get lazy about:

1. **One edge per direction.** If A reads from B's state and B also gets triggered by A, that's two separate edge objects, one with `relation: "reads"` (or whichever fits) from A to B, and one with `relation: "triggers"` from A to B or B to A, whichever direction is true. Never merge two different relations into one edge object, and never describe a two-way relationship with a single edge, write both directions out.
2. **Payload is always plain language.** The `payload` field is never a type signature, a variable name, or a schema. Write what a person would say out loud: "a list of product URLs," "the model's draft reply," "one row: today's price for each retailer." If you can't describe the payload in one plain sentence, you probably haven't traced the edge closely enough yet, go back and look at the actual data, not just the function signature.

## Workflow

1. Start from the component list already produced by the classifier (using `skills/agent-design-patterns`).
2. For each pair of components that interact, ask the four questions above in order: how do they talk, who decided this happens, where does the work run, what can each side see.
3. Pick the single best-fitting `relation` value. When two relations both seem to apply (e.g., a call that's also gated), prefer the one that best explains *why this edge exists*, and note the gate separately if it's a real gate (see `skills/agent-design-patterns/references/detection.md` on P8's false positives, a cosmetic approval isn't a real `gated-by` edge).
4. Write the plain-language payload.
5. Attach `evidence` as `path:line` ranges, same rule as component classification: no evidence, no edge.
6. Write the `eli5` field on any edge where the relation or payload would confuse the learner without an analogy, you don't need it on every edge, only where it earns its place.
