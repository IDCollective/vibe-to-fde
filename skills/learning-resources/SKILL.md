---
name: learning-resources
description: How to read resources.yaml and pick the right learning resources for a component's pattern, plus the anchor list for the system-design and hybrid-RAG projects. Load whenever recommending a resource, article, video, or repo to the learner.
user-invocable: false
---

# Learning resources

`resources.yaml` in this skill folder is the only source of links this plugin is allowed to hand the learner. Every resource in it has already been checked (see the `checked` date on each entry), that verification work is done, and you don't need to redo it.

## The rule: never invent a URL

Only recommend a URL if it is either:
1. an `id` that exists in `resources.yaml`, or
2. a URL you personally saw returned by a live `WebSearch` (or fetched and read) during this conversation.

If you recommend a resource from case 2, say so explicitly, "I found this one just now, it's not in our pre-checked list, so double-check it still works." Never present a case-2 link as if it came from the checked list, and never guess at a URL because it "sounds like it should exist." A wrong link handed to a learner costs them real time and costs the plugin their trust.

The `video-finder` subagent is the one systematic case-2 path: when a card's catalog links include no video, it runs one search, verifies the candidate against YouTube's oEmbed endpoint (`https://www.youtube.com/oembed?url=<video url>&format=json`, which returns the exact title and channel), attaches it to the card as `found_resources` with `vetted: false`, and logs it to `<root>/.fde/found-resources.yaml`. Promoting a find into `resources.yaml` is a human decision made after watching it: copy the entry over, drop `found_for` and `vetted`, and set `checked` to that day.

## Two special uses of the catalog

Worked examples. Entries tagged `worked-example` (most are folders of the AI Engineering Hub, `github-ai-engineering-hub`) are small public projects where a pattern or a gap can be seen in real code. The patterns skill names one per pattern under "See it in real code". Offer one whenever the learner's own build lacks an example of the concept being taught, and say what the example usually gets wrong too.

Where to start. When the learner asks a foundations question (how does the model work, what should I learn before frameworks), point at `ai-engineering-hub-roadmap`, `youtube-3blue1brown-neural-networks`, and `karpathy-zero-to-hero`, in that order, and keep it to one at a time.

## Schema

Each entry in `resources.yaml` has:

| field | meaning |
|---|---|
| `id` | kebab-case unique identifier, use this to reference a resource in `analysis.json`'s `resources` array |
| `title` | the resource's title |
| `url` | the canonical link |
| `type` | `youtube`, `github`, `article`, `docs`, `paper`, `community` (a creator's community/course hub, e.g. a Skool group or cohort landing page), or `social` (a creator's own social profile, credited as the origin of an idea/card) |
| `source` | the channel/publisher/org/author |
| `tags` | topic tags, a resource can carry more than one |
| `why` | one ELI5 sentence on what the learner gets out of it |
| `level` | `beginner`, `intermediate`, or `advanced` |
| `checked` | date the URL was last verified to resolve |

## Picking resources for a component pattern

When a component gets classified with a pattern (from `skills/agent-design-patterns`), use this mapping to pick which tags to filter `resources.yaml` by. Start with `level: beginner` for a learner meeting the pattern for the first time, and offer `intermediate`/`advanced` once they've passed the knowledge check for it.

| pattern | tags to look for |
|---|---|
| `deterministic-pipeline` | `data-scientist-to-engineer` |
| `single-pass-llm` | `agent-design-patterns` |
| `prompt-chain` | `agent-design-patterns` |
| `router` | `agent-design-patterns` |
| `react-tool-loop` | `loop-engineering`, `agent-design-patterns` |
| `planner-executor` | `loop-engineering`, `agent-design-patterns` |
| `reflection-critique` | `loop-engineering` |
| `verified-agent` | `evals`, `loop-engineering` |
| `policy-approval-gated` | `harness-engineering` |
| `orchestrator-workers` | `agent-design-patterns`, `harness-engineering` |
| `memory-backed-agent` (modifier) | `harness-engineering` |
| retrieval components / RAG | `hybrid-rag`, `rag-interview-prep`, `evals` |
| any gap around testing behavior | `evals` |
| Phase 4 (system design project) | `system-design` |
| general FDE-role context | `fde-role` |

