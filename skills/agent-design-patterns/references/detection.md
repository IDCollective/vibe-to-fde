# Detection reference: code shapes per pattern

This is the cheat sheet the `pattern-classifier` agent actually greps against. For each of the 11 patterns from `SKILL.md`, this gives concrete code shapes in Python and JavaScript/TypeScript, plus a "false positives" warning for the shape that looks like the pattern but isn't. Read `SKILL.md` first; this file is the detail, not a replacement.

A reminder before you start: classify at the component level. A repo can and usually does mix several of these. Don't force one label onto the whole thing.

## Ripgrep cheat sheet

Run these from the repo root. They're starting points, not final answers. A hit means "go read this," not "case closed."

```bash
# Any LLM SDK at all (if this returns nothing, you're likely looking at P0)
rg -n "anthropic|openai|litellm|langchain|langgraph|google\.generativeai|ollama|@anthropic-ai|ai/(sdk|core)" --type-add 'code:*.{py,js,ts,jsx,tsx}' -tcode

# Call sites (the moment a prompt goes out and a completion comes back)
rg -n "messages\.create|chat\.completions\.create|generate_content|generateText|streamText|generateObject"

# Tool / function-calling schemas (a sign of P4, P5, P9)
rg -n "tools\s*=|tool_choice|\"type\":\s*\"function\"|function_schema|zodToJsonSchema|z\.object\(" 

# Loop shapes around a call (P4 signature, but check it's not polling)
rg -n "while True|while\s*\(true\)|for .* in range|stop_reason|finish_reason"

# Scheduling (P0 signature)
rg -n "cron|schedule\.every|APScheduler|setInterval|setTimeout.*loop|@repeat|BackgroundTasks"

# Validation / structured output (P7 signature)
rg -n "pydantic|BaseModel|ValidationError|zod|z\.object|\.parse\(|instructor\.|with_structured_output"

# Agent frameworks (P4/P5/P9 signature, the loop is hidden inside these)
rg -n "langgraph|StateGraph|crewai|Crew\(|Agent\(|AutoGen|autogen|claude_agent_sdk|claude-agent-sdk|query\(" 

# Memory / vector stores (P10 signature)
rg -n "chromadb|pinecone|pgvector|qdrant|faiss|redis.*session|conversation_history|memory\." 

# Gates and approvals (P8 signature)
rg -n "approved|approval|human_in_the_loop|hitl|dry_run|permission_mode|require_approval"

# Multiple agent definitions (P9 signature)
rg -n "class .*Agent|Agent\(|subagents?/|\.md.*agent" --glob '*.md' --glob '*.py' --glob '*.ts'
```

---

## P0. deterministic-pipeline

**ELI5 reminder:** a factory line, nothing decides anything on its own.

Python shapes:
```python
import schedule, time
def check_prices(): ...
schedule.every(15).minutes.do(check_prices)

# or
if __name__ == "__main__":
    while True:
        run_once()
        time.sleep(900)
```

JS/TS shapes:
```javascript
setInterval(checkPrices, 15 * 60 * 1000);
// or a cron string in a package.json script / GitHub Actions "schedule:"
```

The tell: no import of any LLM SDK anywhere in the call graph, plus explicit `if/else`, fixed-order function calls, HTTP fetch libraries (`requests`, `httpx`, `fetch`, `axios`), and notification libraries (`smtplib`, `nodemailer`, a Slack webhook `POST`).

**False positives:** none really, this is the default when nothing else matches. The risk runs the other way: don't undersell a genuinely complex deterministic pipeline (retries, dedup logic, a real state machine) just because it has no LLM. Note that complexity in the gaps analysis instead.

---

## P1. single-pass-llm

**ELI5 reminder:** ask a smart friend one question, take the first answer.

Python:
```python
response = client.messages.create(
    model="claude-...", max_tokens=500,
    messages=[{"role": "user", "content": prompt}]
)
summary = response.content[0].text
```

JS/TS:
```typescript
const { text } = await generateText({
  model: anthropic("claude-..."),
  prompt: userPrompt,
});
```

or with OpenAI:
```javascript
const completion = await openai.chat.completions.create({
  model: "gpt-...",
  messages: [{ role: "user", content: prompt }],
});
```

The tell: exactly one call site on the execution path, no `tools=`/`tools:` argument, the result flows straight into formatting or storage, no loop wraps the call.

