import tempfile
import unittest
from pathlib import Path

from prism.contracts import read_jsonl
from prism.generate_fixtures import generate
from prism.scorer import load_gold


class FixtureGeneratorTests(unittest.TestCase):
    def test_disposable_pair_is_reproducible_and_has_independent_gold(self):
        with tempfile.TemporaryDirectory() as temp:
            first, second = Path(temp) / "first", Path(temp) / "second"
            self.assertEqual(generate(first, "dev", 83, 1), generate(second, "dev", 83, 1))
            cases = read_jsonl(first / "public.jsonl")
            gold = load_gold(first / "private.jsonl")
        self.assertEqual(len(cases), 2)
        self.assertEqual(cases[0]["schema"], cases[1]["schema"])
        self.assertEqual(cases[0]["failed_call"], gold[cases[0]["case_id"]]["gold_actions"][0])
        self.assertNotEqual(cases[1]["failed_call"], gold[cases[1]["case_id"]]["gold_actions"][0])
        self.assertEqual(gold[cases[0]["case_id"]]["gold_actions"], gold[cases[1]["case_id"]]["gold_actions"])
