# Language settings and migration

Answer the reviewer in their language. Generate reports and open the assessment dashboard in English unless the reviewer or an approved policy selects another language. A conversation in Serbian does not implicitly select Serbian output.

| Output | Default | Selection |
|---|---|---|
| Assessment Markdown, release review and compliance summary | en | --language en or sr-Latn |
| Assessment HTML and its interactive CSV export | en | --dashboard-language en or sr-Latn. Switch in the open page before export or print. |
| Portfolio, client, executive and specialist bundles | en | --language with one of the 13 locales below |
| Internal distribution formats from a policy | en | reporting.language or an explicit assessment --language |
| New plan placeholders and integration review text | en | --language en or sr-Latn on the relevant script |
| Conversation | Reviewer's language | User preference, independent of artifact settings |

Professional export locales are en, sr-Latn, de, hr, bs, fr, es, it, pt, nl, pl, cs and ro. All 18 audiences share this catalog. The interactive assessment dashboard has two languages. The standalone portfolio HTML uses the selected export language. The assessment narrative falls back to English when a professional locale other than sr-Latn is selected.

## Examples

Run from a trusted installation with the pinned dependencies. The first command uses both defaults. The second produces Serbian Latin Markdown and an English dashboard. The third opens the dashboard in Serbian Latin and keeps English Markdown.

```sh
python mb-audit report --reviewer QA --plan assets/plan.json --input assets/input.json --out ../english
python mb-audit report --reviewer QA --plan assets/plan.json --input assets/input.json --language sr-Latn --out ../latin
python scripts/report.py --plan assets/plan.json --input assets/input.json --dashboard-language sr-Latn --out ../latin-dashboard
```

Use both flags to select Serbian Latin for both outputs. Changing the language button in the browser affects the current view only. It does not rewrite files.

## Policy precedence

For report, compliance and release-review, explicit CLI options override the corresponding output preferences for the current run. The existing policy layers are applied in order from defaults and preset through company, project and environment. An omitted dashboard_language starts the dashboard in English independently of language. The policy record retains its original values. The audit trail records run overrides and run-metadata.json records the resolved narrative and dashboard languages. Existing policies without the new field remain valid if their locale is supported.

```yaml
version: 3.1.11
reporting:
  language: sr-Latn
  dashboard_language: en
  formats: [html, pdf, docx, xlsx, csv, md]
```

## Upgrading from earlier releases

- Replace the retired sr-Cyrl selection with sr-Latn for Serbian Latin or en for English. Replace the old dashboard argument --language sr with --dashboard-language sr-Latn. Update saved CLI arguments, reporting policies and job templates before the next run. Unsupported options are rejected.
- Keep archived reports, policy snapshots, evidence and signatures unchanged. Create a new approved policy revision for future runs. A legacy placeholder is still incomplete after an upgrade.
- Generated headings and explanatory text follow the selected language. Original titles, owner names, evidence, release conditions, source descriptions and technical identifiers retain their spelling and script. Serbian text in supplied evidence can therefore appear inside an English report. Review the supplied wording before client delivery.
- Decisions, control IDs, machine statuses and schema keys remain stable. The SDK and pinned reference cases retain their original assessment data. Exporters localize a separate copy. Language selection does not grant approval or change delivery permissions.
