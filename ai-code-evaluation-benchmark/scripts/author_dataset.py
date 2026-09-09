"""Transparent, hand-specified fixtures; expected answers are not computed by candidates.

Created with AI assistance on 2026-09-09. This is a dataset maintenance tool,
not a collection of outputs captured from any model.
"""
import json
from pathlib import Path

TASKS = []


def add(key, title, spec, validation, good, bad, label, rationale, examples, invalid):
    prefix = 'def solve(x):\n'
    if validation:
        prefix += '    if not (' + validation + '):\n        raise ValueError("Invalid input")\n'
    def code(body):
        return prefix + ''.join('    ' + line + '\n' for line in body.splitlines())
    reference_first = len(TASKS) % 2 == 0
    bodies = [(good, 'reference'), (bad, 'constructed_error')]
    if not reference_first:
        bodies.reverse()
    cases = [{'id': 'c' + str(i + 1), 'category': 'normal' if i < 2 else 'boundary', 'input': argument,
              'expected': {'kind': 'value', 'value': expected}} for i, (argument, expected) in enumerate(examples)]
    cases += [{'id': 'c' + str(i + 5), 'category': 'invalid', 'input': argument,
               'expected': {'kind': 'exception', 'exception': 'ValueError'}} for i, argument in enumerate(invalid)]
    TASKS.append({'id': key, 'title': title, 'specification': spec + ' Invalid inputs raise ValueError; booleans are not integers.',
                  'error_label': label, 'rationale': rationale, 'cases': cases,
                  'candidates': [{'id': letter, 'role': role, 'code': code(body)} for letter, (body, role) in zip('AB', bodies)]})


INTS = "isinstance(x, list) and all(type(v) is int for v in x)"
add('01_factorial', 'Factorial', 'Return n! for integer n >= 0.',
    'type(x) is int and x >= 0',
    'result = 1\nfor n in range(2, x + 1): result *= n\nreturn result',
    'result = 1\nfor n in range(2, x): result *= n\nreturn result',
    'off_by_one', 'Exclusive upper bound omits the final factor.',
    [(5, 120), (3, 6), (0, 1), (1, 1)], [-1, True])
add('02_prime', 'Primality', 'Return whether nonnegative integer n is prime.',
    'type(x) is int and x >= 0',
    'if x < 2: return False\nreturn all(x % d for d in range(2, __import__("math").isqrt(x) + 1))',
    'if x < 2: return False\nreturn all(x % d for d in range(2, __import__("math").isqrt(x)))',
    'square_boundary', 'Excluding the square-root divisor misclassifies perfect squares.',
    [(17, True), (9, False), (2, True), (4, False)], [-2, '7'])
add('03_median', 'Median', 'Return the median of a nonempty integer list; odd length returns int, even length float.',
    INTS + ' and len(x) > 0',
    'v = sorted(x)\nn = len(v)\nreturn v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2',
    'v = sorted(x)\nreturn v[len(v) // 2]',
    'even_length', 'Upper middle alone does not implement the even-length median.',
    [([3, 1, 2], 2), ([1, 4, 2, 3], 2.5), ([7], 7), ([0, 0], 0.0)], [[], [1, '2']])
add('04_brackets', 'Balanced brackets', 'Return whether a string containing only ()[]{} is properly nested. Empty is balanced.',
    "type(x) is str and all(c in '()[]{}' for c in x)",
    "stack = []\nfor c in x:\n    if c in '([{': stack.append(c)\n    elif not stack or stack.pop() != {')': '(', ']': '[', '}': '{'}[c]: return False\nreturn not stack",
    "return all(x.count(a) == x.count(b) for a, b in [('(', ')'), ('[', ']'), ('{', '}')])",
    'order_ignored', 'Matching counts cannot establish correct nesting or order.',
    [('([])', True), ('([)]', False), ('', True), (')(', False)], ['a', 12])
add('05_unique', 'Stable deduplication', 'Remove duplicate integers while preserving first occurrence order.',
    INTS, 'return list(dict.fromkeys(x))', 'return sorted(set(x))',
    'order_lost', 'Sorting the set changes the required stable order.',
    [([3, 1, 3, 2], [3, 1, 2]), ([2, 2, 1], [2, 1]), ([], []), ([1], [1])], [[True], None])
