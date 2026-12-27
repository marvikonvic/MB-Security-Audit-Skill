"""SELF_TEST only reads the installed skill and runs bundled synthetic tests."""
import json
import re
import sys
import unittest
from jsonschema import Draft202012Validator
from reliability import VERSION
from report import ROOT, read, unique


def check(condition, description):
    if not condition:
        raise ValueError(description)


def check_catalog(root):
    ids = set()
    profiles = sorted((root/"profiles").glob("*.md"))
    catalog = (root/"references/catalog.md").read_text("utf-8")
    for path in profiles:
        lines = path.read_text("utf-8").splitlines()
        entries = [line for line in lines if line.startswith("| ") and not line.startswith("| ID ")]
        check(entries, f"Empty profile {path.name}")
        for line in entries:
            found = re.fullmatch(r"\| ([A-Z]+\.\d+) \| ([^|]+) \|",line)
            check(found and found[1].startswith(path.stem+"."), f"Malformed control in {path.name}")
            check(found[1] not in ids, f"Duplicate control in {path.name}")
            ids.add(found[1])
        check(f"../profiles/{path.name}) ({len(entries)})" in catalog, f"Catalog mismatch {path.name}")
    check(len(profiles)==26 and len(ids)==200,"Unexpected profile or control count")
    return ids


def check_docs(root):
    docs = [root, root/"profiles", root/"references", root/"templates"]
    for path in (file for folder in docs for file in folder.glob("*.md")):
        for target in re.findall(r"\]\(([^)]+)\)",path.read_text("utf8")):
            if target.startswith(("https://","http://","#")):
                continue
            resolved = (path.parent/target.split("#")[0]).resolve()
            check(resolved.is_relative_to(root) and resolved.is_file(),f"Broken link in {path.name}")
    for name in ("SKILL.md","README.md"):
        content=(root/name).read_text("utf8")
        check(VERSION in content and "SELF_TEST" in content, f"Version or mode missing in {name}")
    check("200 kontrola u 26 profila" in (root/"README.md").read_text("utf8"), "README count mismatch")


def check_schemas(root):
    schemas = {}
    for path in (root/"schemas").glob("*.schema.json"):
        value = json.loads(path.read_text("utf8"),object_pairs_hook=unique)
        Draft202012Validator.check_schema(value)
        schemas[path.name.split(".")[0]] = value
    check(schemas["finding"] == schemas["input"]["properties"]["rows"]["items"],"Row schema drift")
    for name in ("input","plan","coverage"):
        check(schemas[name] == schemas["report"]["properties"][name],"Report schema drift")
    for name in ("plan","input","exceptions"):
        read(name,root/"assets"/(name+".json"))


def main():
    check_catalog(ROOT)
    check_docs(ROOT)
    check_schemas(ROOT)
    suite=unittest.defaultTestLoader.discover(str(ROOT/"scripts"),pattern="test_*.py")
    result=unittest.TextTestRunner().run(suite)
    check(result.wasSuccessful() and result.testsRun >= 50 and not result.skipped,"Incomplete tests")
    print("SELF_TEST PASS",VERSION,"26 profiles, 200 controls,",result.testsRun,"tests")


if __name__ == "__main__":
    sys.dont_write_bytecode=True
    main()
