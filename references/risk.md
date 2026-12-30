# Risk Management & Remediation · contract 1

Use a trusted assessment plan, its redacted input and an approved [risk record](../assets/risk/review.json) matching the [schema](../schemas/risk.schema.json). Three commands share the same calculation. Each writes a complete risk.json and a focused Markdown report. Use a new private output directory every time.

```sh
python scripts/risk.py --mode RISK_ASSESSMENT --plan assets/plan.json --input assets/input.json --risk assets/risk/review.json --out ../mb-risk
python scripts/risk.py --mode REMEDIATION_REVIEW --plan assets/plan.json --input assets/input.json --risk assets/risk/review.json --out ../mb-fixes
python scripts/risk.py --mode SLA_REVIEW --plan assets/plan.json --input assets/input.json --risk assets/risk/review.json --out ../mb-sla
```

- RISK_ASSESSMENT explains the score, business context, residual risk and matched source records.
- REMEDIATION_REVIEW shows current states, responsibilities, retest and approval history.
- SLA_REVIEW shows deadlines, overdue work, extensions, delays and escalation recipients.

The process runs locally. Exit 0 indicates successful generation only. Use the original [CI policy](reporting.md) and [release procedure](release-review.md) for decisions. Supply --baseline and --exceptions with the same approved inputs as the original review. The script recomputes the gate and shows the release recommendation from RELEASE_REVIEW. Other plans show NOT_ASSESSED. No score, signal, workflow action or extension changes the underlying control result or approval. No automatic messages, ticket changes or releases occur.

## Prepare the register

Set contract to 1. Copy project, env and revision from the plan. Include exactly one record per FAIL and WARN. Keep in-scope prior items through retest. Each record uses the stable control id and includes owner, opened, technical severity matching the current finding, application criticality, exposure, data_type, business impact, compensation, residual risk, effort_hours, cves and chronological events. Use empty lists for absent CVEs and events. Evidence confidence comes from the assessment row. The owner estimates residual risk after accounting for compensating controls and actual business exposure. Keep this judgment separate from technical severity.

Use explicit UTC or offset timestamps with seconds, such as 2026-03-01T08:00:00Z. Dates and times are checked against the processing clock. The original inputs remain unchanged. Keep each approved snapshot to reproduce earlier decisions.

## Security Score

PASS earns 100 points. For FAIL subtract the penalty below. WARN subtracts half the penalty. The existing rules prohibit Critical or High WARN. The score uses observed control results even for accepted issues.

| Severity | Critical | High | Medium | Low | Informational |
|---|---:|---:|---:|---:|---:|
| Penalty | 100 | 75 | 50 | 25 | 10 |

Take the mean of evaluated controls in each area. Multiply each mean by its weight divided by the sum of weights of areas with evaluated controls. Sum those contributions and round to two decimals. Areas without observations have no score and contribute zero. Without any evaluated controls the overall score is null.

| Key | Default weight | Profiles |
|---|---:|---|
| identity | 20 | AUTH |
| data | 15 | PRIV, SEC, DB, S3 |
| dependencies | 15 | DEP, SUPPLY |
| infrastructure | 15 | WEB, LINUX, NGINX, APACHE, DOCKER, CF, CPANEL, REDIS, SEARCH, VARNISH, QUEUE, EMAIL |
| application | 15 | All remaining profiles |
| deployment | 10 | CI |
| recovery | 5 | BACKUP |
| documentation | 5 | MARKET |

Override individual controls with areas and supply integer percentage weights with weights. Defaults fill omitted keys. The effective weights must all be positive and sum to 100. For example, moving five points from identity to recovery uses the following fields in the risk record.

```json
{
  "weights": {"identity": 15, "recovery": 10},
  "areas": {"BACKUP.01": "data"},
  "minimum_coverage": 95,
  "sla_hours": {"High": 120}
}
```

