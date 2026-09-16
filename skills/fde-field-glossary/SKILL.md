---
name: fde-field-glossary
description: A glossary of terms Forward Deployed Engineers use day to day, each with an ELI5 analogy, a field definition, and a data-science bridge where one exists. Load whenever a term needs defining in a lesson, gap report, or interview-prep answer, or when the learner asks "what does X mean."
user-invocable: false
---

# FDE field glossary

How to use this: when a term below is about to come up in a lesson, look it up here first, then explain it inside the learner's own code (per Rule 3 in `COACH.md`, their build is the textbook). Say the ELI5 line, then the field definition, then the data-science bridge if there is one, then point at the exact file and line where the concept shows up in their build. Don't recite the whole entry verbatim if only part of it is relevant to the moment; pull what's needed and move on.

## Agents and orchestration

**agent**: like a smart intern you give a goal to instead of a checklist, it figures out the steps itself. A system where a model decides its own next actions (often using tools) rather than following code-defined steps. Bridge: closer to a reinforcement-learning policy than to a script, it's choosing actions, not just producing a prediction.

**tool**: like handing that intern a calculator or a phone, instead of making them do everything in their head. A function, API, or capability the model can invoke to affect the world or fetch information it doesn't already have. Bridge: like a `sklearn` transformer the model calls, except the model decides when to call it.

**tool use / function calling**: like the intern filling out a request form that says exactly what they want and in what format, instead of just describing it in a sentence. The mechanism where a model's output includes a structured, machine-parseable request to run a specific tool with specific arguments. Bridge: it's the model emitting something closer to a function call's arguments than free text, think of it as the model writing a row that fits a fixed schema.

**loop**: like tasting a soup, adding salt, tasting again, until it's right. The repeated cycle of a model acting, observing the result, and deciding whether to act again. Bridge: similar to an iterative optimization loop, except the "gradient" is the model's own judgment of the last result, not a computed loss.

**harness**: like the scaffolding around a construction site that holds tools, ladders, and safety nets in place so workers can actually do their job. The surrounding code that manages the loop, tool execution, context, retries, and limits around a model, everything that isn't the model itself. Bridge: think of it as the training loop and dataloader around a model, except it runs at inference time, every time, forever.

**orchestration**: like an air traffic controller deciding which plane lands next, based on what's happening right now, not a printed schedule. Control flow where the next step is chosen at runtime (often by a model) rather than fixed in advance by the code's author. See `skills/orchestration-mapping/SKILL.md` for the full test that distinguishes this from a plain call chain.

**context window**: like the size of the desk you're allowed to spread papers out on while you work, anything that doesn't fit has to go in a drawer you can't see. The maximum amount of text (measured in tokens) a model can consider at once, including the system prompt, conversation history, and any retrieved documents. Bridge: a hard resource constraint, similar to GPU memory, everything you want the model to "know" for this call has to fit inside it.

**system prompt**: like the instructions you'd tape to a new employee's monitor on day one, before they start taking calls. The standing instructions given to a model before any user input, setting its role, rules, and tone for the whole session. Bridge: closer to a model's hyperparameters than to a single input row, it shapes every subsequent response, not just one.

**subagent**: like a specialist a general contractor calls in, an electrician who does one thing well and reports back. A separate agent, with its own prompt, tools, and often its own loop, invoked by another agent to handle a specific part of a task. Bridge: closer to a specialized model in a stacked ensemble than to a helper function, it has its own "judgment," not just its own code path.

**handoff**: like a relay racer passing the baton, the receiving runner now owns the race, not the one who passed it. The moment control (and usually context) passes from one agent or component to another, with the receiver now responsible for what happens next.

**state**: like the current score in a game, the one number both players need to see to know what's happening. The data that persists and changes across steps of a process, distinct from any single input or output.

**memory**: like a waiter who remembers you take your coffee black, without you saying so every time. State that persists across separate runs or sessions, not just within one, often stored in a database or vector store and read back in on a later call.

