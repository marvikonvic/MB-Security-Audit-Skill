# Hyvä

Suggested evidence — Theme documentation, release manifest and compatibility confirmation.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| HYVA.01 | Each active theme, parent and compatibility module is recorded with its deployed version and store assignment | Resolved theme inheritance and package versions by store view |
| HYVA.02 | After logout or account switch all displayed private sections reflect only the active identity | Paired section refresh traces and redacted rendered states by identity |
| HYVA.03 | Each dynamic Alpine binding renders data in its intended context with context-specific text or attribute encoding or reviewed HTML sanitization | Binding inventory with source classification and rendered examples |
| HYVA.04 | Each deployed theme and checkout pairing has separate successful CSP results under its intended policy | Storefront and checkout policy dispositions linked to component execution |
