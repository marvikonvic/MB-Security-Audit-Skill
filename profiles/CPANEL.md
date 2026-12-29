# cPanel

**Control owner** — Hosting administrator

**Applicability** — Managed or shared hosting. Separate provider system controls from account settings.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| CPANEL.01 | Provider and customer responsibilities are distinct | Contract and escalation contact |
| CPANEL.02 | Additional domains have approved document roots | Account domain map |
| CPANEL.03 | Delegated panel access has an expiry and owner | Redacted team records |
| CPANEL.04 | Effective PHP profiles match each application's requirements | MultiPHP settings excerpt |
| CPANEL.05 | Scheduled tasks target the active application version | Account cron register |
| CPANEL.06 | Automatic email forwarding uses approved destinations | Forwarding rule register |
| CPANEL.07 | Space and file quotas have thresholds and owners | Capacity alert confirmation |
