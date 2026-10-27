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

**MCP (Model Context Protocol)**: like a USB port, one standard plug shape means any tool that fits it works with any laptop, instead of every tool needing its own custom cable. An open standard that defines how a model-facing application talks to external tools, data sources, and services, so a tool built for one AI app can be connected to another without custom glue code for each pairing. Bridge: think of it as an ODBC driver for tools instead of databases, one interface, many backends, and the app doesn't need to know which backend it's talking to.

**A2A (agent-to-agent) protocol**: like two companies agreeing on a shared shipping label format, so a package from either one can be read and routed by the other's warehouse without a phone call first. A standard that lets one agent hand off a task to another agent built by a different team or vendor, describing the request and the result in a shared format both sides already understand. Bridge: it's an API contract, but for handing off open-ended work to another agent instead of calling a fixed function.

**loop**: like tasting a soup, adding salt, tasting again, until it's right. The repeated cycle of a model acting, observing the result, and deciding whether to act again. Bridge: similar to an iterative optimization loop, except the "gradient" is the model's own judgment of the last result, not a computed loss.

**agent loop**: like a chef's routine of tasting the soup, thinking about what's missing, adding an ingredient, and tasting again, done in the same order every single time. The specific four-beat cycle many agent frameworks build on: perceive (take in the current state and any new input), reason (decide what to do about it), act (call a tool or produce output), reflect (check what happened and decide whether to loop again). Bridge: think of it as one pass through a forward-backward-update cycle, except the "update" is a judgment call the model makes about its own last action, not a computed gradient. A mature loop inserts a check between act and reflect, not just after: it verifies the tool's result instead of trusting every result as automatically true, the same discipline the field calls a verified agent.

**loop engineering**: like setting the rules for a game of twenty questions before it starts, what counts as winning, and how many questions you're allowed before you have to stop guessing. Deciding, before an agent loop runs, what "done" looks like (a goal and success criteria) and the hard rules that force it to stop even if it isn't done: a maximum number of iterations, a time or dollar budget, a check for "we're not getting anywhere" (no-progress detection), and a validation pass before the result ships. Bridge: this is early stopping and a validation set, applied to an agent's actions instead of a training run's epochs.

**termination conditions**: like the finish line and the false-start rules that get set before a race begins, not decided mid-sprint. The explicit rules, written down before an agent loop runs, for when it should stop: it reached the goal, it hit a max number of steps, it ran out of budget, or it detected it wasn't making progress. Without these written down ahead of time, a loop's only real stopping rule is "eventually something breaks."

**harness**: like the scaffolding around a construction site that holds tools, ladders, and safety nets in place so workers can actually do their job. The surrounding code that manages the loop, tool execution, context, retries, and limits around a model, everything that isn't the model itself. Bridge: think of it as the training loop and dataloader around a model, except it runs at inference time, every time, forever.

**harness engineering**: like building the scaffolding, ladders, and safety nets around a construction site before the crew shows up, the workers still do the work, but they can't do it safely or repeatably without that structure. The discipline of building the code around a model call: gathering what it needs, executing its requested actions, verifying the results, and retrying when something goes wrong. Bridge: this is training-loop-and-dataloader work, but for inference, and you have to write it fresh for a system that runs forever instead of for a fixed number of epochs.

**orchestration**: like an air traffic controller deciding which plane lands next, based on what's happening right now, not a printed schedule. Control flow where the next step is chosen at runtime (often by a model) rather than fixed in advance by the code's author. See `skills/orchestration-mapping/SKILL.md` for the full test that distinguishes this from a plain call chain.

**model routing**: like a call center sending simple questions to a junior rep and only escalating to a senior specialist when the junior rep is stuck. Sending each request to the cheapest model that can handle it correctly, with a more capable fallback model kept in reserve for requests that need it. Common strategies are cost-based (route by price), latency-based (route by how fast an answer is needed), and tiered (a fixed ladder of models tried in order). Bridge: this is a threshold-based classifier sitting in front of your model calls, except what it's routing to is another model, not a downstream action.

