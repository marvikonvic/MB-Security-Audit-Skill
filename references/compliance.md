# COMPLIANCE · 1.3.0

## What the matrix measures

MB links local records to selected identifiers from nine sources. Mappings indicate relevant evidence. Control owners assess applicability and adequacy. Results provide neither certification nor legal advice or a percentage for an entire standard. Use the planned edition and approved source copy. Never transfer conclusions across editions based on similar IDs alone.

## Scope

| Key | Source | Items | Interpretation |
|---|---|---:|---|
| ASVS | [OWASP ASVS 5.0.0](https://github.com/OWASP/ASVS/releases/tag/v5.0.0_release) | 66 | Selected requirements. L1, L2 and L3 refer to individual references and cannot establish an application level. |
| TOP10 | [OWASP Top 10 2025](https://top10.owasp.org/2025/) | 10 | All ten risk categories |
| API10 | [OWASP API Security Top 10 2023](https://owasp.org/API-Security/editions/2023/en/0x11-t10/) | 10 | All ten API categories |
| CWE | [MITRE CWE 4.17](https://cwe.mitre.org/data/archive/) | 18 | Selected classifications. A label alone cannot confirm a weakness. |
| CIS | [CIS Docker Benchmark](https://www.cisecurity.org/benchmark/docker) [1.6.0](https://github.com/docker/docker-bench-security/tree/154869da6418089decf7e1ab0cfca0e1cdfc5c49) | 7 | Docker only. Compare with the approved profile and benchmark edition. |
| PCI | [PCI DSS 4.0.1](https://www.pcisecuritystandards.org/document_library/) | 8 | Software, payment and access selections. Confirm the cardholder data environment scope. |
| GDPR | [EU Regulation 2016/679](https://eur-lex.europa.eu/eli/reg/2016/679/oj/eng) | 13 | Selected articles and paragraphs. The controller determines applicable obligations. |
| ISO27001 | [ISO/IEC 27001:2022](https://www.iso.org/standard/27001) | 14 | Selected Annex A controls. Compare with the organization's statement of applicability and licensed edition. |
| NIST | [NIST CSF 2.0](https://doi.org/10.6028/NIST.CSWP.29) | 11 | Selected framework outcomes |

The [crosswalk](../standards/crosswalk.json) has 157 references and 355 mappings covering 220 of 305 local controls across 41 profiles. The remaining 85 have no assigned reference. Cross-platform links do not make every platform mandatory. Resolve actual scope for each OUT_OF_SCOPE or REVIEW item. Topic titles are short local descriptions. MB maintains the relevance judgments. Assume no review beyond the stated scope. Verify CIS and ISO content against the organization's own copies before formal reporting.

## Preparation

From the package root choose one key, comma-separated keys or ALL. Repeat --reference for additional approved identifiers. These enter as UNMAPPED. The program does not check whether an ID exists in an external edition. Include all relevant identifiers from your register, especially for formal reviews.

```sh
python scripts/plan.py --project store --env staging --revision v3 --scope "Access and privacy" --profiles AUTH PRIV BACKUP --mode COMPLIANCE --standard GDPR,NIST --reference "GDPR:15(1)" --required AUTH.15 --max-age-days 90 --out ../mb-plan-13
python scripts/report.py --plan ../mb-plan-13/plan.json --input ../mb-plan-13/input.json --out ../mb-result-13
```

Before the second command enter redacted evidence references, observed_on dates and statuses. Keep automatically assigned standard values intact. Apply the approved evidence age threshold. Set stop to NONE once complete. An unfinished example stays INTERRUPTED and blocks passage. Upgrading a manual plan requires a new approved plan.

## Outputs and decisions

- COMPLIANCE.md and sections in FINAL-REPORT.md and report.html show source, edition, item, level where applicable, local IDs, evidence and exception decisions.
- compliance.json and the compliance field of final.json share the [same structure](../schemas/compliance.schema.json). The controls section lists each selected ID's name, category, required flag, environment, suggested severity, evidence type and description, age limit and source tags.
- [Local policy](../standards/policy.json) suggests severity and evidence type by profile. The approved plan sets required status and age limits. Null means no threshold. Reviewers determine actual severity. These values do not represent publisher requirements.
- One local record can support multiple items. Base coverage and CI count each control once. ALLOW applies to the plan even with out-of-plan items. Review those before any compliance decision.

| Reference status | Meaning |
|---|---|
| UNMAPPED | No local control assigned. Request an owner decision. |
| OUT_OF_SCOPE | Mappings exist but no linked controls are selected. |
| FINDING | At least one linked control has an open FAIL. |
| EXCEPTION | A valid exemption covers FAIL and there is no other open FAIL. |
| NOT_APPLICABLE | All linked controls are planned and justified as N/A. |
| REVIEW | Partial mapping, mixed statuses, unverified evidence or WARN. |
| EVIDENCED | All locally linked controls pass. Other source conditions may still be unverified. |

The missing list retains unselected local IDs even if another control produced FINDING or EXCEPTION. Conversely, unmapped_controls lists local controls without links to the chosen sources.
