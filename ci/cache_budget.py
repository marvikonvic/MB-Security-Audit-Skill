"""Compare exact serialized context bytes for fresh and incremental synthetic runs."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from context_budget import context_encoder

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import mb_audit
from core.records import digest
from plan import expand_profiles
from test_verified_cache import grant, load, write


def measure(root):
    profiles = {p.stem: p for p in (ROOT / "profiles").glob("*.md")}
    controls = expand_profiles(["BUILD", "API"], profiles)
    plan = dict(load(ROOT / "assets/plan.json"), controls=controls, required=controls)
    data = load(ROOT / "assets/input.json")
    data["rows"] = [dict(data["rows"][0], id=key) for key in controls]
    data["rows"][-1].update(status="MANUAL", verification="UNVERIFIED", evidence="Pending")
    input_path, plan_path, auth = root / "input", root / "plan", root / "grant"
    inputs = dict(plan=write(plan_path, plan))

    def run(name, previous=None):
        out = root / name
        inputs["input"] = write(input_path, data)
        permission = grant(inputs)
        args = ["report", "--reviewer", "QA", "--plan", plan_path, "--input", input_path,
                "--out", out, "--cache-client", "Atlas", "--cache-grant", auth]
        if previous:
            path = previous / "context-cache.json"
            permission["previous"] = digest(path.read_bytes())
            args.extend(["--resume-cache", path])
        args.extend(["--grant-sha256", write(auth, permission)])
        with redirect_stdout(StringIO()):
            if mb_audit.run(list(map(str, args))) != 0:
                raise RuntimeError("Fixture failed")
        return out

    seed = run("seed")
    data["rows"][0]["evidence"] = "New synthetic record"
    cold, resumed = run("cold"), run("resumed", seed)
    for name in ("final", "summary", "coverage", "policy", "baseline"):
        if load(cold / (name + ".json")) != load(resumed / (name + ".json")):
            raise RuntimeError("Assessment mismatch")
    name = "incremental-context.json"
    delta = load(resumed / name)
    if (delta["reused"] != 18 or delta["changed"] != controls[:1]
            or [row["id"] for row in delta["items"]] != [controls[0], controls[-1]]):
        raise RuntimeError("Unexpected incremental scope")
    encoder = context_encoder()
    sizes = [len(encoder.encode((folder / name).read_text("utf8"))) for folder in (cold, resumed)]
    print(f"Fresh {sizes[0]}, incremental {sizes[1]}, saved {sizes[0]-sizes[1]} ({1-sizes[1]/sizes[0]:.1%})")
    if sizes[1] >= sizes[0]:
        raise RuntimeError("No context savings")


def compare_views(root):
    encoder = context_encoder()
    original = None
    for level in ("minimal", "standard", "detailed"):
        out = root / level
        args = ["report", "--reviewer", "QA", "--plan", ROOT / "assets/plan.json",
                "--input", ROOT / "assets/input.json", "--out", out, "--context", level]
        with redirect_stdout(StringIO()) as stream:
            if mb_audit.run(list(map(str, args))) != 0:
                raise RuntimeError("Report failed")
        current = [load(out / (name + ".json")) for name in ("final", "policy", "summary", "baseline")]
        if original is not None and current != original:
            raise RuntimeError("Context changed local results")
        original = current
        lines = [line for line in stream.getvalue().splitlines() if line.startswith(("{", "["))]
        view = json.loads(lines[0])
        if (view["gate"], view["policy_gate"], view["coverage"], view["score"]["value"]) != (
                "BLOCK", "BLOCK", 66.67, 62.5):
            raise RuntimeError("Unexpected synthetic decision")
        print(level, len(encoder.encode("\n".join(lines))), "JSON output tokens")
    print("Input tokens", len(encoder.encode((ROOT / "assets/input.json").read_text("utf8"))))


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        measure(Path(directory))
        compare_views(Path(directory))
