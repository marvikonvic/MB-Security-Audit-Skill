"""Measure actual standard routes with tiktoken 0.14.0 in the maintainer environment."""
from pathlib import Path
import sys
from importlib.metadata import version

import tiktoken

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from procedures import ROUTES, procedure

LIMITS = {
    "SELF_TEST": 700, "QUICK": 2500, "FULL": 3500, "COMPLIANCE": 3500,
    "RELEASE_REVIEW": 2500, "CLIENT_REPORT": 1800, "EVIDENCE_IMPORT": 2000,
    "RISK_ASSESSMENT": 3500, "GUIDANCE": 1150, "THREAT_MODEL": 1300,
    "REPORT_ONLY": 1900, "DEPENDENCY_REVIEW": 1850, "REMEDIATION_REVIEW": 2400,
    "SLA_REVIEW": 2500, "PORTFOLIO_REVIEW": 1600, "EXECUTIVE_REPORT": 1600,
    "DIFF": 1900, "PR_REVIEW": 1900, "INCREMENTAL": 1900, "RETEST": 1900,
}
BASE = {"QUICK": 5226, "COMPLIANCE": 7398, "RELEASE_REVIEW": 4996, "CLIENT_REPORT": 3017}


# Standard route measurements at v3.1.6, collected with the same tokenizer.
PREVIOUS = {
    "SELF_TEST": 609, "QUICK": 1701, "FULL": 1701, "COMPLIANCE": 2128,
    "RELEASE_REVIEW": 1953, "CLIENT_REPORT": 1401, "EVIDENCE_IMPORT": 1774,
    "RISK_ASSESSMENT": 2369, "GUIDANCE": 1012, "THREAT_MODEL": 1151,
    "REPORT_ONLY": 1702, "DEPENDENCY_REVIEW": 1646, "REMEDIATION_REVIEW": 2133,
    "SLA_REVIEW": 2220, "PORTFOLIO_REVIEW": 1408, "EXECUTIVE_REPORT": 1401,
    "DIFF": 1704, "PR_REVIEW": 1709, "INCREMENTAL": 1712, "RETEST": 1708,
}


def context_encoder():
    if version("tiktoken") != "0.14.0" or set(ROUTES) != set(LIMITS) or len(ROUTES) != 20:
        raise SystemExit("Review tokenizer and route inventory")
    return tiktoken.get_encoding("o200k_base")


def main():
    encoder = context_encoder()
    repeat = len(encoder.encode((ROOT / "SKILL.md").read_text("utf8")))
    failures = []
    combined = 0
    print("| Mode | Cold | Repeat | Limit | Change since 3.1.6 |")
    print("|---|---:|---:|---:|---:|")
    for mode, limit in LIMITS.items():
        cold = repeat if mode == "SELF_TEST" else repeat + len(encoder.encode(procedure(mode) + "\n"))
        print(f"| {mode} | {cold} | {repeat} | {limit} | {cold - PREVIOUS[mode]:+d} |")
        if cold > limit:
            failures.append(f"{mode} exceeds budget by {cold - limit}")
        if mode in BASE:
            combined += cold
    print(f"Combined {combined} of {sum(BASE.values())}, reduction {1-combined/sum(BASE.values()):.1%}")
    if failures:
        raise SystemExit("\n".join(failures))


if __name__ == "__main__":
    main()
