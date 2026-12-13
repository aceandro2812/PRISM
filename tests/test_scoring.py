import unittest

from prism.fixtures import development_streams
from prism.scorer import score


class ScoringTests(unittest.TestCase):
    def test_strict_entire_response_and_failure_categories(self):
        batches, gold = development_streams(1)
        retry, correct = batches[0]["calibration"]

        def category(case, action):
            return score(case, action, gold[case["case_id"]], mock=True)["result"]

        for invalid in (
            '{"tool":"route_demo","tool":"route_demo","args":{"station":"PNQ"}}',
            '{"tool":"route_demo","args":{"station":"PNQ","station":"PNQ"}}',
            '{"tool":"route_demo","args":{"station":"PNQ"}} extra',
            '{"tool":"route_demo","args":{"station":1e999}}',
            '{"tool":"route_demo","args":{"station":NaN}}',
            '{"tool":"route_demo","args":[]}',
            '{"tool":"route_demo","args":{},"suffix":""}',
        ):
            with self.subTest(invalid=invalid):
                self.assertEqual(category(retry, invalid), "malformed")
        self.assertEqual(
            category(retry, '{"args":{"station":"PNQ"},"tool":"route_demo"}'), "correct",
        )
        self.assertEqual(
            category(retry, '{"tool":"route_demo","args":{"station":true}}'), "missed_retry",
        )
        self.assertEqual(
            category(correct, '{"tool":"route_demo","args":{"station":"Pune"}}'),
            "incorrect_repeat",
        )
