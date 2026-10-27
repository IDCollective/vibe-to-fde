# Interview readiness

This reference backs the knowledge checks now, and the portfolio phase later. It maps the field the learner is entering, gives four rules for any technical answer, and lists the topics an FDE interviewer is likely to probe, each with an ELI5 line and a follow-up question.

## The layer cake orientation

ELI5: think of a layer cake. Each layer sits on top of, and depends on, the one below it. You cannot understand the frosting without knowing there's cake underneath it.

- **AI**, the whole cake. Any system built to do something that normally needs human judgment.
- **ML**, a big layer inside the cake. Systems that improve at a task by learning from data, instead of being told every rule by hand.
- **DL**, a layer inside ML. Learning using many-layered neural networks, good at messy, high-dimensional input like images and text.
- **GenAI**, a layer inside DL. Models that don't just classify or predict a number, they generate new content: text, images, audio, code.
- **LLMs**, a layer inside GenAI. Large language models, generative models specifically trained on huge amounts of text to predict and produce language.
- **RAG**, a technique built on top of LLMs. Retrieval-augmented generation, giving an LLM outside documents to read before it answers, instead of relying only on what it memorized during training.
- **Agentic AI**, the top layer, built on top of LLMs (often using RAG along the way). Systems where the model doesn't just answer once, it decides what to do next, calls tools, and loops.

Instruction for the tutor: use this layer cake in the very first explain or walkthrough session with a learner. Ask them where their own build sits on the ladder before going further. It gives them a place to stand before the vocabulary starts arriving.

## The Core 5 skill areas

ELI5: think of five subjects on a report card for anyone hired to build and ship real AI systems, not just demo them.

- **LLMs and RAG**, ELI5: knowing how to ask a smart-but-forgetful assistant good questions, and how to hand it the right reference material before it answers.
- **Agents and orchestration**, ELI5: knowing how to set up a team of workers (or one worker with a to-do list) so the work actually gets done in the right order.
- **Ops and evaluation**, ELI5: knowing how to tell, with numbers, whether the thing you built is actually working, and keep it working after you ship it.
- **Safety and ethics**, ELI5: knowing where the guardrails need to go so the system doesn't hurt someone or leak something it shouldn't.
- **ML foundations**, ELI5: knowing the basic physics of how these models learn and predict, so you're not just pattern-matching vocabulary.

Credit: the Core 5 grouping is Bashiri Smith's (baswe.ai).

## A second lens: the four skills-map areas

Andrew Ng, writing for DeepLearning.AI's The Batch, groups the same territory into four areas instead of five:

1. **Building and deploying AI applications**: LLMs, context, retrieval, agentic workflows, ML fundamentals, and measuring behavior with discipline.
2. **Software engineering fundamentals**: cost, scale, reliability, speed, security, and privacy, plus the architecture and data-store choices that hold those trade-offs.
3. **Using coding agents well**: their limits, managing their context, planning versus letting them run, and coordinating more than one at once.
4. **Shaping the build**: product sense, business context, MVP versus a careful plan, and owning the problem.

Credit: this second grouping is Andrew Ng's (The Batch, DeepLearning.AI).

The two lenses overlap more than they disagree. The Core 5's "LLMs and RAG," "Agents and orchestration," and "ML foundations" all live inside skills-map area 1; "Ops and evaluation" splits across areas 1 and 2; "Safety and ethics" mostly lives in area 2. What the skills-map view adds that the Core 5 doesn't name on its own is areas 3 and 4: working through a coding agent, and deciding what should get built at all. Use whichever lens fits the moment; they are describing the same job from two directions, not two different jobs.

Two probing questions for area 3, using the same follow-up shape as the topics below:

- "How do you keep a coding agent from wandering off the task you gave it?"
- "When do you plan the whole approach first, and when do you just let the agent try something and see what breaks?"

Two probing questions for area 4:

