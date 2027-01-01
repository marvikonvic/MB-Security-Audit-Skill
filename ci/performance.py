"""Measure real CLI paths in separate processes. No network, customer inputs or persistent outputs."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import platform
import statistics
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns

ROOT = Path(__file__).resolve().parents[1]
COUNT = 10000
REPEATS = 3
CASES = ("cold", "warm", "report", "evidence")


def peak_bytes():
    if os.name == "nt":
        import ctypes
        from ctypes import wintypes

        class Counters(ctypes.Structure):
            _fields_ = [("size", wintypes.DWORD), ("faults", wintypes.DWORD),
                        ("peak", ctypes.c_size_t), ("remaining", ctypes.c_size_t * 7)]

        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.GetCurrentProcess.restype = wintypes.HANDLE
        query = kernel.K32GetProcessMemoryInfo
        query.argtypes = (wintypes.HANDLE, ctypes.POINTER(Counters), wintypes.DWORD)
        data = Counters()
        data.size = ctypes.sizeof(data)
        if not query(kernel.GetCurrentProcess(), ctypes.byref(data), data.size):
            raise ctypes.WinError(ctypes.get_last_error())
        return data.peak
    import resource
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return rss if sys.platform == "darwin" else rss * 1024


def worker():
    import runpy
    sys.argv = ["mb-audit", *sys.argv[2:]]
    try:
        runpy.run_path(str(ROOT / "mb-audit"), run_name="__main__")
    except SystemExit as result:
        if result.code:
            raise
    print("PEAK", peak_bytes(), file=sys.stderr)


def fixtures(folder):
    assets = ROOT / "assets"
    files = {name: (assets / name).read_bytes()
             for name in ("plan.json", "input.json", "evidence/demo-plan.json", "evidence/import.json")}
    bundle = json.loads(files["evidence/import.json"])
    bundle["artifacts"] = bundle["artifacts"][:1]
    files["evidence/import.json"] = json.dumps(bundle, sort_keys=True).encode()
    components = [{"name": f"example-{n:05}", "version": "1.0", "type": "library"} for n in range(COUNT)]
    files["evidence/cyclonedx.json"] = json.dumps(
        dict(bomFormat="CycloneDX", specVersion="1.6", components=components), sort_keys=True).encode()
    (folder / "evidence").mkdir()
    digest = sha256()
    for name, data in sorted(files.items()):
        (folder / name).write_bytes(data)
        digest.update(name.encode() + sha256(data).digest())
    return digest.hexdigest()


def sample(folder, case, index, release):
    out = folder / f"{case}-{index}"
    evidence = folder / "evidence"
    args = ["version"]
    if case == "report":
        args = ["report", "--plan", folder / "plan.json", "--input", folder / "input.json"]
    if case == "evidence":
        args = ["import", "--plan", evidence / "demo-plan.json", "--bundle", evidence / "import.json"]
    if case in ("report", "evidence"):
        args.extend(["--out", out, "--reviewer", "QA"])
    start = perf_counter_ns()
    run = subprocess.run([sys.executable, "-B", __file__, "--worker", *args], cwd=ROOT,
                         capture_output=True, check=True, timeout=180)
    elapsed = (perf_counter_ns() - start) / 1e6
    marker, value = run.stderr.splitlines()[-1].split()
    if marker != b"PEAK" or int(value) <= 0:
        raise ValueError("Missing peak memory")
    if case == "report":
        report = json.loads((out / "final.json").read_bytes())
        if report["gate"] != "BLOCK" or len(report["input"]["rows"]) != 3 or not (out / "report.html").stat().st_size:
            raise ValueError("Report workload changed")
    elif case == "evidence":
        records = json.loads((out / "registry.json").read_bytes())["records"]
        if len(records) != 1 or records[0]["validation"] != "VALID" or len(records[0]["observations"]) != COUNT:
            raise ValueError("Evidence workload changed")
    elif json.loads(run.stdout)["version"] != release:
        raise ValueError("Unexpected version")
    return round(elapsed, 3), int(value)


def measure(folder):
    host = dict(system=platform.system(), release=platform.release(), arch=platform.machine(),
                cpu=platform.processor(), logical_cpus=os.cpu_count(), python=sys.version.split()[0])
    release = json.loads((ROOT / "integrity.json").read_bytes())["version"]
    profile = dict(protocol=1, host=host, fixtures=fixtures(folder), components=COUNT, repeats=REPEATS)
    results = {}
    for case in CASES:
        samples = [sample(folder, case, n, release) for n in range(1 if case == "cold" else REPEATS)]
        results[case] = dict(ms=statistics.median(x for x, _ in samples),
                             peak_bytes=max(y for _, y in samples), samples=samples)
    return dict(profile=profile, release=release, results=results)


def compare(before, after):
    if before["profile"] != after["profile"]:
        raise ValueError("Incompatible host or workload")
    for case in CASES:
        for metric in ("ms", "peak_bytes"):
            old, new = (run["results"][case][metric] for run in (before, after))
            if min(old, new) <= 0:
                raise ValueError("Invalid benchmark")
            delta = (new / old - 1) * 100
            print("REVIEW" if delta > 20 else "DELTA", case, metric, f"{delta:+.1f}%")


def main():
    sys.path.insert(0, str(ROOT / "scripts"))
    from private_io import read_bytes, write_new
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    with TemporaryDirectory() as work:
        result = measure(Path(work))
    if args.baseline:
        compare(json.loads(read_bytes(args.baseline)), result)
    text = json.dumps(result, sort_keys=True)
    if args.out:
        write_new(args.out, (text + "\n").encode())
    print(text)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--worker"]:
        worker()
    else:
        main()