**scratchpad**: like scribbling math on the margin of a test before writing the final answer. A place (often just part of the prompt) where a model writes down intermediate reasoning that isn't the final answer, sometimes never shown to the user.

## Reliability

**retry**: like redialing a phone number that didn't connect the first time. Automatically attempting a failed operation again, usually with a limit on how many times.

**backoff**: like waiting a little longer each time you redial, instead of hammering redial nonstop. Increasing the delay between retries (often exponentially) so a struggling system gets breathing room instead of getting hammered harder. Bridge: similar to a learning-rate schedule, except it's a wait-time schedule for calls, not a step-size schedule for gradients.

**idempotency**: like pressing an elevator button that's already lit, pressing it again doesn't call two elevators. A property where doing the same operation twice (say, because a retry fired after a slow success) has the same effect as doing it once. Bridge: analogous to a `groupby().first()` dedup step, it's the safeguard against double-processing the same event.

**timeout**: like hanging up on a call that's been on hold too long, instead of waiting forever. A hard limit on how long to wait for a response before giving up and treating it as a failure.

**circuit breaker**: like a fuse box that cuts power the moment it detects too many faults, so you don't burn the house down waiting to find out why. A safeguard that stops calling a failing dependency for a while after it fails repeatedly, instead of retrying it into the ground.

**rate limit**: like a bouncer who only lets in twenty people an hour no matter how many are in line. A cap on how many requests a client is allowed to make to a service in a given time window.

**fallback**: like a backup generator that kicks in when the power goes out. An alternate path taken when the primary one fails, a cheaper model, a cached answer, a default value, so the whole system doesn't go down with it.

**graceful degradation**: like a restaurant running out of the special and still serving you a good meal off the rest of the menu, instead of closing for the night. A system continuing to provide reduced but still useful service when part of it fails, rather than failing completely.

**dead letter**: like a "return to sender" pile for mail nobody could deliver. A queue or storage location where messages that repeatedly fail to process get routed, so they're not silently dropped and someone can inspect them later.

## Evals and quality

**eval**: like a held-out test set, but for behavior instead of a single accuracy number. A structured way of measuring how well a model or agent performs on a set of representative tasks, run repeatably so you can compare versions. Bridge: this is literally your held-out test set, generalized to include tasks that can have more than one "correct" answer.

**golden set**: like the answer key a teacher writes before grading any papers. A curated set of example inputs paired with known-good expected outputs (or acceptance criteria), used as the basis for an eval. Bridge: your labeled validation set, except a person usually has to write or approve the labels because there's no ground truth database to pull them from.

**grader / judge**: like a second, stricter model asked to mark another model's answer against a rubric. A model (or deterministic rule) that scores an output as part of an eval, standing in for a human reviewer at scale.

**rubric**: like the grading criteria a teacher hands out before an essay is due, so grading isn't just a gut feeling. A written, specific set of criteria used to judge whether an output is good, so scoring is repeatable rather than vibes-based.

**regression**: like a car passing inspection last year and failing it this year with nothing obviously changed. A previously-passing eval (or previously-working behavior) that starts failing after a change, signaling something broke.

**offline vs online eval**: like taste-testing a recipe in the kitchen versus watching how customers actually react when it's on the menu. Offline evals run against a fixed golden set before shipping; online evals measure real behavior and outcomes from live traffic after shipping.

**trace**: like a flight recorder's black box, every step, every input, every output, in order, for one specific run. A recorded, step-by-step log of everything that happened during one execution of an agent or pipeline, used to debug what went wrong or right.

**observability**: like a car's dashboard that shows speed, fuel, and engine temperature all the time, not just when something breaks. The general capability of seeing what a running system is doing, traces, logs, metrics, well enough to understand and debug it without guessing.

**latency**: like how long you wait after ordering before food arrives. The time between sending a request and getting a response back.

**p95**: like saying "19 out of 20 customers got their food within this time" instead of just quoting the average, which one very slow order could hide. The value below which 95 percent of measurements fall, used because averages hide bad tail experiences that a max or mean would either hide or overweight.

