"""Offline verification of the bundled Engine and its reference vectors."""
from hashlib import sha256
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCK = "engine.lock.json"
PIN = "4aae0e14d21e5947732e0832c13a0d205f651572e5633a0b5474697a64612cf3"
ARTIFACTS = ("scripts/mb_engine/__init__.py", "scripts/mb_engine/assessment.py",
             "scripts/mb_engine/policy.py", "assets/engine/decisions.json")


def verified_engine(read):
    raw = read(LOCK)
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("Engine pin mismatch")
    lock = json.loads(raw)
    for name in ARTIFACTS:
        if sha256(read(name)).hexdigest() != lock["files"][name]:
            raise ValueError("Engine artifact mismatch: " + name)
    return {"kind": "bundled", "version": lock["version"], "sha256": PIN,
            "interface": lock["interface"], "catalog": lock["catalog"]}


def installed_engine(root=ROOT):
    def read(name):
        path = root / name
        if path.is_symlink() or path.resolve() != root.resolve() / name:
            raise ValueError("Unexpected linked Engine artifact")
        return path.read_bytes()
    return verified_engine(read)
