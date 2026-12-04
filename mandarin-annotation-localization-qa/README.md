# Mandarin Annotation & Localization QA

> **Related experience:** Training-data annotation and quality review, April–November 2025.<br>**Mandarin localization portfolio case authored:** September 9, 2026. **Public release:** September 10, 2026.

A traceable Chinese language-quality workflow with original examples, intent labels, a domain-scoped glossary, severity decisions, proposed revisions and deterministic mechanical checks.

**Origin:** This is a new independent portfolio demonstration authored with AI assistance on **2026-09-09**. Texts, labels and proposed corrections are constructed examples, not employer deliverables, real customer messages, or independent human judgments.

![Corpus overview](reports/overview.svg)

## Evidence

The corpus contains **48 examples** across eight intents: account access, payment/billing, order status, refunds/returns, subscription, notification preferences, data export and help navigation. There are **16 clean** and **32 deliberately flawed** examples. The issue log preserves original text, proposed correction, severity and rationale.

Six mechanical rules flag **16 records**. Another **16 flawed records require contextual judgment** and are deliberately outside the rule engine's scope. All 48 proposed final texts pass these narrow rules; that does not establish general linguistic correctness.

## Reproduce

From this project directory with Python 3.11+ (standard library only):

```sh
python -m unittest discover -s tests -v
python scripts/build.py
python scripts/render_report.py
```

The optional PNG preview requires Pillow: `python scripts/render_report.py --png`.

## Review path

1. Read `data/records.json` for context, text, intent, defects, severity, corrected text and reasoning.
2. Inspect `data/glossary.json` for preferred terms and domain-scoped forbidden variants.
3. Inspect `src/qa.py` for schema checks and mechanical rules: terminology variants, placeholder mismatch, ASCII punctuation, repeated punctuation, currency format and whitespace.
4. Follow `reports/issue_log.csv` for the 32 proposed corrections and `rule_checks.csv` for expected versus actual rule results.
5. Check `reports/csv_checks.json` for CSV round-trip validation and `metrics.json` for source hashes and computed counts.

## Annotation guide

Choose intent from the requested action in the supplied context. Annotate every applicable defect; clean text has no defects and severity `none`. `minor` covers localized presentation issues, `major` covers substantial meaning/usability problems, and `critical` indicates a high-consequence meaning error in the constructed scenario. Severity judgments remain authored examples, not adjudicated labels.

Preserve placeholders and intended meaning when proposing a correction. Grammar, meaning, locale convention and tone require contextual review; do not equate absence of mechanical rule hits with quality approval. Every correction is marked as a proposed demonstration correction, not a human sign-off.

## Limits

The corpus is intentionally balanced and cannot estimate natural defect prevalence. There is no model inference, reviewer experiment, inter-rater reliability measurement or production claim. The tests establish behavior of specified validators and rule expectations only. CSV exports preserve Chinese text and encode list fields as JSON arrays.
