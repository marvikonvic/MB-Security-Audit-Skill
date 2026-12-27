"""Reopen a private interrupted report against an unchanged approved plan."""
import argparse
from datetime import date
import json
from pathlib import Path
from report import read, index
from reliability import SUPPORTED_CATALOGS


def resume(plan, report, dest):
    data = report["input"]
    if report["plan"] != plan or plan.get("catalog") not in SUPPORTED_CATALOGS:
        raise ValueError("Plan or catalog differs")
    if report["completion"] != "INTERRUPTED" or data["stop"] != "INTERRUPTED":
        raise ValueError("No interrupted run")
    if any(data[k] != plan[k] for k in ("project","env","revision")):
        raise ValueError("Scope changed")
    if set(index(data["rows"])) != set(plan["controls"]):
        raise ValueError("Incomplete register")
    pending = [r["id"] for r in data["rows"] if r["status"] in {"SKIPPED","MANUAL","BLOCKED"}]
    updated = dict(data,run_date=date.today().isoformat())
    dest.mkdir(parents=True,exist_ok=False)
    for name,item in (("plan",plan),("input",updated),("pending",pending)):
        (dest / (name+".json")).write_text(json.dumps(item,indent=2,ensure_ascii=False)+"\n","utf-8")
    return len(pending)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for option in ("plan","report","out"):
        parser.add_argument("--"+option,required=True,type=Path)
    args = parser.parse_args()
    count = resume(read("plan",args.plan),read("report",args.report),args.out)
    print(count, "pending")
