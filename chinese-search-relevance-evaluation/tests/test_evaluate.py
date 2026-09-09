import copy
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from evaluate import validate, ndcg, rank, evaluate


def fixture():
    queries = [dict(query_id='q1', query='苹果', intent='ambiguous', context='无附加上下文', edge_case='ambiguity')]
    candidates = [dict(candidate_id='q1-a', query_id='q1', title='苹果', snippet='水果', label=3, rationale='覆盖水果义项')]
    return queries, candidates


class ValidationTests(unittest.TestCase):
    def test_valid_fixture(self):
        self.assertEqual(validate(*fixture()), {'queries': 1, 'candidates': 1})

    def test_invalid_labels(self):
        for value in [-1, 4, 1.5, '3', True, None]:
            q, c = fixture()
            c[0]['label'] = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                validate(q, c)

    def test_duplicate_ids(self):
        q, c = fixture()
        with self.assertRaises(ValueError):
            validate(q + copy.deepcopy(q), c)
        with self.assertRaises(ValueError):
            validate(q, c + copy.deepcopy(c))

    def test_empty_groups_and_orphans(self):
        q, c = fixture()
        for queries, candidates in [(q, []), ([], []), ([], c)]:
            with self.assertRaises(ValueError):
                validate(queries, candidates)
        c[0]['query_id'] = 'missing'
        with self.assertRaises(ValueError):
            validate(q, c)

    def test_required_text_and_intent(self):
        for field in ['query_id', 'query', 'context', 'edge_case', 'intent']:
            q, c = fixture()
            q[0][field] = ' '
            with self.subTest(field=field), self.assertRaises(ValueError):
                validate(q, c)
        q, c = fixture()
        c[0]['rationale'] = ''
        with self.assertRaises(ValueError):
            validate(q, c)


class RankingTests(unittest.TestCase):
    def test_ndcg_known_reverse_order(self):
        # At k=2: DCG=1+7/log2(3), IDCG=7+1/log2(3).
        self.assertAlmostEqual(ndcg([1, 3], 2), 0.7098097413968655)

    def test_ndcg_zero_and_perfect_and_k_over_length(self):
        self.assertEqual(ndcg([0, 0], 3), 0.0)
        self.assertEqual(ndcg([3, 2, 1], 9), 1.0)
        self.assertEqual(ndcg([0, 3], 1), 0.0)

    def test_ndcg_invalid_inputs(self):
        for labels, k in [([], 3), ([1], 0), ([1], -1), ([4], 3), ([True], 3), ([1], 1.5)]:
            with self.subTest(labels=labels, k=k), self.assertRaises(ValueError):
                ndcg(labels, k)

    def test_ties_use_id_not_input_order_or_label(self):
        _, c = fixture()
        a, b = copy.deepcopy(c[0]), copy.deepcopy(c[0])
        a.update(candidate_id='a', label=0)
        b.update(candidate_id='b', label=3)
        self.assertEqual([x['candidate_id'] for x in rank('苹果', [b, a])], ['a', 'b'])
        self.assertEqual([x['candidate_id'] for x in rank('苹果', [a, b])], ['a', 'b'])

    def test_lexical_match_outranks_unrelated(self):
        _, c = fixture()
        a, b = copy.deepcopy(c[0]), copy.deepcopy(c[0])
        a.update(candidate_id='a', title='火车', snippet='时刻表')
        b.update(candidate_id='b')
        self.assertEqual(rank('苹果', [a, b])[0]['candidate_id'], 'b')

    def test_per_query_macro_average_and_summary_reconcile(self):
        q, c = fixture()
        q.append(dict(q[0], query_id='q2', intent='informational'))
        c.append(dict(c[0], candidate_id='q2-a', query_id='q2', label=0))
        result = evaluate(q, c)
        self.assertEqual(result['summary']['query_count'], 2)
        self.assertEqual(result['summary']['candidate_count'], 2)
        self.assertEqual(result['summary']['macro_ndcg_at_3'], 0.5)
        self.assertEqual(result['summary']['zero_ideal_queries'], 1)
        self.assertEqual(sum(g['query_count'] for g in result['by_intent']), 2)
        self.assertEqual(len(result['rankings']), 2)


if __name__ == '__main__':
    unittest.main()
