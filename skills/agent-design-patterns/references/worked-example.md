# Worked example: classifying "price-alerts"

This is a fully worked-through classification of an imaginary build, so the `pattern-classifier` and `tutor` agents (and you, reading this) have a concrete model of what good output looks like end to end.

## The build

**price-alerts**: a script that polls three retailer pages every 15 minutes, diffs the prices it finds against a SQLite table of last-known prices, and emails the learner when a price drops more than 5 percent. There's also an optional feature: once a day, a single LLM call reads the day's list of price changes and writes a friendly one-paragraph digest to include in the email.

Files:
```
src/main.py      - entry point, scheduling loop
src/fetch.py      - pulls the three retailer pages
src/diff.py       - compares new prices to the SQLite table, decides what counts as a "drop"
src/notify.py     - sends the email
src/digest.py     - the one optional LLM call that summarizes the day's changes
src/db.py         - SQLite read/write helpers
config.yaml       - retailer URLs, the 5% threshold, email settings
```

## Cartographer inventory summary

This is what the `cartographer` agent would report after a first pass, before any classification happens.

> Found a single Python project, 6 modules plus a config file, no test directory, no `requirements.txt` pin file (checked `pyproject.toml`, not present, so dependencies are inferred from imports: `requests`, `sqlite3`, `smtplib`, `schedule`, and, in `src/digest.py` only, `anthropic`). One entry point: `src/main.py:1` runs a `schedule.every(15).minutes.do(run_cycle)` loop. One external LLM call site, in `src/digest.py:14`. Three external HTTP targets (the retailer pages) and one SMTP target. One local SQLite database at `data/prices.db`. No queue, no vector store, no second agent definition anywhere in the repo.

## Classifier's component list

Six components, five deterministic and one LLM call.

**1. `entry_scheduler`**
- kind: `scheduler`
- files: `src/main.py`
- pattern: `deterministic-pipeline`
- confidence: `high`
- evidence: `src/main.py:8-15`
- eli5: "This is the alarm clock. Every 15 minutes it wakes up and tells the rest of the script to run once."
- field_definition: "A scheduled job using the `schedule` library's polling loop, with no conditional branching on model output."
- why_fde_cares: "Scheduling is the backbone of most background-job systems FDEs build for customers. Recognizing `schedule.every(...)` versus a real cron/queue system tells you whether this survives a server restart (it does not, `schedule` only runs while the process is alive)."
- typical_gaps_present: `["no-process-supervision", "no-missed-run-recovery"]`

**2. `price_fetcher`**
- kind: `fetcher`
- files: `src/fetch.py`
- pattern: `deterministic-pipeline`
- confidence: `high`
- evidence: `src/fetch.py:5-40`
- eli5: "This is the errand-runner. It visits three web pages and reads off the price tag on each one."
- field_definition: "An HTTP scraper using `requests` and, per the code, `BeautifulSoup` to parse each retailer's HTML for a price value."
- why_fde_cares: "Scraping is brittle by nature, retailer HTML changes without notice. This is exactly the kind of component where 'no retries, no error handling' becomes an outage, and it's worth teaching the learner to notice that gap here specifically."
- typical_gaps_present: `["no-retry-backoff", "no-timeout", "silent-failure-on-parse-error"]`

**3. `price_differ`**
- kind: `transform`
- files: `src/diff.py`, `src/db.py`
- pattern: `deterministic-pipeline`
- confidence: `high`
- evidence: `src/diff.py:1-30`, `src/db.py:1-25`
- eli5: "This is the accountant. It looks at today's prices next to yesterday's prices in a little ledger (the SQLite table) and flags anything that dropped by more than 5 percent."
- field_definition: "A pure comparison function reading and writing rows in a local SQLite table, with a fixed threshold read from `config.yaml`."
- why_fde_cares: "This is the actual business logic, the '5 percent' rule is a policy decision, hard-coded here. Worth flagging as a candidate for making configurable and testable in isolation (it's the easiest thing in the whole repo to unit test, and currently isn't)."
- typical_gaps_present: `["no-tests", "threshold-hardcoded-not-configurable-at-runtime"]`

**4. `email_notifier`**
- kind: `notifier`
- files: `src/notify.py`
- pattern: `deterministic-pipeline`
- confidence: `high`
- evidence: `src/notify.py:1-20`
- eli5: "This is the messenger who sends the email once the accountant flags something."
- field_definition: "An `smtplib` call templating a plain-text email with the list of price drops."
- why_fde_cares: "Notification code is where alert fatigue and duplicate-sends usually live. Ask whether this runs once per drop or batches them, dedup logic (or its absence) belongs in the gaps report."
- typical_gaps_present: `["no-dedup", "no-delivery-confirmation"]`

