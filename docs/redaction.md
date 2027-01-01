# Report redaction and client exports

Run from the installed root with a new destination for each command. These examples use synthetic records.

```sh
python mb-audit report --plan assets/plan.json --input assets/input.json --reviewer QA --redaction strict --out private-review
python mb-audit export --manifest assets/portfolio/manifest.json --client Atlas --reviewer QA --redaction client --out atlas-review
```

| Level | Behavior |
| --- | --- |
| standard | Default on private reports. Mask recognized keys, credentials, OAuth and session values, connection strings, PEM private keys, email addresses, phone numbers, labeled user identifiers and home directory names. |
| strict | Also mask owner and reviewer fields, private network addresses and common internal hostnames. |
| client | Use strict masks. Portfolio output requires CLIENT_REPORT with one selected client. This mode always applies client protection even when a weaker setting is requested. |

Assessment commands (report, compliance and release-review) produce private records at every level. Only export or portfolio with CLIENT_REPORT builds a client projection. Keep original approvals, complete evidence, input files, caches, internal distribution folders and trail.json private. Redaction happens after assessment. Do not use a masked record as a replacement for original evidence. Previous files remain unchanged.

Client reports include control IDs, status, severity, history, coverage, CI outcome, decisions and release recommendation when available. Read input.limits in the corresponding private revision before interpreting the results. Supply a reviewed description of limitations separately when sharing. The register retains missing or unverified controls. JUnit and SARIF are partial machine views. Use report.json for the complete client projection.

The export path checks one client, matched references and columns, processed logo bytes and unchanged content before rendering. It checks the nine staged files, JSON equality, visible sheets and Office relationships before publication. The in-process comparison detects accidental edits and confers no human approval. Synthetic tests inspect PDF text and metadata, document and workbook XML, dashboard payloads and other outputs.

Review the selected tenant, labels, version history, filenames, logos and final documents manually. Avoid sensitive free text. Masks can remove a whole line or miss unfamiliar formats, custom internal domains and text visible in pixels. Logo processing removes metadata without OCR. Use neutral output paths and keep shell history private. Export stays local.
