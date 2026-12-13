"""Offline paired report with domain-stratified template group resampling."""

from collections import Counter, defaultdict
from random import Random

CONDITIONS = ("base", "fixed", "self", "guided")
RESULTS = {"correct", "malformed", "incorrect_repeat", "missed_retry", "other_incorrect"}
CLASSES = ("temporary", "permanent")


def percent(count, total):
    return 100 * count / total if total else None


def paired(left, right):
    wins = sum(a and not b for a, b in zip(left, right, strict=True))
    losses = sum(b and not a for a, b in zip(left, right, strict=True))
    return {
        "wins": wins, "losses": losses, "ties": len(left) - wins - losses,
        "delta_pp": percent(wins - losses, len(left)),
    }


def percentile(sorted_values, quantile):
    index = (len(sorted_values) - 1) * quantile
    low = int(index)
    high = min(low + 1, len(sorted_values) - 1)
    return sorted_values[low] + (index - low) * (sorted_values[high] - sorted_values[low])


def paired_interval(case_ids, metadata, corrections):
    grouped = defaultdict(lambda: defaultdict(list))
    for index, case_id in enumerate(case_ids):
        domain, template, _, _ = metadata[case_id]
        grouped[domain][template].append(index)
    deltas = defaultdict(list)
    for domain, templates in grouped.items():
        for indices in templates.values():
            delta = sum(int(corrections["guided"][i]) - int(corrections["self"][i]) for i in indices)
            deltas[domain].append((delta, len(indices)))
    rng = Random(20261213)
    samples = []
    for _ in range(10_000):
        gain, count = 0, 0
        for groups in deltas.values():
            for delta, size in rng.choices(groups, k=len(groups)):
                gain += delta
                count += size
        samples.append(percent(gain, count))
    samples.sort()
    return [percentile(samples, 0.025), percentile(samples, 0.975)]


def summarize(evaluation):
    rows = {condition: {} for condition in CONDITIONS}
    metadata = {}
    for record in evaluation["records"]:
        condition, case_id = record["condition"], record["case_id"]
        if condition not in rows or case_id in rows[condition] or record["result"] not in RESULTS:
            raise ValueError("Unknown condition/result or duplicate scored record")
        key = tuple(record[field] for field in ("domain", "template_id", "failure_class", "pair_id"))
        if key[2] not in CLASSES or metadata.setdefault(case_id, key) != key:
            raise ValueError("Scored metadata differs across conditions")
        rows[condition][case_id] = record["result"]
    case_ids = sorted(metadata)
    if not case_ids or any(set(group) != set(case_ids) for group in rows.values()):
        raise ValueError("Every policy must contain the same nonempty set of cases")
    corrections = {
        condition: [row[case_id] == "correct" for case_id in case_ids]
        for condition, row in rows.items()
    }
    rates = {}
    for condition, row in rows.items():
        counts = Counter(row.values())
        classes = {}
        for label in CLASSES:
            class_counts = Counter(row[case_id] for case_id in case_ids if metadata[case_id][2] == label)
            classes[label] = {
                "correct": class_counts["correct"], "total": class_counts.total(),
                "accuracy_pp": percent(class_counts["correct"], class_counts.total()),
            }
        rates[condition] = {
            "correct": counts["correct"], "total": counts.total(),
            "accuracy_pp": percent(counts["correct"], counts.total()),
            "classes": classes, "outcomes": dict(counts),
        }
    calibration = evaluation.get("calibration", {})
    matched = min(
        (sum(item["reason"] != "time_limit" for item in arm["decisions"]) for arm in calibration.values()),
        default=0,
    )
    return {
        "assessment": evaluation["assessment"],
        "per_condition": rates,
        "guided_minus_self": {
            **paired(corrections["guided"], corrections["self"]),
            "exploratory_95_percent_interval_pp": paired_interval(case_ids, metadata, corrections),
        },
        "gains_over_controls": {
            f"{arm}_minus_{control}": paired(corrections[arm], corrections[control])
            for arm in ("self", "guided") for control in ("base", "fixed")
        },
        "calibration": {
            arm: {key: value for key, value in entry.items() if key != "decisions"}
            for arm, entry in calibration.items()
        },
        "matched_validation_rounds": [
            {
                "round": index + 1,
                **{
                    arm: {
                        key: value for key, value in entry["decisions"][index].items()
                        if key in ("incumbent_correct", "candidate_correct", "accepted", "reason")
                    }
                    for arm, entry in calibration.items()
                },
            }
            for index in range(matched)
        ],
        "test_usage": evaluation.get("test_usage"),
    }


def markdown_table(report):
    effect = report["guided_minus_self"]
    interval = effect["exploratory_95_percent_interval_pp"]
    lines = [
        f"# PRISM paired report ({report['assessment']})",
        "",
        "| Policy | Correct / total | Temporary | Permanent | Accuracy |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for condition, summary in report["per_condition"].items():
        sections = summary["classes"]
        temporary, permanent = (sections[label] for label in CLASSES)
        lines.append(
            f"| {condition} | {summary['correct']}/{summary['total']} | "
            f"{temporary['correct']}/{temporary['total']} | "
            f"{permanent['correct']}/{permanent['total']} | {summary['accuracy_pp']:.1f}% |"
        )
    lines.extend([
        "",
        f"Guided minus Self was {effect['delta_pp']:+.1f} percentage points, "
        f"(wins {effect['wins']}, losses {effect['losses']}, ties {effect['ties']}).",
        f"The exploratory interval was [{interval[0]:.1f}, {interval[1]:.1f}] points.",
        "",
        "| Contrast | Delta (pp) | Wins | Losses | Ties |",
        "| --- | ---: | ---: | ---: | ---: |",
    ])
    for contrast, change in report["gains_over_controls"].items():
        lines.append(
            f"| {contrast.replace('_minus_', ' minus ')} | {change['delta_pp']:+.1f} | "
            f"{change['wins']} | {change['losses']} | {change['ties']} |"
        )
    lines.extend([
        "",
        "| Arm | Logical calls | Execution attempts | Rejected | Invalid | Round wall seconds | Stop |",
        "| --- | ---: | ---: | ---: | ---: | ---: | --- |",
    ])
    for arm, entry in report["calibration"].items():
        ledger = entry["calibration_usage"]
        lines.append(
            f"| {arm} | {ledger['logical_calls']} | {ledger['execution_attempts']} | "
            f"{ledger['rejected_proposals']} | {ledger['invalid_proposals']} | "
            f"{ledger.get('round_wall_seconds', 0):.3f} | "
            f"{entry['stop_reason']} |"
        )
    if report["assessment"] == "mock":
        lines.extend(("", "Synthetic software verification only."))
    return "\n".join(lines) + "\n"
