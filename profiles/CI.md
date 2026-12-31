# GitHub and CI/CD

Suggested evidence — Branch protection policy, workflow report and release manifest.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| CI.01 | Protected branches require approved reviews | Branch protection export and merge records |
| CI.02 | Workflow permissions follow least privilege | Workflow token scopes and job requirements |
| CI.03 | External actions use approved sources and pinned revisions | Action sources and immutable revision list |
| CI.04 | Untrusted changes receive no production secrets | Fork job secret access policy |
| CI.05 | Logs and artifacts are redacted and have retention limits | Redacted job samples and expiry settings |
| CI.06 | Distribution packages contain only intended files. Match final compiled outputs to the approved manifest and digests. Strip unnecessary HTML, CSS and JavaScript comments including internal notes while retaining mandatory license and copyright notices. | Package file list and release manifest plus final artifact hashes, file diff and sanitized comment review. |
| CI.07 | The release pipeline requires a dependency check on the shipped revision and retains its result for every release | Mandatory check configuration and release run linked to artifact revision |
| CI.08 | Every production deployment records approval by an authorized role before execution | Deployment approval record and authorized role list |
| CI.09 | Private runners are isolated from production | Runner access boundaries and production grants |
| CI.10 | Rollback has an owner and verification evidence | Rollback drill record and assigned owner |
| CI.11 | Review policy comes from a trusted source independent of the proposed change | Policy source revision and branch permissions |
