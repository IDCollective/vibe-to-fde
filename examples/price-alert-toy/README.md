# price-alert-toy

A small, deliberately vibe-coded-looking project used as the test fixture
for the `vibe-to-fde` visualizer. It is real, runnable code, not a mock -
it just doesn't talk to the network.

## What it does

Checks three fake "retailers" for price drops on a handful of products,
and writes a plain-text "email" into `outbox/` whenever a price drops more
than 5%. It also writes a one-paragraph digest of the day's drops. If you
set `ANTHROPIC_API_KEY`, that digest is written by a single LLM call
instead of a canned template - but the project works completely fine, and
is graded/tested, with no key set at all.

## Run it

```bash
cd examples/price-alert-toy
python3 src/main.py
```

No `pip install` needed - everything here is Python 3.11 standard library
(`sqlite3`, `json`, `pathlib`, `datetime`). No network calls are made.

Look in `outbox/` afterward for the alert emails and `digest.txt`.
Run it again and you likely won't see any new alerts, because the SQLite
table in `data/prices.db` now remembers the prices from your last run -
that's the whole point of the "last known price" table in `src/db.py`.
Delete `data/prices.db` to reset it back to the seeded starting point.

## How the pieces fit together

- `src/main.py` - the entry point. Loads `config.yaml`, then runs fetch ->
  diff -> notify -> digest for each retailer, in a fixed order.
- `src/fetch.py` - stands in for hitting a retailer's site or API. Really
  just loads `data/<retailer>.json`.
- `src/diff.py` - the percent-drop math and the threshold check.
- `src/notify.py` - writes the "email" text file into `outbox/`.
- `src/db.py` - a tiny SQLite table that remembers the last price we saw
  for each (retailer, sku) pair, so we can tell it dropped.
- `src/digest.py` - the one and only place that could call a language
  model. It is a single, one-shot call with no loop and no tools, and it
  falls back to a deterministic summary when there's no API key.
- `config.yaml` - one flat settings file, parsed by a small hand-rolled
  parser in `main.py` (see `load_config()`) instead of pyyaml, since this
  project has zero third-party dependencies.
- `data/*.json` - the fake retailer catalogs "fetched" each run, plus
  `previous-prices.json`, which seeds the database the first time you run
  this so there's something to compare against immediately.

## Known gaps, on purpose

This project is intentionally left rough in the ways a first vibe-coded
pass usually is, so the coaching plugin has real gaps to point at:

- No retry or backoff anywhere (`fetch.py`, `notify.py`).
- No alert deduplication - if a price flaps above and below the 5% line
  across runs, you'll get repeat alerts for the same item.
- The 5% drop threshold is hard-coded in `config.yaml` and applied the
  same way to a $5 item and a $500 item.
- No automated tests.
- No structured logging, no error handling if a fixture file is missing
  or malformed.
- No real email/SMS delivery - `notify.py` just writes a `.txt` file.

None of that is a bug for the purposes of this fixture - it's the point.
