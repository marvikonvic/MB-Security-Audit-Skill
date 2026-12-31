# Web and production

Suggested evidence — Redacted effective policy records for the application and proxies.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| WEB.01 | Each HTTP entry returns 301 or 308 to its approved HTTPS destination and the final HTTPS route serves the intended content | Paired HTTP redirect status, resolved destination and final HTTPS response by hostname |
| WEB.02 | Each served certificate is current, chains to an approved trust anchor, covers the requested name and has renewal evidence, with only TLS 1.2 or later enabled | Dated chain and hostname validation, renewal records and effective protocol policy per listener |
| WEB.03 | Each effective HSTS lifetime meets the approved duration and subdomain coverage follows policy with documented HTTPS readiness for affected descendants | Effective HTTPS headers and dated descendant inventory with readiness decisions |
| WEB.04 | An enforced CSP limits script execution to approved sources or mechanisms and records exceptions separately from report-only policies | Effective script directives, enforcement modes and dated exception decisions by page type |
| WEB.05 | Effective frame-ancestors or X-Frame-Options restrictions allow only approved embedding contexts on every covered view | Embedding policy matrix and effective response directives with permitted and denied frame results |
| WEB.06 | Each covered response carries X-Content-Type-Options nosniff and the declared media type matches the delivered resource | Effective content types and nosniff values across dynamic and cached resource classes |
| WEB.07 | Effective referrer directives and link overrides prevent disclosure of private paths to unauthorized destinations | Document policies and redacted referrer outcomes by source and destination class |
| WEB.08 | The effective Permissions Policy limits each governed feature to approved origins and excludes unauthorized embedded contexts | Feature-to-origin approvals compared with response directives and frame delegation outcomes |
| WEB.09 | Public response headers and error bodies omit internal hostnames and software build versions across edge and origin paths. Exclude absolute internal paths and private build metadata from headers and public errors. | Redacted header and error field samples for normal, cached and failure responses plus edge and origin header and error comparisons by build. |
| WEB.10 | All serving processes disable debug output and return generic public errors without stack traces or internal diagnostic details. Remove console.log, console.debug, debugger, var_dump, print_r, dd, dump and debug logs from shipped paths. Disable developer modes, toolbars, profilers and diagnostic endpoints. Restrict Swagger UI, GraphiQL and API docs to approved audiences. | Effective production flags joined to sanitized application and fallback error samples plus compiled output review, runtime mode and documentation access matrix. |
| WEB.11 | Production excludes usable test accounts and demo data and prevents public access to backups, private metadata and internal source maps. Exclude mock fixtures, .env, .git, internal paths and build details from public assets. Block public standalone .map files, inline data maps and sourceMappingURL delivery. | Account status and deployment inventory matched to published paths and documented access denials plus release inventory, public asset and CDN access records including inline content. |
| WEB.12 | Failed logins and denied privilege attempts produce redacted events and reach the designated alert channel under the approved trigger rules | Paired redacted authentication and authorization events with rule thresholds and receipt times |
