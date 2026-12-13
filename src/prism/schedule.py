"""Build a fresh paired calibration/validation schedule from synthetic streams."""

import argparse
import json
from pathlib import Path
from random import Random

from .contracts import read_jsonl
from .generate_fixtures import write_jsonl
from .journal import fingerprint
from .scorer import load_gold


def template_bins(cases, split, rounds, rng):
    groups = {}
    for case in cases:
        if case["split"] != split:
            raise ValueError(f"Expected {split} metadata")
        groups.setdefault(case["template_id"], []).append(case)
    if len(groups) < rounds:
        raise ValueError(f"Insufficient fresh template groups for {rounds} {split} rounds")
    keys = list(groups)
    rng.shuffle(keys)
    # Largest groups first, randomized ties, to distribute paired work evenly.
    keys.sort(key=lambda key: len(groups[key]), reverse=True)
    bins = [[] for _ in range(rounds)]
    for key in keys:
        min(bins, key=len).extend(groups[key])
    return bins


def build_schedule(calibration_dir, validation_dir, output_dir, rounds, seed):
    if rounds < 1:
        raise ValueError("Round supply must be positive")
    rng = Random(seed)
    streams = {}
    private = {}
    for split, folder in (("calibration", calibration_dir), ("validation", validation_dir)):
        folder = Path(folder)
        cases = read_jsonl(folder / "public.jsonl")
        answers = load_gold(folder / "private.jsonl")
        if set(answers) != {row["case_id"] for row in cases} or private.keys() & answers.keys():
            raise ValueError("Scorer records must join uniquely to each stream")
        streams[split] = template_bins(cases, split, rounds, rng)
        private.update(answers)

    batches = [
        {split: streams[split][index] for split in streams}
        for index in range(rounds)
    ]
    from .runtime import validate_batches

    validate_batches(batches, private.__getitem__)
    output = Path(output_dir).resolve()
    output.mkdir(parents=True, exist_ok=False)
    schedule = []
    for index, batch in enumerate(batches, 1):
        entry = {}
        for split, cases in batch.items():
            path = output / f"{split}-{index:03}.jsonl"
            entry[split] = str(path)
            entry[f"{split}_sha256"] = write_jsonl(path, cases)
        schedule.append(entry)
    schedule_path = output / "schedule.json"
    with schedule_path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(schedule, stream, indent=2)
        stream.write("\n")
    private_path = output / "private.jsonl"
    private_hash = write_jsonl(private_path, private.values())
    import hashlib

    return {
        "stream": str(schedule_path),
        "stream_sha256": hashlib.sha256(schedule_path.read_bytes()).hexdigest(),
        "private": str(private_path),
        "private_sha256": private_hash,
        "batch_order_fingerprint": fingerprint(
            [[row["case_id"] for rows in batch.values() for row in rows] for batch in batches]
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("calibration", "validation", "out"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    parser.add_argument("--rounds", type=int, required=True)
    parser.add_argument("--seed", type=int, required=True)
    args = parser.parse_args()
    print(json.dumps(build_schedule(args.calibration, args.validation, args.out, args.rounds, args.seed)))


if __name__ == "__main__":
    main()