**False positives:** a single call inside a function that itself gets called in a loop by the *surrounding* deterministic code (e.g., once per row in a CSV) is still P1 at the component level, it's a single-pass call, just invoked repeatedly by something else. Don't mistake the outer loop for a ReAct loop; check whether the model's own output decides whether to call again. If the outer loop is just "for each row, do one call," that's P1 wrapped in P0, not P4.

---

## P2. prompt-chain

**ELI5 reminder:** a relay race, baton passed hand to hand.

Python:
```python
draft = client.messages.create(..., messages=[{"role": "user", "content": outline_prompt}])
edited = client.messages.create(..., messages=[{"role": "user", "content": f"Edit this: {draft.content[0].text}"}])
```

JS/TS:
```typescript
const { text: draft } = await generateText({ model, prompt: outlinePrompt });
const { text: edited } = await generateText({ model, prompt: `Edit this: ${draft}` });
```

The tell: two or more call sites where you can trace call N's output string landing inside call N+1's prompt, and the sequence is fixed by the surrounding code (no branching based on a label, no loop condition tied to quality).

**False positives:** if there's a check between the calls that can stop the chain early ("if draft.length < 10, bail"), that's still P2, a gate between chain steps doesn't make it P6 or P7 unless the check is specifically validating against a schema/test (then it's P7) or a model is critiquing the output (then it's P6). If the calls don't have a fixed order but are picked by matching a label, that's P3, not P2.

---

## P3. router

**ELI5 reminder:** a receptionist who sends you to the right department.

Python:
```python
label = classify(user_input)  # one cheap LLM call, or a small classifier
handlers = {"billing": handle_billing, "support": handle_support, "sales": handle_sales}
handlers.get(label, handle_default)(user_input)
```

JS/TS:
```typescript
const { object: { intent } } = await generateObject({ model, schema: intentSchema, prompt: input });
switch (intent) {
  case "billing": return handleBilling(input);
  case "support": return handleSupport(input);
  default: return handleDefault(input);
}
```

The tell: an LLM call whose output is a small closed set of labels, immediately followed by a `dict.get`, `switch`, `match`, or `if/elif` chain that picks a handler by that label.

**False positives:** an `if/elif` chain on a value that came from user input directly (not from a model call) is plain deterministic branching, not P3, there's no model doing the classifying. And a router that picks between prompts but then just runs one single-pass call per branch is still P3 (the routing is the pattern, not what happens after).

---

## P4. react-tool-loop

**ELI5 reminder:** a cook who tastes, adjusts, tastes again.

Python:
```python
messages = [{"role": "user", "content": task}]
while True:
    response = client.messages.create(model=model, tools=tools, messages=messages)
    if response.stop_reason != "tool_use":
        break
    for block in response.content:
        if block.type == "tool_use":
            result = run_tool(block.name, block.input)
            messages.append({"role": "user", "content": [{"type": "tool_result", "tool_use_id": block.id, "content": result}]})
```

JS/TS (raw OpenAI style):
```typescript
while (true) {
  const completion = await openai.chat.completions.create({ model, tools, messages });
  const msg = completion.choices[0].message;
  if (msg.finish_reason !== "tool_calls") break;
  for (const call of msg.tool_calls) {
    const result = await runTool(call.function.name, JSON.parse(call.function.arguments));
    messages.push({ role: "tool", tool_call_id: call.id, content: result });
  }
}
```

Vercel AI SDK (loop hidden inside the SDK):
```typescript
const { text } = await generateText({
  model, tools, maxSteps: 5,   // <- the loop is here, not visible as a while
});
```

Claude Agent SDK (loop fully hidden):
```typescript
for await (const message of query({ prompt: task, options: { tools } })) { ... }
```

The tell: `tools=`/`tools:` on the call, plus either a visible `while`/`for` around it checking `stop_reason`/`finish_reason`, OR a framework parameter (`maxSteps`, `max_iterations`) that says "the SDK loops for you." When the framework hides the loop, confidence drops to medium, you're inferring the loop exists from the presence of tool schemas plus a framework known to loop.

**False positives:** a `while True` around a `fetch`/`requests.get` with no LLM call inside it is polling (P0), not ReAct, the giveaway is there's no model deciding whether to continue. A single tool call with no loop around it at all (call once, get result, done, no second model turn) is not P4; it's closer to P1 with a tool bolted on, unless the model can genuinely choose to call again and sometimes does.

---

## P5. planner-executor

**ELI5 reminder:** a project manager writes the to-do list, workers execute it.

Python:
```python
plan_response = client.messages.create(..., messages=[{"role": "user", "content": planning_prompt}])
plan = json.loads(plan_response.content[0].text)  # e.g. {"steps": [...]}
for step in plan["steps"]:
    execute_step(step)  # may itself call an LLM or a tool
```

JS/TS:
```typescript
const { object: plan } = await generateObject({ model, schema: planSchema, prompt: planningPrompt });
for (const step of plan.steps) {
  await executeStep(step);
}
```

LangGraph shape (plan and execute as separate graph nodes):
```python
graph.add_node("planner", plan_node)
graph.add_node("executor", execute_node)
graph.add_edge("planner", "executor")
```

The tell: one call/prompt that is explicitly asking for a plan (look for words like "steps," "plan," "task list" in the prompt, or a schema with a `steps` array), and a distinct loop or function that walks that plan and dispatches each item, the dispatching code is separate from the planning code.

**False positives:** if the "plan" is generated but then just concatenated into a single follow-up prompt and never iterated over programmatically, that's P2 (prompt chain), not P5, the planning step has to actually control execution, not just be a nicer-sounding first draft.

---

## P6. reflection-critique

**ELI5 reminder:** write a draft, read it as your harshest editor, fix it.

Python:
```python
draft = generate(prompt)
critique = generate(f"Critique this against the rubric: {rubric}\n\n{draft}")
if "PASS" not in critique:
    draft = generate(f"Revise based on this critique: {critique}\n\n{draft}")
```

JS/TS:
```typescript
let draft = await generateText({ model, prompt });
const critique = await generateText({ model, prompt: `Review this: ${draft.text}` });
if (needsRevision(critique.text)) {
  draft = await generateText({ model, prompt: `Revise using: ${critique.text}\n\n${draft.text}` });
}
```

The tell: two prompts, where the second one's text contains words like "critique," "review," "score," "grade," "improve," and the second call's output feeds back into a third call that revises the first output. Sometimes wrapped in a loop with a max-rounds counter or a quality threshold check.

**False positives:** a second call that just formats or translates the first call's output (no evaluative language, no revision) is P2, not P6, the second step has to be judging quality, not just transforming format. Also don't confuse this with P7: if the "critique" is actually a deterministic check (a test passing, a schema validating) rather than a model's judgment, it's P7.

---

## P7. verified-agent

**ELI5 reminder:** homework checked by the answer key, not by another student.

Python:
```python
from pydantic import BaseModel, ValidationError

class Order(BaseModel):
    sku: str
    qty: int

for attempt in range(3):
    raw = generate(prompt)
    try:
        order = Order.model_validate_json(raw)
        break
    except ValidationError as e:
        prompt = f"{original_prompt}\n\nYour last answer failed validation: {e}. Try again."
```

JS/TS:
```typescript
import { z } from "zod";
const OrderSchema = z.object({ sku: z.string(), qty: z.number() });

for (let attempt = 0; attempt < 3; attempt++) {
  const { object } = await generateObject({ model, schema: OrderSchema, prompt }).catch(handleFail);
  // AI SDK's generateObject retries/validates against the zod schema itself
}
```

Also common: generated SQL or code is actually *executed* and the error message is fed back:
```python
result = run_sql(generated_sql)
if result.error:
    generated_sql = generate(f"This SQL failed: {result.error}\n\nFix it: {generated_sql}")
```

The tell: a schema (`pydantic.BaseModel`, `zod`), a `try/except ValidationError` or `.catch()`, or an actual execution step (running code, SQL, a calculation) whose *deterministic* pass/fail result is what triggers a retry, not a model's opinion.

**False positives:** `generateObject`/`with_structured_output` used once with no retry loop on failure is just P1 or P2 with structured output, not P7, the verified-agent pattern needs the retry-on-failure loop, not just the schema. And if the thing checking the output is another model call judging quality, that's P6, not P7, the checker in P7 must be deterministic.

---

## P8. policy-approval-gated

**ELI5 reminder:** the junior employee drafts, the manager approves before it sends.

Python:
```python
action = decide_action(context)
if action.type == "send_payment":
    if not is_approved(action, user):
        queue_for_approval(action)
        return
execute(action)
```

JS/TS:
```typescript
if (action.type === "delete" && !action.approved) {
  await notifySlackForApproval(action);
  return;
}
await execute(action);
```

Claude Agent SDK / MCP style:
```typescript
options: { permissionMode: "acceptEdits" | "manual", canUseTool: async (tool, input) => { ... } }
```

The tell: a check that runs specifically before a "dangerous" action (send/delete/pay/deploy) and can actually block it, a stored `approved` boolean, a queue, a webhook to a human, a `permission_mode` argument passed to an agent framework, a policy table looked up before executing.

**False positives:** a `print("About to send email, are you sure?")` with no code path that actually stops execution if the answer is no is not a real gate, flag it as `confidence: low` and describe it as "cosmetic approval" in the gaps notes, since the code ignores the human either way. Also, ordinary input validation ("is this email address well-formed") is not a policy gate; the gate has to be about permission to act, not correctness of data.

---

## P9. orchestrator-workers

**ELI5 reminder:** a general contractor hiring a plumber, an electrician, a painter.

Python (CrewAI):
```python
from crewai import Agent, Task, Crew
researcher = Agent(role="researcher", goal="...", tools=[search_tool])
writer = Agent(role="writer", goal="...")
crew = Crew(agents=[researcher, writer], tasks=[research_task, write_task])
crew.kickoff()
```

Python (AutoGen):
```python
from autogen import AssistantAgent, GroupChat
researcher = AssistantAgent(name="researcher", ...)
writer = AssistantAgent(name="writer", ...)
groupchat = GroupChat(agents=[researcher, writer], ...)
```

JS/TS (LangGraph):
```typescript
const graph = new StateGraph(State)
  .addNode("orchestrator", orchestratorNode)
  .addNode("worker_a", workerANode)
  .addNode("worker_b", workerBNode)
  .addConditionalEdges("orchestrator", route, ["worker_a", "worker_b"]);
```

Claude Agent SDK subagents:
```
.claude/agents/researcher.md
.claude/agents/writer.md
```
with a lead prompt that references and dispatches to them.

The tell: two or more distinct agent definitions (classes, `Agent(...)` objects, or subagent `.md` files each with their own prompt/tools), plus a piece of code (an orchestrator agent, a graph, a crew manager) that decides which one runs and merges what comes back. The key difference from P5: the workers are themselves agents with their own loops and tools, not just plain function calls.

**False positives:** calling three separate single-pass LLM functions in sequence, where each function is just a wrapper around one `messages.create` call with no tools or loop of its own, is P2 (prompt chain), not P9, the workers have to be agent-shaped (their own tools/loop), not just named functions. Don't let naming ("agent_one", "agent_two") fool you; read what each one actually does.

---

## P10. memory-backed-agent

**ELI5 reminder:** a waiter who remembers you like your coffee black, weeks later.

Python:
```python
history = db.get_conversation(user_id)
response = generate(messages=history + [{"role": "user", "content": new_message}])
db.save_conversation(user_id, history + [new_message, response])
```

or with a vector store:
```python
import chromadb
collection = chromadb.Client().get_collection("past_interactions")
relevant = collection.query(query_texts=[user_message], n_results=5)
```

JS/TS:
```typescript
const history = await redis.get(`session:${userId}`);
const { text } = await generateText({ model, messages: [...history, newMessage] });
await redis.set(`session:${userId}`, JSON.stringify([...history, newMessage]));
```

The tell: a read from a store keyed by user/session *before* the LLM call, and a write back to that same store *after* the call, the round trip is what makes it memory, not just a single log write. Vector DB client imports (`chromadb`, `pinecone`, `pgvector`, `qdrant`, `faiss`) are a strong signal when paired with a query call feeding into a prompt.

**False positives:** writing every interaction to an application log or analytics table (write-only, never read back into a prompt) is observability, not memory, don't tag it P10. And a RAG lookup over a fixed document corpus (not per-user, not conversational) should be tagged with the `retrieval` modifier or the `retrieval` kind in the orchestration map, not P10, P10 is specifically about the agent's own state persisting across turns or runs.

---

Remember: P10 (`memory-backed-agent`) is a modifier, not a standalone pattern, always attach it to whatever base pattern (P1 through P9) the component otherwise is, in the `modifiers` array.
