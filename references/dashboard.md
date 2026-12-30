# Offline HTML dashboard · 1.4.0

Open report.html in a modern browser with JavaScript enabled. Styles, code and redacted data are embedded. The page uses no CDN, network calls or localStorage. Without JavaScript use FINAL-REPORT.md. Download the [synthetic example](../docs/examples/dashboard.html) and open it locally.

## Generation

```sh
python scripts/report.py --plan assets/plan.json --input assets/input.json --out ../mb-demo-14 --dashboard-language sr-Latn --theme light --organization "Example"
```

The dashboard starts in English with the light theme. Set --dashboard-language sr-Latn or --theme dark independently of the Markdown language. Both settings can change in the open page. The UI supports Serbian and English. Control names, evidence and technical labels retain their original language. Organization names may contain up to 100 characters. Optional --logo accepts a local PNG or JPEG up to 512 KiB. Image metadata is embedded, so use a sanitized logo intended for sharing.

## History

```sh
python scripts/report.py --plan ../current/plan.json --input ../current/input.json --baseline ../v2/baseline.json --history ../v1/final.json --history ../v2/final.json --exceptions ../current/exceptions.json --out ../review-14
```

- Repeat --history from oldest to newest for complete or partial earlier reviews of the same project and environment with unique revisions. Verify dates, authenticity and content first. The dashboard adds the current release automatically and imports only aggregates from previous reports, excluding evidence text.
- The selector compares FAIL and WARN counts and coverage against the current release. The line chart shows FAIL counts per release. A table below the register provides the same data to screen readers. Different ID sets trigger a note. Compare business criteria too, as identical IDs can have different contexts.
- --baseline supplies the approved decision baseline and requires a matching base_ref. History leaves the baseline and CI unchanged. Without history, the dashboard compares open baseline records when available.
- Charts cover the entire plan. Severity includes FAIL and WARN rows, including exceptions. Linked rows count individually. Components use the component field or ID prefix. Coverage excludes N/A.

## Working with findings

Choose all controls, findings, accepted risks or remediation. Search, combine filters, sort via headers and open IDs for evidence. Reset restores all rows on that tab. Deadlines are relative to run_date with a separate view for the next 14 days. Accepted risks use approval expiry. Remediation dates are inclusive. Approval expiry dates are exclusive. Use YYYY-MM-DD.

Draft owners, dates and remediation stages remain in memory until reload. Export CSV to retain them. Editing cannot authorize, close findings or change CI. Accepted and refuted findings stay out of the remediation plan. Use a new RETEST with evidence for closure.

## Export and privacy

- UTF-8 CSV with BOM includes filtered rows in displayed order and draft changes. Formula-like fields receive a leading apostrophe. IDs, statuses and some columns remain standardized for processing.
- For PDF select a tab and filters, expand details and sections, choose Print / PDF and Save as PDF. Use A4 landscape and disable browser headers to avoid printing the local path. Check print preview before sharing because browser layouts vary.
- Hidden rows remain in the report. Filters cannot redact data. Inspect each export and keep real secrets out of drafts. Automated accessibility checks cover only part of a manual screen reader review.

## Logo handling in 2.0.2

The generator embeds a local PNG or JPEG directly in the image element after checking its size and signature. Report data cannot set an image URL. Use trusted images only. Regenerate older standalone HTML files from their original records to update embedded scripts. Do not copy an old script into a new report.

## Score reliability

See [score interpretation](../docs/scoring.md) for mandatory gaps, confidence, coverage and release holds. Review original snapshots separately from regenerated reports.
