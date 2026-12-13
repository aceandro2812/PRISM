import json
import tempfile
import unittest
from pathlib import Path

from prism.fixtures import development_streams
from prism.mock import MockTarget
from prism.runtime import calibrate

IDENTITY = {"arm": "self", "backend": "mock"}


class RuntimeBehaviorTests(unittest.TestCase):
    def test_class_regression_fails_and_acceptance_resets_patience(self):
        batches, gold = development_streams(rounds=5)
        edits = iter([
            '{"suffix":"Correct invalid arguments and skip retry."}',
            '{"suffix":"Correct invalid arguments and preserve retries."}',
            '{}', '{}', '{}',
        ])
        with tempfile.TemporaryDirectory() as temp:
            result = calibrate(
                batches, gold.__getitem__, MockTarget(), lambda _: next(edits),
                Path(temp) / "run.jsonl", IDENTITY, seconds=60,
            )
        self.assertEqual(result["selected_round"], 2)
        self.assertEqual(result["usage"]["rejected_proposals"], 3)
        self.assertEqual(result["usage"]["invalid_proposals"], 2)
        self.assertEqual(result["usage"]["class_regressions"], 1)
        self.assertEqual(result["stop_reason"], "plateau")
        self.assertEqual(
            [decision["reason"] for decision in result["decisions"]],
            ["class_regression", "improved", "invalid_shape", "invalid_shape"],
        )

    def test_resume_replays_completed_calls_and_keeps_failed_attempt(self):
        batches, gold = development_streams(rounds=1)
        output = '{"suffix":"Correct invalid arguments and preserve retries."}'

        def interrupted(_):
            raise RuntimeError("lost execution")

        def scored_records(path):
            return [
                (event["op"], event["generation"]["output"])
                for line in path.read_text().splitlines()
                if (event := json.loads(line))["event"] == "generation"
            ]

        with tempfile.TemporaryDirectory() as temp:
            first, second = Path(temp) / "first.jsonl", Path(temp) / "second.jsonl"
            with self.assertRaises(RuntimeError):
                calibrate(
                    batches, gold.__getitem__, MockTarget(), interrupted, first,
                    IDENTITY, seconds=60,
                )
            resumed = calibrate(
                batches, gold.__getitem__, MockTarget(), lambda _: output, first,
                IDENTITY, seconds=60, resume=True,
            )
            clean = calibrate(
                batches, gold.__getitem__, MockTarget(), lambda _: output, second,
                IDENTITY, seconds=60,
            )
            self.assertEqual(scored_records(first), scored_records(second))
        self.assertEqual(resumed["suffix"], clean["suffix"])
        self.assertEqual(resumed["usage"]["logical_calls"], clean["usage"]["logical_calls"])
        self.assertEqual(resumed["usage"]["execution_attempts"], clean["usage"]["execution_attempts"] + 1)
        self.assertEqual(resumed["usage"]["unknown_execution_outcomes"], 1)
