import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class SmokeTests(unittest.TestCase):
    def test_mock_smoke_reports_both_routes(self):
        result = subprocess.run(
            [sys.executable, "-m", "prism", "smoke", "--backend", "mock"],
            cwd=ROOT,
            env={**os.environ, "PYTHONPATH": str(ROOT / "src")},
            capture_output=True,
            check=True,
            text=True,
        )
        report = json.loads(result.stdout)
        self.assertEqual(report["backend"], "mock")
        self.assertEqual(report["correct"], 2)
        self.assertEqual(report["total"], 2)
        self.assertEqual(
            [record["failure_class"] for record in report["records"]],
            ["temporary", "permanent"],
        )
