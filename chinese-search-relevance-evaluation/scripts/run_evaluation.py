"""Validate the authored fixture and export reproducible ranking evidence."""
import csv
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from evaluate import evaluate

def main():
    source = ROOT / 'data/fixture.json'
    fixture = json.loads(source.read_text(encoding='utf-8'))
    result = evaluate(fixture['queries'], fixture['candidates'])
    out = ROOT / 'reports'
    out.mkdir(exist_ok=True)
    metrics = dict(result['summary'], fixture_sha256=hashlib.sha256(source.read_bytes()).hexdigest(), provenance=fixture['provenance'])
    (out / 'metrics.json').write_text(json.dumps(metrics, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    for key in ('per_query', 'by_intent', 'rankings'):
        rows = result[key]
        with (out / f'{key}.csv').open('w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    mismatches = [r for r in result['per_query'] if not r['top_is_best']]
    summary = f"""# Chinese search relevance: evaluation report

Synthetic AI-assisted fixture authored 2026-09-09. Scores are against constructed rubric judgments, not independently collected human labels.

- Queries: {metrics['query_count']}; candidates: {metrics['candidate_count']}.
- Macro nDCG@1: {metrics['macro_ndcg_at_1']:.4f}; macro nDCG@3: {metrics['macro_ndcg_at_3']:.4f}.
- Top-ranked result has the best available label: {metrics['top_best_count']}/{metrics['query_count']} queries.
- Top-score lexical ties: {metrics['top_tie_queries']}; all-zero ideal groups: {metrics['zero_ideal_queries']}.

## Where the lexical baseline misses the best authored result

These are baseline-versus-rubric mismatches, not disagreements between human reviewers. Inspect candidate rationales in `rankings.csv` alongside query context in `data/fixture.json`.

| Query ID | Query | Top label | Best available label | nDCG@3 |
|---|---|---:|---:|---:|
"""
    summary += '\n'.join(f"| {r['query_id']} | {r['query']} | {r['top_label']} | {r['best_available_label']} | {r['ndcg_at_3']:.4f} |" for r in mismatches)+'\n'
    (out / 'SUMMARY.md').write_text(summary,encoding='utf-8')
    print(json.dumps(metrics, ensure_ascii=True, indent=2))

if __name__ == '__main__':
    main()
