# Changelog

## 1.6.0

- New `/vibe-to-fde:review <folder or describe>`, the open door: bring back anything built anywhere, at any stage, and a new `design-reviewer` subagent (strongest model) reads the project with the entire library loaded at once and writes `docs/<id>/REVIEW.md`: what you built in field terms and as a graph, what is already right, what to change ranked by impact (each with the field term, the trade-off, where it comes from, and how to measure it), the retrieval pipeline stage by stage when the project retrieves, the system design trade-offs, three shaping questions, two sentences for a manager, reading, and questions back. The hub gets a Review tab. The conversation then stays open: any question in any words, logged for the interviewer, and chosen changes can become a short build plan that runs through the same per-step review loop.
- New COACH.md Rule 14: the library is not keyword-gated. In any conversation about a reviewed project, the tutor loads every skill before answering. The interviewer reads reviews as a source of questions. `/vibe-to-fde:next` reports the latest review.
- A plain two-sentence caution about employer code in the review command and the getting-started guide, with `describe` mode (review from a written description plus shareable files) as the alternative.
- Fine-tuning, a first experiment: five verified resources (the DeepLearning.AI short course, Hugging Face's smol course and TRL SFTTrainer docs, Unsloth's notebooks, Sebastian Raschka's LLMs From Scratch repo) and the rule that the experiment answers one question (did the model get better at your task: hold out a test set, compare before and after, record regressions beside improvements), credited to thesherrycode.ai; the fine-tuning two-minute topic now asks how they would prove it helped.

## 1.5.0

- New `skills/fde-coach/references/foundational-papers.md`: the eight papers behind most of the plugin's vocabulary (Attention Is All You Need, InstructGPT, Chain of Thought, RAG, ReAct, Lost in the Middle, LoRA, DPO), each in one breath: plain words, why an FDE cares, where it lives in this plugin, and one line for an interview. Every arXiv page fetched to confirm title, author, and year. The tutor loads it for "where does this come from" and named-paper questions; explain looks there fifth. Seven paper entries added to the catalog, credited to Bashiri Smith's series.
- Three cheat-sheet cards by Ram (techwith.ram) folded in, paraphrased and credited: the four-group harness picture (guides, context, tools, sensors; same model, better harness, better agent) in the harness layer; the five-beat loop with three minimum stop conditions and "memory between laps" (a progress file, a commit per lap, fresh context each lap) in the loop layer and the coding-agents skill; and a new "Reading a build as a graph" section in orchestration-mapping (nodes do the work, edges decide what runs next, shared state carries everything; six node kinds mapped to the patterns; prompts suggest, edges enforce; a support-ticket example), tied to the plugin's own map so the learner can say which arrows are enforced in code and which only live in a prompt.
- Glossary: graph engineering, memory between laps, prompts suggest edges enforce. Interview readiness: "Reading an agent as a graph" two-minute topic.

## 1.4.3

- Capstone track: three more named archetypes with their weekend-sized cuts (a regression detector for an LLM feature, a failure forensics tool for a multi-step pipeline, text to SQL with guardrails), and two more as one-line mentions with their cut (self-healing documentation, output arbitration with the correlated-failure lesson). System design: a cost router named as a sibling of the LLM gateway option. All paraphrased from Bashiri Smith's resume-project series, one credit line.

## 1.4.2

- The guided-project build loop now catches up instead of waiting. Every time the build stage starts with a plan present, the project-coach (new Job 3) works out which steps are already built from their Verify commands, the files, and the git log, and the coach reviews any unreviewed step in order, one per turn, with the checkpoints, instead of asking the learner to rebuild anything. A learner who ran ahead through the whole plan still gets every review.
- Each step review now names what was built in field terms with a path and line (the pattern names from the taxonomy, with the learner's own word beside the field term when they differ, "head agent" next to orchestrator), and returns a step record (field terms, patterns, evidence, correction, question, the learner's answer) that the scribe appends to `projects.<track>.step_log` in progress. The interviewer reads that log as a source of design questions.
- Build plan template: a "How to work this plan" header (one step, come back, say done; what happens if you run ahead), a "Direct your coding agent" line on every step (plan first or let it try, what to put in front of it), and a "Shape so far" line on every checkpoint step naming the architecture built so far. The template no longer invents an hours estimate; the spec's Time section reads "not yet measured" until the final step reports the real total. The "your coding agent writes the code" wording is gone; the learner writes it with their agent and the coach reviews each step.
- The project folder gets a pointer file `.fde/project.json` so `/vibe-to-fde:project` and `/vibe-to-fde:next` find the right progress file when run from inside the project. The session-start hook prints a one-line note whenever a BUILD_PLAN.md is in the folder.
- New eval case `project-catchup` with a fixture where two of three steps were built without review.

## 1.4.1

- The Interview practice block on the Portfolio tab now speaks plainly: one line explaining gates and drills; a gate strip showing which phase gates are passed, not yet, or not run; one card per session with a dot per question (green answered on your own, amber took a second try, hollow did not land yet) and a one-sentence reading; for a gate that has not passed, a labeled next step that names the card to reread (linked, jumps to it on this page) and a copy button for the rerun command; a "Come back to" list with real card titles, jump links, the interviewer's one-line advice, and a "Drill this" button per topic. The interviewer now records per-question results and structured revisit items so the hub has the data.

## 1.4.0

- New `/vibe-to-fde:interview` command and `interviewer` subagent (strongest model, since judging an answer is the one place a wrong call misleads the learner). A mock FDE interview that runs anytime, one question per turn, built from four sources: the learner's own analyzed builds (file and line), the questions they have been asking the coach and tutor (a new log at `.fde/questions.jsonl`, written by the scribe from explain, the card tours, and the project stages), the two-minute topics, and a new data science fundamentals refresher. Design questions are judged against the four answer rules; recall questions get a plain right-or-teach loop. Sessions are recorded in `progress.json` and shown on the hub's Portfolio tab.
- The same interviewer now runs the knowledge check at the end of analyze, gaps, and each project track as a short gate (three or five questions, must pass before the phase is marked complete).
- New `skills/fde-coach/references/data-science-fundamentals.md`: about 40 refresher entries across Python, data analysis, classical ML, probability and statistics, and SQL, each with an analogy, the definition, the shape of a strong interview answer, and an FDE bridge; five research-engineer topics marked "know the one-liner, do not study deep". The tutor loads it for those terms; explain looks there fourth.
- Interview readiness: four new two-minute topics (classification metrics, data leakage, fine-tuning versus RAG versus a bigger prompt, prompt templates) and two extended ones (model drift, multi-agent correlated failure).
- Cheat-sheet ideas folded into the harness checklist, the patterns, and the glossary, paraphrased and credited to Danica Simic (codingmermaid.ai): valid is not safe and identity from the runtime; read and write tools kept apart; checkpoint after every step and never repeat an irreversible write on resume; caps enforced by the runtime, with a token or dollar budget; summarize old turns but keep exact IDs; repeat runs, not a single pass; a parallelization sub-case (sectioning and voting); bind the approval to the exact action; the release-check trio (injection, exfiltration, memory poisoning); the memory write gate and rank fresh corrections higher; test the team against one agent; the handoff cap; agents agreeing on a mistake; a task-brief template for delegation.
- Tracks: a fifth system design option, an LLM gateway with fallback routing (rate limit, provider failover, and a real dashboard); a FastAPI plus Docker stretch step and a three-retrieval-modes note in hybrid RAG; a multi-agent-with-memory-and-escalation archetype with its weekend-sized cut in the capstone; portfolio-format language for evidence-backed RAG claims, infrastructure-first framing, and the single-agent comparison number. Project archetypes credited to Bashiri Smith.
- Catalog: creator credit for codingmermaid.ai; OpenTelemetry, Prometheus, and Grafana docs for the gateway project.
- Getting started covers running the coach inside VS Code or Cursor instead of a bare terminal; the roadmap makes that the default onboarding for the public release.

## 1.3.0

- The AI Engineering Hub (github.com/patchy631/ai-engineering-hub) now informs the teaching. Every pattern P0 to P10 in the patterns skill ends with a "See it in real code" pointer to a small public project where that pattern can be read line by line (brand-monitoring for a deterministic step inside an agentic build, book-writer-flow for planner-executor, corrective-rag for reflection wrapped around retrieval, build-code-harness for a real approval gate, zep-memory-assistant for memory, and so on), with a line on what each usually lacks.
- New P8 note on the two shapes of approval gate (blocking versus durable and resumable) and on what replaces a gate when no human is present.
- Gaps audit: worked examples per section (harness, safety, release, evals), a spot-the-gap example (a router that parses model output with eval()), a new "when no human is present, the environment is the gate" check, a new "owning a gap in writing" check, and an honest note that almost no public example enforces an iteration cap.
- Hybrid RAG track: three hub examples added to Learn first (the smallest local RAG, corrective RAG for the loop-engineering steps, the Opik eval notebook for the metrics vocabulary). Capstone: the hub's project list offered as a menu of shapes, never clones. Coding agents skill: build-code-harness as a look inside a coding agent, plus Anthropic Academy's Claude Code course.
- Catalog: 23 verified entries added (hub folders as worked examples, the hub's roadmap, Anthropic Academy course list and Claude Code in Action, Chip Huyen's AI Engineering companion repo, 3Blue1Brown's neural networks playlist). Classifier and auditor attach the matching worked example to a card when one exists; the tutor offers one when explaining a pattern.
- Credits updated.

## 1.2.0

- Two new teaching skills for the areas of the AI Engineering Skills Map that were exercised but not taught. `skills/coding-agents-well` (what the agent can and cannot see, managing its context with an instructions file, plan-first versus try-first, reviewing its output, running more than one) runs as a short conversation before the build stage of every project. `skills/shaping-the-build` (the request behind the request, who runs it after you leave, MVP or careful plan, when no LLM is the answer, owning the problem) runs at the start of every design session and screens capstone candidates. Each lesson has plain words, the field term, why an FDE cares, a data science bridge, and one check question.
- The tutor loads those skills for questions about working with Claude Code or Cursor, and about whether or why to build something.
- Nine verified resources added to the catalog for the two areas (Anthropic's Claude Code best practices and common workflows, "Mastering Claude Code in 30 minutes", Simon Willison on vibe coding, Karpathy's "Software Is Changing (Again)", Michael Seibel on planning an MVP, Paul Graham's "Do Things that Don't Scale", The Mom Test, SVPG on product discovery); Building Effective Agents also tagged for shaping the build.
- Eleven glossary terms added under two new headings, and two new two-minute interview topics (working with coding agents; deciding what to build).
- Checkpoint steps in the build stage ask once how the learner directed their coding agent.

## 1.1.5

- New `video-finder` subagent (Sonnet): after the classifier and after the gap auditor, every card whose catalog links include no video gets one web search for a fitting teaching video, verified against YouTube's oEmbed endpoint (exact title and channel). The find is attached to the card as `found_resources` and shown in Learn more with a dashed "Found for you, not yet vetted" pill and the channel name, separate from catalog links. Every find is also logged to `<root>/.fde/found-resources.yaml` in the catalog's own shape, so good ones can be promoted into `resources.yaml`.
- Schemas gain an optional `found_resources` array on components and gaps; BREAKDOWN.md and GAPS.md mark found videos "(found for you, not yet vetted)".
- The Welcome page explains the not-yet-vetted label and asks the learner to tell the coach if a found video is a dud.
- Welcome page layout: "How to read a card" now sits right after "How a session works"; "If you want to go deeper" lives inside the This page (browser) column, since it describes something on the page; "Where you are going" and "What you are building toward" sit side by side (stacked on a phone).

## 1.1.4

- The classifier and gap auditor include one video resource per card whenever the catalog has a fitting one, so every card offers a quick-watch option beside the reading.

## 1.1.3

- Learn more sections show each resource with an icon and a type pill (Video, quick watch; Article; Code to read; Docs; Paper; Community; Creator), videos in a warmer color so the quick option stands out.
- The Welcome page and the Lessons note say to do the card's Learn more item before answering and before clicking Next.

## 1.1.2

- A mini-map strip at the top of every lesson and gap card, centered on that piece, with its neighbors readable, arrows in and out named, and a link to the full map.
- The Welcome page explains the session rhythm as a two-column sequence (browser, terminal), and says plainly that each card's Check yourself question is the one the coach is waiting for in the terminal.
- Cards say "Check yourself (answer this in the terminal)" with a visible reminder line; the Lessons tab shows a dismissible two-line note the first time.
- The coach's tour messages now use the card's Check yourself question as the only question (Rule 13), with fixed wording for moving between cards.

## 1.1.1

- Welcome page: the hub now opens on a landing page that explains what the page is, how a session works across the two windows, the six phases, what you are building toward (the four areas of Andrew Ng's AI Engineering Skills Map, credited and linked), how to read a card, and how to ask the coach. A "How this works" link in the header brings it back any time.
- The tour goes Overview, then Map (with a "How to read this map" panel and a "Begin the cards" button), then Lessons.
- The map opens at a readable zoom centered on the first piece, with zoom, "Fit all", "Readable", and drag to pan; bigger boxes and labels.
- "Ask the coach" is now a prominent block on every lesson and gap card, with the command shown and a copy button.
- The skills map is woven into the coaching rules, interview readiness, the tracks, and the resource catalog.

## 1.1.0, the Learning Hub

- Teaching moves to a generated web page. `visualizer/hub.py` builds `docs/<build>/index.html`, a self-contained classroom with Overview (the whole picture, the honest LLM badge, the interview sentence), Map, Lessons (a card tour, one component per card: the real code first, then plain words, the field term, why it matters, a data-science bridge, a self-check with a reveal, and resources), Gaps (strengths first, then gap cards with the smallest fix and how to measure it), Portfolio, and Terms. Progress strip, keyboard navigation, dark mode, phone layout, resume where you left off.
- The terminal becomes the conversation channel (Rule 13): short messages, react to the learner's answer, name the next card.
- Every component and gap now carries a lesson card in the JSON (`lesson`: where, snippet, plain words, field term, definition, why it matters, bridge, check question, model answer), filled by the classifier and the auditor. `summary.whole_picture` and `summary.tour_order` added.
- BREAKDOWN.md and GAPS.md are now rendered by scripts (`breakdown.py`, `gapsdoc.py`) from the JSON, so the scribe is fast and never invents text.
- The label "ELI5" no longer appears on the learner's screen; cards say "In plain words".
- Windows setup steps in GETTING_STARTED and the delivery package.

## 1.0.3

- The map opens in the browser automatically when analysis finishes (`generate.py --open`), and the coach waits for the learner to confirm they can see it before the walkthrough starts.
- Messages are written once: no restarting or repeating a section (Rule 11 addition).

## 1.0.2

- Clean screen: Rule 12. The coach no longer runs scripts or fills templates in the main conversation. A new `scribe` subagent (Haiku) renders BREAKDOWN.md, GAPS.md, the map, the Mermaid diagram, SPEC.md, records learner answers, and updates progress.json, so the learner sees a handful of folded agent lines instead of a wall of tool calls. In a measured run, visible main-session tool calls in /analyze dropped from about 35 to 2.
- Classifier, mapper, gap auditor, and cartographer now have Write and Edit, so they save their own output instead of the coach doing it by hand.

## 1.0.1

- Three marked voices in every message (Working, teaching, Your turn) so the learner can always tell status from lessons from questions. Rule 11 in COACH.md; applied to every command and subagent.

## 1.0.0

First public release.

### Commands

- `/vibe-to-fde:start`, intake: register a build, one easy question at a time, only the code's location required.
- `/vibe-to-fde:analyze <build>`, Phase 1: inventories and classifies the build against the pattern taxonomy, maps the orchestration, writes `BREAKDOWN.md`, draws the clickable map, and walks the learner through it with a knowledge check.
- `/vibe-to-fde:explain <thing>`, explains any single box on the map or any field term, anytime, using the learner's own code plus vetted resources.
- `/vibe-to-fde:next`, always safe, reports exactly where the learner is and what to run next.
- `/vibe-to-fde:gaps <build>`, Phase 2: audits harness, loop, evals, observability, safety, and release against `skills/harness-and-evals`, then coaches guided fixes one gap at a time.
- `/vibe-to-fde:portfolio <build>`, Phase 3: turns an analyzed, gap-audited build into a five-document package (README, ARCHITECTURE with a diagram, DECISIONS, EVALS, DEMO), reviewed line by line and rehearsed against the four answer rules.
- `/vibe-to-fde:project <system-design | hybrid-rag | capstone>`, Phases 4 through 6: three portfolio-project tracks, each with anchor resources, a design session to a one-page spec, a step-by-step build with checkpoints, and an interview-prep close.

### Coaching and taxonomy

- `COACH.md`, the ten coaching rules injected into every session: ELI5 first, understanding before advancing, their build as the textbook, honesty about what is and is not there, one question at a time, bridging from data science, evidence on every claim, cheap models by default, progress tracked in `.fde/`, and a warm, direct tone.
- `skills/agent-design-patterns`, eleven composable patterns (P0 through P10, deterministic pipeline through memory-backed agent), each with an ELI5, a field definition, code signatures, what it usually lacks, and a confidence rule.
- `skills/fde-field-glossary`, `skills/harness-and-evals`, `skills/orchestration-mapping`, and `skills/portfolio-format`, the field references the commands and agents load.
- `skills/learning-resources/resources.yaml`, a vetted catalog of videos, repos, and articles, each with a verified URL and a checked date.

### Visualizer

- `visualizer/generate.py`, a self-contained, dependency-free clickable HTML map of a build's components and edges.
- `visualizer/mermaid.py`, the same analysis rendered as a Mermaid flowchart for pasting straight into a README, a pull request, or ARCHITECTURE.md.
- Guidance for turning a generated map into a public link with GitHub Pages, in both `commands/portfolio.md` and the README, no extra service needed.

### Fixtures and eval suite

- Two worked toy builds under `examples/` (`price-alert-toy`, `speedtest-toy`) with ready-made analyses, used throughout the README and GETTING_STARTED.md.
- Smaller fixtures under `evals/fixtures/` for eval cases, including a pure `deterministic-pipeline` build with no LLM in it at all.
- An eval suite runnable with `claude plugin eval . --eval-dir evals`, covering `/analyze` against both a Python and a JavaScript toy, `/explain`, `/next` before any build is registered, honesty behavior on a no-LLM build, and upfront answers during `/start`.
- `evals/smoke.sh`, a fast, framework-free first pass for contributors: runs the plugin headlessly against the fixtures for a few key cases and greps the output for what the real eval graders check, so most breakage shows up before spending tokens on the full suite.

### Also in this release

- `CONTRIBUTING.md`, explaining the repo layout, the coaching bar every contribution meets, how to run the smoke test and eval suite, and how to propose a new pattern for the taxonomy.
