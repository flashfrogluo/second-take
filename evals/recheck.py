"""Compare two sets of evidence-based judgments against one fixed rubric.

Local files only. Reviewers decide what the evidence establishes. This program
checks completeness, separates scope changes and computes transitions.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys


def unique(items):
    obj = dict(items)
    if len(obj) != len(items):
        raise ValueError('duplicate key in JSON')
    return obj


def load(path):
    return json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=unique)


def require_text(obj, where):
    if any(not isinstance(v, str) or not v.strip() for v in obj.values()):
        raise ValueError(f'{where}: all fields must be nonempty text')
    for v in obj.values():
        v.encode('utf-8')


def rubric(items):
    if not isinstance(items, list) or not items:
        raise ValueError('expected a nonempty list of checks')
    rules = {}
    for n, item in enumerate(items, 1):
        fields = {'id', 'priority', 'scope', 'source', 'criterion'}
        if not isinstance(item, dict):
            raise ValueError(f'check {n}: expected an object')
        if item.get('scope') != 'shared':
            fields.add('change')
        if set(item) != fields:
            raise ValueError(f'check {n}: wrong fields or missing change reason')
        require_text(item, f'check {n}')
        key = item['id']
        if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_-]{0,63}', key) or key in rules:
            raise ValueError(f'check {n}: invalid or repeated ID')
        if item['scope'] not in ('shared', 'new', 'retired'):
            raise ValueError(f'{key}: invalid scope')
        if item['priority'] not in ('required', 'advisory'):
            raise ValueError(f'{key}: invalid priority')
        rules[key] = item
    return rules


def fingerprint(rules):
    # Ignore presentation order, keep wording, sources, scope and priority.
    data = json.dumps(rules, sort_keys=True, separators=(',', ':')).encode('utf-8')
    return hashlib.sha256(data).hexdigest()


def template(rules, phase):
    skip = 'new' if phase == 'before' else 'retired'
    expected = {k for k, item in rules.items() if item['scope'] != skip}
    return dict(rubric_sha256=fingerprint(rules), phase=phase,
                judgments={k: dict(verdict='', evidence='') for k in sorted(expected)})


def read_verdicts(rules, review, phase):
    form = template(rules, phase)
    if not isinstance(review, dict) or set(review) != set(form) or review['phase'] != phase:
        raise ValueError(f'{phase}: expected the matching review template')
    if review['rubric_sha256'] != form['rubric_sha256']:
        raise ValueError(f'{phase}: rubric changed. Re-evaluate both versions under the same rules')
    records = review['judgments']
    if not isinstance(records, dict) or set(records) != set(form['judgments']):
        raise ValueError(f'{phase}: check IDs do not match active scope')
    for key, entry in records.items():
        if not isinstance(entry, dict) or set(entry) != {'verdict', 'evidence'}:
            raise ValueError(f'{phase} {key}: expected verdict and evidence')
        require_text(entry, f'{phase} {key}')
        if entry['verdict'] not in ('pass', 'fail', 'unknown'):
            raise ValueError(f'{phase} {key}: invalid verdict')
    return {k: entry['verdict'] for k, entry in records.items()}


def compare(rules, before, after):
    old = read_verdicts(rules, before, 'before')
    current = read_verdicts(rules, after, 'after')
    changes = {}
    failed, pending, required = [], [], []
    for key in sorted(rules):
        row = rules[key]
        a, b = old.get(key), current.get(key)
        if row['scope'] != 'shared':
            change = row['scope']
        elif a == b:
            change = {'pass': 'kept', 'fail': 'still_failing', 'unknown': 'still_unknown'}[b]
        elif a == 'unknown':
            change = 'now_known'
        elif b == 'unknown':
            change = 'now_unknown'
        else:
            change = 'fixed' if b == 'pass' else 'regressed'
        changes[key] = dict(before=a, after=b, change=change, priority=row['priority'])
        if b is not None and row['priority'] == 'required':
            required.append(key)
            if b == 'fail':
                failed.append(key)
            elif b == 'unknown':
                pending.append(key)
    verdict = 'not_applicable'
    if required:
        verdict = 'fail' if failed else 'unknown' if pending else 'pass'
    # Never echo user-supplied evidence into output or logs.
    return dict(rubric_sha256=fingerprint(rules), required_verdict=verdict, required_failures=failed,
                required_unknowns=pending, changes=changes)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('rules', type=Path)
    parser.add_argument('before', type=Path, nargs='?')
    parser.add_argument('after', type=Path, nargs='?')
    parser.add_argument('--template', choices=('before', 'after'), help='emit a blank review form')
    args = parser.parse_args()
    try:
        rules = rubric(load(args.rules))
        if args.template and args.before is None and args.after is None:
            result = template(rules, args.template)
        elif not args.template and args.before and args.after:
            result = compare(rules, load(args.before), load(args.after))
        else:
            parser.error('supply both reviews or choose --template before/after')
    except (ValueError, OSError, RecursionError) as exc:
        parser.error(str(exc))
    json.dump(result, sys.stdout, indent=2)
    print()


if __name__ == '__main__':
    main()
