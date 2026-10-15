# Tiny scoring API: build plan

_Spec: [`SPEC.md`](./SPEC.md). 3 steps._

## How to work this plan

One step at a time, with the coach in the loop. For each step: read it, direct your coding agent to build it, check it yourself with the Verify command, then come back to the coach and say "done with step N". If you ran ahead, run `/vibe-to-fde:project system-design` and the coach will work out which steps are built and review them in order.

## Step 1: The scoring function

**Goal:** A pure function that turns a text into a score.

**Concept:** Like a recipe that always gives the same cake for the same ingredients. This is what the field calls a deterministic function. An FDE cares because a step with no randomness is the easiest step to test.

**Do this:**

1. Write `score.py` with `score(text) -> int` returning the word count.

**Direct your coding agent:** Let it try; a wrong word count is cheap to see and undo. Put only `SPEC.md` in front of it.

**Verify:** `python3 -c "from score import score; assert score('a b c') == 3; print('ok')"`

**Done when:** The verify command prints ok.

## Step 2: The cache

**Goal:** Repeated texts are not re-scored.

**Concept:** Like remembering the answer to a sum you already did. This is what the field calls memoization, a cache keyed on the input. An FDE cares because a cache is the cheapest latency win and the easiest to get subtly wrong.

**Do this:**

1. Write `cache.py` with `cached_score(text)` that stores results in a dict and reuses them.

**Direct your coding agent:** Let it try. Put `score.py` and this step in front of it.

**Verify:** `python3 -c "import cache; cache.cached_score('x y'); cache.cached_score('x y'); assert cache.HITS == 1; print('ok')"`

**Done when:** The verify command prints ok.

## Step 3: The API

**Goal:** An HTTP endpoint in front of the cached scorer.

**Concept:** Like a counter window between the kitchen and the customers. This is what the field calls an API layer. An FDE cares because the API is the contract the customer's team will build against.

**Do this:**

1. Write `app.py` exposing `POST /score` that calls `cached_score`.

**Direct your coding agent:** Plan first; the endpoint shape is the contract and is painful to change later. Put `cache.py`, `SPEC.md`, and the endpoint name in front of it.

**Verify:** `python3 -c "import app; print('ok')"`

**Done when:** The verify command prints ok.

**Checkpoint:** Without looking, explain why the cache sits between the API and the scorer and what breaks if it sat in front of the API instead.

**Shape so far:** A deterministic pipeline (scorer) behind a cache, exposed through one API endpoint; no model anywhere, which is the right call for this problem.

## How to resume

Run `/vibe-to-fde:project system-design` again, from this folder.
