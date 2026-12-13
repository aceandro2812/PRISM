import unittest

from prism.report import summarize


def example_records():
    results = {
        "base": ("correct", "incorrect_repeat"),
        "fixed": ("correct", "correct"),
        "self": ("correct", "correct"),
        "guided": ("missed_retry", "correct"),
    }
    return [
        {
            "condition": condition, "case_id": label, "failure_class": label,
            "domain": "transit", "template_id": "demo", "pair_id": "demo",
            "result": result,
        }
        for condition, scores in results.items()
        for label, result in zip(("temporary", "permanent"), scores, strict=True)
    ]


class ReportTests(unittest.TestCase):
    def test_paired_report_counts_losses_and_resamples_group(self):
        report = summarize({"assessment": "mock", "records": example_records()})
        effect = report["guided_minus_self"]
        self.assertEqual((effect["wins"], effect["losses"], effect["ties"]), (0, 1, 1))
        self.assertEqual(effect["delta_pp"], -50.0)
        self.assertEqual(effect["exploratory_95_percent_interval_pp"], [-50.0, -50.0])
        self.assertEqual(report["per_condition"]["guided"]["classes"]["temporary"]["correct"], 0)

    def test_unmatched_case_sets_fail(self):
        with self.assertRaisesRegex(ValueError, "same nonempty set"):
            summarize({"assessment": "mock", "records": example_records()[:-1]})
