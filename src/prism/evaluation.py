"""Seal selected suffixes and evaluate a single frozen target across policies."""

from pathlib import Path

from .contracts import strict_json
from .journal import fingerprint, locked_journal
from .runtime import BASE, FIXED, PUBLIC_FIELDS, action_outputs, usage
from .scorer import score


def seal(arm, identity, calibration):
    payload = {
        "version": 1,
        "arm": arm,
        "identity": identity,
        "suffix": calibration["suffix"],
        "selected_round": calibration["selected_round"],
        "calibration_usage": calibration["usage"],
        "decisions": calibration["decisions"],
        "stop_reason": calibration["stop_reason"],
    }
    return {**payload, "policy_hash": fingerprint(payload)}


def read_locks(self_path, guided_path, identity):
    locks = {}
    for arm, path in (("self", self_path), ("guided", guided_path)):
        if path is None or not Path(path).is_file():
            raise ValueError(f"Missing {arm} policy lock")
        lock = strict_json(Path(path).read_text(encoding="utf-8"))
        if not isinstance(lock, dict):
            raise ValueError(f"Malformed {arm} policy lock")
        payload = {key: value for key, value in lock.items() if key != "policy_hash"}
        if (
            lock.get("version") != 1
            or lock.get("arm") != arm
            or lock.get("identity") != identity
            or not isinstance(lock.get("suffix"), str)
            or lock.get("policy_hash") != fingerprint(payload)
        ):
            raise ValueError(f"Mismatched {arm} policy lock")
        locks[arm] = lock
    return locks


def evaluate(
    self_lock, guided_lock, identity, read_cases, get_gold, target, journal_path,
    *, resume=False, known_cases=(),
):
    locks = read_locks(self_lock, guided_lock, identity)
    cases = [
        {key: row[key] for key in PUBLIC_FIELDS}
        for row in read_cases()
    ]
    if not cases or len({case["case_id"] for case in cases}) != len(cases):
        raise ValueError("Held-out cases must have unique IDs")
    pairs = {}
    exclusions = {
        field: {row[field] for row in known_cases}
        for field in ("case_id", "pair_id", "template_id")
    }
    for case in cases:
        if case["split"] != "test" or any(case[field] in values for field, values in exclusions.items()):
            raise ValueError("Evaluation requires unseen test cases and template groups")
        pairs.setdefault(case["pair_id"], []).append(case)
    for pair in pairs.values():
        if sorted(get_gold(case["case_id"])["failure_class"] for case in pair) != ["permanent", "temporary"]:
            raise ValueError("Held-out cases require balanced complete pairs")
        if any(pair[0][field] != pair[1][field] for field in ("domain", "template_id", "schema")):
            raise ValueError("Held-out pair members must share domain, template and schema")
    policies = {
        "base": BASE, "fixed": FIXED,
        "self": locks["self"]["suffix"], "guided": locks["guided"]["suffix"],
    }
    header = {
        "event": "run",
        "stage": "test",
        "identity": identity,
        "case_hash": fingerprint(cases),
        "policy_hashes": {arm: lock["policy_hash"] for arm, lock in locks.items()},
    }
    with locked_journal(journal_path, header, resume=resume) as journal:
        records = []
        for condition, suffix in policies.items():
            outputs = action_outputs(journal, target, cases, suffix, 0, condition)
            for case, output in zip(cases, outputs, strict=True):
                item = score(case, output, get_gold(case["case_id"]), mock=identity["backend"] == "mock")
                records.append({
                    **item, "condition": condition, "domain": case["domain"],
                    "template_id": case["template_id"], "pair_id": case["pair_id"],
                })
        return {
            "assessment": "mock" if identity["backend"] == "mock" else "heldout",
            "records": records,
            "test_usage": usage(journal.events),
            "calibration": {
                arm: {key: lock[key] for key in (
                    "selected_round", "calibration_usage", "stop_reason", "decisions",
                )}
                for arm, lock in locks.items()
            },
        }
