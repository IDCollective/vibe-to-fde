---
name: agent-design-patterns
description: The taxonomy of agent and LLM design patterns used to classify what a vibe-coded build is actually doing (single-pass LLM, prompt chain, router, ReAct tool loop, planner-executor, reflection/critique, verified, policy/approval-gated, orchestrator-workers, memory-backed, and deterministic pipeline). Load whenever classifying components, explaining a pattern, or naming what a piece of code is in field terms.
user-invocable: false
---

# Agent design patterns

This skill is the field guide the `pattern-classifier` agent and the `tutor` agent use. Each pattern has five parts: an ELI5 (the analogy you say first), the field definition (the words an FDE uses), the code signatures to look for (how you recognize it in a vibe-coded repo), what it usually lacks (the gaps that show up in Phase 2), and a confidence rule (when to classify versus ask).

Full detection heuristics with example code shapes are in `references/detection.md`. A worked example of a classified build is in `references/worked-example.md`.

Every pattern below ends with a "See it in real code" pointer to a small public project in the resource catalog (most are folders of the AI Engineering Hub, `github-ai-engineering-hub`). Use them when the learner's own build lacks an example of a pattern (Rule 3 in COACH.md says to say so plainly and show the smallest example); read the named file for the shape, and treat what those projects usually lack (iteration caps, schema-checked outputs, evals) as teaching material too. A learner who asks where to even start, before patterns, gets `ai-engineering-hub-roadmap`.

## Ground rules for classification

1. Classify at the component level, not the repo level. One repo can contain a deterministic pipeline, one single-pass LLM call, and one ReAct loop.
2. Every classification cites evidence as `path:line` ranges. No evidence, no classification.
3. Confidence is `high`, `medium`, or `low`. Below `medium`, ask the learner instead of guessing. The question should be concrete: "In `agent.py` around line 80 the model's output is fed back into the prompt. Does that loop run until a condition is met, or a fixed number of times?"
4. A build with no LLM calls at all is classified as `deterministic-pipeline`. That is a legitimate and often correct design. Say so.
5. The learner can overrule you. Record their override in the analysis JSON with `"overridden_by_learner": true` and their reason.
6. Start deterministic. When the learner asks whether to add an agent, the honest default is a workflow with one or two model-driven decision points; autonomy is added only where measured failures justify it.

## The patterns

### P0. deterministic-pipeline

ELI5: A factory line. Input goes in one end, fixed steps happen in a fixed order, output comes out. No step "decides" anything a human did not already hard-code.

Field definition: A program whose control flow is fully determined by code and data, with no language model in the loop. Includes scheduled jobs, ETL, scrapers, API pollers, and alerting scripts.

Signatures: no calls to an LLM SDK (`anthropic`, `openai`, `litellm`, `langchain`, `google.generativeai`, `ollama`, raw HTTPS to a model endpoint); scheduling (`cron`, `schedule`, `APScheduler`, `setInterval`, GitHub Actions `schedule:`); explicit `if/else` branching; HTTP fetches; notifications (`smtplib`, `twilio`, Slack webhooks, `pushover`).

Usually lacks: retries with backoff, idempotency, structured logging, alert deduplication, tests, a health check.

Confidence: `high` when a repo-wide grep for LLM SDKs returns nothing.

See it in real code: `hub-brand-monitoring` in the resource catalog; the platform bucketing in `main.py` is plain string matching with no model, sitting inside an otherwise agentic build; a deterministic step used exactly where it belongs.

FDE lesson: The question "why did you not add an LLM here?" has a strong answer. Make the learner practice giving it.

### P1. single-pass-llm

ELI5: Asking a smart friend one question and taking the first answer.

Field definition: One prompt in, one completion out. No tools, no loop, no feedback. Often wrapped in light pre- and post-processing (template the prompt, parse the answer).

Signatures: exactly one `messages.create` / `chat.completions.create` / `generate_content` call on the path; the result is used directly; no `tools=` argument; no loop around the call.

Usually lacks: structured output (schema-validated response), input validation, a fallback for a malformed response, any eval.

Confidence: `high` when a single call site is found with no loop or tool schema.

