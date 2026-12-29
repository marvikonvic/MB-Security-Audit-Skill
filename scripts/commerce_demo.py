"""Generate a synthetic, non-installable module and local review inputs."""
import argparse
from io import BytesIO
from pathlib import Path
import sys
from zipfile import ZipFile, ZipInfo

sys.path.insert(1, str(Path(__file__).resolve().parents[1]))
from commerce import CHECKS, TOOLS, binding
from core.records import digest, encoded, save
from plan import expand_profiles
from release_review import prepare
from report import ROOT


def create(folder):
    folder.mkdir(parents=True)
    archive = BytesIO()
    composer = dict(name="demo/module-example", type="magento2-module", version="1.0.0")
    with ZipFile(archive, "w") as package:
        package.writestr(ZipInfo("composer.json"), encoded(composer))
        package.writestr(ZipInfo("etc/module.xml"), b'<config><module name="Demo_Example"/></config>')
    with (folder / "module.zip").open("xb") as stream:
        stream.write(archive.getvalue())
    scope = dict(project="demo", env="staging", revision="release-2")
    identity = dict(contract=1, **scope, commit="a"*40, sha256=digest(archive.getvalue()))
    module = dict(module="Demo_Example", version=composer["version"])
    target = dict(id="T1", edition="magento-open-source", magento="2.4.8", php="8.3",
                  theme="demo-theme", checkout="demo-checkout")
    tests = [dict(target="T1", check=key, status="PASS", binding=binding(identity, target),
                  evidence=digest(b"synthetic-test-report")) for key in CHECKS]
    passport = dict(**identity, **module, package=composer["name"], targets=[target], tests=tests)
    summary = dict(**module, commit=identity["commit"], codes=dict.fromkeys(TOOLS, 0),
                   marketplace=[], assets=[], skylos="Synthetic result")
    save(folder / "passport.json", passport)
    save(folder / "summary.json", summary)
    reviews = {name: dict(status="PASS", evidence=digest(name.encode()))
               for name in ("technical", "marketing", "documentation", "licensing", "assets")}
    exchange = dict(**identity, reviews=reviews, approved=True, approver="DemoOwner", ticket="DEMO-01",
                    approved_on="2025-01-01", expires="2099-01-01",
                    passport_sha256=digest((folder/"passport.json").read_bytes()),
                    summary_sha256=digest((folder/"summary.json").read_bytes()))
    save(folder / "exchange.json", exchange)
    profiles = {p.stem: p for p in (ROOT/"profiles").glob("*.md")}
    controls = expand_profiles(["M2-MARKET"], profiles)
    save(folder / "plan.json", dict(**scope, mode="RELEASE_REVIEW", catalog="2.0", scope="demo",
                                   expected_commit=identity["commit"], controls=controls, required=controls))
    rows = [dict(id=code, status="PASS", verification="TEST_VERIFIED", review="NOT_REVIEWED",
                 evidence="DEMO-TEST / " + code) for code in controls]
    release = prepare(scope["revision"])
    release.update(approver="DemoReleaseLead", condition="Confirm the synthetic revision")
    for key, area in release["areas"].items():
        area.update(status="PASS", owner="DemoTeam", reason="Synthetic review", condition="Demo only",
                    observed_on="2025-05-10", evidence=identity["sha256"] if key == "marketplace" else "DEMO-"+key)
    save(folder / "input.json", dict(**scope, run_date="2025-05-11", tools="Synthetic",
                                    deployed_commit=identity["commit"],
                                    limits="Demo only", stop="NONE", rows=rows, release=release))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    create(parser.parse_args().out)
