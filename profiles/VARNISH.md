# Varnish

Suggested evidence — Cache policy and content change records.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| VARNISH.01 | Shared pages have a defined privacy classification. Classify response variants before enabling shared storage. | Cacheable route classification with dated outcomes for anonymous page and authenticated variant |
| VARNISH.02 | Cache invalidation and administration have authorized owners. Separate purge authority from general cache configuration rights. | Purge and administration grant list with dated outcomes for authorized purge and denied configuration change |
