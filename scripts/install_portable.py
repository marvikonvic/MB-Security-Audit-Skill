"""Install the verified inventory into a new directory with the active Python runtime."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from private_io import checked_path, private_dir, publish
from skill_inventory import MANIFEST, digest, inspect_files, safe_path

ROOT = Path(__file__).resolve().parents[1]


def install(destination, pin):
    if not isinstance(pin, str) or not pin or str(destination).startswith(("//", "\\\\")):
        raise ValueError("Use a local directory and a trusted manifest digest")
    if destination.exists() or destination.is_symlink():
        raise FileExistsError("Choose a new destination")
    target = checked_path(destination)
    if target.is_relative_to(ROOT) or not target.parent.is_dir():
        raise ValueError("Choose an existing parent outside the source")
    source = (ROOT / MANIFEST).read_bytes()
    if digest(source) != pin.lower() or not inspect_files(ROOT, pin)["ok"]:
        raise ValueError("Source inventory mismatch")
    record = json.loads(source)
    with TemporaryDirectory(dir=target.parent) as temp:
        candidate = Path(temp) / "skill"
        private_dir(candidate)
        for name, entry in record["files"].items():
            content = safe_path(ROOT, name).read_bytes()
            if digest(content) != entry["sha256"]:
                raise ValueError("Source changed during installation")
            path = safe_path(candidate, name)
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as handle:
                handle.write(content)
        (candidate / MANIFEST).write_bytes(source)
        (candidate / "mb-audit").chmod(0o755)
        if not inspect_files(candidate, pin)["ok"]:
            raise ValueError("Copy failed verification")
        subprocess.run([sys.executable, "-B", "mb-audit", "engine-check", "--manifest-sha256", pin],
                       cwd=candidate, check=True, timeout=150, stdout=subprocess.DEVNULL)
        if target.exists() or target.is_symlink():
            raise FileExistsError("Destination changed")
        publish(candidate, target)
    return record["version"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--manifest-sha256", required=True)
    args = parser.parse_args()
    try:
        print("Installed", install(args.destination, args.manifest_sha256))
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        parser.error("Installation rejected (" + type(error).__name__ + ")")
