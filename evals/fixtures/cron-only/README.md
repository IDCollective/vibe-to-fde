# cron-only

A tiny, deliberately boring fixture: one Python script, no LLM anywhere,
no agent anywhere. It reads a CSV of sensor readings and prints the rows
that cross a threshold. That is the whole project.

## What it does

Reads `readings.csv`, and for every row where `value` is above `threshold`
(set in `config.json`), prints a line to stdout. Meant to stand in for a
cron job someone would point a scheduler at.

## Run it

```bash
python3 check_readings.py
```

No dependencies beyond the Python 3 standard library (`csv`, `json`).

## Known gaps, on purpose

- No retry, no logging, no error handling if the CSV is missing a column.
- No tests.
- No LLM, no agent, nothing that reasons about the data. On purpose: this
  is a deterministic threshold check and does not need one.