**cost per task**: like knowing not just how much a meal costs to make, but how much it costs per customer served, so you know if the restaurant is actually profitable. The total spend (model tokens, API calls, infrastructure) divided by the number of times a task is completed, used to judge whether a build is economically viable at scale.

## Retrieval

**RAG (retrieval-augmented generation)**: like giving someone an open-book exam instead of asking them to recite everything from memory. A technique where relevant documents are fetched and inserted into a model's prompt before it answers, so it can use information it wasn't trained on or doesn't remember precisely.

**embedding**: like turning a sentence into a set of GPS coordinates, so that similar sentences end up near each other on the map. A numeric vector representation of text (or other data) such that similar meanings end up close together in that vector space. Bridge: same idea as a learned feature vector from an encoder, you're already comfortable with this one.

**vector store**: like a library organized by meaning instead of alphabetically, so "how do I return an item" and "refund process" sit near each other on the shelf even though they share no words. A database optimized for storing embeddings and finding the nearest ones to a query embedding quickly.

**chunking**: like cutting a textbook into index cards instead of trying to hand someone the whole book at once. Splitting long documents into smaller pieces before embedding and indexing them, because a whole document usually doesn't fit (or work well) as a single retrieval unit.

**hybrid search**: like searching a library by both the exact words in the title and the general topic it's shelved under, then combining both sets of results. Combining keyword-based search (like BM25) with embedding-based similarity search, because each catches things the other misses.

**BM25**: like an old-fashioned card catalog that ranks books by how often and how distinctively your search words appear in them. A classic keyword-ranking algorithm that scores documents by term frequency, weighted so common words count less and rare words count more. Bridge: this is TF-IDF's more refined cousin, the same instinct, tuned better.

**reranking**: like a first-pass librarian who quickly grabs twenty maybe-relevant books, then a second, more careful librarian who reads them closely and puts the best five on top. Taking a larger, cheaply-retrieved candidate set and using a more expensive, more accurate model to reorder it so the best results actually end up first.

**contextual retrieval**: like writing a one-line summary of what chapter an index card came from, right on the card, so it makes sense out of context. Adding a short explanatory blurb to each chunk before indexing it, describing what it's about within the larger document, which measurably improves retrieval accuracy. Bridge: it's feature engineering for chunks, giving the retriever more useful signal than the raw text chunk alone provides.

**grounding**: like a witness who can point to the exact page of the contract instead of just asserting something is true. Tying a model's claims back to specific retrieved source material, so an answer can be checked against something real rather than taken on faith.

**hallucination**: like a witness confidently testifying to something that never happened, and sounding just as sure as when they're right. A model generating a plausible-sounding but false or unsupported statement. Bridge: not a bug in the usual sense, it's the expected behavior of a next-token predictor when it isn't grounded in anything real, which is exactly why grounding and evals matter.

## Systems

**API**: like a restaurant menu, a fixed list of things you're allowed to order, without needing to know how the kitchen works. A defined way for one piece of software to request something from another, without either side needing to know the other's internals.

**endpoint**: like a specific counter at that restaurant, one for takeout, one for dine-in orders. A specific URL or address within an API that handles one particular kind of request.

**cache**: like keeping yesterday's newspaper on the coffee table instead of walking to the store every time you want to reread an article. Storing a previously computed result so a repeated request can be answered instantly instead of redoing the work. Bridge: memoization, applied to a live service instead of a function in your notebook.

**CDN (content delivery network)**: like having copies of a popular book in libraries all over the country, so nobody has to ship it from one central warehouse every time someone wants to read it. A network of servers spread out geographically that cache and serve content from the location nearest the requester.

**load balancer**: like a host at a restaurant who seats you at whichever table has an open server, instead of everyone lining up for one waiter. A component that spreads incoming requests across multiple servers so no single one gets overwhelmed.

**queue**: like a deli's take-a-number system, orders get taken in, and workers process them as they get to them, at their own pace. A structure that holds tasks or messages until a worker is ready to process them, decoupling when something is requested from when it's handled. Bridge: think of it as a pandas pipeline where each step runs on a different machine, and the "handoff" between steps is a queue instead of a variable in memory.

