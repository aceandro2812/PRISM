import tempfile
import unittest
from pathlib import Path

from prism.fixtures import development_streams
from prism.runtime import calibrate
from prism.mock import MockTarget


class CalibrationTests(unittest.TestCase):
    def test_both_editors_receive_same_first_packet_and_invalid_is_spent(self):
        batches, gold = development_streams(rounds=3)
        packets = {}
        action_requests = []
        mock = MockTarget()

        def action_only(payload):
            self.assertEqual(set(payload), {"request", "schema", "failed_call", "error", "contract", "suffix"})
            action_requests.append(payload)
            return mock(payload)

        def editor_for(arm):
            def propose(packet):
                self.assertEqual(set(packet), {"instruction", "incumbent", "examples"})
                packets.setdefault(arm, []).append(packet)
                return '{"suffix": "Retry temporary errors and correct invalid arguments."}' if arm == "self" else "{}"

            return propose

        with tempfile.TemporaryDirectory() as temp:
            outcomes = {
                arm: calibrate(
                    batches, gold.__getitem__, action_only, editor_for(arm),
                    Path(temp) / f"{arm}.jsonl", {"arm": arm, "backend": "mock"},
                    seconds=60,
                )
                for arm in ("self", "guided")
            }
        self.assertEqual(
            len(action_requests),
            sum(arm["usage"]["logical_calls"] - arm["usage"]["proposal_calls"] for arm in outcomes.values()),
        )
        self.assertEqual(packets["self"][0], packets["guided"][0])
        self.assertNotIn("gold_actions", packets["self"][0])
        self.assertEqual(outcomes["self"]["selected_round"], 1)
        self.assertEqual(outcomes["guided"]["selected_round"], 0)
        self.assertEqual(outcomes["guided"]["usage"]["rejected_proposals"], 2)
        self.assertEqual(outcomes["guided"]["usage"]["logical_calls"], 6)
