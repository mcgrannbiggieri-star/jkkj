"""Deterministic test-based comparison of trusted, constructed Python samples."""
import csv
import json
from pathlib import Path
import subprocess
import sys

WORKER = Path(__file__).with_name('worker.py')


def validate_expected(value):
    if not isinstance(value, dict):
        raise ValueError('Outcome must be an object')
    kind = value.get('kind')
    if kind == 'value' and set(value) == {'kind', 'value'}:
        json.dumps(value, allow_nan=False)
        return
    if kind == 'exception' and set(value) == {'kind', 'exception'} and isinstance(value['exception'], str) and value['exception']:
        return
    raise ValueError('Expected exactly a value or named exception outcome')


def validate_tasks(tasks):
    if not isinstance(tasks, list) or not tasks:
        raise ValueError('Tasks must be a nonempty list')
    seen = set()
    for task in tasks:
        if not isinstance(task, dict) or set(task) != {'id', 'title', 'specification', 'error_label', 'rationale', 'cases', 'candidates'}:
            raise ValueError('Invalid task schema')
        for field in ('id', 'title', 'specification', 'error_label', 'rationale'):
            if not isinstance(task[field], str) or not task[field]:
                raise ValueError('Task text fields must be nonempty strings')
        if task['id'] in seen:
            raise ValueError('Duplicate task id')
        seen.add(task['id'])
        candidates = task['candidates']
        if not isinstance(candidates, list) or len(candidates) != 2:
            raise ValueError('Exactly two candidates required')
        for candidate in candidates:
            if not isinstance(candidate, dict) or set(candidate) != {'id', 'role', 'code'} or not isinstance(candidate['code'], str) or not candidate['code'].strip():
                raise ValueError('Invalid candidate schema')
        if {c['id'] for c in candidates} != {'A', 'B'} or {c['role'] for c in candidates} != {'reference', 'constructed_error'}:
            raise ValueError('Candidate ids and roles must be unique')
        if not isinstance(task['cases'], list) or not task['cases']:
            raise ValueError('Cases must be a nonempty list')
        case_ids, categories = set(), set()
        for case in task['cases']:
            if not isinstance(case, dict) or set(case) != {'id', 'category', 'input', 'expected'}:
                raise ValueError('Invalid case schema')
            if not isinstance(case['id'], str) or not case['id'] or case['id'] in case_ids:
                raise ValueError('Missing or duplicate case id')
            if case['category'] not in {'normal', 'boundary', 'invalid'}:
                raise ValueError('Invalid case category')
            json.dumps(case['input'], allow_nan=False)
            case_ids.add(case['id'])
            categories.add(case['category'])
            validate_expected(case['expected'])
        if categories != {'normal', 'boundary', 'invalid'}:
            raise ValueError('All three categories required')


def load_tasks(path):
    tasks = json.loads(Path(path).read_text(encoding='utf-8'))
    validate_tasks(tasks)
    return tasks


def execute(code, argument, timeout=2.0):
    if timeout <= 0:
        raise ValueError('Timeout must be positive')
    try:
        process = subprocess.run([sys.executable, '-I', str(WORKER)],
                                 input=json.dumps({'code': code, 'input': argument}, allow_nan=False),
                                 capture_output=True, text=True, encoding='utf-8', timeout=timeout)
    except subprocess.TimeoutExpired:
        return {'kind': 'timeout'}
    if process.returncode != 0:
        return {'kind': 'process_error', 'returncode': process.returncode}
    try:
        actual = json.loads(process.stdout, parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))
        validate_expected(actual)
        return actual
    except (ValueError, TypeError):
        return {'kind': 'protocol_error'}


def exact_equal(left, right):
    if type(left) is not type(right):
        return False
    if isinstance(left, dict):
        return left.keys() == right.keys() and all(exact_equal(left[k], right[k]) for k in left)
    if isinstance(left, list):
        return len(left) == len(right) and all(exact_equal(a, b) for a, b in zip(left, right))
    return left == right


def matches(actual, expected):
    validate_expected(expected)
    try:
        validate_expected(actual)
    except (TypeError, ValueError):
        return False
    return exact_equal(actual, expected)


def summarize(rows):
    if not rows:
        raise ValueError('Cannot summarize zero evaluations')
    candidates, categories, outcomes = {}, {}, {}
    seen = set()
    for row in rows:
        key = (row['task_id'], row['candidate_id'], row['case_id'])
        if key in seen or type(row['passed']) is not bool:
            raise ValueError('Duplicate evaluation or non-boolean pass flag')
        seen.add(key)
        group = candidates.setdefault(key[:2], {'passed': 0, 'total': 0})
        category = categories.setdefault(row['category'], {'passed': 0, 'total': 0})
        for tally in (group, category):
            tally['total'] += 1
            tally['passed'] += row['passed']
        kind = row['actual']['kind']
        outcomes[kind] = outcomes.get(kind, 0) + 1
    candidate_rows = []
    for (task, candidate), tally in sorted(candidates.items()):
        candidate_rows.append({'task_id': task, 'candidate_id': candidate, **tally, 'pass_rate': tally['passed'] / tally['total']})
    preferences = []
    for task in sorted({key[0] for key in candidates}):
        a, b = candidates[(task, 'A')], candidates[(task, 'B')]
        if a['total'] != b['total']:
            raise ValueError('Paired candidates require identical denominators')
        a_cases = {r['case_id'] for r in rows if r['task_id'] == task and r['candidate_id'] == 'A'}
        b_cases = {r['case_id'] for r in rows if r['task_id'] == task and r['candidate_id'] == 'B'}
        if a_cases != b_cases:
            raise ValueError('Paired candidates require identical case sets')
        preferred = 'A' if a['passed'] > b['passed'] else 'B' if b['passed'] > a['passed'] else 'tie'
        preferences.append({'task_id': task, 'preferred': preferred, 'a_passed': a['passed'], 'b_passed': b['passed'], 'cases_per_candidate': a['total'], 'basis': 'Unweighted exact test outcomes only'})
    passed = sum(row['passed'] for row in rows)
    return {'task_count': len(preferences), 'candidate_count': len(candidates), 'evaluation_count': len(rows),
            'passed': passed, 'failed': len(rows) - passed, 'pass_rate': passed / len(rows),
            'fully_passing_candidates': sum(c['passed'] == c['total'] for c in candidate_rows),
            'by_category': {k: {**v, 'pass_rate': v['passed'] / v['total']} for k, v in sorted(categories.items())},
            'outcome_counts': dict(sorted(outcomes.items())), 'candidates': candidate_rows, 'preferences': preferences}


def run(tasks, output, timeout=2.0):
    validate_tasks(tasks)
    rows = []
    for task in tasks:
        for candidate in task['candidates']:
            for case in task['cases']:
                actual = execute(candidate['code'], case['input'], timeout)
                rows.append({'task_id': task['id'], 'candidate_id': candidate['id'], 'case_id': case['id'],
                             'category': case['category'], 'expected': case['expected'], 'actual': actual,
                             'passed': matches(actual, case['expected'])})
    metrics = summarize(rows)
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    for name, data in [('case_results', rows), ('metrics', metrics)]:
        (output / (name + '.json')).write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    for name, data in [('case_results', rows), ('candidate_scores', metrics['candidates']), ('pair_preferences', metrics['preferences'])]:
        with (output / (name + '.csv')).open('w', encoding='utf-8', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=list(data[0]))
            writer.writeheader()
            writer.writerows({k: json.dumps(v, ensure_ascii=False, sort_keys=True) if isinstance(v, dict) else v for k, v in row.items()} for row in data)
    return metrics