**worker**: like the deli employee actually filling the orders that came in through the take-a-number system. A process that pulls tasks off a queue (or otherwise runs jobs) and does the actual work, often running independently of whatever created the task.

**cron**: like a standing weekly reminder on your calendar that fires whether or not you remember to set it. A schedule, defined by a compact time expression, that a system uses to run a job automatically at fixed intervals.

**webhook**: like a doorbell, instead of you checking the door every five minutes to see if someone arrived, the door alerts you the moment someone does. A callback URL that a service calls automatically when a specific event happens, instead of the receiver having to poll and check.

**database index**: like a book's index at the back, instead of reading every page to find "Chicago," you flip straight to the listed page numbers. A data structure that lets a database find rows matching a condition quickly, without scanning the entire table.

**migration**: like renovating a house room by room while people still live in it, with a written record of what changed and in what order. A versioned, repeatable change to a database's schema (or data), applied in order so every environment ends up with the same structure.

**container**: like a shipping container that holds the exact same cargo no matter which ship, truck, or port it moves through. A packaged unit of software with everything it needs to run bundled inside, so it behaves the same regardless of what machine it runs on.

**environment variable**: like a sticky note taped to the outside of a machine telling it which mode to run in today, without changing the machine itself. A named value set outside the code (in the operating system or deployment config) that the program reads at runtime, often used for settings that differ between environments.

**secret**: like a house key you don't tape to the front door. A credential (API key, password, token) that must never be visible in code or logs, and is instead injected at runtime from a protected store.

## FDE practice

**forward deployed**: like a mechanic who works at the customer's garage instead of waiting for them to ship the car to a factory. An engineer embedded with (or very close to) the customer's own environment and workflows, building and adapting the product to fit their specific, messy reality, rather than shipping a one-size-fits-all product from a distance.

**discovery**: like a doctor asking questions and running tests before writing a prescription, instead of guessing. The early phase of a project spent understanding what the customer actually needs, what data and systems they have, and what "success" would mean, before any building starts.

**scoping**: like agreeing on exactly what's in and out of a home renovation contract before the first wall comes down. Defining precisely what will and won't be built or delivered, so expectations are explicit on both sides.

**pilot**: like a limited-run test flight of a new product with one friendly airline before opening it to everyone. A small, time-boxed, often single-customer deployment meant to prove the idea works in the real world before wider rollout.

**production**: like the difference between a recipe you tested once in your own kitchen and the version served nightly at a busy restaurant. The live environment where real users depend on the system working correctly, reliably, and continuously, as opposed to a demo, test, or staging environment.

**handoff to customer**: like a contractor walking the homeowner through where the breaker box is and how the thermostat works before driving away. The transfer of a finished (or pilot-stage) system to the customer's own team to operate going forward, including the knowledge they need to run it without you.

**runbook**: like the laminated card taped inside a fuse box telling you exactly what to do if the power goes out. A written, step-by-step guide for operating or troubleshooting a system, meant to be followed by someone (possibly not the original builder) during an incident or routine task.

**SLA (service-level agreement)**: like a pizza place promising delivery within 30 minutes or the pizza's free. A formal commitment about how reliably or quickly a system will perform, often with consequences if it's missed.

**guardrail**: like the rails on a bowling lane that keep a wild throw out of the gutter. A built-in constraint that limits what a system (especially a model-driven one) is allowed to do or say, catching bad outcomes before they reach a user.

**policy gate**: like a permit office that has to sign off before construction can proceed, regardless of how confident the contractor is. A rule-based or human checkpoint that must approve an action before it's allowed to execute, the mechanism behind the P8 pattern in `skills/agent-design-patterns/SKILL.md`.

**human in the loop**: like a self-driving car that still has a person ready to grab the wheel. A design where a person reviews or approves a step before the system proceeds, rather than the system acting fully on its own.

**audit log**: like a bank keeping a permanent record of every transaction, including who approved it and when. An append-only record of what actions were taken, by whom (or what), and when, kept specifically so it can be reviewed later, for debugging, compliance, or trust.
