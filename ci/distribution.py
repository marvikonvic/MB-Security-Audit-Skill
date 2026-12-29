"""Build a deterministic source package from a committed Git tree."""
from hashlib import sha256
from pathlib import Path
import argparse
import io
import json
import re
import subprocess
import zipfile
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from skill_inventory import MANIFEST, encoded, inventory as package_inventory

PREFIX = "mb-security-audit/"
REPO = "https://github.com/marvikonvic/MB-Security-Audit-Skill"
REQUIRED = {
    "LICENSE", "licenses/Cloudflare-MIT.txt", "NOTICE", "THIRD_PARTY_NOTICES.md",
    "licenses/release-public.pem", "README.md", "README-sr.md", "SKILL.md",
    "SECURITY.md", "PRIVACY.md", "requirements.txt", "scripts/self_test.py",
    "mb_sdk.py", "scripts/sdk_worker.py", "scripts/sdk_runtime.py", "scripts/reviewed_plugins.json",
    "scripts/install_portable.py", "mb-audit.cmd", "engine.lock.json", "mb-audit", "references/privacy.md", "policies/example-commerce.json",
}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def check_path(path):
    parts = path.split("/")
    if any(p in {"", ".", "..", ".git", "private", "reports", "node_modules",
                 "__pycache__", ".venv", ".security-audit", "audit-output",
                 "private-evidence", "audit-results"} or p.startswith(".env") for p in parts):
        raise ValueError(path)
    if "\\" in path or ":" in path or path.endswith((".key", ".pfx", ".zip", ".log", ".bundle", ".pyc")):
        raise ValueError(path)
    if parts[0] != "assets" and parts[-1] in {
        "final.json", "risk.json", "trail.json", "registry.json", "compliance.json",
        "report.html", "FINAL-REPORT.md", "input.json", "plan.json", "baseline.json"
    }:
        raise ValueError(path)


def inventory(files):
    packages = []
    for path in ("requirements.txt", "ci/requirements-pip.txt"):
        for line in files[path].decode().splitlines():
            if line.strip() and not line.lstrip().startswith(("#", "--hash=")):
                name, version = line.split()[0].split("==")
                packages.append(("PyPI", name, version, path))
    lock = json.loads(files["ci/browser/package-lock.json"])
    for path, meta in lock["packages"].items():
        if path:
            packages.append(("npm", path.split("node_modules/")[-1], meta["version"],
                             "ci/browser/package-lock.json"))
    return [{"type": "library", "name": name, "version": version,
             "scope": "required" if path == "requirements.txt" else "optional",
             "properties": [{"name": "mb:ecosystem", "value": ecosystem},
                            {"name": "mb:source", "value": path}]}
            for ecosystem, name, version, path in sorted(packages)]


def source_files(commit):
    entries = {}
    for entry in git("ls-tree", "-r", "-z", commit).split(b"\0"):
        if not entry:
            continue
        meta, path = entry.decode().split("\t", 1)
        mode, kind, digest = meta.split()
        if mode not in ("100644", "100755") or kind != "blob":
            raise ValueError(path)
        check_path(path)
        entries[path] = digest
    if REQUIRED - entries.keys() or len({x.casefold() for x in entries}) != len(entries):
        raise ValueError("Incomplete or ambiguous file inventory")
    # A single Git process keeps packaging practical on Windows.
    payload = "".join(digest + "\n" for digest in entries.values()).encode()
    stream = io.BytesIO(subprocess.check_output(
        ["git", "cat-file", "--batch"], cwd=ROOT, input=payload))
    return {path: read_blob(stream, digest) for path, digest in entries.items()}


def read_blob(stream, expected):
    digest, kind, size = stream.readline().decode().split()
    data = stream.read(int(size))
    if (digest != expected or kind != "blob" or len(data) != int(size)
            or stream.read(1) != b"\n"):
        raise ValueError("Invalid Git blob response")
    return data


def release_version(files):
    version = re.search(rb'(?m)^VERSION = "([0-9.]+)"', files["scripts/reliability.py"])[1].decode()
    for path in ("README.md", "README-sr.md", "SKILL.md", "CITATION.cff", "mb-audit.cmd"):
        if version.encode() not in files[path]:
            raise ValueError(path)
    return version


def write_archive(package, files):
    with zipfile.ZipFile(package, "w") as archive:
        for path, raw in sorted(files.items()):
            info = zipfile.ZipInfo(PREFIX + path)
            info.create_system = 3
            info.external_attr = (0o100755 if path == "mb-audit" else 0o100644) << 16
            archive.writestr(info, raw)
    with zipfile.ZipFile(package) as archive:
        if archive.namelist() != [PREFIX + p for p in sorted(files)] or any(
                archive.read(PREFIX + p) != data for p, data in files.items()):
            raise ValueError("Archive differs from source")


def build(out):
    commit = git("rev-parse", "HEAD").decode().strip()
    files = source_files(commit)
    manifest = package_inventory(files)
    if files.get(MANIFEST) != encoded(manifest):
        raise ValueError("Stale integrity.json. Review and refresh the staged inventory.")
    version = release_version(files)
    out.mkdir(parents=True, exist_ok=False)
    package = out / f"mb-security-audit-{version}.zip"
    write_archive(package, files)

    def emit(name, value):
        (out / name).write_bytes((json.dumps(value, sort_keys=True, indent=2) + "\n").encode())

    def digest(path):
        return sha256(path.read_bytes()).hexdigest()

    emit("sbom.cdx.json", {"bomFormat": "CycloneDX", "specVersion": "1.5", "version": 1,
         "metadata": {"component": {"type": "application", "name": "mb-security-audit",
                                     "version": version}}, "components": inventory(files)})
    emit("provenance.json", {"source": REPO, "commit": commit, "release": version,
         "builder": "local", "recipe": "python ci/distribution.py OUTPUT",
         "files": len(files), "archive": package.name, "engine": manifest["engine"],
         "runtime_sha256": manifest["runtime_sha256"],
         "catalog": manifest["catalog"], "supported_plans": manifest["supported_plans"],
         "manifest_sha256": sha256(files[MANIFEST]).hexdigest(), "sha256": digest(package),
         "sourceTree": git("rev-parse", commit + "^{tree}").decode().strip()})
    (out / "release-public.pem").write_bytes(files["licenses/release-public.pem"])
    sums = "".join(f"{digest(p)}  {p.name}\n" for p in sorted(out.iterdir()))
    (out / "SHA256SUMS").write_bytes(sums.encode())
    (out / (package.name + ".sha256")).write_bytes(f"{digest(package)}  {package.name}\n".encode())
    print(version, commit, len(files), digest(package))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path, nargs="?")
    parser.add_argument("--refresh-inventory", action="store_true")
    args = parser.parse_args()
    if args.refresh_inventory and not args.output:
        staged = source_files(git("write-tree").decode().strip())
        (ROOT / MANIFEST).write_bytes(encoded(package_inventory(staged)))
    elif args.output and not args.refresh_inventory:
        build(args.output)
    else:
        parser.error("Select an output directory or --refresh-inventory")
