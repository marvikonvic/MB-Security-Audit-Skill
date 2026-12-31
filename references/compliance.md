# COMPLIANCE · 3.1.6

## What the matrix measures

MB links local records to selected identifiers from 36 sources. Mappings indicate relevant evidence. Control owners assess applicability and adequacy. Results provide neither certification nor legal advice or a percentage for an entire standard. Use the planned edition and approved source copy. Never transfer conclusions across editions based on similar IDs alone.

## Mapping trace

The [review register](../standards/mapping-review.json) reconciles the local [crosswalk](../standards/crosswalk.json) with control editions. It contains 36 sources, 238 selected references and 546 distinct reference-to-control relationships. There are 313 mapped controls and 142 without a selected link. Nine references have no mapped control. This review concerns the supplied catalog and cited editions. It does not verify the full source texts, legal applicability or current regulatory status.

~~~sh
python mb-audit plan --reviewer QA --project demo --env staging --revision r1 --scope delivery --profiles GHA SUPPLY --mode COMPLIANCE --standard SSDF,SLSA --out ../trace-plan
python mb-audit compliance --reviewer QA --plan ../trace-plan/plan.json --input ../trace-plan/input.json --out ../trace-report
~~~

Read COMPLIANCE.md for scoped evidence and gaps. In compliance.json join frameworks by key and item ID to trace.scopes, then use the linked ID in trace.controls for the edition, criterion digest, applicability and required proof. Source edition and URL are in frameworks. The review date and register digest apply to every link. The register uses English editorial notes. MB- identifiers are local themes.

| Classification | Action |
|---|---|
| SUPPORTING | Confirm scope and obtain the specified proof. The relationship covers only the stated aspect. |
| CONTEXT_ONLY | Obtain direct evidence. A contextual link alone cannot produce EVIDENCED. |
| NO_MAPPING | Supply independent evidence or commission a mapping review. Owner additions stay unmapped. |
| OUTSIDE_PLAN or PARTIAL_SCOPE | Review missing control IDs before interpreting the result. |
| FINDING, REVIEW or EXCEPTION | Inspect the evidence or decision record. A recorded exception does not establish conformity. |

Twelve links supply context only. For example, GHA.07 records authorization for fork runs. For [SSDF PS.2](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-218.pdf), inspect release integrity information available to recipients separately. No matrix state, including EVIDENCED or NOT_APPLICABLE, confers certification.

Keep the independent anchor and baseline.json. Its mapping snapshot records the selected editions and fingerprints of reference membership and link roles. trace.comparison separates SOURCE_EDITION_CHANGED, MAPPING_CHANGED and selection changes from project findings and changed control criteria. Wording alone does not change link identity. NO_MAPPING_BASELINE means the prior selection is unknown. A mapping version change can occur without a source edition change.

