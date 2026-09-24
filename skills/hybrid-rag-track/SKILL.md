---
name: hybrid-rag-track
description: "Project 2 track: a hybrid RAG system with evals and loop engineering built in from day one. Load when running /vibe-to-fde:project hybrid-rag."
user-invocable: false
---

# Hybrid RAG track

This is the field guide for Project 2. The learner builds a real retrieval-augmented generation (RAG) system, but the point of this track is not "make search work." It is to make the learner measure retrieval and answer quality as two separate things, from the first walking skeleton onward, so the habit is load-bearing by the time they interview.

Follow `COACH.md` throughout: ELI5 before any term is used, one question at a time in the design session, their own build (once it exists) becomes the textbook, and no phase is complete until they can explain it back in their own words.

## Why this matters for forward deployment

RAG is the single highest-volume pattern an FDE ships. Almost every customer has some pile of documents (manuals, policies, tickets, contracts, wikis) and wants a system that can answer questions against them. It is also the pattern most often shipped badly: a demo that looks great on five hand-picked questions and falls apart the moment a real user asks something the demo never covered. The difference between the two is not a smarter model. It is measurement.

ELI5 for RAG itself: imagine two students taking the same exam. One has to answer from memory alone, a closed-book exam. The other gets to bring the textbook in and look things up before answering, an open-book exam. RAG is giving the model an open-book exam: before it answers, the system fetches the pages that are actually relevant and hands them to the model along with the question.

An open-book exam only helps if the student flips to the right page. That is the whole game in RAG, and it is why this track exists.

### The eight-stage pipeline, one line each

1. **Ingest**, pulling in the raw documents, breaks when parsing mangles a table or a scanned page.
2. **Chunk**, splitting documents into pieces small enough to retrieve, breaks at a boundary that cuts a fact in half.
3. **Embed**, turning each chunk into a vector, breaks when the embedding model doesn't match the kind of text it's searching.
4. **Index**, storing those vectors for fast lookup, breaks when it goes stale after documents change and nobody re-indexes.
5. **Retrieve**, pulling the top candidates for a query, breaks when top k is too small and the right chunk never makes the shortlist.
6. **Rerank**, re-ordering the shortlist by a more careful check, breaks when it's skipped and a mediocre-but-common match crowds out a rare, better one.
7. **Assemble prompt**, putting the chosen chunks into the model's context with the query, breaks when instructions and retrieved data are jumbled with no clear labels.
8. **Generate plus post-checks**, the model answers and something verifies it, breaks when nothing checks that the answer is actually grounded in what was retrieved.

### Three ways to answer a question, and why this track picks one

This track builds one specific shape, but it is worth knowing the other two exist, so the choice reads as a choice instead of the only option anyone thought of. In plain words: **two-step retrieve-then-answer** is what this track builds, the system always looks things up first, then answers, in that fixed order, like always checking the manual before answering a customer's question. **Agentic retrieval** is the same idea but the model decides for itself, per question, whether to look anything up at all, and can go looking again if the first search came up short, the way a person might just answer from memory for an easy question but flip open the manual for a hard one. **Lookup instead of retrieval** is for questions that were never a search problem in the first place: "what's my order status" or "how many tickets did we close last week" has one exact right answer sitting in a database or behind an API, and no amount of chunking and reranking beats just querying it directly; `hub-rag-sql-router` is the worked example, a router that sends a question to SQL or to document search depending on which one it actually is. Knowing which of the three a question needs, before building, is itself part of the job.

### ELI5: hybrid search

Picture a librarian who is good at two different things. Ask her what you mean, "something about returning a broken item," and she can find books about that idea even if none of them use those exact words, because she understands meaning. Ask her for "part number 4471-B" and she can go straight to it because she also knows how to search on exact text. A hybrid search system does both: dense vector search, which matches by meaning, and BM25, an exact-term keyword search, running side by side. Their two ranked lists get merged by reciprocal rank fusion (RRF), a simple piece of math that rewards a chunk for showing up near the top of either list, so neither kind of match gets buried by the other.

### ELI5: reranking

The first librarian grabs fifty maybe-relevant books off the shelf fast. A second librarian, slower and much more careful, actually reads each of those fifty and puts the best few on top. That second pass is reranking: a more expensive model looks closely at only the shortlist, not the whole library, and reorders it so the best matches genuinely end up first.

### Why evals split retrieval quality from answer quality

