import csv
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


class EvaluatorTests(unittest.TestCase):
    def api(self):
        self.assertIsNotNone(importlib.util.find_spec('src.evaluator'), 'Evaluator implementation is required')
        from src import evaluator
        return evaluator

    def test_subprocess_value(self):
        self.assertEqual(self.api().execute('def solve(x): return x + 1', 4), {'kind': 'value', 'value': 5})

    def test_expected_exception(self):
        self.assertEqual(self.api().execute('def solve(x): raise ValueError("bad input")', None), {'kind': 'exception', 'exception': 'ValueError'})

    def test_timeout(self):
        self.assertEqual(self.api().execute('def solve(x):\n while True: pass', None, timeout=0.2)['kind'], 'timeout')

    def test_process_exit(self):
        self.assertEqual(self.api().execute('def solve(x): raise SystemExit(4)', None)['kind'], 'process_error')

    def test_stdout_noise_is_protocol_error(self):
        self.assertEqual(self.api().execute('def solve(x):\n print("noise")\n return 1', None)['kind'], 'protocol_error')

    def test_non_json_result_is_protocol_error(self):
        self.assertEqual(self.api().execute('def solve(x): return {1, 2}', None)['kind'], 'protocol_error')

    def test_non_finite_number_is_protocol_error(self):
        self.assertEqual(self.api().execute('def solve(x): return float("nan")', None)['kind'], 'protocol_error')

    def test_exact_type_and_nested_schema_comparison(self):
        api = self.api()
        self.assertFalse(api.matches({'kind': 'value', 'value': True}, {'kind': 'value', 'value': 1}))
        self.assertFalse(api.matches({'kind': 'value', 'value': [1.0]}, {'kind': 'value', 'value': [1]}))
        self.assertFalse(api.matches({'kind': 'value', 'value': {'x': False}}, {'kind': 'value', 'value': {'x': 0}}))
        self.assertFalse(api.matches({'kind': 'exception', 'exception': 'TypeError'}, {'kind': 'exception', 'exception': 'ValueError'}))
        self.assertTrue(api.matches({'kind': 'value', 'value': {'a': 1, 'b': 2}}, {'kind': 'value', 'value': {'b': 2, 'a': 1}}))

    def test_strict_outcome_schema(self):
        api = self.api()
        for invalid in [{}, {'kind': 'value'}, {'kind': 'value', 'value': 3, 'extra': 1}, {'kind': 'exception', 'exception': 3}, {'kind': 'unknown'}]:
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                api.validate_expected(invalid)

    def test_dataset_contract(self):
        tasks = self.api().load_tasks(ROOT / 'data/tasks.json')
        self.assertEqual(len(tasks), 20)
        self.assertEqual(sum(len(t['cases']) for t in tasks), 120)
        for task in tasks:
            self.assertEqual(len(task['candidates']), 2)
            self.assertEqual({c['category'] for c in task['cases']}, {'normal', 'boundary', 'invalid'})
            self.assertEqual({c['role'] for c in task['candidates']}, {'reference', 'constructed_error'})

    def test_duplicate_ids_rejected(self):
        api = self.api()
        tasks = api.load_tasks(ROOT / 'data/tasks.json')
        tasks.append(tasks[0])
        with self.assertRaises(ValueError):
            api.validate_tasks(tasks)

    def test_bad_case_schema_rejected(self):
        api = self.api()
        tasks = api.load_tasks(ROOT / 'data/tasks.json')
        tasks[0]['cases'][0]['expected']['extra'] = 'ignored?'
        with self.assertRaises(ValueError):
            api.validate_tasks(tasks)

    def test_aggregation_denominators_and_tie(self):
        api = self.api()
        rows = [{'task_id': 't', 'candidate_id': candidate, 'case_id': str(i), 'category': category, 'passed': passed, 'actual': {'kind': 'value', 'value': 1}}
                for candidate, flags in [('A', [True, False, True]), ('B', [True, True, False])]
                for i, (category, passed) in enumerate(zip(['normal', 'boundary', 'invalid'], flags))]
        metrics = api.summarize(rows)
        self.assertEqual(metrics['evaluation_count'], 6)
        self.assertEqual(metrics['passed'], 4)
        self.assertEqual(metrics['pass_rate'], 4 / 6)
        self.assertEqual(metrics['candidate_count'], 2)
        self.assertEqual(metrics['preferences'][0]['preferred'], 'tie')
        self.assertEqual(metrics['by_category']['normal']['total'], 2)

    def test_saved_artifact_reconciliation(self):
        api = self.api()
        self.assertTrue((ROOT / 'results/case_results.json').exists(), 'Run benchmark before final reconciliation')
        rows = json.loads((ROOT / 'results/case_results.json').read_text(encoding='utf-8'))
        metrics = json.loads((ROOT / 'results/metrics.json').read_text(encoding='utf-8'))
        self.assertEqual(api.summarize(rows), metrics)
        self.assertEqual(len(rows), 240)
        self.assertEqual(len({(r['task_id'], r['candidate_id'], r['case_id']) for r in rows}), 240)
        with (ROOT / 'results/case_results.csv').open(encoding='utf-8', newline='') as stream:
            csv_rows = list(csv.DictReader(stream))
        self.assertEqual(len(csv_rows), len(rows))
        self.assertEqual(sum(r['passed'] == 'True' for r in csv_rows), metrics['passed'])
        tasks = api.load_tasks(ROOT / 'data/tasks.json')
        references = {(t['id'], c['id']) for t in tasks for c in t['candidates'] if c['role'] == 'reference'}
        self.assertTrue(all(r['passed'] for r in rows if (r['task_id'], r['candidate_id']) in references))


if __name__ == '__main__':
    unittest.main()
