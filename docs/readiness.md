# Local readiness and upgrades

Use a clean directory and a dedicated Python 3.11–3.14 environment. Verify the signed [release files](distribution.md) before executing any installed code. Keep the previous installation and interpreter intact. From the new package root run these commands. Choose new report paths each time.

~~~sh
python -m pip install --require-hashes --only-binary=:all: -r requirements.txt
python -m pip check
python mb-audit version
python mb-audit engine-check
python mb-audit integrity --manifest-sha256 EXPECTED_SHA256
python mb-audit doctor --out ../doctor.json
python mb-audit upgrade-check --out ../upgrade.json
python mb-audit ci --out ../ci.json
~~~

Replace EXPECTED_SHA256 with manifest_sha256 from verified provenance.json. For disconnected installation prepare the matching wheels in advance and add --no-index --find-links ../wheels to the pip install command. On Ubuntu ensure libegl1, libgl1 and libxkbcommon0 are installed for Qt. Other operating systems may require additional native libraries.

## Contracts

All six commands emit a single JSON document on stdout. Exit 0 means the requested checks passed, 1 indicates a failed check or unavailable output, and 2 indicates invalid command arguments. --out writes an exclusive copy to an existing directory. Restrict access to reports and keep them outside the installation. No credentials, hosted runner, Docker or network access is required to run checks.

- version reports the standalone release and supported plan catalogs. It works without third-party packages.
- integrity compares the installed bytes with integrity.json. The inventory excludes itself. It records the embedded runtime version and SHA-256, schema hashes, supported catalogs and file hashes. The runtime digest covers the sorted runtime file hashes defined in scripts/skill_inventory.py. Standalone 3.1.11 includes [verified Engine modules](engine.md) with a distinct pin. No external Engine installation is required.
- doctor checks integrity first, then the interpreter range, exact locked package versions and key imports including Qt. Run pip check separately to diagnose package dependency conflicts. A missing module or native library requires repairing the environment.
- upgrade-check previews, migrates and restores archived synthetic reports and baselines from 1.9.0 and 2.0.2 in temporary directories. Use --source ../private/baseline.json to rehearse one supported local baseline or final report. Check its digest against a trusted copy. The original stays unchanged. This is a data rehearsal. Follow the [migration procedure](platform.md) for an actual conversion.
- engine-check verifies the bundle and compares eight recorded Engine decisions.
- ci runs Doctor, Engine parity, all four upgrade cases and the complete offline SELF_TEST in a separate process. It stops at the first failed stage. Run python scripts/self_test.py for detailed test output. The Python test process rejects network connections and name resolution. This guard is not a sandbox. Browser and packaging checks remain separate contributor checks.

The five checking commands accept --manifest-sha256. Without a trusted external digest, the inventory can detect accidental changes but cannot authenticate a modified installation. The check also counts extra Python source files in runtime directories. It is not an exhaustive search for every possible added file. The installed interpreter and verifier must themselves be trusted. Restore a clean verified package if in doubt.

## Rollback rehearsal

Before switching, record the old installation path, runtime and independently verified original report digests. Run the new checks and verify that restored is true for each required case. Switch only after success. To revert, select both the saved installation and its original interpreter, restore the corresponding original data and run the old SELF_TEST. Never overwrite the only copy of a baseline. No maintenance command approves a release or changes an assessment gate.