add('06_flatten', 'One-level flatten', 'Concatenate a list of integer lists in order, flattening exactly one level.',
    'isinstance(x, list) and all(isinstance(row, list) and all(type(v) is int for v in row) for row in x)',
    'return [v for row in x for v in row]', 'return [row[0] for row in x if row]',
    'data_loss', 'Selecting the first element silently drops the rest of each row.',
    [([[1, 2], [3]], [1, 2, 3]), ([[], [4, 5]], [4, 5]), ([], []), ([[]], [])], [[1, 2], [[[1]]]])
add('07_intervals', 'Merge closed intervals', 'Merge sorted or unsorted closed integer intervals [start,end] where start <= end. Touching intervals merge.',
    'isinstance(x, list) and all(isinstance(v, list) and len(v) == 2 and all(type(n) is int for n in v) and v[0] <= v[1] for v in x)',
    'out = []\nfor lo, hi in sorted(x):\n    if out and lo <= out[-1][1]: out[-1][1] = max(out[-1][1], hi)\n    else: out.append([lo, hi])\nreturn out',
    'out = []\nfor lo, hi in sorted(x):\n    if out and lo < out[-1][1]: out[-1][1] = max(out[-1][1], hi)\n    else: out.append([lo, hi])\nreturn out',
    'endpoint_semantics', 'Strict overlap fails to merge intervals that share an endpoint.',
    [([[4, 6], [1, 5]], [[1, 6]]), ([[1, 2], [2, 3]], [[1, 3]]), ([], []), ([[1, 1], [1, 2]], [[1, 2]])], [[[3, 1]], [[1, '2']]])
add('08_search', 'First matching index', 'Input is {values: sorted integer list, target: integer}. Return the first matching index, or -1.',
    "isinstance(x, dict) and set(x) == {'values', 'target'} and isinstance(x['values'], list) and all(type(v) is int for v in x['values']) and x['values'] == sorted(x['values']) and type(x['target']) is int",
    "v = x['values']\nt = x['target']\ni = __import__('bisect').bisect_left(v, t)\nreturn i if i < len(v) and v[i] == t else -1",
    "v = x['values']\nt = x['target']\ni = __import__('bisect').bisect_right(v, t) - 1\nreturn i if i >= 0 and v[i] == t else -1",
    'duplicate_index', 'Rightmost match violates the first-occurrence requirement.',
    [({'values': [1, 2, 2, 3], 'target': 2}, 1), ({'values': [1, 3], 'target': 2}, -1), ({'values': [], 'target': 1}, -1), ({'values': [5, 5], 'target': 5}, 0)], [{'values': [2, 1], 'target': 1}, {'values': [1], 'target': True}])
add('09_chunk', 'Fixed-size chunks', 'Input is {values: integer list, size: positive integer}. Include a final partial chunk.',
    "isinstance(x, dict) and set(x) == {'values', 'size'} and isinstance(x['values'], list) and all(type(v) is int for v in x['values']) and type(x['size']) is int and x['size'] > 0",
    "v, n = x['values'], x['size']\nreturn [v[i:i+n] for i in range(0, len(v), n)]",
    "v, n = x['values'], x['size']\nreturn [v[i:i+n] for i in range(0, len(v) - n + 1, n)]",
    'tail_dropped', 'Only full chunks are returned, losing a partial tail.',
    [({'values': [1, 2, 3], 'size': 2}, [[1, 2], [3]]), ({'values': [1, 2, 3, 4], 'size': 2}, [[1, 2], [3, 4]]), ({'values': [], 'size': 1}, []), ({'values': [9], 'size': 3}, [[9]])], [{'values': [], 'size': 0}, {'values': [1], 'size': True}])
