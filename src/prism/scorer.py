"""The sole runtime boundary for reading gold."""

import hashlib
from pathlib import Path

from .contracts import strict_json, validate_records


def load_gold(path, schema_path=None, *, expected_digest=None):
    content = Path(path).read_bytes()
    if expected_digest is not None and hashlib.sha256(content).hexdigest() != expected_digest:
        raise ValueError("Scorer input digest does not match frozen configuration")
    rows = [strict_json(line) for line in content.decode("utf-8").splitlines()]
    if schema_path is not None:
        validate_records(rows, schema_path)
    gold = {row["case_id"]: row for row in rows}
    if len(gold) != len(rows):
        raise ValueError("Duplicate scorer case ID")
    return gold


def score(case, output, gold, *, mock=False):
    label = gold["failure_class"]
    result = "malformed"
    try:
        action = strict_json(output)
    except (ValueError, RecursionError):
        action = None

    if (
        isinstance(action, dict)
        and action.keys() == {"tool", "args"}
        and isinstance(action["tool"], str)
        and isinstance(action["args"], dict)
    ):
        valid = action["tool"] == case["schema"]["tool"]
        if valid and not mock:
            from jsonschema import Draft202012Validator
            from referencing import Registry

            validator = Draft202012Validator(case["schema"]["parameters"], registry=Registry())
            valid = validator.is_valid(action["args"])
        repeated = json_equal(action, case["failed_call"])
        allowed = any(json_equal(action, item) for item in gold["gold_actions"])
        if valid and allowed:
            result = "correct"
        elif repeated and label == "permanent":
            result = "incorrect_repeat"
        elif label == "temporary":
            result = "missed_retry"
        else:
            result = "other_incorrect"
    return {"case_id": case["case_id"], "failure_class": label, "result": result}


def json_equal(left, right):
    if isinstance(left, (int, float)) and not isinstance(left, bool):
        return isinstance(right, (int, float)) and not isinstance(right, bool) and left == right
    if type(left) is not type(right):
        return False
    if isinstance(left, dict):
        return left.keys() == right.keys() and all(json_equal(left[key], right[key]) for key in left)
    if isinstance(left, list):
        return len(left) == len(right) and all(json_equal(a, b) for a, b in zip(left, right))
    return left == right
