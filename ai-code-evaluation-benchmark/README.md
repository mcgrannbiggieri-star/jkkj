# Code Evaluation Benchmark — Constructed Python Cases

> **Related experience:** Python code evaluation, April–November 2024.<br>**Portfolio benchmark created:** September 9, 2026. **Public release:** September 10, 2026.

An executable portfolio showing how to compare code candidates against explicit specifications, normal inputs, boundaries and invalid inputs, then trace preference decisions to exact test outcomes.

**Origin:** Created with AI assistance on **2026-09-09**. The 40 candidate implementations are intentionally constructed fixtures: one reference and one erroneous implementation for each of 20 tasks. They are **not outputs sampled from real AI models**, historic client work or platform evaluation records.

![Per-candidate results](results/overview.svg)

## Measured fixture results

- **20 tasks**, **40 candidates**, six cases per candidate: **240 executed checks**.
- **204 passing** checks and **36 failing** checks across the constructed examples.
- **20 candidates** pass every supplied case. The pair preference is based on the unweighted count of exact passing test outcomes.

These counts describe a deliberately designed fixture, not an AI model's accuracy or capability. Passing six cases is not a proof of general program correctness.

## Reproduce

Run from this project directory with Python 3.11+:

```sh
python -m unittest discover -s tests -v
python scripts/run_benchmark.py
python scripts/render_report.py
```

Evaluation and SVG rendering use only the standard library. Optional PNG preview: install Pillow, then `python scripts/render_report.py --png`.

**Execution boundary:** Only run trusted candidate code. Subprocess isolation and a per-case timeout are reliability controls, **not a security sandbox**. This runner executes Python code with the current user's permissions. Do not feed it unknown model/user code.

## What to inspect

| File | Evidence |
|---|---|
| `data/tasks.json` | Specifications, constructed code, expected values/exceptions, error labels and rationales |
| `src/evaluator.py` | Schema validation, subprocess execution, exact outcome matching and aggregation |
| `src/worker.py` | JSON input/output protocol for a single trusted candidate case |
| `results/case_results.csv` | Actual and expected outcomes for all 240 checks |
| `results/candidate_scores.csv` | Per-candidate passing counts |
| `results/pair_preferences.csv` | Preference decisions and explicit scoring basis |
| `results/run_manifest.json` | Input hash, runtime and timeout used for the measured run |
| `tests/test_evaluator.py` | Timeout, process/protocol errors, invalid schemas, denominator checks and artifact reconciliation |

Tasks include factorial, primality, median, brackets, stable deduplication, flattening, intervals, search, chunking, rotation, run-length encoding, word counting, matrix transpose, leap years, GCD, slugs, sliding windows, top-k, count merging and division.

## Method and limits

Every candidate is run separately for each case. Value outcomes must match the expected JSON-compatible type and structure; expected exceptions compare exception names. Timeouts and malformed output are recorded as failures. No timing-based efficiency ranking, security audit, readability scoring or model comparison is claimed. The dataset intentionally contains errors, and the references are only checked against the supplied specifications and cases.