**model drift**: like a GPS that was accurate last year but now keeps sending you down a road that got turned into a park. When a model's behavior on your task quietly gets worse over time, either because the model itself changed (a provider updated it) or because the world it's operating on changed (new kinds of inputs, a shifted user base) while the model and its prompts stayed the same. Bridge: this is concept drift and data drift, the same worry you already have about a deployed classifier, applied to a model you don't retrain yourself.

**context window**: like the size of the desk you're allowed to spread papers out on while you work, anything that doesn't fit has to go in a drawer you can't see. The maximum amount of text (measured in tokens) a model can consider at once, including the system prompt, conversation history, and any retrieved documents. Bridge: a hard resource constraint, similar to GPU memory, everything you want the model to "know" for this call has to fit inside it.

**context engineering**: like packing a carry-on bag for a trip, you can't bring everything you own, so you decide what actually earns a spot before you zip it shut. The discipline of deciding what goes into a model's limited context window on a given turn: gathering candidate information, selecting what's relevant, compressing what's too long, and dropping what doesn't earn its place. Bridge: think of it as feature selection, except the "features" are chunks of text and the budget is a token count, not a column count.

**system prompt**: like the instructions you'd tape to a new employee's monitor on day one, before they start taking calls. The standing instructions given to a model before any user input, setting its role, rules, and tone for the whole session. Bridge: closer to a model's hyperparameters than to a single input row, it shapes every subsequent response, not just one.

**prompt engineering**: like writing a very specific job description before an interview, spelling out the role, the instructions, and a couple of worked examples, so the person walks in already knowing what's expected. The craft of composing a single input to a model well: setting its role, writing clear instructions, and including examples that show the shape of a good answer. Bridge: this is closer to writing a good docstring with a couple of worked examples than to model training, it shapes one call, not the model's weights.

**subagent**: like a specialist a general contractor calls in, an electrician who does one thing well and reports back. A separate agent, with its own prompt, tools, and often its own loop, invoked by another agent to handle a specific part of a task. Bridge: closer to a specialized model in a stacked ensemble than to a helper function, it has its own "judgment," not just its own code path.

**handoff**: like a relay racer passing the baton, the receiving runner now owns the race, not the one who passed it. The moment control (and usually context) passes from one agent or component to another, with the receiver now responsible for what happens next. What actually needs to cross with the baton is the goal, the facts gathered so far, and whatever access the new owner needs, not the whole conversation. And a chain of handoffs needs the same code-enforced ceiling a tool-call loop already needs, a hard cap on how many times a task can be passed along before it's forced to stop or escalate to a person, a relay with a fixed number of legs, not one that can keep adding runners forever.

**state**: like the current score in a game, the one number both players need to see to know what's happening. The data that persists and changes across steps of a process, distinct from any single input or output.

**task state**: like a scoreboard at a construction site that shows which rooms are framed, which are wired, and which are done, updated as work happens instead of guessed at afterward. The live, structured record of where one specific job stands right now: what's been attempted, what succeeded, what failed, and what's left. It's a narrower cousin of the `state` entry above, scoped to a single task's progress rather than the whole system's condition.

**memory**: like a waiter who remembers you take your coffee black, without you saying so every time. State that persists across separate runs or sessions, not just within one, often stored in a database or vector store and read back in on a later call.

**four kinds of memory**: like the difference between what's on your desk right now, what you remember about yesterday's meeting, what you just know without thinking about it, and how your hands know how to type without you spelling out each keystroke. The field usually splits an agent's memory into four kinds: working memory (what's in the context window right now, gone when the session ends), episodic memory (a record of specific past interactions or events, "what happened last Tuesday"), semantic memory (general facts and preferences distilled from experience, "this user prefers short answers"), and procedural memory (a learned sequence of steps for doing something, closer to a saved skill than a fact). Bridge: this maps loosely to a cache (working), a log (episodic), a feature store (semantic), and a saved pipeline (procedural), four different storage jobs that are easy to accidentally lump into one "memory" table.

