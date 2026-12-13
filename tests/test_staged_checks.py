import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def staged_check(extra_path=None):
    with tempfile.TemporaryDirectory() as temp:
        checkout = Path(temp)
        for directory in ("contracts", "examples"):
            shutil.copytree(ROOT / directory, checkout / directory)
        if extra_path:
            bad = checkout / extra_path
            bad.parent.mkdir(parents=True, exist_ok=True)
            bad.write_text('{"split":"test"}\n', encoding="utf-8")
        subprocess.run(["git", "init", "-q"], cwd=checkout, check=True)
        subprocess.run(["git", "-c", "core.autocrlf=false", "add", "."], cwd=checkout, check=True)
        return subprocess.run(
            [sys.executable, str(ROOT / "tools/check_staged.py")],
            cwd=checkout, env={**os.environ, "PYTHONPATH": str(ROOT / "src")},
            capture_output=True, text=True,
        )


class StagedChecksTests(unittest.TestCase):
    def test_broken_fixture_is_blocked_in_a_temporary_repo(self):
        result = staged_check("fixtures/broken.jsonl")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("remove held-out data", result.stderr)

    def test_valid_fixture_passes_in_a_temporary_repo(self):
        try:
            import jsonschema  # noqa: F401
        except ImportError:
            self.skipTest("install requirements-dev.lock for staged contract validation")
        result = staged_check()
        self.assertEqual(result.returncode, 0, result.stderr)
