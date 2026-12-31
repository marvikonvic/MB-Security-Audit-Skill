"""Prepare a new local evidence register without reading a project."""
import argparse
from report_languages import language_option, translator
import release_review
from datetime import date
import json
from private_io import private_dir, write_new, read_bytes, staging
from catalog import load_controls
from evidence_io import decode
from control_quality import guidance
from specifications import pins
from compliance import prepare
from report import ROOT, validate, unique
from reliability import VERSION, CATALOG, select_profiles
from pathlib import Path


def production_checks():
    checks = json.loads((ROOT / "standards/production.json").read_text("utf8"), object_pairs_hook=unique)
    expected = {f"{group}.{n:02}" for group in ("BUILD", "API") for n in range(1, 11)}
    if set(checks) != expected:
        raise ValueError("Incomplete production checklist")
    for key, item in checks.items():
        ids = item["include"]
        if (not item["name"].strip() or not isinstance(ids, list) or not ids or len(set(ids)) != len(ids)
                or any("." not in code for code in ids)):
            raise ValueError(f"Invalid production check {key}")
    return checks


def expand_profiles(requested, profiles, scopes=None, infrastructure=None, production=None):
    """Resolve composite selections in order and keep each evidence row once."""
    commerce = json.loads((ROOT/"standards/commerce.json").read_text("utf8"), object_pairs_hook=unique)
    cloud = json.loads((ROOT/"standards/infrastructure.json").read_text("utf8"), object_pairs_hook=unique)
    groups = {"M2-ALL": commerce, "INFRA-ALL": cloud}
    checks = production_checks()
    for group in ("BUILD", "API"):
        groups[group] = [key for key in checks if key.startswith(group + ".")]
    composites = {**commerce, **cloud, **checks}
    ids = {}
    loaded = {}
    for name in dict.fromkeys(requested):
        for key in groups.get(name, [name]):
            if key not in composites and key not in profiles:
                raise ValueError("Unknown profile " + key)
            selected = {}
            for token in composites[key]["include"] if key in composites else [key]:
                prefix = token.partition(".")[0]
                if prefix not in profiles:
                    raise ValueError("Missing composite profile")
                if prefix not in loaded:
                    loaded[prefix] = load_controls(profiles[prefix])
                if token == prefix:
                    selected.update(loaded[prefix])
                elif token in loaded[prefix]:
                    selected[token] = loaded[prefix][token]
                else:
                    raise ValueError("Unknown composite control")
            ids.update(selected)
            if key in checks and production is not None:
                production[key] = dict(name=checks[key]["name"], controls=list(selected))
            if key in commerce and scopes is not None:
                scopes[key] = dict(name=commerce[key]["name"], controls=list(selected),
                                   evidence=commerce[key]["evidence"])
            if key in cloud and infrastructure is not None:
                infrastructure[key] = dict(name=cloud[key]["name"], controls=list(selected),
                                           settings=cloud[key]["settings"], evidence=cloud[key]["evidence"])
    return list(ids)


def main(argv=None):
    parser = argparse.ArgumentParser()
    for name in ("project","env","revision","scope","out"):
        parser.add_argument("--"+name,required=True)
    parser.add_argument("--guidance", action="store_true", help="Write control-guidance.json for selected controls")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--profiles", nargs="+", help="Profiles or selectors such as BUILD, API, API.04")
    source.add_argument("--metadata",type=Path)
    parser.add_argument("--expected-commit")
    parser.add_argument("--max-age-days",type=int)
    parser.add_argument("--reference", action="append", default=[])
    parser.add_argument("--mode",default="FULL")
    parser.add_argument("--required",nargs="*",default=[])
    for name in ("base_ref","pr","standard"):
        parser.add_argument("--"+name)
    language_option(parser)
    args = parser.parse_args(argv)
    tr = translator(args.language)
    profiles = {p.stem:p for p in (ROOT/"profiles").glob("*.md")}
    if args.metadata:
        metadata = decode(read_bytes(args.metadata).decode("utf-8-sig"))
        if not isinstance(metadata,dict):
            parser.error("Metadata must be an object")
        args.profiles = select_profiles(metadata, profiles)
    scopes, infrastructure, production = {}, {}, {}
    try:
        ids = expand_profiles(args.profiles, profiles, scopes, infrastructure, production)
    except ValueError as error:
        parser.error(str(error))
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
    rows = [dict(id=key,status="SKIPPED",evidence=tr("Review has not started.", "Pregled nije započet."),verification="UNVERIFIED",
                 review="NOT_REVIEWED") for key in ids]
    if args.mode == "COMPLIANCE":
        if not args.standard:
            parser.error("COMPLIANCE requires --standard")
        try:
            prepare(plan, rows, args.reference)
        except ValueError as error:
            parser.error(str(error))
    elif args.reference:
        parser.error("--reference requires COMPLIANCE")
    data = dict(meta,run_date=date.today().isoformat(),tools="MB "+VERSION,limits=args.scope,stop="INTERRUPTED",rows=rows)
    if args.mode == "RELEASE_REVIEW":
        data["release"] = release_review.prepare(args.revision, args.language)
    plan["criteria"] = pins(ids)
    validate("plan",plan)
    validate("input",data)
    guides = guidance(profiles, ids) if args.guidance else None
    dest = Path(args.out)
    documents = {
        "plan": plan,
        "input": data,
        "exceptions": dict(project=args.project, env=args.env, accepted=[], false_positives=[]),
    }
    if guides:
        documents["control-guidance"] = guides
    if production:
        documents["production-scope"] = dict(**meta, checks=production)
    if scopes:
        documents["commerce-scope"] = dict(**meta, profiles=scopes)
    if infrastructure:
        documents["infrastructure-scope"] = dict(**meta, profiles=infrastructure)
    with staging(dest) as folder:
        private_dir(folder)
        for name, obj in documents.items():
            content = json.dumps(obj, ensure_ascii=False, indent=2) + "\n"
            write_new(folder / (name + ".json"), content.encode())
    print(len(ids), tr("controls", "kontrola"))
    return dest


if __name__ == "__main__":
    main()
