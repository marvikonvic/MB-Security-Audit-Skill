"""SELF_TEST only reads the installed skill and runs bundled synthetic tests."""
import json
import re
import sys
import unittest
from jsonschema import Draft202012Validator
from catalog import CONTROL_COUNT, PROFILE_COUNT, NEW_CODES, load_controls
from reliability import VERSION
from regression_checks import check_suite
from report import ROOT, read, unique


def check(condition, description):
    if not condition:
        raise ValueError(description)


def check_catalog(root):
    ids = set()
    profiles = sorted((root/"profiles").glob("*.md"))
    catalog = (root/"references/catalog.md").read_text("utf-8")
    check(NEW_CODES <= {p.stem for p in profiles}, "Missing specialized profile")
    criteria = set()
    for path in profiles:
        entries = load_controls(path)
        check(ids.isdisjoint(entries), f"Duplicate control in {path.name}")
        ids.update(entries)
        for criterion in entries.values():
            normalized = " ".join(criterion.casefold().split())
            check(normalized not in criteria, f"Duplicate criterion in {path.name}")
            criteria.add(normalized)
        check(f"../profiles/{path.name}) ({len(entries)})" in catalog, f"Catalog mismatch {path.name}")
    check(len(profiles) == PROFILE_COUNT and len(ids) == CONTROL_COUNT,"Unexpected profile or control count")
    return ids


def check_docs(root):
    docs = [root, root/"profiles", root/"references", root/"templates", root/"docs"]
    for path in (file for folder in docs for file in folder.glob("*.md")):
        for target in re.findall(r"\]\(([^)]+)\)",path.read_text("utf8")):
            if target.startswith(("https://","http://","#")):
                continue
            resolved = (path.parent/target.split("#")[0]).resolve()
            check(resolved.is_relative_to(root) and resolved.is_file(),f"Broken link in {path.name}")
    for name in ("SKILL.md", "README.md", "README-sr.md"):
        content=(root/name).read_text("utf8")
        check(VERSION in content and "SELF_TEST" in content, f"Version or mode missing in {name}")
    editions = (
        ("README.md", "README-sr.md", f"{CONTROL_COUNT} controls across {PROFILE_COUNT} profiles"),
        ("README-sr.md", "README.md", f"{CONTROL_COUNT} kontrola u {PROFILE_COUNT} profilu"),
    )
    for name, other, label in editions:
        content = (root / name).read_text("utf8")
        for required in (label, f"]({other})", "](LICENSE)", "](licenses/Cloudflare-MIT.txt)",
                         "$mb-security-audit SELF_TEST", "/mb-security-audit SELF_TEST"):
            check(required in content, f"Missing {required} in {name}")


def check_schemas(root):
    schemas = {}
    for path in (root/"schemas").glob("*.schema.json"):
        value = json.loads(path.read_text("utf8"),object_pairs_hook=unique)
        Draft202012Validator.check_schema(value)
        schemas[path.name.split(".")[0]] = value
    check(schemas["release"] == schemas["input"]["properties"]["release"], "Release schema drift")
    check(schemas["finding"] == schemas["input"]["properties"]["rows"]["items"],"Row schema drift")
    for name in ("input","plan","coverage","compliance"):
        check(schemas[name] == schemas["report"]["properties"][name],"Report schema drift")
    read("risk", root / "assets/risk/review.json")
    for name in ("import", "dependencies"):
        read("evidence", root / "assets/evidence" / (name + ".json"))
    for name in ("plan","input","exceptions"):
        read(name,root/"assets"/(name+".json"))


def reject_network(event, args):
    if event in {"socket.connect", "socket.getaddrinfo", "socket.sendto"}:
        raise RuntimeError("SELF_TEST is offline")


def main():
    sys.addaudithook(reject_network)
    check_catalog(ROOT)
    check_docs(ROOT)
    check_schemas(ROOT)
    template = (ROOT / "templates/dashboard/index.html").read_text("utf8")
    check("v" + VERSION in template, "Dashboard version mismatch")
    suite=unittest.defaultTestLoader.discover(str(ROOT/"scripts"),pattern="test_*.py")
    protected = check_suite(suite)
    result=unittest.TextTestRunner().run(suite)
    check(result.wasSuccessful() and result.testsRun >= 1010 and not result.skipped,"Incomplete tests")
    print("SELF_TEST PASS",VERSION,f"{PROFILE_COUNT} base profiles, 15 commerce profiles, 20 infrastructure profiles, {CONTROL_COUNT} controls,",result.testsRun,"tests,", protected, "protected scenarios")


if __name__ == "__main__":
    sys.dont_write_bytecode=True
    main()