**5. `daily_digest`**
- kind: `llm-call`
- files: `src/digest.py`
- pattern: `single-pass-llm`
- confidence: `high`
- evidence: `src/digest.py:8-22`
- eli5: "Once a day, this component hands a smart assistant the day's list of price changes and asks it to write one friendly paragraph about it. One question, one answer, done."
- field_definition: "A single `messages.create` call with no `tools=`, no loop, and no retry, the day's diff results are templated into a prompt and the completion is used as-is in the email body."
- why_fde_cares: "This is the one place in the build where a model could hallucinate a wrong number or invent a price that wasn't in the data. Because there's no verification step (P7) checking the digest's numbers against the actual diff, this is worth calling out explicitly as the highest-risk component in an otherwise very safe build."
- typical_gaps_present: `["no-structured-output", "no-fact-check-against-source-data", "no-fallback-if-call-fails"]`

**6. `config_loader`**
- kind: `config`
- files: `config.yaml`
- pattern: `not-applicable`
- confidence: `high`
- evidence: `config.yaml:1-20`

## Summary block

```json
{
  "one_sentence": "A script that checks three store websites every 15 minutes, remembers yesterday's prices in a small local database, emails you when something drops more than 5 percent, and once a day asks an AI to write a friendly paragraph summarizing the day's changes.",
  "interview_sentence": "It's a scheduled scraping-and-diff pipeline with a single-pass LLM call bolted on at the end for the daily summary, no agent loop anywhere, because none of the decisions in this build need one.",
  "has_llm": true,
  "overall_shape": "mixed"
}
```

## Mapper's edges

```json
[
  { "from": "entry_scheduler", "to": "price_fetcher", "relation": "triggers", "payload": "a run signal, no data", "evidence": ["src/main.py:10"] },
  { "from": "price_fetcher", "to": "price_differ", "relation": "calls", "payload": "today's scraped price for each retailer", "evidence": ["src/main.py:11", "src/diff.py:5"] },
  { "from": "price_differ", "to": "db.prices", "relation": "reads", "payload": "yesterday's stored price per retailer", "evidence": ["src/db.py:8"] },
  { "from": "price_differ", "to": "db.prices", "relation": "writes", "payload": "today's price, to become tomorrow's 'yesterday'", "evidence": ["src/db.py:15"] },
  { "from": "price_differ", "to": "email_notifier", "relation": "calls", "payload": "a list of which retailers dropped more than 5 percent, and by how much", "evidence": ["src/main.py:12"] },
  { "from": "price_differ", "to": "daily_digest", "relation": "calls", "payload": "the day's accumulated list of price changes", "evidence": ["src/main.py:18"] },
  { "from": "daily_digest", "to": "email_notifier", "relation": "returns-to", "payload": "one paragraph of friendly summary text", "evidence": ["src/digest.py:20"] }
]
```

Note the shape rule in practice: `price_differ` to `db.prices` gets two separate edges (one `reads`, one `writes`) rather than one vague "interacts with" edge, and each edge's `payload` is a plain-English noun phrase, never a variable name or type.

## The interview sentence, said out loud

"I built a small monitoring pipeline: it scrapes three retailer pages on a schedule, diffs against a local database to catch price drops over a threshold, and sends an email. I added one single-pass LLM call at the very end, purely to turn a list of numbers into a readable paragraph for the email, there's no agent loop anywhere in this build, because nothing here needed one."

## "Why no agent here?", the answer the learner should be able to give

"Every decision in this build is one I already know how to make with plain code: is 15 minutes up, did the price drop more than 5 percent, should an email go out. None of those benefit from a model's judgment, they're comparisons a spreadsheet formula could do. The one place I did reach for a model is turning structured numbers into readable prose for a human, which is a genuinely hard-to-hard-code task. If I ever wanted the system to *decide* which retailers to watch, or *investigate* why a price dropped, that's where a tool-using loop would start to earn its complexity. Right now, adding one would just be a slower, more expensive if-statement."

## Three knowledge-check questions

1. "Your `price_differ` component in `src/diff.py` never calls a model. Walk me through why that's the right call, not a missing feature."
2. "If I renamed `daily_digest` to `daily_digest_agent`, would that be an accurate name? What would have to change in `src/digest.py` for 'agent' to actually be true?"
3. "Suppose the retailer's HTML changes tomorrow and `price_fetcher` starts silently returning `None` for one site. Where in this build would that failure currently go unnoticed, and which pattern-independent gap does that point to?"
