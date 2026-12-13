"""Read public JSONL and validate fixture contracts."""

import json
import math
from pathlib import Path


def strict_json(text):
    def unique_object(members):
        result = {}
        for key, value in members:
            if key in result:
                raise ValueError(f"Duplicate JSON member: {key}")
            result[key] = value
        return result

    def reject_constant(value):
        raise ValueError(f"Invalid JSON constant: {value}")

    def finite_float(value):
        number = float(value)
        if not math.isfinite(number):
            raise ValueError("JSON number is outside the finite float range")
        return number

    return json.loads(
        text, object_pairs_hook=unique_object,
        parse_constant=reject_constant, parse_float=finite_float,
    )


def read_jsonl(path):
    with Path(path).open(encoding="utf-8") as stream:
        return [strict_json(line) for line in stream]


def validate_records(records, schema_path):
    from jsonschema import Draft202012Validator
    from referencing import Registry

    schema = strict_json(Path(schema_path).read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, registry=Registry())
    for index, row in enumerate(records, 1):
        problem = next(validator.iter_errors(row), None)
        if problem is not None:
            location = ".".join(str(part) for part in problem.absolute_path) or "root"
            raise ValueError(f"Record {index} violates {problem.validator} at {location}")