**graph engineering (nodes, edges, shared state)**: like a subway map, where stations are the places work happens, the lines decide where a train goes next, and the luggage rides along the whole trip. Designing an agent as a set of nodes that do the work (a model call, a tool, a human approval, a router, an eval, a checkpoint), edges that decide what runs next, and a shared state that carries everything between them. Bridge: it is a DAG of pipeline steps, plus loops and a pause for a person, with one table of intermediate results every step reads and writes.

**memory between laps (progress file, commit per lap, fresh context)**: like a relay race where each runner gets a baton and a short note, not the last runner's whole day. What lets a long-running loop keep going without carrying its own confusion forward: a progress file recording what is done and what is next, a commit at the end of every lap so any lap can be undone, and a fresh context at the start of each lap. Bridge: it is checkpointing a training run, where you save the weights and restart clean rather than keeping every intermediate tensor in memory.

**prompts suggest, edges enforce**: like a sign saying "please do not enter" versus a locked door. A rule written only in a prompt is a request the model can ignore, and a rule built as an edge in code, where the next step cannot run until a condition holds, is a guarantee. Bridge: a docstring saying "input must be non-null" versus an assertion that raises when it is.

**scratchpad**: like scribbling math on the margin of a test before writing the final answer. A place (often just part of the prompt) where a model writes down intermediate reasoning that isn't the final answer, sometimes never shown to the user.

## Reliability

**retry**: like redialing a phone number that didn't connect the first time. Automatically attempting a failed operation again, usually with a limit on how many times.

**backoff**: like waiting a little longer each time you redial, instead of hammering redial nonstop. Increasing the delay between retries (often exponentially) so a struggling system gets breathing room instead of getting hammered harder. Bridge: similar to a learning-rate schedule, except it's a wait-time schedule for calls, not a step-size schedule for gradients.

**idempotency**: like pressing an elevator button that's already lit, pressing it again doesn't call two elevators. A property where doing the same operation twice (say, because a retry fired after a slow success) has the same effect as doing it once. Bridge: analogous to a `groupby().first()` dedup step, it's the safeguard against double-processing the same event.

**idempotency key**: like a wristband stamped at the door of an event, if you try to get stamped twice, the second stamp just matches the first instead of getting you in twice. A unique value attached to a request so that if the same request is sent (or retried) more than once, the receiving system can recognize the duplicate and process it only once. Bridge: this is the actual mechanism behind the idempotency property above, a specific token the code checks, not just a design goal you hope holds.

**timeout**: like hanging up on a call that's been on hold too long, instead of waiting forever. A hard limit on how long to wait for a response before giving up and treating it as a failure.

**circuit breaker**: like a fuse box that cuts power the moment it detects too many faults, so you don't burn the house down waiting to find out why. A safeguard that stops calling a failing dependency for a while after it fails repeatedly, instead of retrying it into the ground.

**loop detection**: like noticing you've circled the same block three times and finally admitting you're lost instead of driving a fourth lap. Code that watches an agent's actions for a repeating pattern, the same tool call, the same failed answer, and forces a stop or a different strategy instead of letting it spin.

**rate limit**: like a bouncer who only lets in twenty people an hour no matter how many are in line. A cap on how many requests a client is allowed to make to a service in a given time window. A common way to implement one is a token bucket: it refills at a steady rate, and each request spends one token, so a short burst of requests is fine as long as the bucket has tokens saved up, unlike a hard per-second counter that cuts a burst off immediately.

**fallback**: like a backup generator that kicks in when the power goes out. An alternate path taken when the primary one fails, a cheaper model, a cached answer, a default value, so the whole system doesn't go down with it. Worth keeping separate from model routing, which looks similar in code but solves the opposite problem: routing swaps to a different model on purpose, for capability, because the request needs more than the cheap model can give; a fallback swaps because the primary is down or too slow, for availability, and would gladly have kept using it if it were working. Use the wrong word for the wrong reason and an interviewer will hear it.

**graceful degradation**: like a restaurant running out of the special and still serving you a good meal off the rest of the menu, instead of closing for the night. A system continuing to provide reduced but still useful service when part of it fails, rather than failing completely.

**dead letter**: like a "return to sender" pile for mail nobody could deliver. A queue or storage location where messages that repeatedly fail to process get routed, so they're not silently dropped and someone can inspect them later.

