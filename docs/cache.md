# Verified cache and incremental context

Run the normal assessment without cache options whenever you need a fresh review. The optional flags on `report`, `compliance` and `release-review` reduce what the reviewer reads on repeat runs. They never skip the current assessment, policy decision, expiry checks, evidence validation or release review. No cache daemon, shared directory or package dependency is required.

## Operator authorization

Use a private, operator-controlled directory for each client. The operator checks identity, access to current evidence, permission to review prior results and revocation status before each run. Supply a current grant and its SHA-256 pin through a trusted channel independent of evidence and cached files. Protect the current grant and pin against replacement or replay. A digest alone cannot authenticate a human. Offline checks cannot observe an external revocation until the operator updates the local authorization. Where current permissions cannot be established, omit the cache flags.

The operator supplies a UTF-8 JSON object with exactly these fields. Replace all example dates and placeholders. The issuance date must be today in the review environment. Expiry is exclusive.

```json
{
  "client": "Atlas",
  "reviewer": "QA",
  "inputs": {
    "plan": "<SHA-256 of the approved plan bytes>",
    "input": "<SHA-256 of the current input bytes>"
  },
  "permission": "review-context",
  "revoked": false,
  "issued": "2026-12-31",
  "expires": "2027-01-01",
  "epoch": "approval-42",
  "previous": null,
  "dependencies": {"BACKUP.02": ["BACKUP.01"]}
}
```

- Use lowercase hexadecimal SHA-256 over exact file bytes. Include every supplied assessment input by its CLI name with underscores, including any baseline, exceptions, approval_request, policy layers and provenance. The grant does not replace strict-mode provenance or owner approval.
- Keep the epoch stable within the same authorization. Rotate it when access changes. Reissue the grant after each input change. For a resumed run set `previous` to the verified digest of the prior `context-cache.json`. Verify the prior run using its independently retained trail anchor before issuing that grant. Never take an authorization pin from the cache.
- A dependency key names a dependent control. List its prerequisites inside the approved plan. The example reopens BACKUP.02 when BACKUP.01 changes. Related controls from the catalog are included automatically. Use an empty object when there are no additional dependencies.

## Run and resume

Use a fresh destination for every assessment. Substitute real operator pins for the placeholders.

```sh
python mb-audit report --reviewer QA --plan assets/plan.json --input assets/input.json --cache-client Atlas --cache-grant ../private/current.json --grant-sha256 FIRST_PIN --out ../private/first
python mb-audit verify --folder ../private/first --anchor SAVED_TRAIL
python mb-audit report --reviewer QA --plan assets/plan.json --input assets/input.json --cache-client Atlas --cache-grant ../private/current.json --grant-sha256 NEXT_PIN --resume-cache ../private/first/context-cache.json --out ../private/next
```

Use the second report command only after the operator issues the new grant. Read `incremental-context.json` for the current summary, changed IDs, transitive dependents and open items. The full reports and trail are retained. The cache stores compact projections and digests, without raw evidence. Both files remain private. Keep the prior run immutable.

## Invalidation

An invalid, expired, incomplete or revoked grant stops the cache-enabled command before publication. Authorization is checked again after reading the prior context. A missing, altered, malformed, incompatible or foreign prior cache under a valid current grant causes a fresh view. Stale evidence can still invalidate the assessment itself. Review and correct the evidence before retrying.

The cache scope includes the client, reviewer, approved plan and scope, project, environment, revision, date, installation manifest, Skill and Engine versions, control editions, effective policy, plugins, input metadata, exceptions and approval state. A scope change resets reuse. Within a scope, row digests include original and evaluated evidence, status changes and applied decisions. Changed controls invalidate their dependents transitively, including cycles. Only matching closed passes can be omitted. Conflicts keep the full list visible. Aggregate decisions are always recomputed. Earlier packages and runs without cache files continue to work normally.

## Reproduce the measurement

From a source checkout with the runtime dependencies and tiktoken 0.14.0, run `python -B ci/cache_budget.py`. The synthetic BUILD and API plan has 20 controls, one changed record and one pending manual review. The benchmark compares identical current inputs with and without a prior cache, confirms identical final, summary, coverage, policy and baseline records and counts both serialized context files with o200k_base.

| Fresh | Resumed | Saved |
|---:|---:|---:|
| 1,096 | 380 | 716 (65.3%) |

This measures the context file only. It excludes command text, approval overhead and report generation. Savings depend on the number of closed controls. The [test suite](../scripts/test_verified_cache.py) also covers cross-client rejection, altered files and changing permissions.