If the right page never made it into the student's hands, no amount of exam-writing skill saves the answer. That's the whole reason this track insists on measuring retrieval and generation separately. A bad answer can come from two very different places: the retriever handed over the wrong chunks (a retrieval problem, fixed by better chunking, indexing, or search), or the retriever did its job and the model still botched or ignored what it was given (a generation problem, fixed by prompting or the model itself). Grading only the final answer hides which one happened, and you end up tuning the wrong layer for weeks.

Credit: the framing "measure retrieval first" and "evaluate each layer separately" in this track follows the production framing Bashiri Smith teaches at baswe.ai.

**Data-science bridge.** An eval set is just a held-out test set for behavior instead of a single accuracy score. Recall at k is the recall you already know, redefined over "did the right chunk make the top k results," not "did the model predict the right label." The golden set is your labeled validation data, a fixed set of questions with a known-good answer or known-good source chunk attached, except here a person usually has to write or approve the labels because there's no ground-truth table to pull them from.

### Loop engineering in RAG

RAG systems need a loop, not just a straight pipeline, because "no good chunk found" is a real outcome the system has to handle on purpose, not by accident. Three pieces, decided in code before the system runs, not left to the model to improvise:

- **A retrieval confidence gate.** If the best retrieved score is low, the system abstains, "I don't have enough to answer that," instead of guessing off a weak match. Abstaining on a genuinely unanswerable question counts as a correct, successful outcome in an eval, not a failure.
- **One retry with a rewritten query.** If the first retrieval comes back weak, the system gets exactly one more shot with a reformulated query, not an open-ended number of tries.
- **Hard caps enforced in code.** A retry limit that's actually a `if attempts >= 1: break` in the code, not a line in the prompt asking the model to be reasonable about it.

Check question before moving on: "If your retriever's top score for a query is low, what should your system do, and where in the code does that decision actually live?"

This project is the main place the curriculum's building-and-deploying-AI-applications area gets exercised: retrieval, agentic behavior in the loop gate and retry, and the disciplined, split evaluation this track insists on (see "What we are building toward" in `COACH.md`).

## Learn first

Work through these in order. Each one earns its spot: read or watch it, then write down the terms listed after it before moving to the next.

1. **`anthropic-contextual-retrieval`** (~30 min). Anthropic's own explanation of adding a short blurb to each chunk before indexing it, so a chunk still makes sense once it's ripped out of its document.
2. **`youtube-hybrid-search-guide`** (~30 min). Watch BM25, embeddings, and reranking actually work together in one walkthrough, not as three separate ideas.
3. **`weaviate-fusion-algorithm`** (~15 min). The short, clear explanation of reciprocal rank fusion, the math that merges a keyword list and a vector list into one ranking.
4. **`sbert-cross-encoder-reranking`** (~15 min). Why you retrieve a wide net cheaply first, then rerank only that shortlist with a slower, more accurate model.
5. **`hamel-husain-your-ai-product-needs-evals`** (~30 min). The case for why "it feels like it's working" is not good enough, and what a real eval set looks like.
6. **`ragas-docs`** (skim, ~20 min). The home base for a library built specifically to score a RAG pipeline's retrieval and generation, not just eyeball the outputs.
7. **`github-hybrid-rag-example`** (read the code, ~45 min). A real repo combining contextual retrieval, hybrid search, and reranking. Read it for how the pieces actually connect, not to copy it wholesale.
8. **`chroma-homepage`**, as the build reference for a simple, open-source place to store and query embeddings.
9. **`hub-simple-rag-workflow`** (read the code, ~20 min). The smallest honest RAG, fully local, with its own small retrieval eval notebook. Read it before the skeleton step so the learner knows what "minimum" looks like.
10. **`hub-corrective-rag`** (read the code, ~30 min). Two files that grade retrieved chunks, rewrite the query, and fall back to web search: the loop-engineering shape steps 6 and 7 of the build plan ask for, and a good place to spot the missing retry cap.
11. **`hub-eval-and-observability`** (skim, ~20 min). Per-call tracing plus hallucination, context precision, and context recall scored on a real question set; the vocabulary for steps 3, 8, and 9.

**Six terms to write down** as you go, in your own words: hybrid search, BM25, reciprocal rank fusion, reranking, recall at k, groundedness.

### Design session prerequisites

Before the design session, be ready to answer these three, in your own words:

1. Why would BM25 find something a vector search misses?
2. What does recall at 5 mean, and how would you actually compute it?
3. What should the system do when the best retrieval score is low?

