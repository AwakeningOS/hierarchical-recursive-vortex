"""Canonical full-state checkpoint, with durable atomic publication at a completed tick."""
import hashlib
import json
import os
from pathlib import Path
import tempfile
from .world import World
from .programs import digest


def publish(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="wb",dir=path.parent,prefix="."+path.name+".",delete=False) as tmp:
        tmp.write(data)
        tmp.flush()
        os.fsync(tmp.fileno())
    os.replace(tmp.name,path)
    fd = os.open(path.parent,os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def write_json(path,data):
    publish(path,(json.dumps(data,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode())


def save(w,path):
    state = w.state()
    checksum = digest(state)
    write_json(path,{"schema":1,"sha256":checksum,"state":state})
    return checksum


def load(path):
    with open(path) as f:
        record = json.load(f)
    if record["schema"]!=1 or digest(record["state"])!=record["sha256"]:
        raise ValueError("checkpoint schema or digest mismatch")
    return World.restore(record["state"])

