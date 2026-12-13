import tempfile
import unittest
from pathlib import Path

from prism.contracts import read_jsonl, strict_json
from prism.generate_fixtures import generate
from prism.schedule import build_schedule


class ScheduleTests(unittest.TestCase):
    def test_paired_schedule_keeps_template_variants_together(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            generate(root / "cal", "calibration", 33, 9)
            generate(root / "val", "validation", 77, 9)
            one = build_schedule(root / "cal", root / "val", root / "one", 3, 99)
            two = build_schedule(root / "cal", root / "val", root / "two", 3, 99)
            self.assertEqual(one["batch_order_fingerprint"], two["batch_order_fingerprint"])
            schedule = strict_json(Path(one["stream"]).read_text())
            for split in ("calibration", "validation"):
                seen = set()
                for item in schedule:
                    cases = read_jsonl(item[split])
                    templates = {row["template_id"] for row in cases}
                    self.assertFalse(seen & templates)
                    self.assertEqual(len(cases) % 2, 0)
                    seen.update(templates)
                self.assertEqual(len(seen), 5)