Coverage uses evaluated PASS, WARN and FAIL rows divided by applicable controls. The default minimum_coverage is 90 percent. Mark scores INCOMPLETE below the threshold, without evaluated controls or when execution stopped. Confidence is the mean of finding confidence values mapped to 100 for Confirmed, 85 for High, 70 for Medium, 40 for Low and 0 for Unknown. With no findings it is unavailable. These are local reporting conventions. They have no certification meaning.

The synthetic register has one PASS worth 100, one High FAIL worth 25 and one MANUAL row. The result is 62.5 at 66.67% coverage, INCOMPLETE with CI BLOCK. The example represents fictional data, including the CVE identifier.

## Approved local intelligence

Supply optional sources with kind, original source reference in source, date (YYYY-MM-DD) and relative file. Keep one prefiltered snapshot per kind under the risk record directory. Use regular UTF-8 files up to 4 MiB within the [evidence limits](evidence.md). Never fetch feeds during assessment. Verify the original publisher, dates and relevance before transfer.

| Kind | Accepted local subset |
|---|---|
| cvss | [JSON excerpt](../assets/risk/cvss.json) with cve and cvssData containing version (2.0, 3.0, 3.1 or 4.0) and numeric baseScore from 0 to 10 |
| epss | [CSV excerpt](../assets/risk/epss.csv) with cve,epss,percentile columns and values from 0 to 1. Lines beginning with # are ignored. See [FIRST data format](https://www.first.org/epss/data). |
| kev | [JSON excerpt](../assets/risk/kev.json) with a vulnerabilities array containing cveID and dateAdded. See [CISA KEV](https://www.cisa.gov/known-exploited-vulnerabilities-catalog). |

Only explicitly listed CVEs are joined. Keep the date and SHA-256 of each supplied file. Duplicate CVEs within a source and future dates are rejected. No match means no supplied evidence. Offline data cannot establish current exploit activity or complete catalog coverage. Imported values inform human review without automatically changing severity or score.

## Remediation and acceptance

Start at OPEN. Each event requires action, at, actor and reason. The actor records the responsible person or approving authority. Preserve original records and append events. The reviewer verifies identity, authority and evidence.

```text
OPEN → ASSIGNED → IN_PROGRESS → FIX_IMPLEMENTED → PENDING_RETEST → VERIFIED → CLOSED
```

- VERIFIED requires retest and revision. A current VERIFIED or CLOSED state requires a matching PASS with the same retest_evidence and revision. PENDING_RETEST, VERIFIED and CLOSED may return to REOPENED.
- Before verification, active work may enter DEFERRED or BLOCKED with a reason. Resume via IN_PROGRESS or REOPENED. These states do not pause deadlines. REOPENED permits ASSIGNED or IN_PROGRESS.
- Active work may enter RISK_ACCEPTED or FALSE_POSITIVE. Record risk_owner, business rationale in reason, compensation, residual, ticket, revision, approval time in at and exclusive expires. Keep owner approval records separately from CI exceptions. An active decision requires FAIL or WARN. Use REOPENED to resume early.
- Replaying at or after expiry reopens the unresolved item. A revision change also invalidates the earlier decision. Record the new revision on the next action or explicitly reopen before resuming. The acceptance_registry retains approval details and the current disposition.

## Service levels and security debt

SLA defaults from opened are Critical 24 hours, High 168, Medium 720 and Low 2160. Informational items start UNSCHEDULED. Record CASE_DEADLINE with due for a case-specific deadline. Use sla_hours to override any severity with a positive number of whole hours.

- An EXTENDED event needs a later due time, actor and delay reason. Keep the original and previous deadlines. Record ESCALATED with to for the recipient. Escalations are recorded locally.
- At the deadline a finding remains ON_TRACK. After it, unresolved work becomes OVERDUE and needs escalation review. Closure by the effective deadline counts as MET. Late closure counts as MISSED. Active approved exceptions are EXEMPT.
- SLA compliance is MET divided by MET + MISSED + OVERDUE as a percentage. Show N/A when the denominator is zero. The calculation uses effective deadlines. Inspect extension history for original commitments.
- Unresolved debt includes accepted risks and excludes CLOSED and active FALSE_POSITIVE items. Track average age since opening, total estimated remaining hours, average time from opening to verification for closed items, recurring items (EXISTING or reopened) and baseline regressions.

For release trends supply --previous with an approved risk.json for the same project and environment matching base_ref. Use --baseline separately for control history. Preserve prior opening times and event prefixes. The trend retains release scores and debt. Out-of-scope prior items are listed separately. A score delta requires complete scores with matching control IDs, evaluated flags, required flags, areas, weights and coverage threshold. Review changes in underlying scope before interpreting a trend.

## Business context and remediation budgets

Run from the Skill directory using synthetic data and a fresh destination.

```sh
python mb-audit business-review --reviewer QA --plan assets/plan.json --input assets/input.json --risk assets/risk/review.json --business assets/risk/business.json --out ../business
python mb-audit verify --folder ../business --anchor SAVED_DIGEST
```

Replace SAVED_DIGEST with the printed TRAIL value stored separately. Inspect BUSINESS-REVIEW.md and business.json. Protect both files and the trail as internal records. Use redacted identifiers and aliases. The command replays existing risk events in UTC. Optional --baseline and --exceptions use the assessment contracts. The business review is advisory. Its exit status indicates report generation, so keep the original CI and release checks.

### Registers and scores

Start with the [example](../assets/risk/business.json) and [schema](../schemas/business.schema.json). Match project, environment and revision. Register service assets, their owners and optional vendors. Assign each asset an impact from 1 (minor disruption) through 5 (critical service loss). Rate vendor criticality on the same scale. Provide exactly one treatment for every risk record, including closed records. Use unique IDs within each register. Link at least one asset, one accountable risk owner and one budget per treatment. Limit expanded asset and vendor links to 20,000 and the report to 4 MiB.

- The weight is the highest linked asset impact or vendor criticality. Multiple assets never multiply the treatment cost.
- Rate severity and residual exposure from Informational (1) through Low, Medium and High to Critical (5). The inherent score uses severity and the residual score uses the recorded residual rating. Both equal four times weight times rating, plus ten once for an existing, regressed or reopened finding, capped at 100. These are prioritization points, independent of the existing control score.
- A residual score at or below appetite is within appetite. Above appetite requires owner review. Above tolerance requires escalation, even for accepted risk. Thresholds range from 0 to 100. Choose them with the business owner.
- Select MITIGATE, AVOID, TRANSFER or ACCEPT. Selecting ACCEPT requests an owner decision. Only an active RISK_ACCEPTED event from the designated risk owner documents acceptance. The actor, event risk owner and treatment risk owner must match, along with the residual rating. Verify identity and authority separately. Keep the ticket, compensation, revision and expiry in the risk event. Expiry or revision changes reopen exceptions under the existing workflow. Superseded decisions remain visible. No proposal alters the source history or authorizes spending.

### Capacity and prioritization

Use one currency code per review and integer minor units for all amounts. Provide each budget owner, total limit, prior spending and remaining hours. Enter outstanding treatment costs and remaining effort_hours. Sort by descending residual score, then inherent score, then ascending finding ID. Each budget reserves a whole treatment only when both money and hours fit. An unfunded item leaves capacity available for smaller items. This is a priority queue without partial funding or automatic transfers. Closed findings and active false positives are excluded. Accepted risks retain outstanding costs. Shortfall measures total demand beyond capacity and includes prior overspending.

In the example, BACKUP.03 scores 60 from an impact of 5 and a residual rating of 3. That equals tolerance and exceeds appetite. The recovery budget has EUR 750 available after spending. The EUR 900 treatment needs another EUR 150 even though eight hours fit. The gate remains BLOCK.

## Score reliability

See [score interpretation](../docs/scoring.md) for mandatory gaps, confidence, coverage and release holds. Review original snapshots separately from regenerated reports.
