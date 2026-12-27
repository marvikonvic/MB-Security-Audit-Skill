"""Prepare a new local evidence register without reading a project."""
import argparse
from datetime import date
import json
import re
from report import ROOT, validate, unique
from reliability import VERSION, CATALOG, select_profiles
from pathlib import Path

parser = argparse.ArgumentParser()
for name in ("project","env","revision","scope","out"):
    parser.add_argument("--"+name,required=True)
source = parser.add_mutually_exclusive_group(required=True)
source.add_argument("--profiles",nargs="+")
source.add_argument("--metadata",type=Path)
parser.add_argument("--expected-commit")
parser.add_argument("--max-age-days",type=int)
parser.add_argument("--mode",default="FULL")
parser.add_argument("--required",nargs="*",default=[])
for name in ("base_ref","pr","standard"):
    parser.add_argument("--"+name)
args = parser.parse_args()
profiles = {p.stem:p for p in (ROOT/"profiles").glob("*.md")}
if args.metadata:
    metadata = json.loads(args.metadata.read_text("utf-8-sig"),object_pairs_hook=unique)
    if not isinstance(metadata,dict):
        parser.error("Metadata must be an object")
    args.profiles = select_profiles(metadata, profiles)
ids = []
for profile in args.profiles:
    if profile not in profiles:
        parser.error("Unknown profile. Choose from " + ", ".join(sorted(profiles)))
    ids.extend(re.findall(r"^\| ([A-Z]+\.\d+) \|",profiles[profile].read_text("utf-8-sig"),re.M))
if not set(args.required) <= set(ids):
    parser.error("Required control outside requested profiles")
meta = dict(project=args.project,env=args.env,revision=args.revision)
plan = dict(meta,catalog=CATALOG,mode=args.mode,scope=args.scope,controls=ids,required=args.required)
for name in ("base_ref","pr","standard"):
    if getattr(args,name):
        plan[name] = getattr(args,name)
if args.expected_commit:
    plan["expected_commit"] = args.expected_commit
if args.max_age_days is not None:
    plan["max_age_days"] = dict.fromkeys(ids,args.max_age_days)
rows = [dict(id=key,status="SKIPPED",evidence="Pregled nije započet.",verification="UNVERIFIED",
             review="NOT_REVIEWED") for key in ids]
data = dict(meta,run_date=date.today().isoformat(),tools="MB "+VERSION,limits=args.scope,stop="INTERRUPTED",rows=rows)
validate("plan",plan)
validate("input",data)
dest = Path(args.out)
dest.mkdir(parents=True,exist_ok=False)
for name,obj in (("plan",plan),("input",data),("exceptions",dict(project=args.project,env=args.env,accepted=[],false_positives=[]))):
    (dest/(name+".json")).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n","utf-8")
print(len(ids),"controls")
