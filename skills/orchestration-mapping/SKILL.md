---
name: orchestration-mapping
description: How to read a codebase and produce the edges of an orchestration map: who calls whom, who decides what runs next, where the work actually happens, and what each piece can see. Load whenever building or explaining the `edges` array of an analysis, or explaining how components in a build relate to each other.
user-invocable: false
---

# Orchestration mapping

This skill is the field guide the `mapper` agent uses to turn a list of components (produced by the `pattern-classifier`, using `skills/agent-design-patterns`) into the `edges` array of `.fde/analysis/<build>.json`. The schema those edges have to match is `references/analysis-schema.json`, read that file before writing any edges. This skill explains how to find the edges by reading code, and what each `relation` value actually means.

## Orchestration topologies

Once you know a build has real orchestration (more than one component, with the next step chosen at runtime), the next question is what shape that orchestration takes. There are four common shapes. Learn to name the shape out loud, the learner should be able to say "this is centralized" or "this is peer-to-peer" the same way they'd name a design pattern.

### Centralized

ELI5: like a dispatcher at a taxi company who takes every call and assigns every car, no driver talks to another driver, they only talk to dispatch.

Field definition: one orchestrator component holds all the delegation decisions and directly calls every worker. Workers don't call each other; they report back to the one orchestrator and it decides what happens next.

Code signatures: a single `Orchestrator` class or agent whose methods call out to each worker (`self.worker_a.run(...)`, `self.worker_b.run(...)`); workers with no reference to each other, only to a return value or callback; a single event loop or `main()` that owns every dispatch decision.

When it's the right call: a small number of workers (roughly two to six), a task that decomposes cleanly into independent pieces, and a team that wants one place to look when something goes wrong. It's the shape to default to, see Ground rule 6 in `skills/agent-design-patterns/SKILL.md`.

### Hierarchical

ELI5: like a general contractor who doesn't personally manage every electrician and plumber, they manage a foreman for electrical and a foreman for plumbing, and each foreman manages their own crew.

Field definition: a top-level orchestrator delegates whole subtasks to sub-orchestrators, each of which runs its own centralized orchestration underneath. Delegation is nested, not flat.

Code signatures: an orchestrator whose "workers" are themselves orchestrator objects or agents that further dispatch to their own workers; multiple levels of `delegates-to` edges in the map, an orchestrator-of-orchestrators; a project structure with `orchestrator/`, `sub_orchestrators/`, or similarly nested agent directories.

When it's the right call: the task naturally splits into distinct domains (data-gathering versus writing versus fact-checking) each complex enough to deserve its own internal orchestration, and a flat centralized map would have so many workers it stopped being readable.

### Peer-to-peer

ELI5: like a group project where the three teammates message each other directly to coordinate, instead of every message routing through a team lead first.

Field definition: agents call each other directly, with no single component holding all the delegation decisions. Any agent can, in principle, hand work to any other agent it knows about.

Code signatures: multiple agent objects each holding references to one or more of the others (`agent_a.ask(agent_b, ...)`); message-passing between agents without a central dispatcher in the call stack; an A2A-protocol style handoff where one agent calls another agent's endpoint directly (see `skills/fde-field-glossary/SKILL.md` on A2A) rather than going through an orchestrator.

When it's the right call: agents built and owned by different teams or systems that need to collaborate without a shared central authority, or a task where the next best agent to hand off to genuinely depends on what the current agent just found, not something a central dispatcher could have predicted. It's also the shape most likely to produce a build nobody can fully trace, so it earns extra scrutiny in the gaps phase.

### Blackboard

ELI5: like a shared whiteboard in a war room, anyone can walk up, read what's there, and write a new note, and nobody is standing at the board directing who writes next.

Field definition: agents (or components) read from and write to a shared piece of state, with no component deciding who acts when. Coordination happens implicitly, through what's currently on the board, rather than through explicit delegation calls.

Code signatures: a shared object, database table, or file that multiple independent agents both read and write (`shared_state.get(...)` / `shared_state.set(...)` from more than one agent); no direct calls between the agents themselves, only `reads` and `writes` edges to the same shared store; agents that poll or get triggered by a change in the shared state rather than being called directly.

When it's the right call: an open-ended number of agents that may come and go, or a problem where the useful next step only becomes visible once you see what's already been written, and no single agent has enough information to direct all the others up front.

### Field note: recording the topology

When a build has more than one agent, the mapper should record the topology as one plain sentence in the analysis summary, for example: "This build uses a centralized topology, one orchestrator dispatching to three workers with no worker-to-worker calls." Say which of the four shapes it is and name the evidence (how many orchestrators, whether workers call each other or only a shared store). Skip this note entirely for a single-agent or no-agent build, there's no topology to describe yet.

