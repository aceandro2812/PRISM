"""Durable append-only trial events and operation replay."""

import hashlib
import json
import os
from contextlib import contextmanager
from pathlib import Path

from .contracts import strict_json


def fingerprint(value):
    data = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


@contextmanager
def locked_journal(path, header, *, resume):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.with_suffix(path.suffix + ".lock").open("a+b") as lock:
        lock.seek(0)
        if os.name == "nt":
            import msvcrt

            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl

            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)

        if path.exists() != resume:
            raise ValueError("Resume requires an existing journal. New runs require a fresh path.")
        with path.open("a+b" if resume else "x+b") as stream:
            journal = Journal(stream)
            if resume:
                if not journal.events or journal.events[0] != header:
                    raise ValueError("Journal run identity does not match")
            else:
                journal.append(header)
            yield journal


class Journal:
    def __init__(self, stream):
        self.stream = stream
        stream.seek(0)
        self.events = []
        for raw in stream:
            if not raw.endswith(b"\n"):
                # A crash can leave an incomplete final write.
                stream.truncate(stream.tell() - len(raw))
                stream.flush()
                os.fsync(stream.fileno())
                break
            self.events.append(strict_json(raw.decode("utf-8")))
        self.completed = {
            event["op"]: event["generation"]
            for event in self.events if event["event"] == "generation"
        }

    def append(self, event):
        data = json.dumps(event, ensure_ascii=True, allow_nan=False).encode("utf-8") + b"\n"
        self.stream.write(data)
        self.stream.flush()
        os.fsync(self.stream.fileno())
        self.events.append(event)
