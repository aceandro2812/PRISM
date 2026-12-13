"""Check proposed Git index contents without inspecting private workspaces."""

import re
import subprocess
import sys
from pathlib import PurePosixPath

from prism.contracts import strict_json

FORBIDDEN_DIRS = {"sealed", "weights", "runs", "raw-traces", "private", "heldout", "wheelhouse"}
FORBIDDEN_SUFFIXES = {".gguf", ".pt", ".pth", ".safetensors", ".pem", ".key", ".pfx", ".whl"}
SECRET = re.compile(
    rb"(?m)^-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----|"
    rb"\b(?:gh[pousr]_[A-Za-z0-9]{25,}|AKIA[A-Z0-9]{16}|sk-[A-Za-z0-9_-]{24,})\b"
)
DEMO_PRIVATE = "examples/dev/private.jsonl"


def git(*arguments):
    return subprocess.check_output(["git", *arguments])


def check_path(path, data):
    path_obj = PurePosixPath(path.lower())
    if (
        FORBIDDEN_DIRS.intersection(path_obj.parts)
        or path_obj.suffix in FORBIDDEN_SUFFIXES
        or path_obj.name.startswith(".env")
        or ("gold" in path_obj.stem and path_obj.suffix in {".json", ".jsonl", ".csv"})
        or (path_obj.name == "private.jsonl" and path != DEMO_PRIVATE)
    ):
        raise ValueError(f"{path}: remove forbidden data from the Git index")
    if SECRET.search(data):
        raise ValueError(f"{path}: remove the credential from the Git index")
    return path_obj


def main():
    committed = sys.argv[1:] == ["--committed"]
    paths = (
        git("ls-tree", "-r", "--name-only", "-z", "HEAD")
        if committed
        else git("diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z")
    )
    rows = {}
    for path in paths.decode("utf-8").split("\0"):
        if not path:
            continue
        blob = git("show", f"HEAD:{path}" if committed else f":{path}")
        path_obj = check_path(path, blob)
        if path_obj.suffix != ".jsonl":
            continue
        for line in blob.decode("utf-8").splitlines():
            row = strict_json(line)
            if isinstance(row, dict) and (
                row.get("split") == "test"
                or ("gold_actions" in row and path != DEMO_PRIVATE)
            ):
                raise ValueError(f"{path}: remove held-out data or scorer answers from Git")
    for filename, name in (("public", "public-case"), ("private", "private-score")):
        from jsonschema import Draft202012Validator

        revision = "HEAD:" if committed else ":"
        schema = strict_json(git("show", f"{revision}contracts/v1/{name}.schema.json").decode("utf-8"))
        Draft202012Validator.check_schema(schema)
        lines = git("show", f"{revision}examples/dev/{filename}.jsonl").decode("utf-8").splitlines()
        rows[filename] = [strict_json(line) for line in lines]
        for row in rows[filename]:
            Draft202012Validator(schema).validate(row)
    if not committed:
        subprocess.run(["git", "diff", "--cached", "--check"], check=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        sys.exit(f"PRISM check failed ({type(error).__name__}). Review staged paths, formatting and contract dependencies. {error if isinstance(error, (ValueError, ImportError)) else ''}")