- "How did you decide what not to build?"
- "Who is the actual user here, and what did they tell you, in their own words?"

## Four rules for any technical answer

Credit: these four rules, in the framing below, follow Bashiri Smith's approach (baswe.ai).

1. **Attach a number.** Don't say "it got faster," say "latency dropped from 4.2s to 1.1s p95." A claim with no number is a guess dressed up as a fact.
2. **Name the trade-off.** Nothing is free. If you chose a bigger model, say what it cost you (money, latency). If you chose a smaller one, say what you gave up (some accuracy on hard cases).
3. **Say how you would measure it.** Even if you haven't measured it yet, say what number you'd look at and how you'd get it. This proves you think in evals, not vibes.
4. **Name the failure modes before being asked.** Volunteer the ways this could break, hallucination, stale data, a runaway loop, before the interviewer has to dig for it. It reads as honesty, not weakness.

## Topics you should be able to explain out loud in two minutes

For each: one ELI5 line, then the probing follow-up an interviewer would likely ask. The tutor should close an explanation of any of these topics with that topic's follow-up as the check-your-understanding question.

**RAG.** ELI5: giving the model an open book instead of making it answer from memory alone. Follow-up: "What happens to your answer quality if the retriever returns the wrong document, and how would you catch that?"

**Chunking strategies.** ELI5: deciding how big to cut the slices of bread before you hand them out, too big and it's unwieldy, too small and each slice loses context. Follow-up: "How did you pick your chunk size, and what did you see change when you tried a different one?"

**Reranking.** ELI5: a second, pickier pass that re-sorts your first rough list of candidates by how well they actually fit. Follow-up: "What's the cost of adding a reranker, and when would you skip it?"

**Hybrid search.** ELI5: using both a keyword search (matching exact words) and a meaning-based search (matching ideas) together, because each catches things the other misses. Follow-up: "Give me a query where keyword search wins and one where semantic search wins."

**Embeddings and vector databases.** ELI5: turning a sentence into a list of numbers that captures its meaning, then storing those number-lists so you can find similar meanings fast. Follow-up: "What happens to retrieval quality when your embedding model doesn't match the kind of text you're searching?"

**Context windows.** ELI5: the size of the desk the model gets to work on, everything it can see at once has to fit on that desk. Follow-up: "What do you do when your relevant information doesn't fit in the context window?"

**Agent architectures.** ELI5: the different shapes a "does things on its own" system can take, from a simple relay race to a full project team. Follow-up: "Why did you pick this architecture over a simpler one?"

**Multi-agent systems.** ELI5: a general contractor with specialist subcontractors, instead of one person trying to do every trade. Follow-up: "What did splitting into multiple agents actually buy you over one agent with more tools? And what happens when your verifier and your worker agree on the wrong answer, how would you even find out?"

**Tool and function calling.** ELI5: giving the model a set of buttons it can press instead of just letting it talk. Follow-up: "What happens if the model calls a tool with a malformed argument, and who catches that?"

**MCP.** ELI5: a common plug shape so any model can talk to any tool without a custom adapter for every pair. Follow-up: "What would you have had to build by hand if MCP didn't exist?"

**Agent evaluation.** ELI5: a report card for a system that takes multiple steps, not just one answer. Follow-up: "How do you evaluate a multi-step agent differently than a single model call?"

**Human in the loop.** ELI5: a manager's sign-off before the junior employee's draft goes out the door. Follow-up: "Which actions in your system needed a human gate, and which didn't, and why?"

**Eval sets and LLM-as-judge.** ELI5: a fixed test with real questions, sometimes graded by another AI trained to grade like a person would. Follow-up: "How did you calibrate your judge against a human, and what bias did you check for?"

**Observability and tracing.** ELI5: a flight recorder for every request, so you can replay what happened when something goes wrong. Follow-up: "Walk me through what you'd look at first when a user reports a bad answer."

