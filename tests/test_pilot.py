import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class PilotTests(unittest.TestCase):
    def test_frozen_config_cannot_reach_pilot_inputs(self):
        with tempfile.TemporaryDirectory() as directory:
            config = Path(directory) / "pilot.json"
            config.write_text('{"backend":"local","purpose":"frozen"}', encoding="utf-8")
            result = subprocess.run(
                [sys.executable, "-m", "prism", "pilot", "--config", str(config), "--arm", "self"],
                cwd=ROOT, env={**os.environ, "PYTHONPATH": str(ROOT / "src")},
                capture_output=True, text=True,
            )
        self.assertEqual(result.returncode, 1)
        self.assertIn("A local pilot requires a development configuration", result.stderr)
