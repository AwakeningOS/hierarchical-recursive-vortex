"""Canonical full-state atomic checkpointing for HRV v2.1."""
import json
import os
from pathlib import Path
import tempfile

from .dsl import digest
from .world import World

SCHEMA_VERSION = "2.1"


def publish(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="wb", dir=path.parent, prefix="." + path.name + ".", delete=False) as tmp:
        tmp.write(data)
        tmp.flush()
        os.fsync(tmp.fileno())
    os.replace(tmp.name, path)
    fd = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def write_json(path, data):
    publish(path, (json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode())


def save(w, path):
    state = w.state()
    checksum = digest(state)
    write_json(path, {"schema": SCHEMA_VERSION, "sha256": checksum, "state": state})
    return checksum


def load(path):
    with open(path) as f:
        record = json.load(f)
    if record["schema"] != SCHEMA_VERSION or digest(record["state"]) != record["sha256"]:
        raise ValueError("checkpoint schema or digest mismatch")
    return World.restore(record["state"])
