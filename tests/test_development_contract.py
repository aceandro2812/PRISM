import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ContractTests(unittest.TestCase):
    def test_development_pair_matches_v1_contracts(self):
        cases = [
            json.loads(line)
            for line in (ROOT / "examples/dev/public.jsonl").read_text().splitlines()
        ]
        gold = [
            json.loads(line)
            for line in (ROOT / "examples/dev/private.jsonl").read_text().splitlines()
        ]
        self.assertEqual(len(cases), 2)
        self.assertEqual(len(gold), 2)
        self.assertEqual(len({case["pair_id"] for case in cases}), 1)
        self.assertEqual({case["split"] for case in cases}, {"dev"})
        self.assertEqual([case["case_id"] for case in cases], [row["case_id"] for row in gold])
        self.assertEqual({row["failure_class"] for row in gold}, {"temporary", "permanent"})

    def test_synthetic_rows_pass_standard_json_schema_validation(self):
        try:
            from jsonschema import Draft202012Validator
        except ImportError:
            self.skipTest("install requirements-dev.lock for JSON Schema validation")
        for name, filename in (("public-case", "public"), ("private-score", "private")):
            schema = json.loads((ROOT / f"contracts/v1/{name}.schema.json").read_text(encoding="utf-8"))
            Draft202012Validator.check_schema(schema)
            validator = Draft202012Validator(schema)
            for line in (ROOT / f"examples/dev/{filename}.jsonl").read_text(encoding="utf-8").splitlines():
                validator.validate(json.loads(line))
