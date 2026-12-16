"""Test rubric identity, complete evidence records and all verdict changes."""
from pathlib import Path
import importlib.util
import itertools
import json
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('recheck', ROOT / 'evals/recheck.py')
review = importlib.util.module_from_spec(spec)
spec.loader.exec_module(review)
EXAMPLE = ROOT / 'evals/example'


class RecheckTests(unittest.TestCase):
    def setUp(self):
        self.items = review.load(EXAMPLE / 'checks.json')
        self.rules = review.rubric(self.items)
        self.before, self.after = [review.load(EXAMPLE / (phase + '.json')) for phase in ('before', 'after')]

    def test_example_separates_scope_from_quality(self):
        report = review.compare(self.rules, self.before, self.after)
        self.assertEqual(report['required_verdict'], 'fail')
        self.assertEqual(report['required_unknowns'], ['R3'])
        self.assertEqual(report['required_failures'], ['R1'])
        self.assertEqual({k: row['change'] for k, row in report['changes'].items()}, dict(
            R1='regressed', R2='fixed', R3='still_unknown', R4='retired', R5='new'))
        self.assertNotIn('003', json.dumps(report, ensure_ascii=False))

    def test_all_nine_transitions(self):
        expected = ['kept', 'regressed', 'now_unknown', 'fixed', 'still_failing',
                    'now_unknown', 'now_known', 'now_known', 'still_unknown']
        rules = review.rubric(self.items[:1])
        for (a, b), label in zip(itertools.product(('pass', 'fail', 'unknown'), repeat=2), expected):
            old, new = [review.template(rules, p) for p in ('before', 'after')]
            for form, v in ((old, a), (new, b)):
                form['judgments']['R1'] = dict(verdict=v, evidence='fixture')
            report = review.compare(rules, old, new)
            self.assertEqual(report['changes']['R1']['change'], label)
            self.assertEqual(report['required_verdict'], b)

    def test_changed_rule_needs_new_reviews(self):
        self.assertEqual(review.fingerprint(self.rules), review.fingerprint(review.rubric(self.items[::-1])))
        for field, value in [('criterion', 'different'), ('priority', 'advisory'), ('source', 'new source')]:
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, 'rubric changed'):
                changed = review.rubric([dict(self.items[0], **{field: value}), *self.items[1:]])
                review.compare(changed, self.before, self.after)
        with self.assertRaisesRegex(ValueError, 'rubric changed'):
            review.compare(self.rules, self.before, dict(self.after, rubric_sha256='changed'))

    def test_missing_checks_incomplete_evidence_and_swapped_order(self):
        with self.assertRaises(ValueError):
            review.compare(self.rules, self.after, self.before)
        for record in [dict(verdict='pass', evidence=' '), dict(verdict='yes', evidence='text'), None]:
            broken = dict(self.after['judgments'], R1=record)
            if record is None:
                del broken['R1']
            with self.assertRaises(ValueError):
                review.compare(self.rules, self.before, dict(self.after, judgments=broken))

    def test_advisory_failure_does_not_block(self):
        for required, expected in [(True, 'pass'), (False, 'not_applicable')]:
            rules = review.rubric([dict(self.items[0], priority='advisory'), *self.items[1:2 if required else 1]])
            forms = [review.template(rules, phase) for phase in ('before', 'after')]
            for form in forms:
                for key in form['judgments']:
                    form['judgments'][key] = dict(verdict='fail' if key == 'R1' else 'pass', evidence='fixture')
            self.assertEqual(review.compare(rules, *forms)['required_verdict'], expected)

    def test_bad_rubrics(self):
        for rows in [[], self.items * 2, [dict(self.items[0], source=' ')],
                     [dict(self.items[0], scope='new')], [dict(self.items[0], scope='retired', change='')]]:
            with self.assertRaises(ValueError):
                review.rubric(rows)
        with self.assertRaises(ValueError):
            review.unique([('R1', 'pass'), ('R1', 'fail')])


if __name__ == '__main__':
    unittest.main()
