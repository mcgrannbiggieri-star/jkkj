"""Deterministic schema and narrow text checks; no language-model inference."""
import re
from collections import Counter

INTENTS = {"account_access", "payment_billing", "order_status", "refund_return",
           "subscription", "notification_preferences", "data_export", "help_navigation"}
DOMAINS = {"account", "commerce", "settings", "workspace"}
RULES = {"term_variant", "placeholder_mismatch", "ascii_punctuation",
         "repeated_punctuation", "currency_format", "whitespace"}
DEFECTS = RULES | {"grammar", "meaning", "locale_convention", "tone"}
SEVERITIES = {"none", "minor", "major", "critical"}
LIST_FIELDS = {"defects", "expected_rules", "required_placeholders"}
TEXT_FIELDS = {"id", "locale", "domain", "context", "text", "intent",
               "severity", "corrected_text", "rationale"}
FIELDS = TEXT_FIELDS | LIST_FIELDS


def validate_records(records):
    """Return all validation errors, including cross-row ID/text duplicates."""
    if not isinstance(records, list) or not records:
        return ["records: expected non-empty list"]
    errors, seen_ids, seen_texts = [], set(), set()
    for index, row in enumerate(records):
        prefix = f"row {index + 1}"
        if not isinstance(row, dict) or set(row) != FIELDS:
            errors.append(f"{prefix}: fields must equal {sorted(FIELDS)}")
            continue
        if any(not isinstance(row[k], str) or not row[k].strip() for k in TEXT_FIELDS):
            errors.append(f"{prefix}: text fields must be non-empty strings")
            continue
        if any(not isinstance(row[k], list) or any(not isinstance(v, str) or not v for v in row[k]) for k in LIST_FIELDS):
            errors.append(f"{prefix}: list fields must contain non-empty strings")
            continue
        if any(len(set(row[k])) != len(row[k]) for k in LIST_FIELDS):
            errors.append(f"{prefix}: duplicate list values")
        if not re.fullmatch(r"ZH\d{3}", row["id"]):
            errors.append(f"{prefix}: invalid id")
        if row["locale"] != "zh-CN" or row["domain"] not in DOMAINS:
            errors.append(f"{prefix}: unsupported locale/domain")
        if row["intent"] not in INTENTS or row["severity"] not in SEVERITIES:
            errors.append(f"{prefix}: invalid intent/severity")
        if not set(row["defects"]) <= DEFECTS or not set(row["expected_rules"]) <= RULES:
            errors.append(f"{prefix}: invalid defect/rule label")
        if set(row["expected_rules"]) != (set(row["defects"]) & RULES):
            errors.append(f"{prefix}: mechanical defect/rule labels disagree")
        if any(not re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", token) for token in row["required_placeholders"]):
            errors.append(f"{prefix}: invalid placeholder name")
        flawed = bool(row["defects"])
        if flawed != (row["severity"] != "none") or flawed != (row["text"] != row["corrected_text"]):
            errors.append(f"{prefix}: defect, severity and correction must agree")
        if row["id"] in seen_ids:
            errors.append(f"{prefix}: duplicate id {row['id']}")
        normalized = " ".join(row["text"].split())
        if normalized in seen_texts:
            errors.append(f"{prefix}: duplicate normalized text")
        seen_ids.add(row["id"])
        seen_texts.add(normalized)
    return errors


def validate_glossary(glossary):
    """Reject conflicting scoped replacements; terms in different domains may differ."""
    if not isinstance(glossary, list) or not glossary:
        return ["glossary: expected non-empty list"]
    errors, mappings, preferred = [], {}, set()
    for entry in glossary:
        if (not isinstance(entry, dict) or set(entry) != {"domain", "preferred", "forbidden"}
            or not isinstance(entry.get("domain"), str) or entry["domain"] not in DOMAINS
            or not isinstance(entry.get("preferred"), str) or not entry["preferred"].strip()
            or not isinstance(entry.get("forbidden"), list) or not entry["forbidden"]
            or any(not isinstance(v, str) or not v.strip() for v in entry["forbidden"])):
            errors.append("glossary: invalid entry")
            continue
        key = (entry["domain"], entry["preferred"])
        if key in preferred:
            errors.append(f"duplicate preferred term: {key}")
        preferred.add(key)
        for variant in entry["forbidden"]:
            variant_key = (entry["domain"], variant)
            if variant_key in mappings:
                errors.append(f"ambiguous or duplicate variant: {variant_key}")
            mappings[variant_key] = entry["preferred"]
    for key in mappings:
        if key in preferred:
            errors.append(f"preferred term also forbidden: {key}")
    return errors


def check_rules(record, glossary):
    """Return sorted rule IDs. Caller must validate input first.

    URL spans are masked before punctuation checks; decimals and extensions are
    not punctuation defects. A single ASCII comma/question/exclamation must
    touch a Han character. These intentionally narrow checks miss many defects.
    """
    text = record["text"]
    masked = re.sub(r"https?://[^\s\u3000-\u303f\uff00-\uffef]+", "URL", text)
    hits = set()
    if any(e["domain"] == record["domain"] and any(v in text for v in e["forbidden"]) for e in glossary):
        hits.add("term_variant")
    actual = re.findall(r"\{([A-Za-z_][A-Za-z_0-9]*)\}", text)
    # Every configured token is expected once; doubled tokens are an error.
    if Counter(actual) != Counter(record["required_placeholders"]):
        hits.add("placeholder_mismatch")
    if re.search(r"[!?！？。]{2,}", masked):
        hits.add("repeated_punctuation")
    # Strip runs already assigned to repeated_punctuation to avoid double counting.
    single = re.sub(r"[!?！？。]{2,}", "", masked)
    if re.search(r"[\u4e00-\u9fff][,?!]|[,?!][\u4e00-\u9fff]", single):
        hits.add("ascii_punctuation")
    if text != text.strip() or re.search(r" {2,}|\t|\n|\r", text):
        hits.add("whitespace")
    if re.search(r"\bRMB\s*\d", text):
        hits.add("currency_format")
    return sorted(hits)
