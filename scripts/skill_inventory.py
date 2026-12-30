"""Release file inventory and compatibility metadata. Standard library only."""
from hashlib import sha256
import json
import re
import stat

from engine_bundle import verified_engine

MANIFEST = "integrity.json"
RUNTIME = ("scripts/", "core/", "adapters/", "reporting/", "templates/", "profiles/",
           "policies/", "standards/", "schemas/", "assets/", "licenses/", "localization/",
           "risk/", "integrations/", "evidence/", "dashboard/")


def digest(data):
    return sha256(data).hexdigest()


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()


def inventory(files):
    source = files["scripts/reliability.py"].decode()
    version = re.search(r'^VERSION = "([0-9.]+)"', source, re.M)[1]
    catalog = re.search(r'^CATALOG = "([0-9.]+)"', source, re.M)[1]
    hashes = {name: digest(raw) for name, raw in files.items() if name != MANIFEST}
    runtime = {key: value for key, value in hashes.items() if key.startswith(RUNTIME)
               or key in {"requirements.txt", "mb-audit", "mb-audit.cmd", "mb_sdk.py"}}
    engine = verified_engine(files.__getitem__)
    if engine["catalog"] != catalog:
        raise ValueError("Engine catalog mismatch")
    return {"format": 2, "version": version, "catalog": catalog,
            "engine": engine, "runtime_sha256": digest(encoded(runtime)),
            "schemas": {p: h for p, h in hashes.items() if p.endswith(".schema.json")},
            "supported_plans": ["1.1", "1.2", catalog], "files": {name: {"sha256": value} for name, value in hashes.items()}}


def safe_path(root, name):
    if not isinstance(name, str) or not name or ":" in name or "\\" in name:
        raise ValueError("Invalid inventory name")
    path = root
    for part in name.split("/"):
        if part in ("", ".", ".."):
            raise ValueError("Invalid inventory segment")
        path = path / part
        if path.is_symlink() or (path.exists() and getattr(path.lstat(), "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
            raise ValueError("Linked inventory entry")
    if not path.resolve().is_relative_to(root.resolve()):
        raise ValueError("Outside installation")
    return path


def read_entries(root, expected):
    missing, changed, files = [], [], {}
    for name, checksum in expected.items():
        path = safe_path(root, name)
        if not path.is_file():
            missing.append(name)
            continue
        if path.stat().st_size > 16 * 1024 * 1024:
            raise ValueError("Oversized installation entry")
        files[name] = path.read_bytes()
        if {"sha256": digest(files[name])} != checksum:
            changed.append(name)
    return files, missing, changed


def inspect_files(root, pin=None):
    raw = safe_path(root, MANIFEST).read_bytes()
    actual = digest(raw)
    if pin is not None and actual != pin.lower():
        raise ValueError("Inventory pin mismatch")
    record = json.loads(raw)
    if not isinstance(record, dict) or not isinstance(record.get("files"), dict):
        raise ValueError("Invalid inventory")
    files, missing, changed = read_entries(root, record["files"])
    unexpected = sum(1 for folder in RUNTIME for p in (root / folder).rglob("*.py")
                     if p.relative_to(root).as_posix() not in files)
    unexpected += sum(1 for p in root.glob("*.py") if p.name not in files)
    consistent = not missing and not changed and not unexpected and raw == encoded(inventory(files))
    return {"ok": consistent, "manifest_sha256": actual, "pinned": pin is not None,
            "checked": len(files), "missing": missing, "changed": changed,
            "unexpected_python_files": unexpected}
