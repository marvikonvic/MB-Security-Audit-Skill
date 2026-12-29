"""Compare synthetic decision vectors with the pinned reference outputs."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def compare(cases):
    from sdk_runtime import assess
    mismatches = []
    if not cases:
        raise ValueError("Missing parity cases")
    for case in cases:
        actual, _ = assess(**case["inputs"], preset=case["preset"], layers=case["layers"],
                           as_of=case["as_of"])
        if actual.pop("plugins"):
            raise ValueError("Plugins must be opt-in")
        if actual != case["expected"]:
            mismatches.append(case["name"])
    return {"ok": not mismatches, "cases": len(cases), "mismatches": mismatches}


def check():
    return compare(json.loads((ROOT / "assets/engine/decisions.json").read_bytes()))
