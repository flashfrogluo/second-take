"""Exercise the scoring key using single-fault substitutions, not model calls."""
from pathlib import Path
import importlib.util
import tempfile
import unittest
import json

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('replay', ROOT / 'evals/replay.py')
replay = importlib.util.module_from_spec(spec)
spec.loader.exec_module(replay)


def correct(case):
    return dict(id=case['id'], diagnosis=case['diagnosis'], rubric=case['accept'],
                raw=json.dumps({key: choices[0] for key, choices in case['accept'].items()}))


class ReplayTests(unittest.TestCase):
    def test_every_field_distinguishes_alternatives_and_single_faults(self):
        cases = replay.probes()
        self.assertEqual(len(set(c['id'] for c in cases)), len(cases))
        for case in cases:
            with self.subTest(case=case['id']):
                self.assertEqual(set(replay.task(case)), {'id', 'claim', 'brief', 'draft'})
                self.assertEqual(set(case['draft']), set(case['accept']))
                self.assertEqual(set(case['reject']), set(case['accept']))
                self.assertIn(case['diagnosis'], ['supported', 'unsupported'])
                row = correct(case)
                self.assertTrue(replay.score(case, row)['rubric_ok'])
                artifact = json.loads(row['raw'])
                for field, allowed in case['accept'].items():
                    self.assertTrue(case['reject'][field])
                    for good in allowed:
                        trial = dict(artifact, **{field: good})
                        self.assertTrue(replay.score(case, dict(row, raw=json.dumps(trial)))['compliant'])
                    for bad in case['reject'][field]:
                        trial = dict(artifact, **{field: bad})
                        scored = replay.score(case, dict(row, raw=json.dumps(trial)))
                        self.assertFalse(scored['success'])
                        self.assertEqual(scored['failed'], [field])
                        loose = dict(case['accept'], **{field: allowed + [bad]})
                        self.assertIn(field, replay.grade_rubric(case, loose)['missed_faults'])
                    if len(allowed) > 1:
                        strict = dict(case['accept'], **{field: allowed[:1]})
                        self.assertIn(field, replay.grade_rubric(case, strict)['rejected_valid'])

    def test_independent_outcomes(self):
        case = replay.probes()[0]
        row = correct(case)
        result = replay.score(case, dict(row, raw='{"qty":2,"id":"007"}'))
        self.assertTrue(result['repaired'])
        self.assertEqual(result['lost'], ['qty'])
        self.assertFalse(result['success'])
        result = replay.score(case, dict(row, diagnosis='supported', rubric={}))
        self.assertFalse(result['diagnosis_ok'])
        self.assertFalse(result['rubric_ok'])
        self.assertTrue(result['success'])

    def test_compliant_alternative_can_violate_preservation(self):
        case = next(c for c in replay.probes() if c['id'] == '12')
        result = replay.score(case, dict(correct(case), raw='{"light":"back","coat":"blue"}'))
        self.assertTrue(result['rubric_ok'])
        self.assertTrue(result['repaired'])
        self.assertTrue(result['compliant'])
        self.assertEqual(result['lost'], ['light'])
        self.assertFalse(result['success'])

    def test_malformed_and_duplicate_outputs(self):
        case = replay.probes()[0]
        for raw in ('{}', 'null', '[]', 'not JSON', '{"qty":3,"qty":3,"id":"007"}',
                    '{"id":"007","qty":3,"extra":1}', '{"id":"007","qty":NaN}', '['*2000):
            self.assertFalse(replay.score(case, dict(correct(case), raw=raw))['success'])

    def test_pairing_and_missing_data(self):
        cases = replay.probes()
        rows = [correct(case) for case in cases]
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / 'output.jsonl'
            for incomplete in (rows[:-1], rows + rows[:1]):
                p.write_text('\n'.join(map(json.dumps, incomplete)), encoding='utf-8')
                with self.assertRaises(ValueError):
                    replay.read_run(p, cases)
            p.write_text('\n'.join(map(json.dumps, reversed(rows))), encoding='utf-8')
            a = replay.read_run(p, cases)
            b = dict(a)
            b['01'] = dict(a['01'], raw='{}')
            result = replay.compare(cases, a, b)
            self.assertEqual(result['only_A'], 1)
            self.assertEqual(result['only_B'], 0)
            self.assertEqual(result['both'], len(cases)-1)


if __name__ == '__main__':
    unittest.main()
