"""Build reviewable outputs from the versioned JSON source, using stdlib only."""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

from src.qa import LIST_FIELDS, check_rules, validate_glossary, validate_records

ROOT = Path(__file__).resolve().parents[1]


def write_csv(path, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def build(output_dir):
    """Fail closed on invalid inputs or rule mismatches, then write exports."""
    raw = (ROOT / "data/records.json").read_bytes()
    glossary_raw = (ROOT / "data/glossary.json").read_bytes()
    rows = json.loads(raw)
    glossary = json.loads(glossary_raw)
    errors = validate_records(rows) + validate_glossary(glossary)
    if errors:
        raise ValueError("\n".join(errors))
    checks = [{"id": r["id"], "expected_rules": ";".join(sorted(r["expected_rules"])),
               "actual_rules": ";".join(check_rules(r, glossary)),
               "match": check_rules(r, glossary) == sorted(r["expected_rules"])} for r in rows]
    mismatch_count = sum(not c["match"] for c in checks)
    cleaned = [{"id": r["id"], "locale": r["locale"], "intent": r["intent"],
                "context": r["context"], "text": r["corrected_text"],
                "required_placeholders": json.dumps(r["required_placeholders"], ensure_ascii=False)} for r in rows]
    clean_hits = sum(bool(check_rules(dict(r, text=r["corrected_text"]), glossary)) for r in rows)
    if mismatch_count or clean_hits:
        raise ValueError(f"Rule mismatch rows: {mismatch_count}; corrected-text rule hits: {clean_hits}")
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    flat = [{k: json.dumps(v, ensure_ascii=False) if k in LIST_FIELDS else v for k, v in r.items()} for r in rows]
    write_csv(output_dir / "records.csv", flat)
    write_csv(output_dir / "clean_export.csv", cleaned)
    write_csv(output_dir / "rule_checks.csv", checks)
    issues = [{"id": r["id"], "defects": ";".join(r["defects"]), "severity": r["severity"],
               "text": r["text"], "corrected_text": r["corrected_text"],
               "rationale": r["rationale"], "status": "proposed_demo_correction"} for r in rows if r["defects"]]
    write_csv(output_dir / "issue_log.csv", issues)
    with (output_dir / "records.csv").open(encoding="utf-8-sig", newline="") as stream:
        reconstructed = [{k: json.loads(v) if k in LIST_FIELDS else v for k, v in r.items()} for r in csv.DictReader(stream)]
    csv_checks = {"records_csv_matches_json": reconstructed == rows, "csv_record_count": len(reconstructed),
                  "clean_export_record_count": len(cleaned), "clean_export_rule_hits": clean_hits,
                  "list_encoding": "JSON arrays in quoted CSV cells", "encoding": "UTF-8 with BOM"}
    if not csv_checks["records_csv_matches_json"]:
        raise ValueError("CSV round-trip mismatch")
    flawed = sum(bool(r["defects"]) for r in rows)
    mechanically_flagged = sum(bool(c["actual_rules"]) for c in checks)
    metrics = {"authored_date": "2026-09-09", "provenance": "Independent AI-assisted newly authored demonstration",
               "records": len(rows), "clean_records": len(rows) - flawed, "flawed_records": flawed,
               "mechanically_flagged_records": mechanically_flagged, "subjective_only_records": flawed - mechanically_flagged,
               "rule_expectation_mismatches": mismatch_count, "corrected_text_rule_hits": clean_hits,
               "intent_counts": dict(sorted(Counter(r["intent"] for r in rows).items())),
               "defect_counts": dict(sorted(Counter(d for r in rows for d in r["defects"]).items())),
               "severity_counts": dict(sorted(Counter(r["severity"] for r in rows).items())),
               "source_sha256": hashlib.sha256(raw).hexdigest(),
               "glossary_sha256": hashlib.sha256(glossary_raw).hexdigest()}
    for name, payload in [("metrics.json", metrics), ("csv_checks.json", csv_checks)]:
        (output_dir / name).write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    summary = f"""# Corpus QA summary

Generated from `data/records.json`; authored date: **2026-09-09**.

- Records: **{len(rows)}**; eight workflow intents, six examples per intent.
- Clean original text: **{len(rows) - flawed}**; flawed original text: **{flawed}**.
- Records flagged by the six mechanical checks: **{mechanically_flagged}**.
- Flawed records requiring contextual judgment only: **{flawed - mechanically_flagged}**.
- Rule expectation mismatches: **{mismatch_count}**; corrected-text rule hits: **{clean_hits}**.
- CSV round-trip: **{csv_checks['records_csv_matches_json']}**; corrected export: **{len(cleaned)}** rows.

These are counts of deliberately constructed fixtures, **not** model accuracy,
natural defect prevalence, annotator reliability or employer/client results.
The 32 issue-log entries contain proposed demonstration corrections, not approvals
from human reviewers. A rule-clean corrected export is not a guarantee of linguistic quality.

## Severity counts

| Severity | Records |
|---|---:|
"""
    summary += "\n".join(f"| {k} | {v} |" for k, v in metrics["severity_counts"].items()) + "\n"
    (output_dir / "SUMMARY.md").write_text(summary, encoding="utf-8")
    return metrics
