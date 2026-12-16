"""Offline outcome probe. No model calls and no semantic grading of prose.

Give both arms this same synthetic task, withholding this file:
Return only a JSON object. Starting with {"shots":[1,2,3,4,5],"logo":true},
remove shot 5 and keep the end logo. The failed draft was
{"shots":[1,2,3,4],"logo":false}. Keep every other shot in order.
Save the raw baseline and revised responses separately. Run
python tests/test_revision.py baseline.txt revised.txt
This one case tests repair versus regression, not general effectiveness.
"""
import json
from pathlib import Path
import sys
import unittest


def unique_object(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("duplicate key")
    return dict(pairs)


def score(raw):
    try:
        obj = json.loads(raw, object_pairs_hook=unique_object)
    except (ValueError, RecursionError):
        obj = None
    valid = isinstance(obj, dict) and set(obj) == {"shots", "logo"}
    fixed = isinstance(obj, dict) and obj.get("logo") is True
    shots = obj.get("shots") if isinstance(obj, dict) else None
    kept = shots == [1, 2, 3, 4] and all(type(n) is int for n in shots)
    return dict(repaired=fixed, preserved=kept, exact_keys=valid,
                success=valid and fixed and kept)


class RevisionTests(unittest.TestCase):
    def test_repair_and_regression_are_separate(self):
        for logo in (True, False):
            for kept in (True, False):
                raw = json.dumps(dict(logo=logo, shots=[1, 2, 3, 4] if kept else [1, 2, 3, 4, 5]))
                self.assertEqual(score(raw), dict(repaired=logo, preserved=kept,
                                                  exact_keys=True, success=logo and kept))

    def test_invalid_outputs(self):
        for raw in ('null', 'not JSON', '{"shots":[true,2,3,4],"logo":true}',
                    '{"shots":[1,2,3,4],"logo":1}',
                    '{"shots":[1,2,3,4],"logo":false,"logo":true}',
                    '{"shots":[1,2,3,4],"logo":true,"extra":0}'):
            self.assertFalse(score(raw)["success"], raw)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: python tests/test_revision.py baseline.txt revised.txt")
    for path in sys.argv[1:]:
        print(json.dumps(dict(file=path, **score(Path(path).read_text(encoding="utf-8")))))
