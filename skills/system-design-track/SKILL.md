---
name: system-design-track
description: Project 1 track: systems architecture for forward deployment. Load when running /vibe-to-fde:project system-design.
user-invocable: false
---

# System design track

This is Phase 4, Project 1. The learner has already broken down their own builds and named the gaps in them. This track teaches the vocabulary and habits of systems architecture, then has them build a small, real system that produces real numbers. Follow `COACH.md`'s rules throughout: ELI5 first, one question at a time in the design session, their build (and this new one) as the textbook, honesty about what is and isn't there.

## Why this matters for forward deployment

Here's the bridge, said plainly, ready to use in conversation: a notebook is one machine, one user, one run. You hit "run all," it works or it doesn't, and if it's slow you just wait. A deployed system is different on every axis that matters: many users at once, not one; failures that happen while people are depending on the answer, not while you're watching; and real money attached to every choice, compute cost, storage cost, the cost of an outage.

FDEs sit with a customer and, often in the first week, get asked to sketch how something will work, on a literal whiteboard. Not "will it work," but "how," with numbers, and with the ability to defend why one choice beats another. That's the skill this track builds.

Every system, no matter how fancy, is built from a small set of pieces. Here they are, ELI5 first, with the bridge back to what a data scientist already knows:

- **API**: like the counter you order at. You don't need to know how the kitchen works, you just need to know what you're allowed to ask for and in what shape. Bridge: it's the function signature of your whole service, the part strangers are allowed to call.
- **Database and indexes**: like a filing cabinet, and the tabs on its folders. The cabinet holds everything; the tabs (indexes) are what let you find the folder you need without opening every drawer. Bridge: an index is doing for a database query what a sorted column does for a fast `.loc` lookup instead of scanning every row.
- **Cache**: like the sticky note on the fridge with a phone number you look up a lot, so you don't call information every time. Bridge: this is memoization, the same idea you already use to avoid recomputing an expensive function, just running in front of a live service instead of inside one Python process.
- **Queue and workers**: like the ticket spool in a busy kitchen, orders come in, get stuck on the spool, and whichever cook is free grabs the next one. Bridge: it's a batch job split across machines, the work that used to be one long-running script becomes a queue of small tasks that several workers chew through in parallel.
- **Load balancer**: like the host at a restaurant who seats you at whichever table has an open server, instead of everyone crowding one waiter. It spreads incoming requests across multiple servers so no single one gets overwhelmed.
- **CDN**: like keeping a copy of the menu at every corner of town instead of making every customer walk to the one kitchen to read it. It serves content from a location near the requester instead of one central server every time.

Two more things make an FDE credible in that whiteboard moment, beyond just naming the boxes:

**Back-of-envelope estimation.** Before you can say a design is good, you need rough numbers: requests per second, storage per year, cost per month. Nobody expects precision, they expect you to reach for numbers instead of vibes. "About 50 requests a second at peak, each response is small, so we're talking kilobytes not megabytes, storage grows by maybe 10GB a year" is a sentence a customer can trust. "It should scale fine" is not.

**Naming the failure mode before being asked.** What happens when the cache is wrong? When a server dies mid-request? When traffic spikes 10x? Say it out loud before the interviewer or the customer has to dig for it. It reads as someone who has actually run something, not just built it once and walked away.

This project is where the curriculum's software engineering fundamentals area gets exercised directly: the trade-offs among cost, scale, reliability, speed, security, and privacy, and the architecture and data-store decisions that hold them (see "What we are building toward" in `COACH.md`, credited there to Andrew Ng, The Batch, DeepLearning.AI).

Check question to end on, in your own words: if your notebook's `predict()` function suddenly had to serve one thousand people at once instead of just you, what's the first thing that would break?

## Learn first

Work through these in order. Say the ELI5 line for each new term as it comes up, even from the video itself, don't assume the video's own explanation counts as done until you can restate it.

1. **`github-system-design-primer`** (about 2 hours). Read the top-level README, then the "system design topics: start here" section. This is the reference you'll come back to for the rest of this track, not something to finish in one sitting.
2. **`youtube-system-design-tradeoffs-1`** (about 30 minutes), and its follow-up **`youtube-system-design-tradeoffs-2`** as optional. This is the fastest path to understanding why almost every system design answer is "it depends," walking through the handful of trade-offs that explain most decisions.
3. **`youtube-system-design-course-freecodecamp`** (3 to 4 hours). It's long. Watch the sections on APIs, databases, caching, and load balancing, and it's fine to skip the rest for now, you'll come back to more of it in later projects.
4. **`fastapi-docs`**: not a video to watch start to finish, a reference to keep open while you build. This is the tool you'll actually use to serve something in the design session below.

