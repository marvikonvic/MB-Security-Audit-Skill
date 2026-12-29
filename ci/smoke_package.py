"""Build, extract and exercise the portable distribution on each supported runner."""
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import zipfile


def run(folder, *args):
    return subprocess.check_output([sys.executable, "-B", *args], cwd=folder)


def smoke(work):
    root = Path(__file__).resolve().parents[1]
    build = work / "build"
    run(root, "ci/distribution.py", build)
    meta = json.loads((build / "provenance.json").read_bytes())
    package = build / meta["archive"]
    if sha256(package.read_bytes()).hexdigest() != meta["sha256"]:
        raise ValueError("Archive mismatch")
    with zipfile.ZipFile(package) as archive:
        archive.extractall(work)
    installed = work / "Installed Skill"
    source = work / "mb-security-audit"
    pin = meta["manifest_sha256"]
    run(source, "scripts/install_portable.py", installed, "--manifest-sha256", pin)
    if os.name == "nt":
        output = subprocess.check_output(["cmd.exe", "/d", "/c", "mb-audit.cmd", "sdk-info"],
                                         cwd=installed)
    else:
        output = subprocess.check_output(["./mb-audit", "sdk-info"], cwd=installed)
    info = json.loads(output)
    if not info["ok"] or info["version"] != meta["release"] or info["checks"]["sdk"]["api"] != 1:
        raise ValueError("Launcher mismatch")
    run(installed, "mb-audit", "ci", "--manifest-sha256", pin)
    print("PASS portable archive, launcher, SDK and offline CI", meta["release"])


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        smoke(Path(folder))