**Model drift.** ELI5: the ground shifting slowly under your feet, the world changes but the model's training didn't. This is the same worry as classical dataset drift, wearing an LLM's clothes: the inputs a model sees shift away from what it was built or tuned on, and the tools for catching it are the same ones, watching for feature distribution shift, a PSI or KS test flagging that the incoming data no longer looks like the training data, and a retraining trigger that fires before quality quietly slides. Follow-up: "How would you detect that your model's performance had quietly degraded?"

**Choosing an evaluation metric for classification.** ELI5: picking the ruler that actually measures what a wrong answer costs you, not just the one everyone reaches for by default. Follow-up: "Your classes are 99-to-1 imbalanced. Why is accuracy lying to you, and what would you report instead?"

**Data leakage in a pipeline.** ELI5: grading yourself with the answer key still sitting in the room. Follow-up: "Walk me through one place leakage sneaks into a pipeline that a plain train/test split wouldn't catch."

**Fine-tuning versus RAG versus a bigger prompt.** ELI5: teaching a new employee everything starting on day one, versus hiring someone who already knows the trade and just handing them your company handbook. Follow-up: "What would make you say no to fine-tuning and reach for RAG or a bigger prompt instead, and if you did fine-tune, how would you prove it helped (held-out test set, before and after outputs, regressions recorded)?"

**Prompt templates and few-shot behavior.** ELI5: a form letter with blanks to fill in, instead of writing every letter from scratch. Follow-up: "What happens to your output format if you change the order or the number of few-shot examples in your template?"

**Token and cost optimization.** ELI5: not paying for a limousine when a bicycle gets the job done just as well. Follow-up: "Where did most of your cost actually go, and what did you do about it?"

**Fallbacks and reliability.** ELI5: a backup generator that kicks in the moment the power goes out. Follow-up: "What's your system's behavior when the primary model or tool call fails?"

**Working with coding agents.** ELI5: directing a very fast contractor who can only see what you hand them. Follow-up: "What do you put in the agent's context before you start, when do you ask it for a plan first, and what do you check before you trust what it wrote?"

**Reading an agent as a graph.** ELI5: reading a subway map, where stations do the work, the lines decide where to go next, and the luggage rides along. Follow-up: "Pick one arrow in your system: is it enforced in code or only described in the prompt, and what happens when the model ignores it?"

**Deciding what to build.** ELI5: finding the problem under the request before choosing a solution. Follow-up: "Tell me about a time the right answer was smaller than what was asked for, or was no LLM at all, and how you knew."

**Prompt injection defense.** ELI5: not following instructions that were smuggled into a note you were just supposed to read. Follow-up: "Show me a specific input that could hijack your system, and how you'd stop it."

**RAG access control.** ELI5: making sure the librarian doesn't hand someone a book they're not cleared to read. Follow-up: "How does your retrieval step know which documents a given user is allowed to see?"

**Compliance basics (GDPR, EU AI Act awareness).** ELI5: knowing the traffic laws of the road you're driving on, even if you're not the one who wrote them. Follow-up: "What personal data does your system touch, and what would you need to do if someone asked you to delete theirs?"

**Discovery and scoping (FDE-specific).** ELI5: measuring the room before you buy the furniture. Follow-up: "What's the one question you'd ask a customer before writing a line of code?"

**Pilot to production (FDE-specific).** ELI5: the difference between a working prototype in a demo and something that survives real customers on a bad day. Follow-up: "What broke, or would have broken, when you moved this from a demo to something real users touched?"

**Handoff and runbooks (FDE-specific).** ELI5: leaving a clear note for whoever's on call after you go home. Follow-up: "If you got hit by a bus tomorrow, what would the next person need to know to keep this running?"

**"Why not an LLM here?" (FDE-specific).** ELI5: knowing when a calculator beats a conversation. Follow-up: "Give me an example from your own build where you decided not to use an LLM, and why that was the right call."