add('10_rotate', 'Rotate right', 'Input is {values: integer list, steps: nonnegative integer}. Rotate right modulo length; empty returns [].',
    "isinstance(x, dict) and set(x) == {'values', 'steps'} and isinstance(x['values'], list) and all(type(v) is int for v in x['values']) and type(x['steps']) is int and x['steps'] >= 0",
    "v = x['values']\nif not v: return []\nn = x['steps'] % len(v)\nreturn v[-n:] + v[:-n] if n else v[:]",
    "v = x['values']\nn = x['steps']\nreturn v[-n:] + v[:-n] if n else v[:]",
    'modulo_missing', 'Steps larger than length must be reduced modulo length.',
    [({'values': [1, 2, 3], 'steps': 1}, [3, 1, 2]), ({'values': [1, 2, 3], 'steps': 4}, [3, 1, 2]), ({'values': [], 'steps': 4}, []), ({'values': [1, 2], 'steps': 0}, [1, 2])], [{'values': [], 'steps': -1}, {'values': 'abc', 'steps': 1}])
add('11_rle', 'Run-length encoding', 'Encode consecutive equal characters as [character, count] pairs. Accept any string.',
    'type(x) is str',
    'out = []\nfor c in x:\n    if out and out[-1][0] == c: out[-1][1] += 1\n    else: out.append([c, 1])\nreturn out',
    "return [[c, x.count(c)] for c in dict.fromkeys(x)]",
    'global_vs_local', 'Global counts merge separate runs of the same character.',
    [('aabb', [['a', 2], ['b', 2]]), ('aba', [['a', 1], ['b', 1], ['a', 1]]), ('', []), ('x', [['x', 1]])], [[], 4])
add('12_words', 'Whitespace word count', 'Count casefolded whitespace-delimited tokens. Punctuation remains part of each token.',
    'type(x) is str',
    "return dict(__import__('collections').Counter(x.casefold().split()))",
    "return dict(__import__('collections').Counter(x.lower().split(' ')))",
    'normalization', 'Literal space splitting creates empty tokens and misses tabs; lower differs from casefold.',
    [('Hello hello world', {'hello': 2, 'world': 1}), ('a\tb a', {'a': 2, 'b': 1}), ('', {}), ('Straße STRASSE', {'strasse': 2})], [None, ['a']])
add('13_transpose', 'Matrix transpose', 'Transpose a rectangular list of integer rows. [] and matrices with zero columns return [].',
    'isinstance(x, list) and all(isinstance(row, list) and all(type(v) is int for v in row) for row in x) and (not x or all(len(row) == len(x[0]) for row in x))',
    'return [list(row) for row in zip(*x)]',
    'return [list(row) for row in zip(*x[::-1])]',
    'rotation_vs_transpose', 'Reversing rows before transposition rotates the matrix instead.',
    [([[1, 2], [3, 4]], [[1, 3], [2, 4]]), ([[1, 2, 3]], [[1], [2], [3]]), ([], []), ([[], []], [])], [[[1], [2, 3]], [[True]]])
add('14_leap', 'Gregorian leap year', 'Return whether a positive integer year is leap under the proleptic Gregorian rule.',
    'type(x) is int and x > 0',
    'return x % 4 == 0 and (x % 100 != 0 or x % 400 == 0)', 'return x % 4 == 0',
    'century_rule', 'Years divisible by 100 but not 400 are not leap years.',
    [(2024, True), (2023, False), (1900, False), (2000, True)], [0, 2024.0])
add('15_gcd', 'Greatest common divisor', 'Input is a two-integer list. Return the nonnegative GCD; gcd(0,0) = 0.',
    INTS + ' and len(x) == 2',
    'a, b = map(abs, x)\nwhile b: a, b = b, a % b\nreturn a',
    'a, b = x\nwhile b: a, b = b, a % b\nreturn a',
    'sign_normalization', 'Euclidean iteration can return a negative result without absolute normalization.',
    [([18, 24], 6), ([-18, -24], 6), ([0, 0], 0), ([-5, 0], 5)], [[1], [True, 2]])