**canary rollout**: like sending one dish from a new recipe out to a couple of tables before putting it on the whole menu, so a problem shows up on two plates instead of two hundred. Releasing a change to a small slice of real traffic first, watching it closely, and only rolling it out further if it behaves.

**shadow deployment**: like a trainee doctor writing their own diagnosis privately, next to the attending's real one, purely to see how often they'd have agreed, without the trainee's diagnosis ever reaching a patient. Running a new version of a system alongside the live one on real traffic, comparing its outputs, but never actually returning its results to users, so you learn how it would have performed at zero risk.

## Evals and quality

**eval**: like a held-out test set, but for behavior instead of a single accuracy number. A structured way of measuring how well a model or agent performs on a set of representative tasks, run repeatably so you can compare versions. Bridge: this is literally your held-out test set, generalized to include tasks that can have more than one "correct" answer.

**golden set**: like the answer key a teacher writes before grading any papers. A curated set of example inputs paired with known-good expected outputs (or acceptance criteria), used as the basis for an eval. Bridge: your labeled validation set, except a person usually has to write or approve the labels because there's no ground truth database to pull them from.

**grader / judge (LLM-as-judge)**: like a second, stricter model asked to mark another model's answer against a rubric. A model (or deterministic rule) that scores an output as part of an eval, standing in for a human reviewer at scale. When the grader itself is a model, the field calls this LLM-as-judge, and it comes with its own catch: the judge's scores are only trustworthy once you've checked them against a set of answers people already graded by hand and confirmed the judge agrees with people often enough to rely on, a step called calibrating the judge. Skip that step and you've just added a second source of unreliable judgment instead of removing the first one.

**rubric**: like the grading criteria a teacher hands out before an essay is due, so grading isn't just a gut feeling. A written, specific set of criteria used to judge whether an output is good, so scoring is repeatable rather than vibes-based.

**regression**: like a car passing inspection last year and failing it this year with nothing obviously changed. A previously-passing eval (or previously-working behavior) that starts failing after a change, signaling something broke.

**offline vs online eval**: like taste-testing a recipe in the kitchen versus watching how customers actually react when it's on the menu. Offline evals run against a fixed golden set before shipping; online evals measure real behavior and outcomes from live traffic after shipping.

**trace**: like a flight recorder's black box, every step, every input, every output, in order, for one specific run. A recorded, step-by-step log of everything that happened during one execution of an agent or pipeline, used to debug what went wrong or right.

**observability**: like a car's dashboard that shows speed, fuel, and engine temperature all the time, not just when something breaks. The general capability of seeing what a running system is doing, traces, logs, metrics, well enough to understand and debug it without guessing.

**latency**: like how long you wait after ordering before food arrives. The time between sending a request and getting a response back.

**p95**: like saying "19 out of 20 customers got their food within this time" instead of just quoting the average, which one very slow order could hide. The value below which 95 percent of measurements fall, used because averages hide bad tail experiences that a max or mean would either hide or overweight.

**cost per task**: like knowing not just how much a meal costs to make, but how much it costs per customer served, so you know if the restaurant is actually profitable. The total spend (model tokens, API calls, infrastructure) divided by the number of times a task is completed, used to judge whether a build is economically viable at scale. In a system with more than one tenant, track and cap this per team or customer too, not only in aggregate, since one noisy caller can otherwise burn through the whole shared budget without anyone noticing until the bill arrives.

## Retrieval

**RAG (retrieval-augmented generation)**: like giving someone an open-book exam instead of asking them to recite everything from memory. A technique where relevant documents are fetched and inserted into a model's prompt before it answers, so it can use information it wasn't trained on or doesn't remember precisely.

**embedding**: like turning a sentence into a set of GPS coordinates, so that similar sentences end up near each other on the map. A numeric vector representation of text (or other data) such that similar meanings end up close together in that vector space. Bridge: same idea as a learned feature vector from an encoder, you're already comfortable with this one.

**vector store**: like a library organized by meaning instead of alphabetically, so "how do I return an item" and "refund process" sit near each other on the shelf even though they share no words. A database optimized for storing embeddings and finding the nearest ones to a query embedding quickly.

