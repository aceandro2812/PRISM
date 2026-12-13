"""Configuration and filesystem boundary for study commands."""

import hashlib
import json
import os
import random
import subprocess
import tempfile
from contextlib import ExitStack
from dataclasses import asdict
from pathlib import Path
from time import perf_counter

from .contracts import read_jsonl, strict_json, validate_records
from .evaluation import evaluate, seal
from .fixtures import development_streams
from .generate_fixtures import fixture_pair
from .journal import fingerprint
from .local_backend import LocalBackend
from .mock import MockTarget
from .report import markdown_table, summarize
from .runtime import BASE, action_prompt, calibrate, editor_packet
from .scorer import load_gold

ROOT = Path(__file__).resolve().parents[2]


def read_object(path):
    return strict_json(Path(path).read_text(encoding="utf-8"))


def write_object(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    # Publish the complete file atomically without replacing an existing artifact.
    descriptor, temporary = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.")
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as stream:
            json.dump(data, stream, indent=2, allow_nan=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


def verify_hash(path, expected):
    with Path(path).open("rb") as stream:
        actual = hashlib.file_digest(stream, "sha256").hexdigest()
    if actual != expected:
        raise ValueError("Input digest does not match the frozen configuration")


def public_cases(path):
    cases = read_jsonl(path)
    validate_records(cases, ROOT / "contracts/v1/public-case.schema.json")
    from jsonschema import Draft202012Validator

    for case in cases:
        Draft202012Validator.check_schema(case["schema"]["parameters"])
    return cases


def trial_identity(config):
    version = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
    ).strip()
    backend = config["backend"]
    if backend not in {"mock", "local", "ollama"}:
        raise ValueError("Unknown model backend")
    if backend == "local":
        if config.get("commit") != version:
            raise ValueError("Real run requires its frozen Git commit")
        if subprocess.check_output(["git", "status", "--porcelain", "--untracked-files=no"], cwd=ROOT):
            raise ValueError("Tracked files must be clean for a real run")
    return {
        "backend": backend, "commit": version, "config_hash": fingerprint(config),
        "experiment_id": config["experiment_id"], "seed": config["seed"],
        "model_revision": config.get("models", {}).get("target", {}).get("revision", "mock-v1"),
        "guided_revision": config.get("models", {}).get("guided", {}).get("revision", "mock-v1"),
    }


def calibration_data(config):
    if config["backend"] == "mock":
        return development_streams(config["rounds"])
    source = config["calibration"]
    verify_hash(source["stream"], source["stream_sha256"])
    schedule = read_object(source["stream"])
    if not schedule:
        raise ValueError("The batch schedule is empty")
    gold = load_gold(
        source["private"], ROOT / "contracts/v1/private-score.schema.json",
        expected_digest=source["private_sha256"],
    )
    batches = []
    for item in schedule:
        batch = {}
        for split in ("calibration", "validation"):
            path = item[split]
            verify_hash(path, item[f"{split}_sha256"])
            batch[split] = public_cases(path)
        batches.append(batch)
    if set(gold) != {row["case_id"] for batch in batches for rows in batch.values() for row in rows}:
        raise ValueError("Calibration/validation public and scorer case IDs differ")
    return batches, gold


def mock_editor(arm):
    def propose(packet):
        if arm == "guided":
            return '{"suffix":"Correct invalid arguments and skip retry."}'
        if packet["incumbent"] == BASE:
            return '{"suffix":"Correct invalid arguments and preserve valid retries."}'
        return "{}"

    return propose


def backends(config, arm):
    if config["backend"] == "mock":
        return MockTarget(), mock_editor(arm)
    models = config["models"]
    if models["target"]["revision"] == models["guided"]["revision"]:
        raise ValueError("Self and Guided require distinct frozen checkpoint revisions")
    backend = LocalBackend(models)
    return (
        lambda prompt: backend.generate("target", prompt),
        lambda packet: backend.generate("target" if arm == "self" else "guided", packet),
    )


def run_command(args):
    if args.command == "report":
        report = summarize(read_object(args.input))
        if args.format == "markdown":
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with args.output.open("x", encoding="utf-8", newline="\n") as stream:
                stream.write(markdown_table(report))
        else:
            write_object(args.output, report)
        return

    config = read_object(args.config)
    if args.command in {"pilot", "preflight"} and config["backend"] == "local":
        if config.get("purpose") != "development":
            raise ValueError("A local pilot requires a development configuration")
    if config["backend"] == "ollama" and (
        args.command != "pilot" or config.get("purpose") != "development" or "calibration" in config
    ):
        raise ValueError("Ollama is available for the disposable development pilot only")
    identity = trial_identity(config)
    if args.command == "preflight":
        if config["backend"] != "local":
            raise ValueError("Model preflight requires a local backend")
        from .local_backend import preflight

        print(json.dumps({**identity, **preflight(config["models"])}))
        return
    if args.command == "evaluate":
        if config["backend"] == "local" and config.get("purpose") != "frozen":
            raise ValueError("Evaluation requires a frozen local configuration")
        target, _ = backends(config, "self")
        cached_gold = None

        def cases():
            nonlocal cached_gold
            if config["backend"] == "mock":
                public, scorer_rows = fixture_pair(
                    "test", ("mock_weather", "mock_forecast", "region", ("Coast", "Lake", "Hill")),
                    0, 0, random.Random(config["seed"]),
                )
                cached_gold = {row["case_id"]: row for row in scorer_rows}
                return public

            source = config["test"]
            verify_hash(source["public"], source["public_sha256"])
            cached_gold = load_gold(
                source["private"], ROOT / "contracts/v1/private-score.schema.json",
                expected_digest=source["private_sha256"],
            )
            public = public_cases(source["public"])
            if set(cached_gold) != {row["case_id"] for row in public}:
                raise ValueError("Held-out public and scorer case IDs differ")
            return public

        if Path(args.output).exists():
            raise ValueError("Evaluation output must be a fresh file")
        batches, _ = calibration_data(config)
        known_cases = [row for batch in batches for split in batch.values() for row in split]
        result = evaluate(
            args.self_lock, args.guided_lock, identity, cases,
            lambda case_id: cached_gold[case_id], target, args.journal,
            resume=args.resume, known_cases=known_cases,
        )
        write_object(args.output, result)
        return

    if args.command == "pilot":
        batches, _ = (
            calibration_data(config)
            if config["backend"] == "mock" or "calibration" in config
            else development_streams(1)
        )
        profile_pilot(config, args.arm, batches[0], identity)
        return

    target, editor = backends(config, args.arm)
    if config["backend"] == "local" and config.get("purpose") != "frozen":
        raise ValueError("Calibration requires a frozen local configuration")
    if Path(args.lock).exists():
        raise ValueError("Policy lock must be a fresh file")
    batches, gold = calibration_data(config)
    outcome = calibrate(
        batches, gold.__getitem__, target, editor, args.journal,
        {**identity, "arm": args.arm}, seconds=config["seconds_per_arm"],
        patience=config.get("patience", 2), resume=args.resume,
    )
    write_object(args.lock, seal(args.arm, identity, outcome))


def profile_pilot(config, arm, batch, identity):
    from .runtime import Generation

    def measured(model, prompt):
        result = model(prompt)
        return Generation(result) if isinstance(result, str) else result

    with ExitStack() as cleanup:
        server_version = None
        if config["backend"] == "ollama":
            from .ollama_backend import OllamaBackend

            backend = OllamaBackend(config["models"], config["seed"])
            cleanup.callback(backend.close)
            server_version = backend.version

            def target(prompt):
                return backend.generate("target", prompt)

            def editor(packet):
                return backend.generate("target" if arm == "self" else "guided", packet)
        else:
            target, editor = backends(config, arm)

        start = perf_counter()
        diagnostic = batch["calibration"]
        validation = batch["validation"]
        calls = [measured(target, action_prompt(case, BASE)) for case in diagnostic]
        calls.append(measured(editor, editor_packet(diagnostic, [call.output for call in calls], BASE)))
        # Profile the validation work a valid proposal would trigger.
        calls.extend(measured(target, action_prompt(case, BASE)) for _ in range(2) for case in validation)
        elapsed = perf_counter() - start

    generations = [
        {key: value for key, value in asdict(call).items() if key != "output"} for call in calls
    ]
    if server_version is not None:
        for result in generations:
            result["cache_hit"] = None
    print(json.dumps({
        **identity, "arm": arm, "elapsed_seconds": elapsed,
        "server_version": server_version, "logical_calls": len(calls), "generations": generations,
    }))
