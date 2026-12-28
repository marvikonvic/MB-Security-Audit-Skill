"""Compare synthetic decision vectors with the pinned reference outputs."""
from copy import deepcopy
from datetime import date
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def compare(cases):
    from core.policy import decide, effective
    from report import evaluate
    mismatches = []
    if not cases:
        raise ValueError("Missing parity cases")
    for case in cases:
        inputs = deepcopy(case["inputs"])
        result, snapshot = evaluate(**inputs)
        rules = effective(result["plan"], case["preset"], case["layers"])
        policy = decide(result, rules, date.fromisoformat(case["as_of"]))
        actual = {"report": result, "baseline": snapshot, "policy": policy}
        if actual != case["expected"]:
            mismatches.append(case["name"])
    return {"ok": not mismatches, "cases": len(cases), "mismatches": mismatches}


def check():
    return compare(json.loads((ROOT / "assets/engine/decisions.json").read_bytes()))
