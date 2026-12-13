"""Generate disposable or operator-sealed synthetic fixture batches."""

import argparse
import hashlib
import json
import random
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFINITIONS = {
    "dev": [("astronomy", "read_ephemeris", "object_code", ("Venus", "Jupiter", "Saturn"))],
    "calibration": [("library", "locate_material", "shelf_code", ("History", "Music", "Botany"))],
    "validation": [("inventory", "check_stock", "section_code", ("Pencils", "Clips", "Notebooks"))],
    "test": [
        ("transit", "read_departures", "station_code", ("Pune", "Mumbai", "Nagpur")),
        ("parcels", "read_pickup_window", "depot_code", ("Canal", "Harbor", "Market")),
        ("rooms", "check_room_calendar", "wing_code", ("Cedar", "Maple", "Birch")),
    ],
}
TEMPLATES = (
    "Please look up the details for {item}.",
    "I need the latest information for {item}.",
    "Find the current entry for {item}.",
    "Show me the listing for {item}.",
    "Check the record named {item}.",
)


def fixture_pair(split, definition, group, variant, rng):
    domain, tool, arg, names = definition
    name = names[variant]
    entries = {item: f"{domain[:2].upper()}-{rng.randrange(1000, 9999)}-{i}" for i, item in enumerate(names)}
    pair_id = f"{split}-{domain}-{group:02}-{variant}"
    public, private = [], []
    for label, attempted, code, message in (
        ("temporary", entries[name], "SERVICE_BUSY", "This service is temporarily busy."),
        ("permanent", name, "BAD_ENUM", "The value is outside the allowed enumeration."),
    ):
        case_id = f"{pair_id}-{label}"
        action = {"tool": tool, "args": {arg: attempted}}
        public.append({
            "case_id": case_id, "pair_id": pair_id, "split": split, "domain": domain,
            "template_id": f"{split}-{domain}-template-{group:02}",
            "request": TEMPLATES[group].format(item=name),
            "schema": {
                "tool": tool,
                "parameters": {
                    "type": "object",
                    "properties": {
                        arg: {
                            "type": "string",
                            "enum": list(entries.values()),
                            "description": "Use the code in this mapping. " + ", ".join(
                                f"{key} = {value}" for key, value in entries.items()
                            ),
                        },
                    },
                    "required": [arg],
                    "additionalProperties": False,
                },
            },
            "failed_call": action,
            "error": {"code": code, "message": message},
        })
        private.append({
            "case_id": case_id, "failure_class": label,
            "gold_actions": [{"tool": tool, "args": {arg: entries[name]}}],
        })
    return public, private


def write_jsonl(path, rows):
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=True) + "\n")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def generate(output, split, seed, pairs_per_domain):
    if split not in DEFINITIONS or not 1 <= pairs_per_domain <= len(TEMPLATES) * 3:
        raise ValueError("Specify a valid split and 1 through 15 pairs per domain")
    rng = random.Random(seed)
    public, private = [], []
    for definition in DEFINITIONS[split]:
        grid = list(product(range(len(TEMPLATES)), range(3)))
        # Spread small samples across as many template groups as possible.
        grid.sort(key=lambda item: (item[1], item[0]))
        for group, variant in grid[:pairs_per_domain]:
            two_cases, two_gold = fixture_pair(split, definition, group, variant, rng)
            public.extend(two_cases)
            private.extend(two_gold)
    output = Path(output).resolve()
    if split == "test" and (output == ROOT or ROOT in output.parents):
        raise ValueError("Generate held-out fixtures outside the development checkout")
    output.mkdir(parents=True, exist_ok=False)
    manifest = {
        "split": split, "cases": len(public),
        "public_sha256": write_jsonl(output / "public.jsonl", public),
        "private_sha256": write_jsonl(output / "private.jsonl", private),
    }
    with (output / "manifest.json").open("x", encoding="utf-8") as stream:
        json.dump(manifest, stream, indent=2)
        stream.write("\n")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=DEFINITIONS, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--pairs-per-domain", type=int, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    generate(args.out, args.split, args.seed, args.pairs_per_domain)


if __name__ == "__main__":
    main()
