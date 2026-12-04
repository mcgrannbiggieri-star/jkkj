# Chinese Search Relevance Evaluation

> **Portfolio case authored:** September 9, 2026.<br>**Public release:** September 10, 2026.

An inspectable Chinese query-to-result evaluation workflow: intent and context, graded candidate judgments, a deterministic lexical ranking baseline, and per-query ranking diagnostics.

**Origin:** Independently authored with AI assistance on **2026-09-09**. All queries and candidate snippets are synthetic illustrations. They are not live search results, platform tasks, customer records, or independent human gold judgments.

![Evaluation overview](reports/overview.svg)

## Inspect the evidence

- `data/fixture.json`: canonical queries, contexts, edge cases, three candidates per query, labels and written rationales.
- `data/queries.csv` and `data/candidates.csv`: spreadsheet-friendly views of the same authored examples.
- `src/evaluate.py`: strict validation, lexical feature extraction, deterministic tie-breaking and nDCG calculation.
- `reports/SUMMARY.md`: real computed results and baseline-versus-rubric mismatches.
- `reports/per_query.csv`, `rankings.csv`, `by_intent.csv`: drill down from aggregate scores to specific decisions.
- `tests/test_evaluate.py`: invalid labels, duplicate IDs, missing query groups, known nDCG values, tie behavior and aggregation.

## Reproduce

From this project directory, using Python 3.11+ (standard library only):

```sh
python -m unittest discover -s tests -v
python scripts/build_fixture.py
python scripts/run_evaluation.py
python scripts/render_report.py
```

For an optional PNG preview, install Pillow and run `python scripts/render_report.py --png`. SVG generation has no external dependency.

## Rubric

| Label | Meaning |
|---|---|
| 3 | Directly satisfies the stated intent and context |
| 2 | Useful but incomplete or missing an important constraint |
| 1 | Related topic with little direct help for the specific intent |
| 0 | Irrelevant or incompatible with the stated need |

Intent labels are navigational, informational, transactional and ambiguous. Context resolves the intended interpretation of ambiguous queries. Judgments are authored illustrations; they have not been independently validated.

## Method and limits

The baseline normalizes NFKC and lowercase, extracts CJK characters/bigrams and ASCII words, and scores the fraction of query features present in a candidate title plus snippet. It does not use context or labels. Ties sort by candidate ID; `top_tie_queries` makes that limitation visible.

nDCG uses gain `2^label - 1` and logarithmic rank discount. The ideal ranking uses the complete supplied candidate group. An all-zero ideal group receives nDCG 0; its count is reported. Macro averages give every query equal weight.

The fixture is small, intentionally designed and not a random sample of production traffic. Results demonstrate reproducibility and failure analysis, not general search quality, commercial impact or annotator agreement. Authoring scripts reconstruct this same fixture; they do not collect new evaluation data.
