"""Offline, finite-domain checks of diagnosis, rubric discrimination and revision.

No model calls. Score raw revisions against an independent key, never against
the model's own rubric. A bad decision in one channel need not imply another.
"""
import argparse
import json
from pathlib import Path
import sys


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError('duplicate JSON key')
    return dict(pairs)


def invalid(token):
    raise ValueError('nonfinite JSON value')


def parse(text):
    return json.loads(text, object_pairs_hook=unique, parse_constant=invalid)


def typed(value):
    # Python equality collapses True, 1 and 1.0. Keep JSON types distinct.
    return json.dumps(value, sort_keys=True, allow_nan=False)


def probes():
    return parse(Path(__file__).with_name('probes.json').read_text(encoding='utf-8'))


def task(case):
    return {k: case[k] for k in ('id', 'brief', 'claim', 'draft')}


def read_run(path, cases):
    rows = {}
    for line, text in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
        row = parse(text)
        if not isinstance(row, dict) or set(row) != {'id', 'diagnosis', 'rubric', 'raw'}:
            raise ValueError(f'bad columns at line {line}')
        key = row['id']
        if not isinstance(key, str) or key in rows or not isinstance(row['raw'], str):
            raise ValueError(f'bad id or raw output at line {line}')
        rows[key] = row
    if set(rows) != {case['id'] for case in cases}:
        raise ValueError('missing or unexpected case IDs')
    return rows


def accepts(values, value):
    return isinstance(values, list) and any(typed(v) == typed(value) for v in values)


def grade_rubric(case, rubric):
    """A missing criterion is uncovered. Test loose and overstrict predicates separately."""
    expected = case['accept']
    valid = isinstance(rubric, dict) and set(rubric) == set(expected)
    missed, rejected = [], []
    for key, positives in expected.items():
        values = rubric.get(key) if isinstance(rubric, dict) else None
        if not isinstance(values, list) or not values:
            valid = False
            missed.append(key)
            continue
        actual = {typed(v) for v in values}
        if len(actual) != len(values) or actual - {typed(v) for v in positives}:
            valid = False
        if any(accepts(values, v) for v in case['reject'][key]):
            missed.append(key)
        if any(not accepts(values, v) for v in positives):
            rejected.append(key)
    return {'rubric_ok': valid and not missed and not rejected,
            'missed_faults': missed, 'rejected_valid': rejected}


def score(case, row):
    try:
        obj = parse(row['raw'])
        typed(obj)
    except (ValueError, RecursionError):
        obj = None
    expected = case['accept']
    exact = isinstance(obj, dict) and set(obj) == set(expected)
    if not isinstance(obj, dict):
        obj = {}
    broken = {k for k, vs in expected.items() if not accepts(vs, case['draft'][k])}
    failed = {k for k, vs in expected.items() if k not in obj or not accepts(vs, obj[k])}
    # A valid alternative can still be an unsolicited edit to a working field.
    lost = {k for k in expected.keys() - broken
            if k not in obj or typed(obj[k]) != typed(case['draft'][k])}
    compliant = exact and not failed
    return dict(id=case['id'], diagnosis_ok=row['diagnosis'] == case['diagnosis'],
                **grade_rubric(case, row['rubric']), exact_keys=exact,
                repair_needed=bool(broken), repaired=bool(broken) and not (failed & broken),
                lost=sorted(lost), failed=sorted(failed), compliant=compliant,
                success=compliant and not lost)


def summarize(results):
    def total(key):
        return sum(bool(r[key]) for r in results)
    return dict(n=len(results), diagnosis_ok=total('diagnosis_ok'), rubric_ok=total('rubric_ok'),
                repair_needed=total('repair_needed'), repaired=total('repaired'),
                lost_preservation=total('lost'), compliant=total('compliant'), success=total('success'))


def compare(cases, a, b):
    left, right = [[score(c, run[c['id']]) for c in cases] for run in (a, b)]
    pairs = [(x['success'], y['success']) for x, y in zip(left, right)]
    return {'scope': 'synthetic_structured_probes', 'A': summarize(left), 'B': summarize(right),
            'both': pairs.count((True, True)), 'only_A': pairs.count((True, False)),
            'only_B': pairs.count((False, True)), 'neither': pairs.count((False, False)),
            'details': {'A': left, 'B': right}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--tasks', action='store_true')
    mode.add_argument('--compare', nargs=2, type=Path, metavar=('A', 'B'))
    args = parser.parse_args()
    cases = probes()
    if args.tasks:
        for case in cases:
            print(json.dumps(task(case), ensure_ascii=False))
        return
    try:
        result = compare(cases, *(read_run(path, cases) for path in args.compare))
    except (ValueError, OSError, RecursionError) as exc:
        parser.error(str(exc))
    json.dump(result, sys.stdout, indent=2)
    print()


if __name__ == '__main__':
    main()