## Design session

Ask these one at a time, per Rule 5 in `COACH.md`. No question is required; "no problem, I'll figure that out as we build" is a fine answer and the session moves on.

1. What documents do you actually have and care about? Your own notes, a manual, a policy set, public docs, something else entirely?
2. Who asks questions of them, and what kinds of questions?
3. What would a wrong answer cost? A minor annoyance, a wasted hour, something worse?
4. Do answers need citations, a pointer back to the source they came from?
5. What is the latency budget, how long can someone wait for an answer?
6. Local models, or an API?

### Project menu

Every option below includes evals and the loop gate as non-negotiable parts of the build, not a stretch goal. Recommend option 1 as the default unless the learner's answers above clearly point somewhere else.

**1. "Ask my docs" (default).** Hybrid RAG over the learner's own corpus, a folder of markdown or PDFs. BM25 (`rank_bm25` or SQLite FTS5) plus a local embedding model or an API, RRF fusion, a cross-encoder reranker, a citation-required prompt, a retrieval confidence gate with abstention, a golden set of 50 questions labeled with their source chunks, retrieval metrics (recall at 5, MRR) and answer metrics (groundedness, citation validity) via RAGAS or a hand-rolled judge on a 3-point rubric, and a small trace log per query.
- Blocks exercised: chunking, hybrid search, reranking, the confidence gate, the full eval split.
- Trade-off forced: local embedding model (cheap, private, weaker) versus an API embedding model (better quality, costs money, sends the learner's own notes out over the network).
- Numbers produced: recall at 5, MRR, groundedness rate, citation validity rate.
- Stretch: add contextual retrieval (the blurb-per-chunk trick from the first anchor) and show the recall move.
- What an interviewer will ask: "What happens to your answer quality if the retriever returns the wrong document, and how would you catch that?"

**2. "Policy assistant with access control."** Same core as option 1, plus per-document permissions enforced at retrieval time (not just at ingest) and an audit log. For the learner working in a regulated setting.
- Blocks exercised: everything in option 1, plus RAG access control and an audit log.
- Trade-off forced: filtering by permission before ranking (slower, always correct) versus after ranking (faster, risks a near-miss where a restricted chunk almost leaks through before being dropped).
- Numbers produced: everything from option 1, plus a permission-leak test rate (does a restricted document ever appear in a response to a user who shouldn't see it, measured on a deliberate test set of denied queries).
- Stretch: a second role with different permissions, run the same golden set against both roles and confirm the answers actually differ where they should.
- What an interviewer will ask: "How does your retrieval step know which documents a given user is allowed to see?"

**3. "Support triage RAG."** RAG plus a router that classifies the incoming question and escalates to a human queue when confidence is low, instead of answering.
- Blocks exercised: everything in option 1, plus a router pattern and an escalation path.
- Trade-off forced: a stricter confidence threshold (more escalations, fewer bad answers reach a customer) versus a looser one (fewer escalations, more risk of a confident wrong answer).
- Numbers produced: everything from option 1, plus escalation rate and, on a labeled slice, how many escalations were actually necessary versus how many a slightly better retriever could have answered.
- Stretch: log the escalated questions and use them to grow the golden set over time.
- What an interviewer will ask: "The model answers confidently with no relevant context, what do you do?"

### Spec fields to fill

Use `templates/PROJECT_SPEC.md`. For this track, fill these fields specifically:

- **Problem**: who has this problem and what actually hurts about it today, in the learner's own words.
- **What done looks like**: three checkable bullets.
- **Architecture and components**: the pipeline stages that apply, and the concrete technology for each.
- **Trade-off and alternative**: one real trade-off, chosen and rejected, with the honest reason.
- **Numbers**: at minimum, recall at 5, groundedness rate, abstention rate, p95 latency, and cost per query.
- **Risks**: what could go wrong, and what observation would change the design.
- **Scope cuts**: what's deliberately out, said plainly.
- **Tools**: the language, libraries, and any framework already committed to.
- **Time**: an honest estimate.

## Build plan guidance

Every step below should take 30 to 120 minutes. ELI5 the concept before the learner writes any code for that step. Prefer the standard library and small, single-purpose libraries; no framework is required to build this. LangChain or LlamaIndex are allowed, but the learner has to be able to explain every one of the eight stages without pointing at the framework as the explanation.

1. **Walking skeleton, by step 3.** Ingest about 10 documents, do naive vector-only retrieval (no BM25, no reranking yet), and get one real answer out the other end. The goal here is an end-to-end path that runs, not quality.
2. **Golden set, by step 4, before any tuning starts.** Write 50 real questions against the actual corpus, with the correct source chunk (or "unanswerable") labeled for each. Hold out a slice and promise not to look at it while iterating, the same discipline as a held-out test set the tutor never sees.
3. **Retrieval eval harness, by step 5.** Report recall at 5 and MRR against the golden set on the vector-only skeleton. This is the baseline number everything after this step has to beat.
4. **Add BM25 and RRF fusion.** Re-run the same harness and show the recall/MRR number move. If it doesn't move, that's a real finding, say why and look at which questions changed.
5. **Add reranking.** Re-run the harness again and show the move. Note the added latency and decide if it's worth it for this project's latency budget.
6. **Add the confidence gate and abstention.** Measure the false-refusal rate, how often the system abstains on a question it actually could have answered well, using the held-out slice.
7. **Add the query-rewrite retry, hard capped at one.** Confirm in code, not just in the prompt, that it can only fire once per query. (`hub-corrective-rag` has the grade-then-rewrite shape and no cap; the learner's version is the one with the cap.)
8. **Add citation validation.** Reject (or flag) any answer whose citations don't actually appear in the retrieved chunk set.
9. **Add per-query traces.** One record per query: the query, retrieved chunk ids, scores, prompt version, tokens, latency.
10. **One deliberate failure step.** Corrupt the index, or swap in a mismatched embedding model, and watch the evals from step 3 onward actually catch it. If nothing catches it, that's the most important finding in this whole build.
11. **Numbers step.** Pull every metric from the spec's numbers field into one table: recall at 5, MRR, groundedness rate, citation validity, abstention rate, false-refusal rate, p95 latency, cost per query.
12. **"What I'd do next" paragraph.** One honest paragraph: what's still weak, what a real production version would need that this one skips, and why.
13. **Stretch: wrap it as a service.** Wrap the pipeline in a small FastAPI service (`fastapi-docs` is already a plugin reference, from the system-design track) with one `/ask` endpoint, and a Dockerfile so `docker run` is the one command. This is what makes the portfolio credibility checklist's "deployed or runnable with one command" item (`skills/portfolio-format/SKILL.md`) trivially true, instead of leaving a reader to piece together which script to run in what order.

## Close

Interview-prep anchors for this track: `youtube-rag-interview-prep-1` and `youtube-rag-interview-prep-2`.

### Five mock-interview questions

**1. "Walk me through the pipeline and where quality breaks."**
What it's really testing: whether the learner actually understands all eight stages, or just the two everyone remembers (retrieve, generate).
Push: "You said it breaks at chunking, show me the exact code and the exact question where that happened in your build."

**2. "When do you use keyword search, when vector, when both, and why rerank?"**
What it's really testing: whether hybrid search is understood as a real engineering choice, not just a buzzword to drop.
Push: "Give me a real query from your golden set where keyword search wins, and one where vector search wins."

**3. "The model answers confidently with no relevant context. What do you do?"**
What it's really testing: whether the learner built a confidence gate, or is relying on the model to somehow know it doesn't know.
Push: "Show me the threshold in your code, and tell me how you picked that number instead of another one."

**4. "How do you evaluate this? Be specific."**
What it's really testing: whether "we tested it and it seemed good" is going to be the actual answer.
Push: "Recall at 5 on how many questions, and what's the number, right now, today?"

**5. "Cut cost and latency without wrecking quality. What do you do first?"**
What it's really testing: whether the learner can reason about where the cost and time actually go in an eight-stage pipeline, instead of reaching straight for "use a cheaper model."
Push: "Which stage was actually the slowest or most expensive in your own build, and what did you do about that one specifically?"

### The four answer rules

Credit: these four rules follow Bashiri Smith's approach at baswe.ai.

1. **Attach a number.** Not "retrieval got better," say "recall at 5 went from 0.61 to 0.84 after adding BM25 and RRF."
2. **Name the trade-off.** Every choice cost something. Say what it cost.
3. **Say how you would measure it.** Even for something not yet measured, say exactly what number you'd look at and how you'd get it.
4. **Name the failure modes before being asked.** Volunteer the ways this could still break, a stale index, a query that needs a document the corpus doesn't have, before the interviewer has to dig for it.