**chunking**: like cutting a textbook into index cards instead of trying to hand someone the whole book at once. Splitting long documents into smaller pieces before embedding and indexing them, because a whole document usually doesn't fit (or work well) as a single retrieval unit.

**chunking strategies**: like deciding how to cut those index cards, at even intervals no matter what's on the page, or along the lines where one idea actually ends and the next begins. Fixed-size chunking cuts every N tokens regardless of content, simple but sometimes slices a sentence in half. Semantic chunking cuts at natural breaks like paragraph or section boundaries, so each card holds one complete idea. Sliding-window chunking lets consecutive chunks overlap a little, so an idea that spans a cut isn't lost to either card. The strategy you pick changes what shows up when someone searches.

**hybrid search**: like searching a library by both the exact words in the title and the general topic it's shelved under, then combining both sets of results. Combining keyword-based search (like BM25) with embedding-based similarity search, because each catches things the other misses.

**BM25**: like an old-fashioned card catalog that ranks books by how often and how distinctively your search words appear in them. A classic keyword-ranking algorithm that scores documents by term frequency, weighted so common words count less and rare words count more. Bridge: this is TF-IDF's more refined cousin, the same instinct, tuned better.

**reranking**: like a first-pass librarian who quickly grabs twenty maybe-relevant books, then a second, more careful librarian who reads them closely and puts the best five on top. Taking a larger, cheaply-retrieved candidate set and using a more expensive, more accurate model to reorder it so the best results actually end up first.

**contextual retrieval**: like writing a one-line summary of what chapter an index card came from, right on the card, so it makes sense out of context. Adding a short explanatory blurb to each chunk before indexing it, describing what it's about within the larger document, which measurably improves retrieval accuracy. Bridge: it's feature engineering for chunks, giving the retriever more useful signal than the raw text chunk alone provides.

**grounding**: like a witness who can point to the exact page of the contract instead of just asserting something is true. Tying a model's claims back to specific retrieved source material, so an answer can be checked against something real rather than taken on faith.

**groundedness**: like a news article where every single quote and figure is traceable to a named source, not just the article's general subject being roughly accurate. A stricter, checkable property than grounding in general: every specific claim in an answer can be traced back to a specific piece of retrieved text, not just the answer's overall topic being on target. It's usually what an eval actually measures, claim by claim, rather than a gut sense of the whole answer.

**abstention**: like a good witness saying "I don't know" under oath instead of guessing and sounding confident about it anyway. A model (or a retrieval system) declining to answer when it doesn't have enough grounded information to answer well, counted as a correct, successful outcome in an eval, not as a failure that only gets partial credit.

**recall at k**: like checking whether the one book you actually needed made it onto the librarian's cart of ten candidates, not whether it landed on top of the stack. A retrieval metric that asks whether the correct chunk or document showed up anywhere in the top k results returned, regardless of its exact rank. Bridge: this is your familiar recall metric, redefined over "did the right item make the shortlist" instead of "did the right label get predicted."

**hallucination**: like a witness confidently testifying to something that never happened, and sounding just as sure as when they're right. A model generating a plausible-sounding but false or unsupported statement. Bridge: not a bug in the usual sense, it's the expected behavior of a next-token predictor when it isn't grounded in anything real, which is exactly why grounding and evals matter.

## Safety and permissions

**agent identity**: like an employee badge that says who you are and what you're allowed to touch, so security can tell your actions apart from a coworker's or an intruder's. A credential and a unique identifier assigned to an agent so a system can tell, after the fact, which agent took a given action, separate from the human or service account that deployed it. Bridge: think of it as a service account with its own audit trail, except the "service" sometimes decides on its own what to do next.

**sandboxing**: like letting a toddler experiment with a chemistry set inside a sealed, ventilated box instead of on the kitchen counter, so a mistake stays contained. Running untrusted or risky code, especially model-generated code, inside an isolated environment with limited access to the real filesystem, network, and credentials, so a mistake or a malicious instruction can't reach anything that matters. Bridge: this is your notebook's kernel restart taken seriously, a blast-proof room instead of a chore to remember.

