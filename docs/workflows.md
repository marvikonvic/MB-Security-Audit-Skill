# Guided review

Use the installed CLI on approved local records. These commands do not read a project checkout, run a target, contact a service or authorize an exception.

## From a request to an approved plan

Describe the task briefly, without credentials or customer information.

```sh
python mb-audit guide "Review a Magento 2 extension"
```

The preview proposes AUTH, APP, DEP, SEC, PRIV, CI and MEX. It writes nothing. The local keyword matcher recognizes common English and Serbian descriptions of Magento, WordPress, WooCommerce, PHP and Laravel projects. Ambiguous or unfamiliar platforms require manual clarification. Confirm the owner, purpose, project, environment, revision, exclusions, profiles and mandatory controls with the requester. Ask about deployment, emails, personal data and interfaces before accepting the proposal.

After explicit authorization, supply the approved profiles. The confirmation flag records the caller's assertion. It cannot establish identity or prove human approval. Keep a private directory per client and a new directory for each run.

```sh
python mb-audit guide "Review a Magento 2 extension" --confirm-scope --project demo --env staging --revision r1 --scope "Module records only, hosting excluded" --owner Platform --reviewer QA --profiles AUTH APP DEP SEC PRIV CI MEX --required APP.29 --out ../private/plan
```

Save the TRAIL anchor separately. The plan includes the scope, criterion versions, initial input register, empty exception ledger and missing-evidence.json. Send the evidence requests to the responsible owner through the approved process. Work on a copy of input.json outside the sealed directory. Preserve unknowns. Record the actual review date and stop condition. Only change INTERRUPTED to NONE when no stop condition remains.

## Record a specific gap

For a missing record, set the status to MANUAL and describe the available proof in evidence. Use the existing condition field for the exact outstanding categories when known. Allowed tokens after `missing:` are `policy`, `deployment`, `independent` and, for APP.29, `backup-encryption`. Separate multiple tokens with commas. For example, `missing:policy,independent` requests both an approved policy and independent verification. Without a category the checklist uses the control's full evidence requirement. These labels guide follow-up only.

A primary storage record alone leaves backup encryption unverified. This synthetic row goes in the working copy in place of APP.29.

```json
{
  "id": "APP.29",
  "status": "MANUAL",
  "verification": "CONDITIONAL",
  "condition": "missing:backup-encryption",
  "evidence": "Record A7 confirms primary storage encryption only.",
  "owner": "Storage",
  "review": "NOT_REVIEWED"
}
```

## Review records and prioritize follow-up

```sh
python mb-audit report --reviewer QA --plan ../private/plan/plan.json --input ../private/records.json --out ../private/R1
python mb-audit checklist --folder ../private/R1 --anchor R1_ANCHOR --owner Platform
python mb-audit explain APP.29 --folder ../private/R1 --anchor R1_ANCHOR
```

Use the independently retained TRAIL value from each report in place of its anchor placeholder. Read the current summary for blockers, priority IDs and separate assessment and policy decisions. The checklist lists MANUAL, BLOCKED and SKIPPED work. Mandatory controls and High or Critical items come first. A row owner takes precedence over the supplied fallback. Unassigned items require an owner. For confirmed failures use findings.

The explanation returns recorded status, criterion, missing proof, reason, next action and pointers into the verified final.json. Follow the pointers only with permission to view the evidence. In the example the storage owner must document encryption and key access for backups and snapshots. No PASS follows from the primary store alone.

## Resume after new evidence

Assess the current records with the same approved plan, policy and client root. Keep R1 immutable. Use a new directory and retain the new anchor independently.

```sh
python mb-audit report --reviewer QA --plan ../private/plan/plan.json --input ../private/updated.json --out ../private/R2
python mb-audit resume --review ../private/R1 --anchor R1_ANCHOR --current ../private/R2 --current-anchor R2_ANCHOR
```

The review ID is the local directory name or path. Both directories must be siblings in one trusted client root. For reviews with cache grants, resume also compares private client fingerprints in both anchored trails. A different or one-sided binding requires fresh assessment. The fingerprints are linkable and must remain private. Reviews without grants still rely on operator separation. Directory layout alone cannot authenticate client identity. Verify the client and authorization separately. Resume verifies both trails, checks chronology and compares the plan, Skill edition, criterion pins, policy, evidence bindings, expiry and previous decisions. It reports changes, outstanding work and expired items. An expired current record suppresses the current summary until reassessment. Incompatible reviews require a fresh assessment. Resume never transfers approvals, edits a report or reuses an old gate as a new decision.
