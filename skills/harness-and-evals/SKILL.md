---
name: harness-and-evals
description: How to audit and improve a build's harness, evals, and loop engineering. Load for the gaps phase, the hybrid RAG track, and whenever the learner asks how to make an LLM feature reliable.
user-invocable: false
---

# Harness and evals

This skill is the field guide for the gap audit. It teaches what separates a demo that works once on your laptop from a build that survives real traffic: the engineering that sits around the model, not the model itself.

## Four layers of engineering around a model

Think of a model call as the engine of a car. An engine alone does not get you anywhere; you need a chassis, a fuel line, and a driver who knows when to stop for gas. These four layers are that surrounding machinery, from smallest unit of work to largest.

### Prompt engineering

ELI5: Writing clear instructions for a new temp worker on their first day, so they don't have to guess what you want.

Unit of work: one assembled input, the role, the instructions, and any examples that go into a single call. You refine it by finding the weakest ingredient (a vague instruction, a missing example, an unclear role) and fixing that one thing.

### Context engineering

ELI5: Packing a backpack before a hike. You cannot bring your whole house, so you choose what actually helps for this trip and leave the rest.

Unit of work: one context window. You gather candidates (the user's query, retrieved documents, memory, prior turns), then curate by selecting what matters, compressing what is too long, and dropping what does not help. What comes out of one call often becomes an ingredient in the next call's context. Compression can be lossy on purpose, an older turn can shrink down to a paraphrase and lose nothing that matters. Exact identifiers cannot: an order number, a file path, a ticket ID that gets paraphrased instead of carried through verbatim is not shortened, it is gone, and nothing downstream can act on a summary of an ID.

### Harness engineering

ELI5: A safety harness on a construction worker. It does not stop them from doing the work, but it catches them if a step goes wrong.

Unit of work: one gather, act, verify pass. The model calls tools and, sometimes, subagents. Before the answer goes back to the user, a verifier, a test suite, a schema check, or a judge model, checks the work. If the check fails, the harness retries with fresh context rather than piling more confusion onto the old one.

Picture a workshop. The model is the craftsperson, and the harness is everything else in the room, in four groups. The rulebook on the wall is the guides: the system prompt, the conventions file, the hard limits. What is laid out on the bench is the context: memory of past jobs, the right reference documents, the files the work touches today. Which tools are unlocked is the tools group: the list of things the craftsperson may pick up, a safe corner to try risky cuts, and a rule to ask first before the dangerous ones. The inspector at the door is the sensors: tests and evals that say whether it worked, format and lint checks on what comes out, a log of every step, and a way to send the work back with notes. Swap in a better harness and keep the same craftsperson, and you get a better agent. That is why most "the model is dumb" complaints are really harness complaints: the rulebook was vague, the bench was cluttered, or nobody was at the door.

### Loop engineering

ELI5: A thermostat. It does not run forever; it has a target temperature and it knows when to stop.

Unit of work: one loop. Before the loop starts, the goal and the success criteria are written down in code, not left as a vibe the model is supposed to infer. The harness runs, then a set of stopping rules gets checked: has it hit a hard cap on iterations, has it used up its token, dollar, or time budget, is it making no progress (the same call and the same arguments repeating), or has validation already passed. Only after that check does the loop decide it is done, or add the results to the context and go again.

In plain words, one lap has five beats: look at where things stand and what errors came back (observe), plan the next move (reason), make the edit or run the tool (act), run the tests or evals (check), and then ask whether the goal is met, stopping if so and going around again if not (decide). The shift is from prompting every step yourself to designing the loop once. Three stop conditions are the minimum: the goal is met (all tests green), a cap on laps and minutes (say ten laps or thirty minutes), and a hard token budget. A loop missing any of the three can run forever or cost too much.

Memory between laps is its own idea, and it is easy to skip. Think of a relay race where each runner is handed a baton and a note, not the previous runner's whole day. The baton here is three things: a progress file that records what is done and what is next, a commit for every lap so any lap can be undone, and a fresh context at the start of each lap so the loop does not drag its own confusion forward. The progress file carries the facts, and the fresh context drops the clutter. This is the same loop a coding agent runs on your repo, which is why `skills/coding-agents-well` cares about it.

Credit: this four-layer framing is adapted from a widely shared card by @realaization.

One honest note about public examples: almost none of the small open-source agent projects a learner will find (including most of the AI Engineering Hub) enforce a hard iteration cap or a no-progress check in code; the loop lives inside a framework and the cap, if any, is a default nobody set. So when the audit flags this on the learner's build, say plainly that they are in good company and that fixing it is what separates their build from the tutorials it was copied from.

## The gap audit checklist

Use this when running `/vibe-to-fde:gaps`. Every item gets a one-line ELI5 and a way to spot it in the actual code, not just in the prompt.

### Harness

- **Structured output with schema validation.** ELI5: a form with labeled boxes instead of a blank sheet of paper, so you know where to find the answer. Spot it: look for `pydantic`, a JSON schema, or `response_format` on the call; its absence is a `.strip()` or regex parse of free text.
- **Tool schemas typed with enums and required fields.** ELI5: a vending machine with numbered buttons, not a slot where you shout what you want. Spot it: tool definitions with `type`, `enum`, and `required` versus a single free-text `"input": string` parameter. The name on the button matters too: a tool named with a verb and the thing it acts on, `send_email`, `cancel_order`, tells the model what it does without opening the docstring; a tool named `email` or `order` makes the model guess.
- **Tool descriptions that say when NOT to use the tool.** ELI5: a sign on a door that also tells you which door to use instead. Spot it: read the tool's docstring or description field for an explicit exclusion, most have none.
- **Argument validation returning structured errors the model can fix.** ELI5: a form that tells you exactly which field was wrong, not just "error." Spot it: a `try/except` around tool execution that returns a plain string like `"failed"` instead of a field name and reason, and does the error say what to try next, a shorter date range, a different ID, not only which field was wrong. The same discipline runs the other direction: a successful result should also come back structured, a status and any IDs the call created, not just a blob of text, so the next step can reference the new record without re-deriving it.
- **Timeouts.** ELI5: hanging up the phone if nobody answers after a while. Spot it: any network or tool call with no `timeout=` set.
- **Retry with backoff.** ELI5: knocking again a bit louder, then waiting longer before the third knock. Spot it: a bare `for i in range(3): try...` with no increasing delay, or no retry at all. A retry only helps if the next attempt has a real chance of a different outcome: a timeout or a dropped connection is worth retrying unchanged after a backoff, but a call that failed because the input was wrong will fail the same way every time unless the error gets fed back and the argument actually changes.
- **Idempotency keys.** ELI5: a receipt number that stops the same order from being charged twice if you click "buy" twice. Spot it: a write or side-effecting call (charge, send, create) with no unique key attached to detect a duplicate. Either the code checks current status before writing again, or the receiving system enforces the key, one of the two has to exist, or a retry (or a resumed run) can double-charge or double-send.
- **A none-of-these option.** ELI5: an "other, please explain" box on a survey, so people are not forced into a wrong bucket. Spot it: a router or classifier whose set of labels has no fallback label.
- **Small, non-overlapping tool set.** ELI5: a toolbox with one screwdriver, not five slightly different ones you'd have to think to pick between. Spot it: two or more tools whose descriptions could both plausibly handle the same request.
- **Read and write tools kept separate.** ELI5: a library card that lets you browse the shelves is not the card that lets you check a book out, one card should not do both. Spot it: is a tool that only reads data (a lookup, a search) a different tool, with a different name and a narrower scope, from any tool that changes data, or does one tool do both depending on which arguments get passed, which makes it impossible to grant read access without also handing over write access.
- **Valid is not safe.** ELI5: a form filled out perfectly is not the same as a form filled out by someone allowed to submit it. Spot it: after a tool call passes schema validation, is there a separate check that this specific record and this specific action are actually permitted for this caller, or does passing the schema alone let the call through.
- **Identity comes from the runtime, not the model's arguments.** ELI5: a bank teller checks the ID handed over the counter, not the name the customer says out loud. Spot it: does the authorization check use an identity the harness already knew before the model said anything, the logged-in session, the API key, or does it trust a caller-identity field the model itself generated as one of the tool call's arguments. A tool that trusts the second one lets the model claim to be anyone.
- **A write gate on memory.** ELI5: a bouncer at the door of the filing cabinet, not everything that happens gets filed. Spot it: before a fact is written to long-term memory, does the code check that it is actually worth keeping, that it is not a one-off, and that it is not sensitive, a password, a health detail, anything the user would not expect stored, before it gets saved.

Worked examples in the catalog: `hub-build-code-harness` has most of this list present and commented line by line (typed tools, a sandbox, an approval hook). `hub-database-memory-agent` is the spot-the-gap read: its router parses the model's tool choice with `eval()` instead of a checked JSON parse, the first item on this list, missing in a project people actually copy. Both are good practice for the learner before they audit their own code.

### Loop

- **Hard caps enforced in code, not in the prompt.** ELI5: a physical stop on an oven dial, not a sticky note asking you to turn it off. Spot it: "don't loop more than 5 times" in the system prompt with no matching `if step >= max_steps: break` in code. Enforced by the runtime means whatever code is actually driving the loop, not an instruction the model is supposed to obey; if the cap only exists as a sentence in the prompt, it isn't a cap, it's a request. And a cap should never be just a step count: add a token or dollar budget too, since an expensive step can blow the budget in far fewer iterations than the step cap allows.
- **Checkpoint after every step, not just at the end.** ELI5: saving a document after every paragraph, not only when you close the file. Spot it: if the process crashes mid-run, does it resume from the last completed step, or does the whole run start over from nothing. Resuming from a checkpoint also has to know which side-effecting writes already happened, so a crashed-and-resumed run never resends an email or recharges a card, the same idempotency discipline applied to resuming a run, not only to a single retry.
- **Loop detection.** ELI5: noticing you have walked past the same lamppost three times. Spot it: hash the tool name plus normalized arguments each turn and check it against a set of seen calls; its absence means the loop can call the same tool with the same arguments forever.
- **Progress tracking.** ELI5: checking whether you actually learned anything new this lap, and stopping if you didn't. Spot it: a state object that is compared before and after each turn; if nothing new entered it, the run should end rather than continue.
- **Graceful failure.** ELI5: coming back from a trip with what you did find, and saying honestly what you could not find, rather than silence. Spot it: what happens when the loop hits its cap, does it return a partial answer with a reason, or just an exception or an empty response.

### Evals

- **A golden set of 100 to 300 cases.** ELI5: a driving test with real road scenarios, not just questions about traffic signs. Spot it: is there a fixed set of real (not made-up) inputs with expected outcomes, sampled from actual usage and covering easy cases, long-tail cases, ambiguous cases, adversarial cases, and out-of-scope cases. And when a case passes, check how, not just whether: a correct final answer reached through the wrong tool, or reached by luck, should still count as a finding, not a pass.
- **Repeat runs, not a single pass.** ELI5: flipping a coin once tells you nothing about whether it's fair. Spot it: is each golden-set case, or at least a sample of them, run more than once, especially at a non-zero temperature, so the eval reports a pass rate instead of a single pass or fail that a lucky or unlucky run could flip.
- **Every bug becomes a permanent regression case.** ELI5: once you slip on a step, you paint a warning stripe on it forever. Spot it: does a bug fix ever add a new eval case, or does the fix just quietly ship.
- **A held-out slice the prompt author never sees.** ELI5: the test the teacher writes without letting the tutor peek, so the tutor can't just teach to the test. Spot it: is any portion of the eval set withheld from whoever is iterating on the prompt.
- **Evaluate each layer separately before end to end.** ELI5: taste the sauce before you taste the whole dish, so you know which part is off. Spot it: for RAG specifically, are retrieval metrics (recall at k, MRR, NDCG) measured on their own, then generation metrics (groundedness, relevance, citation correctness) measured on a known-good context, before an end-to-end task-success number is trusted.
- **LLM-as-judge done carefully.** ELI5: a second opinion from a doctor who has to write down their reasoning before giving a diagnosis, not just a number. Spot it: does the judge prompt ask for a written reason before a score on a 3 or 5 point rubric, is the judge calibrated against human labels with agreement reported, and are known biases (favoring the first option shown, favoring longer answers, favoring its own outputs) named and the judge's model version pinned so it doesn't silently drift.

### Observability

- **A trace per request.** ELI5: a flight's black box, recording everything that happened on that one trip. Spot it: does each request produce one record with input, retrieved chunk ids, prompt version, model version, tool calls, output, tokens, cost, and per-stage latency, or is only a final log line kept.
- **Percentile latency, not just averages.** ELI5: knowing how slow your worst customers' experience is, not just the typical one. Spot it: is p50/p95/p99 tracked anywhere, or only a mean.
- **Quality metrics on sampled live traffic.** ELI5: a restaurant inspector doing spot checks, not just watching the kitchen at opening night. Spot it: is any live traffic re-scored on a rubric after it ships, or does quality checking stop at the eval set.
- **Paging and review cadence.** ELI5: a smoke detector for cost and errors, and a weekly walk-through for taste. Spot it: is there alerting on cost, latency, and error spikes, and a standing weekly review of quality, or does anyone only look when a customer complains.

### Safety and gates

ELI5: picture a mailroom for a building that assumes every package could be a problem. Nothing untrusted comes in without going through the same five stops: it arrives as unopened mail (untrusted input), it gets screened (checked before anything acts on it), it's checked against the building's rules (policy), whoever handles it only gets the key to what they actually need (least privilege), and every step is written down afterward (audit). The checklist below is that pipeline, spelled out as things to spot in code.

- **Least privilege.** ELI5: giving the intern a key to the supply closet, not the master key to the building. Spot it: does a tool's credentials or scope exceed what that tool actually needs to do. The safer default is to start with read-only access and add write access only where a real need shows up, not the other way around. And secrets stay out of prompts entirely, not just out of code and logs, a model that has an API key sitting in its context can repeat it back or act on it in ways nobody intended.
- **Untrusted content labeled as data, not instructions.** ELI5: reading a stranger's note out loud without treating it as a command just because it says "do this now." Spot it: is fetched web content, a document, or a tool result wrapped and marked as data in the prompt, or dropped in raw where the model could follow instructions hidden inside it. This isn't only external content: a subagent's returned report and anything pulled back from memory are just as untrusted and need the same labeling, a poisoned memory record or a compromised subagent can smuggle in an instruction exactly the way a webpage can.
- **Action gating on irreversibility and blast radius, not model confidence.** ELI5: requiring a manager's signature to fire someone, no matter how sure the junior employee sounds. Spot it: is the decision to require human approval based on what the action does (can it be undone, how much could go wrong) or just on the model saying it's confident.
- **Output filtering.** ELI5: a bouncer checking what's leaving the building, not just what's coming in. Spot it: is model output checked for things like leaked secrets or disallowed content before it's returned. Watch the actual sinks the output lands in: is it escaped before it's rendered as HTML, is it kept out of a raw SQL string or a shell command instead of concatenated straight in, and is a link the model produced blocked from being auto-fetched or auto-loaded.
- **Sandboxing for generated code.** ELI5: letting a new hire try their idea in a test kitchen, not the one serving real customers. Spot it: does generated code run in an isolated environment with no access to production data or credentials.
- **An attack corpus run on every release.** ELI5: hiring someone to try to trick the lock before you sell the safe. Spot it: is there a fixed set of adversarial prompts (injection attempts, jailbreaks, off-topic asks) run automatically before each release. A release check worth its name covers three separate attacks, not one: can the corpus get the agent to follow an injected instruction or escalate what it's allowed to do, can it get the agent to leak or exfiltrate data it shouldn't hand over, and can it plant a false fact in memory that a later run ends up trusting. Injection and jailbreak attempts alone only cover the first.
- **When no human is present, the environment is the gate.** ELI5: a night-shift warehouse with no supervisor does not leave the forklift keys on the wall; it locks the doors, limits what the badge opens, and keeps the camera running. Spot it: for anything that runs unattended (a scheduled job, a headless server), an approval prompt just hangs, so check whether the build deliberately turned prompts off and moved the protection into least privilege, sandboxing, network lockdown, and an audit log, and whether that trade is written down anywhere. `hub-openclaw-secure-deployment` is a worked example; `hub-parlant-conversational-agent` shows the other honest shape, rules in plain code the model cannot bypass.
- **Owning a gap in writing.** ELI5: a "wet paint" sign is more useful than a perfect-looking bench. Spot it: does the README or the decisions log name what the build does not yet protect against (for example "no authentication, so any known order id resolves; a production build would scope lookups to the signed-in customer"). `hub-conversational-support-flow` does exactly this in its README, and it is the model for how the learner's own DECISIONS.md should read.

Several of the checks in this section paraphrase ideas from codingmermaid.ai's agent cheat-sheet cards (credited in the resource catalog); nothing is reproduced.

### Release

- **Offline gate on the golden set.** ELI5: a driving test you must pass before they hand you the keys. Spot it: does a release have to clear a score threshold on the golden set before it goes out at all.
- **Shadow, then canary with automatic rollback, then full rollout with the old version behind a flag.** ELI5: watching the new employee shadow the old one, then letting them handle a few real customers with a supervisor ready to step in, before giving them the whole shift. Spot it: is a new version ever run silently alongside the old one first, then given a small slice of real traffic with automatic revert on regression, before it takes over completely.
- **Never change prompt and model in the same deploy.** ELI5: changing one variable at a time in an experiment, so you know what actually caused the result. Spot it: does a single release ever touch both the prompt and the model version, making a regression impossible to attribute.
- **Version everything.** ELI5: labeling every batch of a recipe with which version of the recipe, and which brand of flour, made it. Spot it: are prompts, tool schemas, model versions, and the retrieval index each independently versioned and tied to the trace of any run that used them.

Credit: several of these checks follow the production framing Bashiri Smith teaches at baswe.ai.

Worked examples: there is no small public project that shows shadow, canary, and rollback end to end, which is itself worth telling the learner. `hub-deploy-agentic-rag` shows the minimum honest first step (a crew behind a private API in one file) and none of the gates above, so it makes a good "what would you add before real users" exercise. `hub-eval-and-observability` and `hub-simple-rag-workflow` show the golden-set half: a fixed question set scored with separate retrieval and answer metrics.

## The RAG evaluation cycle

ELI5: If a librarian hands you the wrong book, no amount of careful reading will get you the right answer. You have to check whether they grabbed the right book before you judge how well you read it.

The cycle: evaluate answer quality, evaluate retrieval quality separately, identify where things break down, refine the evaluation strategy, and repeat. The rule to hold onto: if the right chunk is not in the retrieved set, no prompt change will save the answer, so measure retrieval first.

The eight-stage RAG pipeline, and where quality usually breaks:

1. **Ingest** (pulling in the raw documents), breaks when parsing mangles tables, headers, or scanned pages. Attach metadata to each chunk while you're here, the source document, section, date, and who's allowed to see it, not just the text; a chunk that arrives at retrieval time with no idea where it came from can't be filtered, dated, or cited properly later.
2. **Chunk** (splitting documents into pieces small enough to retrieve), breaks at chunk boundaries that cut a fact in half or separate a heading from the text it governs.
3. **Embed** (turning each chunk into a vector), breaks when the embedding model was trained on different kinds of text than yours, an embedding-domain mismatch, for example a general web embedding model used on dense legal contracts.
4. **Index** (storing vectors for fast lookup), breaks when the index goes stale after documents change and nobody re-indexes.
5. **Retrieve** (pulling the top candidate chunks for a query), breaks when top k is too small and the right chunk never makes the shortlist.
6. **Rerank** (re-ordering the shortlist by a more careful relevance check), breaks when this stage is skipped entirely and a mediocre-but-plentiful match crowds out a better, rarer one.
7. **Assemble prompt** (putting the chosen chunks into the model's context with the query), breaks when instructions and retrieved data are jumbled together with no clear labeling.
8. **Generate plus post-checks** (the model answers, then something verifies it), breaks when there is no check that the answer is actually grounded in the retrieved chunks.

## Four kinds of memory

ELI5: think of a person's memory. What they're holding in mind right now during a conversation is different from what they remember happened last week, which is different again from facts they just know, which is different again from how to ride a bike without thinking about it.

Type (what a memory holds) and scope (how long it lasts and who it belongs to, per-user, per-project, or global) are two separate questions. A build can get the type right, storing the right kind of fact, and still get the scope wrong, leaking one user's preferences into another user's session, or losing project-specific facts because everything was saved globally.

- **Working memory**, ELI5: the sticky note on your desk for today. What's in the current context window, the live conversation and immediate task state.
- **Episodic memory**, ELI5: your diary entry for a specific day. A record of a specific past interaction or event, tied to a time.
- **Semantic memory**, ELI5: the encyclopedia in your head. General facts and preferences that hold across interactions, not tied to one moment.
- **Procedural memory**, ELI5: knowing how to ride a bike without narrating each step. Learned patterns of how to do something, distilled from repeated experience.

Hygiene rules: keep the live context small, don't let it become a junk drawer. Write anything meant to last through an explicit extraction step with a schema, don't just dump raw conversation into long-term storage. Every record needs a source, a timestamp, and a confidence, so you can tell later whether to trust it. When a memory and a later correction to it are both retrieved, the correction should win by default, ranked by how recently it corrected the fact, not just by how recently either one was written; an agent that surfaces the stale fact next to its own later correction and picks the stale one has a ranking bug, not a memory bug. And the user has to be able to see, correct, and delete what's been remembered about them, a memory store with no way for its owner to fix or clear a wrong entry is a liability, not a feature.

## Severity and ordering

When a gap audit turns up more than one problem, fix in this order:

1. **Blast radius first**, anything touching money, deletion, or outbound messages to real people. A bug here can hurt someone before you notice.
2. **Correctness next**, verification that the output is actually right, not just well-formed.
3. **Cost after that**, loops and budgets that could otherwise run away silently.
4. **Quality after that**, the evals that tell you if it's actually good, not just safe and cheap.
5. **Polish last**, everything that makes the build nicer but doesn't change whether it's trustworthy.

## The two-minute answer

For every gap the learner fixes, they should be able to say, in about two minutes and without notes: what the gap was, why it was a gap (what could have gone wrong), what they changed, and how they measured that the change actually helped, with a real number attached. "I added retries" is not the two-minute answer. "Before, a flaky network call failed the whole run about 1 in 20 times with no retry; I added three retries with exponential backoff, and reruns of the same 50 test cases now fail 0 times" is.
