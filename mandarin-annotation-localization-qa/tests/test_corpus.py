import csv
import json
import tempfile
import unittest
from pathlib import Path

from src.pipeline import build
from src.qa import check_rules, validate_glossary, validate_records

ROOT = Path(__file__).resolve().parents[1]
ROWS = json.loads((ROOT / "data/records.json").read_text(encoding="utf-8"))
GLOSSARY = json.loads((ROOT / "data/glossary.json").read_text(encoding="utf-8"))

class CorpusTests(unittest.TestCase):
    def test_entire_corpus_schema(self):
        self.assertEqual(len(ROWS), 48)
        self.assertEqual(validate_records(ROWS), [])
        self.assertEqual(validate_glossary(GLOSSARY), [])

    def test_authored_rule_expectations_and_corrected_text(self):
        for row in ROWS:
            with self.subTest(id=row["id"]):
                self.assertEqual(check_rules(row, GLOSSARY), sorted(row["expected_rules"]))
                corrected = dict(row, text=row["corrected_text"])
                self.assertEqual(check_rules(corrected, GLOSSARY), [])

    def test_build_reports_actual_counts(self):
        with tempfile.TemporaryDirectory() as path:
            actual = build(Path(path))
            self.assertIn("records", actual)
            self.assertEqual(actual["records"], 48)
            self.assertEqual(actual["clean_records"], 16)
            self.assertEqual(actual["flawed_records"], 32)
            self.assertEqual(actual["mechanically_flagged_records"], 16)
            self.assertEqual(actual["subjective_only_records"], 16)
            self.assertEqual(actual["rule_expectation_mismatches"], 0)

    def test_export_roundtrip_and_all_corrected_rows(self):
        with tempfile.TemporaryDirectory() as path:
            build(Path(path))
            export = Path(path) / "clean_export.csv"
            self.assertTrue(export.exists())
            with export.open(encoding="utf-8-sig", newline="") as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual(len(rows), 48)
            self.assertEqual([r["text"] for r in rows], [r["corrected_text"] for r in ROWS])
            checks = json.loads((Path(path) / "csv_checks.json").read_text(encoding="utf-8"))
            self.assertTrue(checks["records_csv_matches_json"])
            self.assertEqual(checks["clean_export_rule_hits"], 0)

if __name__ == "__main__":
    unittest.main()
