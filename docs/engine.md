# Verified Engine bundle

Skill 3.1.10 includes a pinned snapshot of the MB Security Audit Engine 2.1.0 decision code. The Engine version identifies the development snapshot by its reviewed source hashes. It is not a separately published upstream release. No registry, Docker image, external executable or second repository is needed. The Skill owns the command line, 455 controls, schemas, rendering, installation and release cycle.

## Verify a local installation

Verify the [signed release](distribution.md) first. Compare manifest_sha256 in the verified provenance with integrity.json. From the extracted package run the following commands.

~~~sh
python mb-audit version
python mb-audit engine-check --manifest-sha256 EXPECTED_SHA256
python mb-audit ci --out ../local-ci.json
~~~

Use the manifest digest for EXPECTED_SHA256. The version response includes both versions, catalog compatibility, interface and the SHA-256 of engine.lock.json. The lock pins the assessment and policy modules, the package initializer and the expected decisions. The separate runtime_sha256 in the inventory covers the surrounding runtime. The signed provenance records both digests. A local pin detects drift relative to trusted code. Verify the external signature before trusting that code.

engine-check runs integrity and environment checks, then replays eight synthetic scenarios. It compares the complete assessment, updated baseline and policy result against recorded Engine output. The cases cover required failures, a previously known issue, clean evidence, retests, a stricter production policy, optional and mandatory evidence gaps and release review. A fixed review date and explicit company limit make policy results comparable across catalogs. A parity result applies only to these cases. It is independent of project readiness. Exit 1 means a check failed. A missing or changed bundle must be restored from a verified installation. Do not regenerate hashes to accept a damaged copy.

## Module and compatibility boundaries

- scripts/mb_engine/assessment.py owns evaluation, validation and baseline updates. scripts/report.py preserves the historical import surface, report writers, arguments and CI exit codes.
- scripts/mb_engine/policy.py owns policy loading, layering and decisions. core/policy.py re-exports the historical names.
- The Skill supplies its current evidence helpers, risk scoring, compliance mapping, release review, schema files, controls and presets. No older catalog is installed over the Skill catalog.
- Existing 1.x and 2.x upgrade rehearsals still run. No record migration is required for this release.

## Reproduce the extraction

The reviewed source pair is byte-identical to the public [Skill 2.1.0 source](https://github.com/marvikonvic/MB-Security-Audit-Skill/tree/v2.1.0). To check it from a local clone containing that tag, use a fresh directory. These steps read files without importing the supplied source.

~~~sh
git archive --format=zip --output=../engine-source.zip v2.1.0 scripts/report.py core/policy.py
python -m zipfile -e ../engine-source.zip ../engine-source
python ci/bundle_engine.py ../engine-source
~~~

The extraction script verifies both source hashes, separates the evaluator from presentation code and adjusts imports and the resource root. It compares the rebuilt files byte for byte. With --out NEW_DIRECTORY it writes candidates for review. The public source is covered by [LICENSE](../LICENSE) and the [Cloudflare notice](../licenses/Cloudflare-MIT.txt).

When updating the pin, review the source, schema and catalog compatibility, regenerate decisions with the reference implementation in an isolated environment and compare them independently. Change the version, expected hashes and test fixtures together. Review the lock and verifier before refreshing the release inventory. Do not substitute outputs from the candidate for expected reference decisions.

See the [SDK and portable installation guide](sdk.md) for verification, supported systems and rollback.
