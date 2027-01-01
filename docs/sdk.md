# Skill SDK v1 and reviewed plugins

The standalone Skill exposes a Python interface to the [bundled Engine](engine.md). The API major is 1, the Skill release is 3.1.11 and the Engine pin remains 2.1.0. The public contract consists of mb_sdk.API_VERSION, capabilities, assess and AuditError. Existing fields and their meanings are stable within API v1. Callers should tolerate new response fields. Breaking changes require a new API major.

## Install and verify

Use the [signed distribution guide](distribution.md) first. Install pinned dependencies into a Python environment before running the package. The ZIP contains source and launchers. Python, Qt system libraries, system fonts and dependency wheels are separate prerequisites. To provision without network access, prepare a matching wheel directory for each Python and OS combination on a trusted connected build machine.

```sh
python -m pip download --require-hashes --only-binary=:all: -r requirements.txt -d ../wheels
```

On the offline machine, activate the intended environment. In the extracted directory use the manifest_sha256 from verified provenance.json in place of VERIFIED_PIN. The parent directory must exist. Keep the previous installation for rollback.

```sh
python -m pip install --no-index --find-links ../wheels --require-hashes --only-binary=:all: -r requirements.txt
python scripts/install_portable.py ../installed-skill --manifest-sha256 VERIFIED_PIN
cd ../installed-skill
python mb-audit sdk-info --manifest-sha256 VERIFIED_PIN
python mb-audit ci --manifest-sha256 VERIFIED_PIN
```

The installer stages inventoried files only, verifies both copies, restores Unix executable permissions and runs the Engine parity check before publishing the directory. Existing destinations are rejected. Switch back to the previous directory and Python environment to roll back. No record conversion is needed.

| CI runtime | Source tests | Installed ZIP, launcher and offline CI |
|---|---|---|
| Ubuntu | Python 3.11–3.14 | Python 3.11–3.14, ./mb-audit |
| Windows | Python 3.11–3.14 | Python 3.11–3.14, mb-audit.cmd |
| macOS 15 (Intel by default, ARM64 via manual dispatch) | Python 3.11–3.14 | Python 3.11–3.14, ./mb-audit |

## Python interface

Run from the verified installation root or add that trusted directory to the application import path. Pass an independently verified manifest_sha256 to both functions when enforcing a particular build. A local inventory alone cannot establish publisher identity.

```python
import json
from pathlib import Path
import mb_sdk

def read(name):
    return json.loads(Path("assets", name + ".json").read_bytes())

print(mb_sdk.capabilities()["plugins"])
result = mb_sdk.assess(read("plan"), read("input"), as_of="2026-12-28",
                       plugins=["status-summary"])
print(result["report"]["gate"], result["policy"]["policy_gate"])
print(result["plugins"]["status-summary"]["counts"])
```

Use JSON objects for plan and data. Optional base and exceptions take the corresponding baseline and exception documents. Optional preset defaults to default. The layers object accepts company, project and environment policies. Supply a trusted YYYY-MM-DD date for policy measurements. The SDK returns the report, baseline, policy and selected plugins in memory. Treat the full result as private because it contains the supplied evidence. The SDK calls the active Python interpreter in isolated mode with an 8 MiB request limit, 32 MiB response limit and 90 second timeout. Handle AuditError as an unsuccessful evaluation. No reports, network requests or tickets are created by the API.

## Reviewed plugin policy

Use the following command to reproduce the example on the CLI. Repeat --plugin for more summaries. The same flags work with compliance and release-review. The CLI uses today's local date by default and rejects --as-of with --ci.

```sh
python mb-audit report --reviewer QA --plan assets/plan.json --input assets/input.json --as-of 2026-12-28 --plugin status-summary --out ../summary
```

| Reviewed ID | Only permission | Aggregate |
|---|---|---|
| status-summary | counts.status | Current control states |
| severity-summary | counts.severity | FAIL and WARN findings by severity |
| changes-summary | counts.changes | Change states including unverified history |

Plugins are declarative projections computed by the host after both decisions. They have no executable entry point, file access, external delivery or gate override. No plugins run by default. Selection produces plugins.json alongside the CLI reports and records the selection in the audit trail. Unknown IDs, duplicate selections and modified registry bytes stop processing.

Each registry addition needs review of scope, version, minimum permissions and aggregate output. Add synthetic privacy and decision parity tests. Review the registry diff and update its source pin together with the signed distribution inventory. Never load code from an assessment bundle. The SDK is a local interface for trusted callers and does not provide a sandbox for arbitrary Python.

## Evidence and authority

The optional evidence_conflicts list identifies flagged sources and row digests. Passing an approval_request JSON object to assess adds a separate approval refusal. Never interpret an assessment, a claimed owner or an exception as permission to act. SDK output applies the same known credential masks as CLI exports. Inspect sensitive content manually before retention. See [decision boundaries](evidence-trust.md).

See [evidence precision](../docs/precision.md) for confidence, score contributions and independent review bindings.
