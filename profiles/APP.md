# PHP and application security

Suggested evidence — Development standards, implementation records and approved regression test results. For each criterion, cite a separate reference, version and date or describe the specific gap.

| ID | PASS criterion |
|---|---|
| APP.01 | Queries use bound parameters and approved identifiers |
| APP.02 | Output encoding matches the rendering context |
| APP.03 | CORS rules reflect the intended use of public and private resources |
| APP.04 | Validation follows the contract and returns appropriate errors including 400 or 422 |
| APP.05 | Dynamic execution is limited to trusted code |
| APP.06 | Upload policies cover type, size, naming and isolated storage |
| APP.07 | Client bundles contain only public configuration |
| APP.08 | File access is restricted to permitted locations |
| APP.09 | External scripts use SRI or a documented integrity control |
| APP.10 | URLs and analytics exclude persistent secrets |
| APP.11 | Production errors are redacted |
| APP.12 | WebSocket operations verify origin, identity and permissions |
| APP.13 | An approved policy limits outbound network access |
| APP.14 | Logs follow data minimization and redaction rules |
| APP.15 | API fields match the role and response purpose |
| APP.16 | System operations have a fixed permitted purpose |
| APP.17 | Serialized data uses approved formats and schemas |
| APP.18 | XML processing follows a safe external resource policy |
| APP.19 | Redirect destinations belong to an approved set |
| APP.20 | Code loads from trusted sources |
| APP.21 | Shared caches isolate private content |
| APP.22 | Writes are limited to permitted fields |
| APP.23 | Integrations authenticate webhook events |
| APP.24 | Repeat delivery does not duplicate a business operation |
| APP.25 | Job queues restrict message types and processing rights |
| APP.26 | Temporary files have an owner, safeguards and a removal deadline |
| APP.27 | Private document downloads respect assigned permissions |
| APP.28 | The trusted proxy list matches the architecture |
| APP.29 | Sensitive data has the required protection at rest |
| APP.30 | External services have timeouts, bounded retries and error handling |