## The orchestration flow

Separately from the topology (the shape of who talks to whom), the field also describes orchestration in terms of a flow, the steps a build works through from a task landing to a result going out. Five steps show up again and again, and it helps the learner to spot each one in their own code:

1. **Understand the goal**: something turns a raw request (a user's message, a ticket, a scheduled trigger) into a concrete objective the rest of the system can act on. In code, look for the very first LLM call or parsing step that takes free-form input and produces a structured task description.
2. **Plan and decompose**: the goal gets broken into steps or subtasks, either by a model (a planner call, see P5 in `skills/agent-design-patterns/SKILL.md`) or by fixed code that always splits work the same way.
3. **Delegate and execute**: each step gets assigned to whichever component (worker, subagent, tool) will actually do it, and that component runs. This is where most of the `delegates-to` and `calls` edges in the map come from.
4. **Monitor and adapt**: something checks how execution is going, a retry, a re-plan, an escalation to a different worker, a policy gate, and decides whether to keep going as planned or change course. In code, look for error handling that does more than log, and any point where a result feeds back into a decision about what to do next.
5. **Deliver**: the final result gets assembled and handed back, to a user, a caller, a file, or a queue. In code, look for the return path, the last write, the final notification.

Not every build has all five steps as distinct code, a single-pass LLM call collapses steps one through five into one prompt and one completion. Naming which steps are present, and which are missing or merged, is itself useful information for the learner's gaps phase.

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

## Reading a build as a graph

Think of a subway map. Stations are where things happen, the lines between them decide where a train can go next, and the passengers' luggage rides along the whole way. A build reads the same way. **Nodes** do the work, **edges** decide what runs next, and **shared state** carries everything between them.

There are six kinds of node, and each maps to something already in this plugin:

- **LLM node:** a model call that reads state and writes something back, such as a classification or a draft.
- **Tool node:** ordinary code or an API call, with no model deciding anything inside it.
- **Human node:** the run stops and waits for a person. This is the approval gate, pattern P8 (policy-approval-gated).
- **Router node:** the next step is picked from something in state, such as the intent a classifier wrote. This is pattern P3 (router).
- **Eval node:** a check that scores the output. With a retry edge sending the work back below a threshold, it is pattern P6 (reflection-critique) when the checker is a model's opinion, or P7 (verified-agent) when it is a test.
- **Checkpoint node:** the state is saved so a crashed run can resume. This is the checkpoint item in the Loop checklist in `skills/harness-and-evals`.

The key sentence is: prompts suggest, edges enforce. A rule that only exists in a prompt is a request, and the model may ignore it. A rule that exists as an edge, meaning the code will not reach the next node until a condition holds, is a guarantee.

Worked example, a support ticket. A model node classifies the ticket and writes the intent into shared state. A router node reads that intent and picks a branch. On the refund branch, a tool node checks the refund policy, then a human node pauses the run until a person approves, and only then does a tool node issue the refund. The edge from the human node to the refund tool is what makes approval a guarantee: no approval, no refund, whatever the model says. On the question branch, two tool nodes search the docs and past tickets in parallel, and a model node drafts a reply that merges both. An eval node scores the draft, and if the score is below the threshold (say 0.85) a retry edge sends it back to the drafting node. Otherwise the run ends. The shared state holds the intent, the gathered context, the review result, and the final outcome, and a checkpoint saves it along the way.

The plugin's own map (`visualizer/generate.py`, `visualizer/hub.py`) draws exactly this: boxes are nodes, arrows are edges. The learner should be able to point at any arrow on their map and say whether it is enforced in code or only hoped for in a prompt. Bridge from data science: an edge in code is like a validation step in a pipeline that raises an error, and an edge in a prompt is like a comment in a notebook asking people to please check the data.

The graph reading, the four-group harness picture, and the loop-with-memory framing paraphrase three cheat-sheet cards by Ram (techwith.ram, credited in the resource catalog); nothing is reproduced.

## Workflow

1. Start from the component list already produced by the classifier (using `skills/agent-design-patterns`).
2. For each pair of components that interact, ask the four questions above in order: how do they talk, who decided this happens, where does the work run, what can each side see.
3. Pick the single best-fitting `relation` value. When two relations both seem to apply (e.g., a call that's also gated), prefer the one that best explains *why this edge exists*, and note the gate separately if it's a real gate (see `skills/agent-design-patterns/references/detection.md` on P8's false positives, a cosmetic approval isn't a real `gated-by` edge).
4. Write the plain-language payload.
5. Attach `evidence` as `path:line` ranges, same rule as component classification: no evidence, no edge.
6. Write the `eli5` field on any edge where the relation or payload would confuse the learner without an analogy, you don't need it on every edge, only where it earns its place.