A component can span more than one row, a `react-tool-loop` that also does retrieval should pull from both `loop-engineering` and `hybrid-rag`.

Every pattern id is also a tag on its `worked-example` entry (for example `hub-book-writer-flow` carries `planner-executor`), so always add the pattern id itself to the filter to pick up the see-it-in-real-code example.

These cross-cutting tags don't map to a single classified pattern, but come up often enough to call out on their own:

| topic | tags to look for |
|---|---|
| connecting an agent to outside tools/data via a standard protocol | `mcp` |
| letting separate agents on different platforms talk to each other | `a2a` |
| an app being exploitable by a malicious input | `safety`, `prompt-injection` |
| watching a live system and catching it getting quietly worse | `observability`, `model-drift` |
| a learner still shaky on writing prompts, before anything else | `prompt-engineering` |
| a learner missing the underlying ML basics (what a model even is) | `ml-foundations` |
| adapting a big pretrained model to a narrower task cheaply | `fine-tuning` |
| the FDE role itself, interview prep, or "what's the curriculum" questions | `fde-role`, `interview-prep`, `curriculum` |

## Filtering the yaml by tag

A small snippet the tutor can actually run:

```python
import yaml

with open("skills/learning-resources/resources.yaml") as f:
    resources = yaml.safe_load(f)

def by_tag(tag, level=None):
    hits = [r for r in resources if tag in r.get("tags", [])]
    if level:
        hits = [r for r in hits if r["level"] == level]
    return hits

# example: beginner resources for someone just meeting a ReAct loop
for r in by_tag("loop-engineering", level="intermediate"):
    print(r["id"], "-", r["title"], "-", r["url"])
```

## Curriculum anchors

**The framing resource for the whole plugin: `deeplearning-ai-engineering-skills-map`.** This is Andrew Ng's four-area map of what an AI engineer needs to know, and it is the frame this entire curriculum hangs on: every phase, project, and track below exercises one or more of its four areas. Point a learner here early, and again whenever they ask why a given lesson matters in the bigger picture.

These are the specific resources Phase 4 (system design) and Phase 5 (hybrid RAG) are built around, pulled straight from `resources.yaml` by id. Use these ids specifically when a command references "the system design curriculum" or "the hybrid RAG project", don't substitute a different resource for these four/anchor slots without telling the learner you're deviating from the plan.

**System design (Phase 4), the four required anchors:**
- `github-system-design-primer`: the primer to read first.
- `youtube-system-design-tradeoffs-1` (plus its follow-up `youtube-system-design-tradeoffs-2`), the ByteByteGo trade-offs video.
- `youtube-system-design-course-freecodecamp`: the freeCodeCamp full course.
- `youtube-bytebytego-channel`: the ByteByteGo channel, for ongoing interview prep.

**Hybrid RAG (Phase 5), the anchors:**
- `anthropic-contextual-retrieval`: the contextual retrieval trick.
- `youtube-hybrid-search-guide`: BM25 + embeddings + reranking walked through together.
- `github-hybrid-rag-example`: a working repo combining both.
- `github-ragas` and `ragas-evaluate-and-improve-rag`, for scoring the RAG pipeline once it's built, not just building it blind.
- `youtube-rag-interview-prep-1` and `youtube-rag-interview-prep-2`, interview-style Q&A once the build itself is solid.

If a command needs a resource for a topic these tags don't cover well (say, a very specific framework question), it's fine to fall back to a live `WebSearch`, just follow the never-invent-a-URL rule above and say plainly that this one wasn't from the pre-checked list.