**What to write down while you watch**, six terms, in your own words, no copying the video's phrasing: latency, throughput, cache hit vs. cache miss, horizontal vs. vertical scaling, consistency vs. availability, single point of failure.

### Design session prerequisites

Before moving into the design session, the learner should be able to answer these three, in their own words:

1. What is a cache, and when does it lie to you?
2. What does a load balancer do when one of its servers dies?
3. Why would you put a queue between two services instead of having one call the other directly?

If an answer shows a gap, teach that gap right there using the glossary entries in `skills/fde-field-glossary/SKILL.md` (the Systems group) and ask again. Don't move to the design session on a shaky answer.

## Design session

Ask these one at a time, per COACH.md Rule 5. Don't move to the next question until you've gotten an answer or a genuine "I don't know, let's figure it out together."

1. What data do you know well? (Pick something from their own domain, their existing build, or something they'd enjoy working with, not an abstract dataset.)
2. Who would use it, and how often? (One person testing it, versus a thousand people hitting it a minute, changes everything about the design.)
3. What must never be wrong, versus what's allowed to be a little stale? (This is the seed of the consistency vs. availability trade-off, asked in plain language first.)
4. What's your latency budget? (How long can someone wait for an answer before it stops feeling usable?)
5. What would a bad day look like? (A server dies, traffic spikes, the cache goes stale, someone sends garbage input, pick the one that's most likely for their idea.)

### Project menu

Offer these five. Each is sized for a data scientist who knows Python but hasn't built a served system before.

**1. A scoring API.** A FastAPI service that serves predictions from a saved model, backed by a cache (Redis or plain in-memory) and a rate limit. Blocks exercised: API, cache, rate limiting. The trade-off it forces: cache freshness versus speed, how long can a cached prediction sit before it's stale enough to matter. Numbers it produces: p95 latency with the cache on versus off, from a small load test. Stretch: add a second model version behind a flag and route a slice of traffic to it. What an interviewer will ask: "What happens when two requests for the same uncached input arrive at the same instant?"

**2. A batch job queue.** A producer, a queue (Redis, SQLite, or even a plain folder used as a spool), and N workers that score files in parallel, with retries and a dead letter folder for the ones that keep failing. Blocks exercised: queue, workers, retries. The trade-off it forces: how many workers to run, more throughput against more resource cost and more chance of collisions. Numbers it produces: throughput, files processed per minute, at 1 worker versus N workers. Stretch: add a priority lane so urgent files jump the queue. What an interviewer will ask: "A worker dies halfway through a file. What state is that file in now, and how do you know?"

**3. A metrics ingestion pipeline.** An endpoint that accepts events, writes them to a store, aggregates them hourly, and exposes a dashboard endpoint to read the aggregates back. Blocks exercised: API, database, a simple aggregation job. The trade-off it forces: write-heavy versus read-heavy, should you aggregate on write or on read. Numbers it produces: writes per second the ingestion endpoint can sustain, and how long the hourly aggregation takes as the data grows. Stretch: add a second aggregation window (daily) without reprocessing everything from scratch. What an interviewer will ask: "Your aggregation job is running. A new event arrives mid-run for the hour it's currently summing. What happens to it?"

**4. A URL-shortener-style read-heavy service.** A service that maps short codes to long URLs, backed by a cache and a simulated CDN-style edge layer (a second cache in front of the first, standing in for a real CDN). Blocks exercised: API, database, cache, a discussion of hashing and collisions. The trade-off it forces: how you generate the short code, random and check-for-collision versus a counter you encode, and what that costs you at scale. Numbers it produces: read latency with the edge cache warm versus cold. Stretch: add basic click analytics without slowing down the redirect itself. What an interviewer will ask: "Two users request a short code for the same long URL at the same moment. Do they get the same code back, and does that matter?"

**5. An LLM gateway.** A FastAPI (or Go) service every model call routes through, enforcing a per-caller rate limit (a token bucket, specifically, not just a counter) and failing over to a second provider when the primary one errors or times out. Blocks exercised: API, rate limiting, the model-routing sub-case from `agent-design-patterns/SKILL.md` (here used for availability, not cost), and a first real taste of observability, a dashboard, not just a one-off load-test number. The trade-off it forces: fail over immediately on any error (safer, but a slow-but-working provider looks identical to a broken one and gets abandoned too eagerly) versus only failing over after a threshold of repeated failures (fewer false failovers, but a real outage takes longer to route around). Numbers it produces: requests served per provider, failover latency (the extra time a failed-over request took versus a normal one), and p95 latency with and without the gateway in front. Stretch: per-team budgets and rate limits, so one caller's spike can't starve another's quota. What an interviewer will ask: "Your primary provider is degraded but not fully down, slow, not erroring, how does your gateway know to fail over, and how does it know when to fail back?"

A sibling of option 5 worth offering to a learner who liked it: a cost router. The same gateway, with one more job: look at each request and send it to the cheapest model that can handle it at acceptable quality, then keep checking that the routing decision was right (sample routed requests, score them against the expensive model's answer, report how often the cheap route was wrong). That is the model-routing sub-case of the router pattern (`skills/agent-design-patterns/SKILL.md`, P3) built as the product, and it turns the gateway's numbers into a business number: dollars saved per thousand requests at a measured quality cost. Same stack, one extra validator step, and an interviewer question to match: "how do you know the cheap model was good enough, and what does it cost you to find out?"

Recommend project 1 (scoring API) or project 2 (batch job queue) as the default for a data scientist: both sit closest to work they've likely already done (serving a model, running a job over many files), so the new material is the systems layer around code they already understand, not the code itself.

### Filling the spec

Once a project is picked, fill out `templates/PROJECT_SPEC.md` together: problem, what "done" looks like, architecture and components, the key trade-off and what was rejected, the numbers to measure, risks, scope cuts, tools, and estimated time. Don't let any field stay generic, per the template's own guidance a metric with no plan for measuring it doesn't belong yet, and a trade-off has to be a real one, not a fake one dressed up to look like a decision.

## Build plan guidance

Rules for the project-coach building the step-by-step plan for whichever project was chosen:

- **Walking skeleton by step 3.** One endpoint that returns a hard-coded answer, running locally, reachable with a single `curl`. Nothing clever yet, just proof the shape works end to end.
- **One building block per step.** Don't introduce the cache and the queue in the same step. Each new block gets its own ELI5 explanation before any code, per COACH.md Rule 1, and its own small win the learner can see.
- **Measurement harness by the midpoint.** A small load-test script, using `time`, `asyncio`, or `hey`/`wrk` if either is installed, that hits the running service and records p50 and p95. This turns "it feels fast" into a number the learner can defend.
- **One deliberate failure step.** Kill a worker mid-job, fill the cache with stale data on purpose, or send 10x normal traffic at it, then walk through recovering. This is where the failure-mode habit from the "why this matters" section above gets practiced, not just talked about.
- **Every step verifiable by a command.** No step should end on "trust me, it works," each one ends with something the learner can run and see pass or fail.
- **Finish with a numbers step and an architecture diagram.** The final numbers (from the measurement harness, before and after whatever the build's key trade-off was) and a simple ARCHITECTURE diagram showing the components and how requests flow through them.
- **ELI5 before each concept, always**, and keep individual steps to 30 to 120 minutes so a data scientist working around a day job can actually finish one in a sitting.

## Close

For ongoing interview prep, the anchor is **`youtube-bytebytego-channel`**. To be straight about this: the specific video title "System Design Interview Prep" couldn't be verified as a real, findable video, so rather than guess at a link, the ByteByteGo channel itself is the anchor, run by Alex Xu, author of the System Design Interview book series. Once you're there, pick one of its interview walkthrough videos and watch it start to finish.

Five mock-interview questions, specific to whichever project was built, and what each is really testing:

1. "Walk me through what happens, end to end, when a request comes in." Testing: can you actually explain your own architecture out loud, not just point at a diagram.
2. "What's your p95 latency, and what's the single biggest thing driving it?" Testing: whether you measured anything at all, or you're guessing.
3. "What happens when [the component you added last] fails?" Testing: whether you thought about failure before it was demanded of you.
4. "Why this design instead of [the simpler alternative]?" Testing: whether you can defend a trade-off, not just describe a choice.
5. "How would this change if traffic went up 100x tomorrow?" Testing: whether you understand what actually scales in your design and what would fall over first.

Four rules for answering any of these, credited to Bashiri Smith (baswe.ai):

1. **Attach a number.** Not "it got faster," but the actual p95 before and after.
2. **Name the trade-off.** Say what you gave up to get what you chose.
3. **Say how you'd measure it.** Even for something you haven't measured yet, say what number you'd look at and how you'd get it.
4. **Name the failure modes first.** Volunteer them before the interviewer has to dig for them.
