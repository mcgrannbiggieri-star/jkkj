"""Offline evaluation. No network, model, tokenizer dependency, or training."""
import math
import re
import unicodedata
from collections import Counter, defaultdict

INTENTS = {'navigational', 'informational', 'transactional', 'ambiguous'}


def validate(queries, candidates):
    """Validate canonical JSON types, IDs, links and nonempty query groups."""
    if not isinstance(queries, list) or not isinstance(candidates, list) or not queries:
        raise ValueError('queries must be a nonempty list; candidates must be a list')
    ids = {}
    for rows, id_field, fields in [
        (queries, 'query_id', ['query_id', 'query', 'intent', 'context', 'edge_case']),
        (candidates, 'candidate_id', ['candidate_id', 'query_id', 'title', 'snippet', 'rationale']),
    ]:
        seen = set()
        for row in rows:
            if not isinstance(row, dict):
                raise ValueError('each row must be an object')
            for field in fields:
                if not isinstance(row.get(field), str) or not row[field].strip():
                    raise ValueError(f'missing/non-text field: {field}')
            if row[id_field] in seen:
                raise ValueError(f'duplicate {id_field}: {row[id_field]}')
            seen.add(row[id_field])
        ids[id_field] = seen
    groups = Counter()
    for query in queries:
        if query['intent'] not in INTENTS:
            raise ValueError(f'unknown intent: {query["intent"]}')
    for candidate in candidates:
        if type(candidate.get('label')) is not int or candidate['label'] not in range(4):
            raise ValueError('label must be an integer 0..3 (not bool)')
        if candidate['query_id'] not in ids['query_id']:
            raise ValueError(f'orphan candidate: {candidate["candidate_id"]}')
        groups[candidate['query_id']] += 1
    if any(groups[qid] == 0 for qid in ids['query_id']):
        raise ValueError('every query must have at least one candidate')
    return {'queries': len(queries), 'candidates': len(candidates)}


def ndcg(labels, k):
    """Ranked labels; ideal order uses the entire supplied candidate group."""
    if type(k) is not int or k <= 0 or not labels:
        raise ValueError('nonempty labels and positive integer k required')
    if any(type(label) is not int or label not in range(4) for label in labels):
        raise ValueError('labels must be integers 0..3')
    def dcg(values):
        return sum((2 ** label - 1) / math.log2(i + 2) for i, label in enumerate(values[:k]))
    ideal = dcg(sorted(labels, reverse=True))
    return dcg(labels) / ideal if ideal else 0.0


def features(text):
    """NFKC + lowercase; CJK unigrams/bigrams and ASCII alphanumeric words."""
    text = unicodedata.normalize('NFKC', text).lower()
    result = set(re.findall(r'[a-z0-9]+', text))
    for run in re.findall(r'[\u4e00-\u9fff]+', text):
        result.update(run)
        result.update(run[i:i + 2] for i in range(len(run) - 1))
    return result


def rank(query, candidates):
    """Query-feature coverage; title and snippet have equal weight.

    Context and labels are intentionally not read by this baseline. Equal
    scores sort by candidate_id ascending, independent of input/label order.
    """
    terms = features(query)
    scored = []
    for candidate in candidates:
        document = features(candidate['title'] + ' ' + candidate['snippet'])
        score = len(terms & document) / len(terms) if terms else 0.0
        scored.append(dict(candidate, lexical_score=score))
    return sorted(scored, key=lambda row: (-row['lexical_score'], row['candidate_id']))


def evaluate(queries, candidates):
    validate(queries, candidates)
    groups = defaultdict(list)
    for candidate in candidates:
        groups[candidate['query_id']].append(candidate)
    per_query, rankings = [], []
    for query in sorted(queries, key=lambda row: row['query_id']):
        ranked = rank(query['query'], groups[query['query_id']])
        labels = [row['label'] for row in ranked]
        best_label = max(labels)
        per_query.append({
            'query_id': query['query_id'], 'query': query['query'], 'intent': query['intent'],
            'edge_case': query['edge_case'], 'candidate_count': len(ranked),
            'ndcg_at_1': ndcg(labels, 1), 'ndcg_at_3': ndcg(labels, 3),
            'top_candidate_id': ranked[0]['candidate_id'], 'top_label': labels[0],
            'best_available_label': best_label, 'top_is_best': int(labels[0] == best_label),
            'zero_ideal': int(best_label == 0),
            'top_tie': int(sum(row['lexical_score'] == ranked[0]['lexical_score'] for row in ranked) > 1),
        })
        for position, row in enumerate(ranked, 1):
            rankings.append(dict(row, rank=position))
    by_intent = []
    for intent in sorted({row['intent'] for row in per_query}):
        rows = [row for row in per_query if row['intent'] == intent]
        by_intent.append({'intent': intent, 'query_count': len(rows),
                          'macro_ndcg_at_3': sum(row['ndcg_at_3'] for row in rows) / len(rows),
                          'top_best_count': sum(row['top_is_best'] for row in rows)})
    count = len(per_query)
    summary = {
        'query_count': count, 'candidate_count': len(candidates),
        'macro_ndcg_at_1': sum(row['ndcg_at_1'] for row in per_query) / count,
        'macro_ndcg_at_3': sum(row['ndcg_at_3'] for row in per_query) / count,
        'top_best_count': sum(row['top_is_best'] for row in per_query),
        'top_tie_queries': sum(row['top_tie'] for row in per_query),
        'zero_ideal_queries': sum(row['zero_ideal'] for row in per_query),
        'label_distribution': dict(sorted(Counter(row['label'] for row in candidates).items())),
    }
    return dict(summary=summary, per_query=per_query, by_intent=by_intent, rankings=rankings)