See it in real code: `hub-guidelines-vs-traditional-prompt` in the resource catalog; `traditional_llm_prompt.py` is one enormous system prompt and one call, used on purpose as the weak side of an A/B against a real policy gate.

### P2. prompt-chain

ELI5: A relay race. Runner one hands the baton to runner two. Each runner has one job.

Field definition: Several LLM calls in a fixed sequence, where each call's output becomes the next call's input. The order is decided by code, not by the model. (Anthropic's "Building Effective Agents" calls this prompt chaining; it is a workflow, not an agent.)

Signatures: two or more LLM calls in sequence in the same function or pipeline; output of call N appears in the prompt of call N+1; optional programmatic "gate" checks between steps.

Usually lacks: gates between steps (check step 1 before paying for step 2), per-step evals, cost tracking. Without a gate, an early mistake doesn't stay local, it flows silently into every later stage's input and compounds; one bad first draft followed by three unchecked revision passes ends up worse than a single carefully checked pass would have.

Confidence: `high` when the sequence is visible in one file; `medium` when calls are split across modules and the data flow has to be traced.

See it in real code: `hub-deploy-agentic-rag` in the resource catalog; `server.py` runs a researcher agent then a writer agent in a fixed order behind an API; the folder says agentic, the code says prompt chain, which is worth noticing out loud.

### P3. router

ELI5: A receptionist who listens to why you came in and sends you to the right department.

Field definition: An LLM (or a classifier) reads the input and picks which of several downstream handlers, prompts, or models to use. Also called routing or dispatch.

Signatures: an LLM call whose output is matched against a small set of labels, then a `dict` lookup, `match`, or `if/elif` chain selecting a handler; sometimes a cheap model picks and an expensive model executes.

Usually lacks: a fallback route for "none of the above," logging of routing decisions, an eval of routing accuracy, built specifically from mixed or ambiguous requests, not just clean single-intent ones, since routing usually looks fine right up until a request straddles two routes.

Confidence: `high` when the label-to-handler mapping is explicit.

See it in real code: `hub-conversational-support-flow` in the resource catalog; a router model classifies each message into one of four routes, one of which is a plain database lookup with no model, and the router and the conversation run on two different models (the model-routing sub-case).

**Sub-case: model routing.** Like a call center sending simple questions to a junior rep and only pulling in a senior specialist when the junior rep is stuck, this is the same P3 pattern applied specifically to choosing which *model* handles a request, not just which handler or prompt. Signatures: a mapping from task type or a confidence score to model names (`{"simple": "small-model", "complex": "large-model"}`); a cheap model tried first, with escalation to a more expensive model when its confidence is low or it declines to answer; a fallback provider or model swapped in on an API error rather than on the content of the request. FDE lesson: this is one of the cheapest credibility wins a learner can show in an interview, it demonstrates cost-awareness without needing a single line of extra model capability, and interviewers notice when a candidate thought about spend before being asked.

**Sub-case: parallelization.** Like asking three friends the same question and going with whatever most of them say, instead of trusting whichever one answers first. Two different shapes fall under this name, and it's worth keeping them apart: sectioning splits one big job into independent parts that run at the same time and get combined at the end; self-consistency runs the identical prompt several times and takes the most common answer, used when a single call's output is unreliable enough that agreement across tries is worth paying for. Both trade more tokens for either speed (sectioning) or confidence (self-consistency). Usually lacks: an actual measurement that voting improves the eval score over a single call, most builds add self-consistency on a hunch and never check whether it moved the number at all.

### P4. react-tool-loop

ELI5: A cook who tastes, adjusts, tastes again, until the dish is right. Think, act, look, repeat.

Field definition: The model reasons about what to do, calls a tool (function, API, search, code execution), observes the result, and decides whether to call another tool or finish. Named after the ReAct paper (Reason + Act). The Claude and OpenAI tool-use loops are this pattern.

Signatures: an LLM call with `tools=` or a function-calling schema; a `while` or `for` loop that checks `stop_reason == "tool_use"` (or `finish_reason == "tool_calls"`), executes the tool, appends a `tool_result`, and calls again; a max-iteration cap (or, often, none).

Usually lacks: a hard iteration cap, a token or cost budget, tool error handling, tool-result size limits (pagination, so a large result comes back in pages instead of one blob that blows the context budget), tracing of each turn, an eval that checks the final answer rather than "it ran."

Confidence: `high` when the loop and tool schema are both found; `medium` when a framework (LangGraph, Agent SDK, CrewAI) hides the loop and only the tool definitions are visible.

See it in real code: `hub-rag-sql-router` in the resource catalog; `workflow.py` shows the loop in the open: input, gather tool calls, run them, feed results back, repeat, with the model choosing document search or SQL per question.

### P5. planner-executor

ELI5: A project manager writes the to-do list, then hands each item to a worker. The manager does not do the work.

Field definition: One model call produces a plan (an ordered list of steps or subtasks); a separate loop or separate model executes each step, often with tools. Sometimes the planner re-plans after seeing results.

Signatures: a prompt that asks for a plan, steps, or a task list (often as JSON); code that iterates over the plan and dispatches each item; a distinct "execute step" function or agent; optional re-planning call.

Usually lacks: plan validation before execution, a way to stop a bad plan early, per-step success criteria, handling of step dependencies.

Confidence: `high` when plan generation and step execution are clearly separated; ask if the "plan" is just a single-pass output that is never iterated.

See it in real code: `hub-book-writer-flow` in the resource catalog; `main.py` has one crew produce the outline (the plan) and a second crew write each chapter (the execution), dispatched concurrently over the plan.

### P6. reflection-critique

ELI5: Writing a draft, then reading it as your harshest editor, then fixing it.

Field definition: A model produces output; the same or a second model critiques it against criteria; the output is revised. May run one round or loop until the critic is satisfied. Also called self-refinement, evaluator-optimizer, or Reflexion when the critique is stored as memory for the next attempt.

Signatures: two prompts where the second contains the first's output plus words like "critique," "review," "score," "improve"; a loop with a quality threshold or max rounds; sometimes a separate `critic`/`judge`/`reviewer` function.

Usually lacks: a clear stopping rule (loops until budget runs out), a critic rubric that is written down, evidence the critic actually improves outcomes (an eval comparing with and without).

Confidence: `high` when critic and generator prompts are both visible.

See it in real code: `hub-corrective-rag` in the resource catalog; `workflow.py` grades every retrieved chunk yes or no, rewrites the query, and falls back to web search when the grade is no; a critic wrapped around retrieval, in two files.

### P7. verified-agent

ELI5: A student whose homework is checked by the answer key, not by another student. Rerun if wrong.

Field definition: The model's output is checked by something deterministic (a test suite, a schema validator, a compiler, a calculation, a database constraint, a rules engine) before it is accepted. Failure triggers a retry with the error fed back. Distinct from P6 because the checker is not a model.

Signatures: `pydantic` or JSON-schema validation of model output with retry on `ValidationError`; running generated code or SQL and checking for errors; unit tests invoked after generation; `assert` or rule checks feeding error messages back into the next prompt.

Usually lacks: a retry cap, logging of what failed and why, distinguishing "model was wrong" from "checker was wrong," and a check for correlated failure, whether the verifier and the thing it's verifying share the same underlying model or the same blind spot, so agreement between them isn't actually independent evidence.

Confidence: `high` when the validator and the retry loop are both visible; `medium` when validation exists but the retry path is unclear.

See it in real code: `hub-context-engineering-workflow` in the resource catalog; `flow.py` declares a typed schema for the evaluator's output and validates it before the synthesizer sees it; also read `hub-rag-sql-router` for a trust score attached to each answer.

### P8. policy-approval-gated

ELI5: A junior employee who can draft the email but must get a manager's OK before sending it.

Field definition: Certain actions require a check against a policy (allow-list, role, dollar threshold, content filter) or an explicit human approval before they execute. The model proposes; the gate disposes. Often called human-in-the-loop (HITL) when a person is the gate. An approval is scoped to the exact action shown, not to "whatever the model does next," so if the action changes between the approval and the execution, even slightly, the gate has to ask again rather than treat the earlier yes as covering it.

Signatures: a pause or callback before "dangerous" tools (send, delete, pay, deploy); an `approved` flag, a queue, a Slack/email approval message, a `permission` check; a policy table; a "dry run" mode; database-enforced rules the agent cannot bypass.

Usually lacks: a written list of which actions are gated and why, an audit log of approvals, a timeout when nobody approves, tests that prove the gate cannot be skipped, a gate that re-checks at execution time, audit evidence that the authority was still valid when the action ran, and a dry-run mode for any tool with a side effect, one that shows exactly what the action would do without doing it, so a nervous first production run (or a learner) can see the blast radius before committing.

Confidence: `high` when a gate is explicit; `low` when "approval" is just a printed prompt the code ignores.

See it in real code: `hub-build-code-harness` in the resource catalog; `code_harness.py` registers a hook that blocks file writes, test runs, and sandbox commands behind a real yes or no prompt; compare `hub-parlant-conversational-agent`, where the gate is a business rule in plain code the model cannot argue with.

**Permission is not continuing authority.** ELI5: getting a permit to build a deck last spring doesn't mean you're still allowed to start digging today without checking whether the property line moved, the permit expired, or the neighbor filed an objection in the meantime. Being allowed to do something at the moment authority was granted (call that T0) is not the same as still being allowed to do it at the moment the action actually runs (T1), because the data, the policy, who delegated what, or the risk involved may all have changed in between. A mature policy gate re-checks at the execution boundary, right before the action fires, not only at the moment approval was first given, and it leaves evidence (an audit record) showing that the authority was still valid when the action actually ran, not just that it was valid once, earlier. The chain to look for in code: authorization (something was approved), delegation (who that approval actually covers), changing conditions (what could have shifted since), runtime reassessment (does the gate check again, right before execution), execution (the action fires), evidence (a record proving the reassessment happened). A build that only has the first and fifth links, approval once, then execution, whenever later, has a gate in name only.

**Two shapes of gate, and what replaces one when nobody is there.** A gate can be blocking (the program stops and waits for a person at a prompt; simple, and it dies with the process, so it suits an interactive tool run by its author) or durable (the request is written to a store, the workflow pauses, and it resumes later when someone approves, surviving a restart; more work, and the only shape that fits a queue or a workflow others will use). Name which one a build has. And when an agent runs where no human is present (a scheduled job, a headless server), an approval prompt just hangs forever, so mature builds turn the prompt off on purpose and move the protection into the environment instead: least privilege on the credentials, a sandbox for anything that executes, network lockdown, and an audit log. That is a legitimate design, as long as the trade is written down. `hub-openclaw-secure-deployment` in the catalog is a worked example of exactly that trade.

### P9. orchestrator-workers

ELI5: A general contractor who hires a plumber, an electrician, and a painter, tells each what to do, and assembles the house.

Field definition: A central agent breaks the task down and delegates subtasks to specialized agents (workers), each with its own prompt, tools, or model, then combines results. Anthropic's multi-agent research system is the canonical write-up. Distinct from P5 because workers are themselves agents with their own loops, and the orchestrator often decides delegation dynamically. A delegation, end to end, moves through the same five beats every time: a task with a named owner, scoped context (only what that worker needs to see), bounded work (a clear stop), a typed result handed back, and a verify-and-merge step before the orchestrator trusts it. The trade-off to say out loud before building one: this adapts far better to a task that can't be planned in one shot, at the cost of more model calls and a system that's harder to reason about than a fixed chain.

Signatures: multiple agent definitions (classes, prompt files, `Agent(...)` objects, subagent `.md` files); one of them spawns or calls the others; results are merged; shared state (a dict, a database row, a message bus); frameworks like the Claude Agent SDK, LangGraph, CrewAI, AutoGen.

Usually lacks: a clear contract for what each worker returns, cost visibility across agents, a way to know which worker failed, evals per worker, and an actual comparison against a single agent on the same golden set, not just a reason why multiple agents beat one agent with more tools, most multi-agent builds assume the split helps and never run the one-agent version to check. Also usually lacks: a check for whether the orchestrator itself has become the bottleneck, every worker's result funneling through one agent that now has to read, judge, and merge all of it; and a check for duplicate work, two workers quietly covering the same ground because the split wasn't as clean as it looked on paper.

When it helps, beyond the task splitting naturally into distinct domains: the combined reading material for the whole task would blow one context's budget even though any single part fits comfortably, or different parts genuinely need different permissions (one worker needs write access to a database, another only needs to read a webpage), so keeping them as separate agents keeps each one's scope narrow.

A short task brief, written for the worker before it starts, keeps a delegation honest: the objective, which tools it has, the exact shape of the result it must hand back, its budget (tokens, dollars, or time), and what's explicitly out of scope for it to touch.

Confidence: `high` when two or more agents and the delegation call are visible.

See it in real code: `hub-build-code-harness` in the resource catalog; a manager agent delegates to explorer, coder, and tester agents in one readable file; `hub-context-engineering-workflow` shows the same shape with workers running in parallel.

### P10. memory-backed-agent

ELI5: A waiter who remembers you like your coffee black, even weeks later.

Field definition: The agent reads from and writes to persistent state across runs: conversation history in a database, a vector store of past interactions, a scratchpad file, user preferences. Any pattern above can be memory-backed; it is a modifier, not a standalone pattern. RAG (retrieval-augmented generation) over documents is a cousin; classify document retrieval separately as `retrieval` in the orchestration map.

Signatures: reads and writes to a store keyed by user or session before and after LLM calls; vector DB clients (`chromadb`, `pinecone`, `pgvector`, `qdrant`, `faiss`); a `memory` module; summarization of old turns. A checkpointer is a fourth storage shape worth telling apart from the rest: it saves enough of a loop's own state to resume a run after a crash or a restart, which is a different job from remembering a past conversation.

Usually lacks: memory hygiene (what gets forgotten and when), a way to inspect what the agent remembers, privacy handling, tests for memory corruption.

Confidence: `high` when the store and the read-before-write pattern are both visible.

See it in real code: `hub-zep-memory-assistant` in the resource catalog; `agent.py` writes every assistant turn to memory and reads recalled facts into the system message before the next reply; write after, read before, in about forty lines.

## How the patterns combine

These are composable control patterns, not mutually exclusive agent types, a single build can use several at once, layered rather than swapped out for each other. A typical production stack, read bottom to top, looks like: a request comes in, hits routing or a policy check, optionally passes through a planner, reaches an executor that calls tools, optionally loops through reflection, passes a verifier or policy gate, and only then takes its final action. All of that sits on top of state and memory, observability and evals, identity and permissions, guardrails, and human escalation, the supporting layers that make the stack trustworthy rather than just functional.

Real builds stack these. A typical vibe-coded "agent" is P4 (ReAct loop) with a bit of P10 (memory) and no P7 (verification). A mature FDE build is often P9 (orchestrator) whose workers are P4, with P7 on every output that matters and P8 on every action that costs money. When both a deterministic check and a model critique are options for the same output, prefer P7's test over P6's opinion wherever the task allows it: a critic can be talked around, a compiler cannot. Report the stack per component, and then describe the whole in one sentence the learner could say in an interview. The same stack can be read as a graph of nodes, edges, and shared state; see "Reading a build as a graph" in `skills/orchestration-mapping`. The question to ask of any arrow on the map is whether the prompt suggests it or the code enforces it.

## Output contract

The classifier writes, per component, into `.fde/analysis/<build>.json`:

```json
{
  "component_id": "price_checker",
  "name": "Price checker job",
  "files": ["src/check_prices.py"],
  "pattern": "deterministic-pipeline",
  "modifiers": [],
  "confidence": "high",
  "evidence": ["src/check_prices.py:12-48"],
  "eli5": "...",
  "field_definition": "...",
  "why_fde_cares": "...",
  "typical_gaps_present": ["no-retry-backoff", "no-dedup"],
  "questions_for_learner": [],
  "overridden_by_learner": false
}
```

The full schema lives in `skills/orchestration-mapping/references/analysis-schema.json`.

Several of the checks in this section paraphrase ideas from codingmermaid.ai's agent cheat-sheet cards (credited in the resource catalog); nothing is reproduced.
