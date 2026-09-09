import copy
import json
import unittest
from pathlib import Path

from src.qa import check_rules, validate_glossary, validate_records

ROOT = Path(__file__).resolve().parents[1]
GLOSSARY = [{"domain": "account", "preferred": "登录", "forbidden": ["登陆"]}]

def sample(**updates):
    row = {"id": "ZH001", "locale": "zh-CN", "domain": "account",
           "context": "登录按钮下方的状态提示。", "text": "请登录账户。",
           "intent": "account_access", "defects": [], "severity": "none",
           "corrected_text": "请登录账户。", "rationale": "术语与操作目的一致，无需修改。",
           "expected_rules": [], "required_placeholders": []}
    row.update(updates)
    return row

class SchemaTests(unittest.TestCase):
    def test_accepts_clean_schema(self):
        self.assertEqual(validate_records([sample()]), [])

    def test_rejects_missing_and_unknown_fields(self):
        row = sample(extra="unexpected")
        del row["context"]
        self.assertTrue(validate_records([row]))

    def test_rejects_unknown_label(self):
        for field, value in [("intent", "other"), ("severity", "urgent"),
                             ("defects", ["unknown"]), ("expected_rules", ["meaning"])]:
            with self.subTest(field=field):
                self.assertTrue(validate_records([sample(**{field: value})]))

    def test_rejects_wrong_types_and_empty_text(self):
        for update in [{"text": " "}, {"defects": "grammar"}, {"id": 3},
                       {"required_placeholders": [3]}, {"expected_rules": [None]},
                       {"locale": "zh-TW"}, {"domain": "anything"}]:
            with self.subTest(update=update):
                self.assertTrue(validate_records([sample(**update)]))

    def test_rejects_duplicate_id_and_text(self):
        self.assertTrue(validate_records([sample(), sample(text="账户已登录。", corrected_text="账户已登录。")]))
        self.assertTrue(validate_records([sample(), sample(id="ZH002")]))

    def test_rejects_inconsistent_annotation(self):
        for update in [{"severity": "major"}, {"defects": ["grammar"]},
                       {"corrected_text": "请登录。"},
                       {"defects": ["grammar"], "severity": "minor"},
                       {"expected_rules": ["term_variant"]}]:
            with self.subTest(update=update):
                self.assertTrue(validate_records([sample(**update)]))

class GlossaryTests(unittest.TestCase):
    def test_rejects_ambiguous_variant_in_same_domain(self):
        ambiguous = GLOSSARY + [{"domain": "account", "preferred": "签到", "forbidden": ["登陆"]}]
        self.assertTrue(validate_glossary(ambiguous))

    def test_rejects_preferred_as_forbidden(self):
        self.assertTrue(validate_glossary([{"domain": "account", "preferred": "登录", "forbidden": ["登录"]}]))

    def test_rejects_cross_entry_preferred_conflict(self):
        self.assertTrue(validate_glossary(GLOSSARY + [{"domain": "account", "preferred": "登陆", "forbidden": ["登入"]}]))

    def test_allows_scoped_variant(self):
        self.assertEqual(validate_glossary(GLOSSARY + [{"domain": "commerce", "preferred": "签到", "forbidden": ["登陆"]}]), [])

class RuleTests(unittest.TestCase):
    def test_exact_expected_mechanical_rules(self):
        cases = [("请登陆账户。", [], ["term_variant"]),
                 ("请重试!!", [], ["repeated_punctuation"]),
                 ("你好,请继续。", [], ["ascii_punctuation"]),
                 (" 订单已发货。", [], ["whitespace"]),
                 ("应付 RMB39.00。", [], ["currency_format"]),
                 ("欢迎，{username}。", ["name"], ["placeholder_mismatch"]),
                 ("{name}，{name}。", ["name"], ["placeholder_mismatch"])]
        for text, placeholders, expected in cases:
            with self.subTest(text=text):
                self.assertEqual(check_rules(sample(text=text, required_placeholders=placeholders), GLOSSARY), expected)

    def test_clean_counterexamples_have_no_hits(self):
        for text in ["请登录账户。", "金额为 ¥39.00。", "文件名为 report.csv。",
                     "访问 https://example.invalid/a?b=1。", "本地文件夹名为 notes_v2。"]:
            with self.subTest(text=text):
                self.assertEqual(check_rules(sample(text=text), GLOSSARY), [])

    def test_scoped_terminology_avoids_unrelated_domain(self):
        self.assertEqual(check_rules(sample(domain="workspace", text="登陆资料保存在本地。"), GLOSSARY), [])

    def test_subjective_defects_are_outside_rule_scope(self):
        self.assertEqual(check_rules(sample(text="你怎么又忘记密码了。"), GLOSSARY), [])

if __name__ == "__main__":
    unittest.main()
