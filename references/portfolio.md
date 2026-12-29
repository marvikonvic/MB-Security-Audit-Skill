# Multi-project reporting

Start from the [synthetic manifest](../assets/portfolio/manifest.json) and the [schema](../schemas/portfolio.schema.json). Run from the installed root with the pinned Python dependencies. PDF uses PySide6 Essentials in offscreen mode. Install system fonts with Latin and Cyrillic support and the Qt runtime libraries for your OS. Linux needs libGL and libEGL. The report generator does not launch a browser, contact services, run a target or deliver files.

~~~sh
python scripts/portfolio.py --manifest assets/portfolio/manifest.json --mode PORTFOLIO_REVIEW --out ../portfolio
python scripts/portfolio.py --manifest assets/portfolio/manifest.json --mode EXECUTIVE_REPORT --language de --out ../management
python scripts/portfolio.py --manifest assets/portfolio/manifest.json --mode CLIENT_REPORT --client Atlas --language sr-Cyrl --out ../atlas
python scripts/portfolio.py --manifest assets/portfolio/manifest.json --mode PORTFOLIO_REVIEW --client Atlas --type technical --out ../technical
~~~

Select en (CLI default), sr-Latn, sr-Cyrl, de, hr, bs, fr, es, it, pt, nl, pl, cs or ro with --language. The reporting.language policy field accepts the same 14 values for distribution exports. The separate assessment dashboard retains its English and Serbian switch. The same localized template labels appear throughout the portfolio dashboard and reports. Source text, product names, technical identifiers and machine states retain their original wording. Supply approved translated source text where needed.

## Approve the bundle

1. Create a private bundle directory. Use one directory per client ID, matching case exactly. Place approved final.json snapshots there under distinct names. Keep IDs stable and avoid identifying secrets. A snapshot file path is relative to its client directory. Use regular local files up to 4 MiB each. Links, traversal and external references are rejected.
2. Enter project, env, revision and technology for every snapshot. Confirm ownership and content independently, then set approved to true. This is a declaration, not authentication. Use one snapshot per date per client, project and environment. To attach an optional [risk output](risk.md), set risk to the relative risk.json path for the same review. Verify its as_of date before publication.
3. Set the shared brand's company, reviewer, number, classification, watermark, color (#RRGGBB), font (sans or serif) and history (revision, date and author per line). Use only public or recipient-approved shared values. For a private cover, copy the complete brand object into clients.Atlas.brand and replace all fields with approved values. This replaces the shared brand and history only when Atlas is selected explicitly. Its optional logo filename resolves inside Atlas. Multi-client output uses the shared profile exclusively. An optional shared brand logo is a filename beside the manifest. A client's logo is relative to its directory and used only with an explicit client. Both must be PNG or JPEG, at most four million pixels. Images are resized and re-encoded. Check contrast and review visible logo content.
4. Choose a new private output folder. Use CLIENT_REPORT for external review. Check every artifact before sending. The HTML filters are view controls only. Never send an internal portfolio or its manifest to a client.

## Select an audience

| Mode or --type | Scope and interpretation |
|---|---|
| PORTFOLIO_REVIEW | Internal project groups, current registers and shared failing or warning components by exact name within one client |
| EXECUTIVE_REPORT | Business impacts and the existing CI decision, optionally scoped with --client |
| CLIENT_REPORT | Exactly one client, project metadata, scores, counts, control identifiers and statuses. Excludes raw evidence, free-text findings, owners, actions, components and passports |
| technical | Register, evidence, retesting and remediation plan |
| infrastructure | Prioritized operational tasks for infrastructure, recovery, deployment and data controls |
| developer | Fixes, owners, deadlines and SLA states |
| compliance | Coverage of mapped controls and missing IDs per requirement. Supply only COMPLIANCE snapshots. Coverage is not certification |
| release | Manual conditions and the recorded recommendation. Supply only RELEASE_REVIEW snapshots |
| evidence | Current IDs, statuses and evidence references |
| gaps | Controls outside PASS, FAIL, WARN and N/A, with available evidence and owner |
| remediation | FAIL and WARN fixes, severity, owner and due date |
| retest | FAIL and WARN retest instructions and owner |
| owners | Open findings grouped by owner, with unassigned work last |
| deadlines | Open findings ordered by due date, with undated work last and optional recorded SLA |
| components | Open findings by component and severity |
| changes | Current control IDs present in the snapshot change map |
| priority | Critical and High findings with business impact |
| warnings | WARN findings and recommended actions |

For the last 15 types use PORTFOLIO_REVIEW with --client and --type. Create a subset manifest for a specialist review. The latest date determines the current register. Scores use default v1.8 weights even when an attached risk assessment used custom weights. Deltas require matching controls, required IDs, technology and coverage. Treat incomplete scores as provisional. Production and staging are paired by project using the literal environment names production and staging. Confirm revision and scope before comparing. A dash denotes unavailable data. Overdue counts come from the supplied risk snapshot, never from a live clock.

For example, run the following from the installation directory.

```sh
python mb-audit portfolio --reviewer QA --manifest assets/portfolio/manifest.json --mode PORTFOLIO_REVIEW --client Atlas --type deadlines --language fr --out ../atlas-deadlines
```

The ten specialist views from evidence through warnings keep project-wide history, severity counts and environment comparisons for context. The detail table, JSON control list, JUnit cases and SARIF candidates use the selected subset. A matching risk file supplies task owner, due date and SLA where available. An empty result makes no assurance claim. Always consult the original assessment gate.

## Outputs

Open report.html offline. Filter by client, technology and environment. PDF is the print master with cover, watermark, page numbers and space for manual signature. DOCX contains editable tables and a classification footer. The XLSX workbook groups tables by topic, including a remediation sheet for technical, infrastructure and developer reports. CSV contains successive labeled tables. JSON, Markdown, SARIF 2.1.0 and JUnit XML use the same scope. JUnit maps FAIL and WARN to failures, PASS to success and other states to skipped. SARIF includes FAIL and WARN. These exports describe current controls and do not replace the original CI gate or authorize release.

## Accessibility and review

Use Tab to focus filters and scrollable tables, then use arrow keys to navigate wide content. HTML exposes named tables, column headers, text scores and empty results. A dark fallback replaces colors with less than 4.5 to 1 contrast against white for branded headings and spreadsheet headers. PDF and DOCX repeat column headers across pages. DOCX records the report language. CSV and machine files carry data without a visual cover.

Review the rendered text, fonts, logo meaning and page breaks for the intended audience. The automated mobile and axe checks cover HTML. PDF is a print copy without a PDF/UA claim. Include HTML for keyboard and assistive technology users.

## Magento Extension Release Passport

For each current RELEASE_REVIEW snapshot, add extensions as in the sample. Each module needs the reviewed release revision, Magento and PHP support ranges, and nine check records. Record PASS, FAIL, PENDING or N/A with an approved evidence reference or a gap record for each. The fields cover code quality, Marketplace criteria, dependencies, security, documentation, package integrity, Hyvä, upgrade and rollback. Verify references against the same artifact. The generator does not inspect binaries or validate the factual accuracy of references.

Portfolio, technical and release bundles include a numbered PDF per extension. Each shows the [release recommendation](release-review.md). Review discrepancies and pending checks manually before sign-off. No check changes the original decision.