The [archived crosswalk](../standards/crosswalk-2.5.0.json) retains the previous local topics and links. Older mapping versions use their released framework subsets. Keep the original report for historical evidence and exact control wording. For a future mapping release, preserve the previous book and receipts, reconcile source and control versions, update reviewed digests after review and rerun the [mapping tests](../scripts/test_mapping_trace.py). Never infer coverage of requirements outside this selection.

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
| SAMM | [OWASP SAMM 2.0](https://owaspsamm.org/model/) | 3 | software assurance maturity |
| MASVS | [OWASP MASVS 2.1.0](https://mas.owasp.org/MASVS/) | 3 | mobile clients with device evidence |
| LLM10 | [OWASP Top 10 for LLM Applications 2025](https://genai.owasp.org/llm-top-10/) | 3 | model features |
| SSDF | [NIST SP 800-218 1.1](https://csrc.nist.gov/pubs/sp/800/218/final) | 3 | software producers |
| SP80053 | [NIST SP 800-53 Rev. 5 release 5.2.0](https://csrc.nist.gov/News/2025/nist-releases-revision-to-sp-800-53-controls) | 3 | tailored information system controls |
| SOC2 | [AICPA Trust Services Criteria 2017 with 2022 revised points of focus](https://www.aicpa-cima.com/resources/article/2017-trust-services-criteria-with-revised-points-of-focus-2022) | 3 | service organizations within attestation scope |
| ISO27002 | [ISO/IEC 27002 2022](https://www.iso.org/standard/75652.html) | 3 | information security control guidance |
| ISO27701 | [ISO/IEC 27701 2025](https://www.iso.org/standard/27701) | 3 | PII controllers and processors |
| ISO22301 | [ISO 22301 2019 + Amd 1:2024](https://www.iso.org/standard/88412.html) | 3 | continuity management |
| CISCONTROLS | [CIS Critical Security Controls 8.1](https://www.cisecurity.org/controls/v8-1) | 3 | enterprise safeguards by implementation group |
| NIS2 | [Directive (EU) 2022/2555 2022/2555](https://eur-lex.europa.eu/eli/dir/2022/2555/oj/eng) | 3 | covered entities under applicable national law |
| DORA | [Regulation (EU) 2022/2554 2022/2554](https://eur-lex.europa.eu/eli/reg/2022/2554/oj/eng) | 3 | in-scope financial entities with proportionality review |
| ISO27017 | [ISO/IEC 27017 2015](https://www.iso.org/standard/43757.html) | 3 | Local topics for cloud |
| ISO27018 | [ISO/IEC 27018 2025](https://www.iso.org/standard/27018) | 3 | Local topics for cloud privacy |
| ISO27005 | [ISO/IEC 27005 2022](https://www.iso.org/standard/80585.html) | 3 | Local topics for risk |
| ISO27035 | [ISO/IEC 27035-1 2023](https://www.iso.org/standard/78973.html) | 3 | Local topics for incidents |
| ISO42001 | [ISO/IEC 42001 2023](https://www.iso.org/standard/42001) | 3 | Local topics for AI governance |
| ISO23894 | [ISO/IEC 23894 2023](https://www.iso.org/standard/77304.html) | 3 | Local topics for AI risk |
| NISTPF | [NIST Privacy Framework 1.0](https://www.nist.gov/privacy-framework/privacy-framework) | 3 | privacy |
| AIRMF | [NIST AI RMF 1.0](https://www.nist.gov/itl/ai-risk-management-framework/nist-ai-rmf-playbook) | 3 | AI risk |
| SP800171 | [NIST SP 800-171 Rev.3](https://csrc.nist.gov/pubs/sp/800/171/r3/final) | 3 | CUI |
| CSACCM | [CSA Cloud Controls Matrix 4.1](https://cloudsecurityalliance.org/artifacts/cloud-controls-matrix-v4-1) | 3 | Local topics for cloud |
| SLSA | [SLSA 1.2](https://slsa.dev/spec/v1.2/) | 3 | Local topics for supply chain |
| SCORECARD | [OpenSSF Scorecard 5.7.0](https://github.com/ossf/scorecard/blob/v5.7.0/docs/checks.md) | 3 | supply chain |
| CRA | [EU Cyber Resilience Act 2024/2847](https://eur-lex.europa.eu/eli/reg/2024/2847/oj) | 3 | legislation |
| AIACT | [EU AI Act 2024/1689](https://eur-lex.europa.eu/eli/reg/2024/1689/oj) | 3 | legislation |
| ZZPL | [Serbian Law on Personal Data Protection 87/2018](https://poverenik.rs/zastita-podataka-o-licnosti/) | 3 | legislation |

The [crosswalk](../standards/crosswalk.json) has 238 references and 546 mappings covering 313 of 455 local controls across 61 profiles. The remaining 142 have no assigned reference. Cross-platform links do not make every platform mandatory. Resolve actual scope for each OUT_OF_SCOPE or REVIEW item. Topic titles are short local descriptions. MB maintains the relevance judgments. Assume no review beyond the stated scope. Verify CIS and ISO content against the organization's own copies before formal reporting.

## Source and use limits for the 2.0 additions

The register uses identifiers, source links and original local topics. Each new framework has three selected references. Unlisted requirements remain unassessed. Import additional identifiers with --reference to show explicit UNMAPPED results. Never infer device verification from server-only evidence, a maturity level from a practice mapping, or a legal conclusion from a technical check. For NIS2 also review national transposition, entity status and deadlines. For DORA verify entity scope and applicable technical standards.

- [SAMM](https://github.com/OWASP/samm), [MASVS](https://mas.owasp.org/MASVS/02-Frontispiece/) and [GenAI](https://genai.owasp.org/project-governance/) publish CC BY-SA terms. Credit the project and review share-alike obligations before adapting source materials.
- [NIST publications](https://www.nist.gov/nist-research-library/library-faqs) may contain third-party material. Preserve credits and check notices for each publication.
- Keep [ISO](https://www.iso.org/copyright.html) and [AICPA](https://www.aicpa-cima.com/resources/article/terms-of-service) text in authorized copies. The local references do not grant redistribution rights.
- [CIS terms](https://cas8.docs.cisecurity.org/en/latest/source/terms-of-use/) restrict commercial use and derivatives of covered content. Check the exact downloaded v8.1 terms and obtain permissions before reuse. No CIS text or assessment specification is shipped here.
- Consult the [EUR-Lex reuse notice](https://eur-lex.europa.eu/content/legal-notice/legal-notice.html?locale=en) for attribution and exclusions. Refer to the official consolidated texts at assessment time.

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

## Edition and source boundaries

An ALL plan retains its original set of nine sources for 1.3.0 or 21 for 2.0.0. Versions 2.5.0, 3.1.5 and 3.1.6 select 36 sources. The 3.1.6 review updates criterion bindings without changing the 546 relationships. The [3.1.5 record](../standards/mapping-review-3.1.5.json) preserves earlier evidence requirements. Regenerate a new plan and review the evidence to adopt newer mappings. The [gap review](../standards/gap-review.json) records each of the 194 previously unlinked controls. A list contains newly selected links. An empty list preserves a gap where the selected topics lack a specific connection. These are local evidence judgments.

The table links each edition to its publisher. MB- identifiers describe original local topics for ISO, CSA and SLSA. They do not identify official clauses or assurance levels. The package contains no ISO text, CSA questionnaire or standards copies. Consult [ISO copyright guidance](https://www.iso.org/copyright.html) and [CSA licensing](https://cloudsecurityalliance.org/research/cloud-controls-matrix) before integrating source material. The OpenSSF names identify checks from the linked version. No external score is calculated. Use NIST publications for the specified editions and review their third-party notices. EU regulation links identify the selected legal instruments. Verify amendments, applicable dates, entity roles and jurisdiction separately.

See [privacy registers](privacy.md) to track processing, ROPA and DPIA evidence alongside a scoped compliance assessment.
