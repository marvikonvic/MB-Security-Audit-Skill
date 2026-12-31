# Production Build & API Hardening

Prepare a local register from the package root. Supply a new output directory.

```sh
python mb-audit plan --reviewer QA --project shop --env production --revision r12 --scope "web and API" --profiles BUILD API --guidance --out review-r12
```

For a narrower review use `--profiles BUILD.01 API.02`. Each selector opens the full linked control. Inspect `production-scope.json` for the checklist and `control-guidance.json` for decision rules. Keep the approved scope and a redacted result per applicable check. The scope file is a navigation aid. Only canonical IDs belong in evidence, exceptions, required controls and scores.

| Selector | Review | Control IDs |
|---|---|---|
| BUILD.01 | Block public source maps, including inline maps and referenced files | WEB.11 |
| BUILD.02 | Strip development comments from HTML, CSS and JavaScript while preserving required notices | CI.06 |
| BUILD.03 | Remove debug logging, dumps and breakpoints from production builds | WEB.10 |
| BUILD.04 | Exclude development dependencies and tooling from runtime packages | DEP.06 |
| BUILD.05 | Keep credentials out of releases and limit browser configuration to public values | SEC.03 APP.07 |
| BUILD.06 | Remove localhost, test and staging URLs from production configuration | APP.07 |
| BUILD.07 | Remove test fixtures, mock data and usable demo accounts | WEB.11 |
| BUILD.08 | Disable developer modes, toolbars, profilers and diagnostic endpoints | WEB.10 |
| BUILD.09 | Verify the final compiled artifacts against the release manifest | CI.06 |
| BUILD.10 | Exclude private files, backups, internal paths and build metadata from public delivery | WEB.11 WEB.09 |
| API.01 | Require authentication by default and verify service and webhook identities | AUTH.01 APP.23 |
| API.02 | Allow only explicitly documented, justified and independently reviewed public endpoints | AUTH.01 |
| API.03 | Enforce server-side authorization for every operation | REST.03 |
| API.04 | Check tenant isolation, ownership and explicit delegation per object | AUTH.06 |
| API.05 | Authorize readable and writable fields separately | APP.15 APP.22 |
| API.06 | Bound request rates, payloads, pagination and operation cost | AUTH.03 REST.04 GQL.03 |
| API.07 | Validate request and response schemas including errors | APP.04 REST.05 |
| API.08 | Restrict API documentation and interactive development consoles | WEB.10 |
| API.09 | Minimize returned fields for each role and purpose | APP.15 |
| API.10 | Reconcile undocumented, deprecated and retired routes with deployed versions | REST.01 REST.07 |

## Decide once per control

- Both groups together select 20 distinct controls from the existing 455. Adding overlapping profiles preserves the first occurrence. For example, BUILD.03, BUILD.08 and API.08 share WEB.10. Review all applicable clauses before one decision. Record failures individually within that decision. A clean bundle cannot offset an exposed profiler.
- Separate credentials (SEC.03) from public configuration policy (APP.07), public asset contents (WEB.11) from response metadata (WEB.09), and contract shape (REST.05) from field permissions (APP.15). Cite a shared artifact once. Require independent facts for separate findings.
- Inspect only supplied, authorized offline records for the same release. Include package digest, environment, date and observed results. Source settings alone cannot establish the final build or effective access policy. Use the control's incomplete evidence rules when proof is missing. The planner does not modify code, contact endpoints or infer a pass.

## Build evidence

Compare the final HTML, CSS, scripts, package and published asset inventory with the approved release manifest. Check private upload destinations separately. Hidden or unlinked maps may still be served. Private Sentry uploads are acceptable with proof of restricted access and exclusion from public delivery. Review TODO, FIXME and other development notes while preserving mandatory attribution. Keep approved redacted operational logging.

Review effective settings for each relevant stack and worker. Examples include Laravel Telescope, Debugbar and Ignition, Symfony Profiler, Magento developer mode, template hints and profiler, WordPress WP_DEBUG, WP_DEBUG_DISPLAY, debug log exposure and Query Monitor. Include cached assets and edge behavior.

## API evidence

Require authentication by default. Document every public method, path and version with owner, purpose, allowed fields, justification and independent approval. Login, registration, password reset and public catalog operations may qualify individually. A verified service identity or authenticated webhook can operate without browser sign-in.

Compare the deployed route inventory, authorization matrix and sanitized outcomes for anonymous, allowed, denied and cross-tenant cases. Include nested and bulk operations, write projections, schema errors, workload limits and retired routes. Include resolver permissions and aggregate query cost for GraphQL. Add GQL for its full protocol checks. Document why unrelated protocols are outside scope.

## Upgrade

Rebuild the plan for the changed criteria. Review prior evidence and exceptions before reuse. Historical editions remain readable. A mapping revision alone does not indicate a project regression.
