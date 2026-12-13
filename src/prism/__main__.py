"""PRISM bootstrap commands."""

import argparse
import json
import sys
from pathlib import Path

from .contracts import read_jsonl, validate_records
from .mock import generate_mock_action
from .scorer import load_gold, score

ROOT = Path(__file__).resolve().parents[2]


def main(argv=None):
    parser = argparse.ArgumentParser(prog="prism")
    commands = parser.add_subparsers(dest="command", required=True)
    validation = commands.add_parser("validate")
    validation.add_argument("--public", type=Path, required=True)
    validation.add_argument("--private", type=Path)
    preflight = commands.add_parser("preflight")
    preflight.add_argument("--config", type=Path, required=True)
    smoke = commands.add_parser("smoke")
    smoke.add_argument("--backend", choices=["mock"], required=True)
    for name in ("pilot", "calibrate", "evaluate"):
        command = commands.add_parser(name)
        command.add_argument("--config", type=Path, required=True)
        if name != "evaluate":
            command.add_argument("--arm", choices=("self", "guided"), required=True)
        if name != "pilot":
            command.add_argument("--journal", type=Path, required=True)
            command.add_argument("--resume", action="store_true")
        if name == "calibrate":
            command.add_argument("--lock", type=Path, required=True)
        if name == "evaluate":
            command.add_argument("--self-lock", type=Path, required=True)
            command.add_argument("--guided-lock", type=Path, required=True)
            command.add_argument("--output", type=Path, required=True)
    report = commands.add_parser("report")
    report.add_argument("--input", type=Path, required=True)
    report.add_argument("--format", choices=("json", "markdown"), default="json")
    report.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)

    try:
        if args.command == "validate":
            schemas = ROOT / "contracts/v1"
            cases = read_jsonl(args.public)
            validate_records(cases, schemas / "public-case.schema.json")
            case_ids = {row["case_id"] for row in cases}
            if len(case_ids) != len(cases):
                raise ValueError("Duplicate public case ID")
            if args.private:
                gold = load_gold(args.private, schemas / "private-score.schema.json")
                if case_ids != gold.keys():
                    raise ValueError("Public and private case IDs differ")
            print(json.dumps({"validated": len(cases)}))
            return 0

        if args.command != "smoke":
            from .commands import run_command

            run_command(args)
            return 0

        examples = ROOT / "examples/dev"
        cases = read_jsonl(examples / "public.jsonl")
        gold = load_gold(examples / "private.jsonl")
        records = [
            score(case, generate_mock_action(case), gold[case["case_id"]], mock=True)
            for case in cases
        ]
        correct = sum(row["result"] == "correct" for row in records)
        print(json.dumps({"backend": "mock", "correct": correct, "total": len(records), "records": records}))
        return int(correct != len(records))
    except (OSError, ValueError, ImportError, KeyError) as error:
        print(f"prism: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
