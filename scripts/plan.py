"""Prepare a new local evidence register without reading a project."""
import argparse
from datetime import date
import json
import re
from report import ROOT, validate
from pathlib import Path

parser = argparse.ArgumentParser()
for name in ("project","env","revision","scope","out"):
    parser.add_argument("--"+name,required=True)
parser.add_argument("--profiles",nargs="+",required=True)
parser.add_argument("--mode",default="FULL")
parser.add_argument("--required",nargs="*",default=[])
for name in ("base_ref","pr","standard"):
    parser.add_argument("--"+name)
args = parser.parse_args()
profiles = {p.stem:p for p in (ROOT/"profiles").glob("*.md")}
ids = []
for profile in args.profiles:
    if profile not in profiles:
        parser.error("Unknown profile. Choose from " + ", ".join(sorted(profiles)))
    ids.extend(re.findall(r"^\| ([A-Z]+\.\d+) \|",profiles[profile].read_text("utf-8-sig"),re.M))
if not set(args.required) <= set(ids):
    parser.error("Required control outside requested profiles")
meta = dict(project=args.project,env=args.env,revision=args.revision)
plan = dict(meta,mode=args.mode,scope=args.scope,controls=ids,required=args.required)
for name in ("base_ref","pr","standard"):
    if getattr(args,name):
        plan[name] = getattr(args,name)
rows = [dict(id=key,status="SKIPPED",evidence="Pregled nije započet.",verification="UNVERIFIED",
             review="NOT_REVIEWED") for key in ids]
data = dict(meta,run_date=date.today().isoformat(),tools="MB 1.0.0",limits=args.scope,stop="INTERRUPTED",rows=rows)
validate("plan",plan)
validate("input",data)
dest = Path(args.out)
dest.mkdir(parents=True,exist_ok=False)
for name,obj in (("plan",plan),("input",data),("exceptions",dict(project=args.project,env=args.env,accepted=[],false_positives=[]))):
    (dest/(name+".json")).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n","utf-8")
print(len(ids),"controls")
