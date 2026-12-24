# resume-matcher-ai

Seeded synthetic data for a resume matcher. Runs on a laptop CPU with no API keys.

## Setup (Python 3.10+)

1. Create and activate a virtual environment:
   `python -m venv .venv && source .venv/bin/activate`
   (Windows PowerShell: `python -m venv .venv; .venv\Scripts\Activate.ps1`)
2. Install: `pip install -r requirements.txt`
3. Generate and test: `python -m matcher.data_gen && pytest`

## Expected output

```
candidates: 300
jobs: 60
outcomes: 1200
shortlisted: 354
```

Files are written to `data/synthetic/*.jsonl` (not committed).

## Reproducibility

- Seed 42 by default; override with `--seed`.
- All randomness uses `Random.random()`, and no wall-clock time is read.
- Tests compare two separate processes against stored SHA-256 hashes.
- If you change the generator on purpose, update the hashes in the test.

## Data

- Timestamps are UTC, 1 January to 30 June 2026.
- About 20% of candidates are fresh grads; some profiles are sparse or empty.
- Skills include casing, whitespace and alias noise.
- Shortlisting depends on skill overlap and experience, not city.
