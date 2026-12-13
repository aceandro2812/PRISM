import json
import tempfile
import unittest
from pathlib import Path

from prism.evaluation import evaluate, seal


class LockTests(unittest.TestCase):
    def test_both_matching_policy_locks_required_before_data_access(self):
        identity = {"backend": "local", "config_hash": "abc"}
        outcome = {
            "suffix": "Keep valid calls.", "selected_round": 1, "usage": {},
            "decisions": [], "stop_reason": "plateau",
        }

        def forbidden(*_):
            self.fail("Evaluation crossed the lock gate")

        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            self_lock, guided_lock = (path / f"{arm}.json" for arm in ("self", "guided"))
            self_lock.write_text(json.dumps(seal("self", identity, outcome)))
            for failure in ("missing", "mismatched"):
                if failure == "mismatched":
                    lock = seal("guided", identity, outcome)
                    lock["suffix"] = "Changed without resealing."
                    guided_lock.write_text(json.dumps(lock))
                with self.assertRaisesRegex(ValueError, "(?:Missing|Mismatched) guided"):
                    evaluate(self_lock, guided_lock, identity, forbidden, forbidden, forbidden, path / "run")
            guided_lock.write_text(json.dumps(seal("guided", {"backend": "mock"}, outcome)))
            with self.assertRaisesRegex(ValueError, "Mismatched guided"):
                evaluate(self_lock, guided_lock, identity, forbidden, forbidden, forbidden, path / "run")
