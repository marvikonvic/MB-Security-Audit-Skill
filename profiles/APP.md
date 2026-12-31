# PHP and application security

Suggested evidence — Development standards, implementation records and approved regression test results.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| APP.01 | Queries use bound parameters and approved identifiers | Query binding samples and identifier allowlist |
| APP.02 | Output encoding matches the rendering context | Template sink and encoding matrix |
| APP.03 | Cross-origin response origins and credential flags match the approved list for each route | Route origin and credentials matrix |
| APP.04 | Invalid input returns the contract error code such as 400 or 422 without persisting the rejected change. Validate request types, ranges and structure against the active schema before side effects. | Contract and invalid input test results plus schema revision and accepted and rejected payload outcomes with unchanged state on rejection. |
| APP.05 | Dynamic execution accepts only code from approved immutable sources | Execution source allowlist and change approvals |
| APP.06 | Upload policies cover type, size, naming and isolated storage | Upload limits and isolated path settings |
| APP.07 | Client bundles contain only public configuration. Allowlist exposed environment keys and production destinations. Exclude localhost, test and staging URLs from shipped configuration. | Build manifest and public variable list plus public key names and final endpoint origins compared with the release allowlist. |
| APP.08 | File access is restricted to permitted locations | Resolved path checks and permitted roots |
| APP.09 | External scripts use SRI or a documented integrity control | Script inventory and integrity attributes |
| APP.10 | URLs and analytics exclude persistent secrets | Redacted URL and analytics field samples |
| APP.11 | Production errors are redacted | Production error response samples |
| APP.12 | WebSocket operations verify origin, identity and permissions | Handshake and action permission tests |
| APP.13 | An approved policy limits outbound network access | Egress rules and destination register |
| APP.14 | Logs follow data minimization and redaction rules | Log field inventory and masking samples |
| APP.15 | API fields match the role and response purpose. Return only authorized response fields including nested data, exports and error details. | Role to response field matrix plus role-specific response projections against the approved field list. |
| APP.16 | System operations have a fixed permitted purpose | Operation allowlist and parameter contract |
| APP.17 | Serialized data uses approved formats and schemas | Deserializer settings and schema versions |
| APP.18 | XML parsers disable external resources or restrict them to an approved local list | Parser settings and external resource allowlist |
| APP.19 | Redirect destinations belong to an approved set | Redirect allowlist and rejection tests |
| APP.20 | Loaded code matches the approved publisher and revision | Component provenance and loader configuration |
| APP.21 | Shared caches isolate private content | Cache keys and private response tests |
| APP.22 | Writes are limited to permitted fields. Enforce server-side write allowlists on nested and bulk updates. | Write schema and rejected field test plus before and after records for approved and restricted field changes. |
| APP.23 | Integrations authenticate webhook events. Verify sender identity and freshness before processing events and reject replayed deliveries. | Sender authentication records by integration plus accepted, stale and duplicate event records with sender verification. |
| APP.24 | Repeat delivery does not duplicate a business operation | Replay test and transaction count |
| APP.25 | Job queues restrict message types and processing rights | Message schema and queue grants |
| APP.26 | Temporary files have a named owner, owner-limited access and a removal deadline | Temporary path ACL and cleanup schedule |
| APP.27 | Private document downloads respect assigned permissions | Document entitlement and denial records |
| APP.28 | The trusted proxy list matches the architecture | Proxy address register and effective settings |
| APP.29 | Every in-scope store, snapshot, backup and export containing classified sensitive data uses approved encryption at rest and limits key use to authorized identities | Classified storage inventory, encryption state per store and key access grants |
| APP.30 | External services have timeouts, bounded retries and error handling | Timeout settings and retry exhaustion records |