**prompt injection**: like a con artist slipping a forged note into a stack of documents you were asked to read, hoping you'll follow the note's instructions instead of your actual assignment. Text that tries to make a model do something other than what its actual user or operator intended, by disguising instructions as ordinary content. Direct prompt injection comes straight from a user typing it into the chat; indirect prompt injection is smuggled in through something the model reads along the way, a retrieved document, a webpage, a tool's result, that nobody told the model to treat with suspicion.

**RAG access control**: like a librarian who checks your card before handing you a book, every single time, rather than trusting that whoever built the shelves already sorted out who's allowed to see what. Enforcing who is allowed to see which documents at the moment of retrieval itself, not just hoping the documents that got embedded and indexed were already filtered correctly ahead of time. Without this, a model can retrieve and repeat back something the person asking was never supposed to see.

**least privilege**: like giving a substitute teacher a key to the one classroom they're covering, not a master key to the whole school. Granting an agent, or any account, only the specific permissions it needs to do its job, nothing broader, so a mistake or a hijacked action can only reach what it actually needed to touch.

**blast radius**: like asking, before lighting a match, how much of the room would actually burn if it went wrong. How much damage a single failure, bug, or bad action could cause given the permissions and access it has, the thing least privilege and sandboxing are both working to shrink.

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

## Using coding agents well

**instructions file (CLAUDE.md, rules file)**: like the note you leave on the kitchen counter for a house-sitter: where things are, what not to touch, how the finicky door works. A short file a coding agent reads at the start of every session, holding the project's conventions, run commands, and the things that must not change. Bridge: it is the README, written for the agent instead of the next human.

**plan mode (plan-then-execute)**: like asking a contractor to walk you through what they would change before they pick up a hammer. Asking a coding agent to describe the files it would touch and in what order, and to stop there for your review, before any line changes. Bridge: running the pipeline on a sample before the whole dataset.

**review discipline**: like never signing for a delivery without opening the box. The habit of running the verify command yourself, reading every line of the diff against the goal, and checking which files were touched, before accepting an agent's "done." Bridge: never reporting a metric without looking at the confusion matrix.

**parallel sessions (multi-agent work)**: like two contractors working in two rooms that do not share a wall. Running more than one coding-agent session at once, each with its own scoped task and its own files, so they cannot step on each other. Bridge: parallelizing a pipeline by rows that do not depend on each other.

## Shaping the build

**problem discovery**: like a doctor asking where it hurts and for how long before prescribing anything. The work of finding the real problem under a stated request, by asking about what the person does today and what went wrong last time, rather than whether they like your idea. Bridge: asking what decision the analysis will change before choosing the method.

**the Mom Test**: like the rule that your mom will say she loves your idea no matter what, so you ask her about her life instead. Rob Fitzpatrick's set of rules for talking to people about a problem: ask about their past behavior and specifics, never pitch, and treat compliments as noise.

**operability**: like a car that a normal mechanic can service, not one that needs the factory. How easily someone other than the author can run a system, tell when it is broken, and fix the common problems. Bridge: the notebook-to-production gap, seen from the operator's side.

**MVP (minimum viable product)**: like a food truck before a restaurant. The smallest version of a thing you can put in front of a real person to learn whether you are right, chosen when being wrong is cheap and reversible. Bridge: a quick baseline model before the elaborate one.

**reversibility and cost of error**: like the difference between a haircut and a tattoo. The two questions that decide whether to prototype fast or design carefully first: can this be undone, and what does it cost if it is wrong. High cost or hard to reverse means plan first.

**start deterministic**: like using a thermostat, not a butler, to keep the room at 70 degrees. Reaching for plain rules and code before a model, adding a model only where the input is too varied for rules, and adding an agent loop only where the number of steps cannot be known ahead. Ground rule 6 of the patterns skill. Bridge: a linear model before a neural net.

**decisions log**: like the margin notes a good cook leaves in a recipe: why the oven is at 375, what happened at 400. A short, running record of the choices made in a build and the reasons, kept so the next person (or you in six months) can tell a deliberate trade-off from an accident.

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
