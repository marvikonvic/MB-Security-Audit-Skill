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


def rehearsal_proof(work, build):
    """Sign disposable build checksums. Never use or persist the publisher's key."""
    tool = Path("/usr/bin/openssl")
    if os.name == "nt":
        tool = Path(os.environ["ProgramFiles"]) / "Git/usr/bin/openssl.exe"
    with TemporaryDirectory(dir=work) as private:
        key = Path(private) / "temporary.pem"
        for args in (["genrsa", "-out", key, "2048"],
                     ["rsa", "-in", key, "-pubout", "-out", build / "release-public.pem"],
                     ["dgst", "-sha256", "-sign", key, "-out", build / "SHA256SUMS.sig", build / "SHA256SUMS"]):
            if args[0] == "dgst":
                public = build / "release-public.pem"
                checksums = build / "SHA256SUMS"
                lines = checksums.read_bytes().splitlines()
                entry = sha256(public.read_bytes()).hexdigest().encode() + b"  release-public.pem"
                checksums.write_bytes(b"\n".join(entry if line.endswith(b"  release-public.pem") else line
                                                for line in lines) + b"\n")
            subprocess.run([tool, *args], check=True, timeout=45, capture_output=True)
    return sha256((build / "release-public.pem").read_bytes()).hexdigest()


def rehearse(work, installed, build, pin):
    key = rehearsal_proof(work, build)
    proof = ["--release-proof", build, "--key-sha256", key]
    check = ["mb-audit", "integrity", "--manifest-sha256", pin, *proof]
    signed = json.loads(run(installed, *check))
    if not signed["ok"] or signed["installation"] != "OFFICIAL":
        raise ValueError("Synthetic proof did not verify")
    signature = build / "SHA256SUMS.sig"
    original = signature.read_bytes()
    signature.write_bytes(bytes([original[0] ^ 1]) + original[1:])
    invalid = subprocess.run([sys.executable, "-B", *check], cwd=installed, capture_output=True, timeout=60)
    if invalid.returncode != 1 or json.loads(invalid.stdout)["ok"]:
        raise ValueError("Changed proof accepted")
    signature.write_bytes(original)
    upgrades = json.loads(run(installed, "mb-audit", "upgrade-check", *proof))
    cases = upgrades["checks"]["upgrade"]["cases"]
    if not upgrades["ok"] or len(cases) < 4 or not all(case["restored"] for case in cases.values()):
        raise ValueError("Upgrade rehearsal failed")
    bindings = work / "bindings.json"
    bindings.write_text(json.dumps({k: sha256((installed / "assets" / (k + ".json")).read_bytes()).hexdigest()
                                    for k in ("plan", "input")}), encoding="utf8")
    out = work / "Izveštaj 東京"
    args = [sys.executable, "-I", "-B", "mb-audit", "report", "--offline-strict", *proof,
            "--reviewer", "QA", "--plan", "assets/plan.json", "--input", "assets/input.json",
            "--provenance", bindings, "--provenance-sha256", sha256(bindings.read_bytes()).hexdigest(),
            "--out", out]
    result = subprocess.run(args, cwd=installed, capture_output=True, stdin=subprocess.DEVNULL, timeout=120)
    if sys.platform.startswith("linux") and os.geteuid() != 0:
        if result.returncode or json.loads((out / "final.json").read_bytes())["gate"] != "BLOCK":
            raise ValueError("Strict assessment failed")
        print("PASS Linux kernel isolation and signed report")
    elif result.returncode != 3 or out.exists() or b"Command rejected" not in result.stderr:
        raise ValueError("Strict mode must refuse unsupported hosts")
    else:
        print("PASS unsupported strict mode refused without output")
    print("PASS disposable proof, tamper rejection and exact restoration", len(cases))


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
    installed = work / "Installed Skill Čačak 東京"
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
    preview = run(installed, "mb-audit", "draft", "--reviewer", "QA", "--provider", "github",
                  "--source", "assets/portfolio/Atlas/sample-1.json", "--preview")
    if preview.strip() != b"Local preview github BLOCK 1 open":
        raise ValueError("Unexpected draft preview")
    blocked = subprocess.run([sys.executable, "-B", "mb-audit", "send"], cwd=installed,
                             capture_output=True, timeout=60)
    if blocked.returncode != 3 or blocked.stdout or b"disabled" not in blocked.stderr:
        raise ValueError("Delivery boundary failed")
    rehearse(work, installed, build, pin)
    run(installed, "mb-audit", "ci", "--manifest-sha256", pin)
    print("PASS portable archive, launcher, SDK and offline CI", meta["release"])


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        smoke(Path(folder))
