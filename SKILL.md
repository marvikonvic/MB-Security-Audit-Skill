---
name: mb-security-audit
description: "MB Security Audit. Use for requested defensive security control assessments, compliance evidence, threat model documentation, release or PR policy review, retesting and baseline reports for Magento 2, Hyvä, WordPress, WooCommerce, Laravel, Symfony, Laminas, PHP, Adobe Commerce, ERP, SaaS, payments, REST, GraphQL, AI applications and infrastructure. Use supplied records and approved local evidence. Excludes penetration testing, vulnerability hunting and ordinary development."
---
# MB Security Audit · 1.6.0

Respond in the user's language. Repository templates are in English. Generated narrative reports default to Serbian in Latin script.

1. Clarify only missing information that affects scope. Record the project, environment, version, module, evidence owner and objective. A URL is an identifier and is optional for local packages. Follow the [operating rules](references/safety.md).
2. For SELF_TEST run only scripts/self_test.py from a trusted installation in a prepared environment, report the actual result and stop. Otherwise check [upgrade notes](references/upgrade.md) and choose one of the twelve [modes](references/workflows.md). GUIDANCE produces no files. THREAT_MODEL uses the [template](templates/THREAT-MODEL.md). REPORT_ONLY uses existing results. For reports from other tools follow the [import contracts](references/integrations.md) and use scripts/integrations.py. Show disagreements separately.
3. For RELEASE_REVIEW follow the [release procedure](references/release-review.md). Present the recommendation separately from the CI gate. Never approve or publish a release. For COMPLIANCE read the [mapping rules](references/compliance.md) first. State exact scope and uncovered references. For other assessment modes record the plan first. Select applicable profiles, required controls and evidence from the [catalog](references/catalog.md). Reserve a row for every in-scope ID even when evidence is missing. Freeze the plan before assessment and explain profile exclusions.
4. Use only authorized, existing evidence of control implementation, such as approved policies, redacted configuration excerpts, change records and existing test results. Do not run scanners, projects, network checks or active tests. Do not hunt for vulnerabilities or reproduce attacks. Request missing evidence from the responsible person.
5. Apply the [assessment rules](references/decisions.md). Distinguish code from installed state, local from independent verification and production from staging. Review claims spanning teams. Never accept exceptions on the owner's behalf.
6. Follow the [reporting procedure](references/reporting.md). For offline HTML, draft plans, comparison and export read the [dashboard guide](references/dashboard.md). Use the installed scripts/report.py for automation. State scope, unverified facts, up to three priorities, recommended corrections and verification steps. Report the CI policy result separately. Never publish findings automatically.
7. Include [methodology sources and standard versions](references/sources.md) when relevant. Never describe the report as certification.

Start with the [examples](README.md).
