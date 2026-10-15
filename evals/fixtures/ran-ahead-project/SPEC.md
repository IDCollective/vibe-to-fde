# Tiny scoring API: spec

## The problem
A small HTTP API that returns a score for a text, with a cache in front so repeated texts are not re-scored.

## Architecture and components
One FastAPI app, one in-memory cache, one scoring function (deterministic, word count based, no model).

## Numbers we will measure
p95 latency with and without the cache, cache hit rate.

## Time
Not yet measured; actual time per step is recorded during the build.