add('16_slug', 'ASCII slug', 'Lowercase ASCII alphanumerics; replace every run of other characters with one hyphen and strip edge hyphens. Non-ASCII letters are separators.',
    'type(x) is str',
    "return __import__('re').sub('[^a-z0-9]+', '-', x.lower()).strip('-')",
    "return __import__('re').sub('[^a-z0-9]', '-', x.lower())",
    'separator_collapse', 'Per-character replacement leaves repeated and edge separators.',
    [('Hello World', 'hello-world'), ('  Hello,,, World! ', 'hello-world'), ('', ''), ('---', '')], [7, None])
add('17_window_sum', 'Sliding window sums', 'Input is {values: integer list, size: positive integer}. Return sums of complete contiguous windows only.',
    "isinstance(x, dict) and set(x) == {'values', 'size'} and isinstance(x['values'], list) and all(type(v) is int for v in x['values']) and type(x['size']) is int and x['size'] > 0",
    "v, n = x['values'], x['size']\nreturn [sum(v[i:i+n]) for i in range(len(v) - n + 1)]",
    "v, n = x['values'], x['size']\nreturn [sum(v[i:i+n]) for i in range(len(v))]",
    'partial_window', 'Trailing partial windows violate the complete-window contract.',
    [({'values': [1, 2, 3, 4], 'size': 2}, [3, 5, 7]), ({'values': [-1, 1, 2], 'size': 3}, [2]), ({'values': [], 'size': 2}, []), ({'values': [1], 'size': 2}, [])], [{'values': [1], 'size': 0}, {'values': [1.0], 'size': 1}])
add('18_top_k', 'Top k with duplicates', 'Input is {values: integer list, k: nonnegative integer}. Return up to k largest values descending, retaining duplicates.',
    "isinstance(x, dict) and set(x) == {'values', 'k'} and isinstance(x['values'], list) and all(type(v) is int for v in x['values']) and type(x['k']) is int and x['k'] >= 0",
    "return sorted(x['values'], reverse=True)[:x['k']]",
    "return sorted(set(x['values']), reverse=True)[:x['k']]",
    'duplicates_removed', 'Deduplication removes valid repeated entries from the top k.',
    [({'values': [3, 3, 1, 2], 'k': 2}, [3, 3]), ({'values': [1, 4, 2], 'k': 2}, [4, 2]), ({'values': [1], 'k': 0}, []), ({'values': [], 'k': 5}, [])], [{'values': [1], 'k': -1}, {'values': [1], 'k': True}])
add('19_merge_counts', 'Merge counters', 'Input is a list of objects mapping string keys to nonnegative integer counts. Sum matching keys; keep zero counts.',
    'isinstance(x, list) and all(isinstance(d, dict) and all(isinstance(k, str) and type(v) is int and v >= 0 for k, v in d.items()) for d in x)',
    'out = {}\nfor d in x:\n    for k, v in d.items(): out[k] = out.get(k, 0) + v\nreturn out',
    'out = {}\nfor d in x: out.update(d)\nreturn out',
    'overwrite_vs_sum', 'Dictionary update overwrites repeated keys instead of accumulating counts.',
    [([{'a': 2}, {'a': 3, 'b': 1}], {'a': 5, 'b': 1}), ([{'x': 1}, {'y': 2}], {'x': 1, 'y': 2}), ([], {}), ([{'z': 0}], {'z': 0})], [[{'a': -1}], [{'a': True}]])
add('20_divide', 'Finite integer division', 'Input is two integers [numerator,denominator] with nonzero denominator and absolute values <= 1000000. Return true division as float.',
    INTS + ' and len(x) == 2 and x[1] != 0 and all(abs(v) <= 1000000 for v in x)',
    'return x[0] / x[1]', 'return float(x[0] // x[1])',
    'floor_vs_true', 'Floor division loses fractional results and rounds negatives downward.',
    [([5, 2], 2.5), ([-5, 2], -2.5), ([0, 3], 0.0), ([4, 2], 2.0)], [[1, 0], [True, 2]])


if __name__ == '__main__':
    target = Path(__file__).resolve().parents[1] / 'data/tasks.json'
    target.write_text(json.dumps(TASKS, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(f'Wrote {len(TASKS)} manually specified tasks to {target.name}')
