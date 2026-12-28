"""Recreate the bundled decision modules from a reviewed local source snapshot."""
import argparse
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    "scripts/report.py": "395eed1d3a3845f035d0352e03b740f5280b70c4438c58cda0a5a2e74f408fe4",
    "core/policy.py": "dbce673035bbb0b4dac112069c0d947dfc7d181376d6abd417b086a6da47c0c0"
}
HEADER = '''"""Pinned assessment core. Rebuild with ci/bundle_engine.py."""
from collections import Counter
from datetime import date
import json
from pathlib import Path
from jsonschema import Draft202012Validator

import compliance
import release_review
from reliability import CATALOG, check_evidence, migrate, update_history

ROOT = Path(__file__).resolve().parents[2]
'''


def extract(source):
    originals = {}
    for name, expected in SOURCES.items():
        raw = (source / name).read_bytes()
        if sha256(raw).hexdigest() != expected:
            raise ValueError(f"Source does not match the reviewed pin: {name}")
        originals[name] = raw
    report = originals["scripts/report.py"].decode()
    body = report[report.index("RANK = "):report.index("def clean(")].rstrip()
    return {"assessment.py": (HEADER + body + "\n").encode(),
            "policy.py": originals["core/policy.py"]}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("--out", type=Path, help="Write only to a new directory")
    args = parser.parse_args()
    files = extract(args.source)
    if args.out:
        args.out.mkdir(exist_ok=False)
        for name, raw in files.items():
            (args.out / name).write_bytes(raw)
    else:
        for name, raw in files.items():
            if (ROOT / "scripts/mb_engine" / name).read_bytes() != raw:
                raise ValueError(f"Bundle mismatch: {name}")
        print("Verified both bundled modules")


if __name__ == "__main__":
    main()
