# cPanel

**Control owner** — Hosting administrator

**Applicability** — Managed or shared hosting. Separate provider system controls from account settings.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| CPANEL.01 | Provider and customer responsibilities are distinct. Assign every operational duty and escalation path. | Contract and escalation contact with dated outcomes for provider incident and customer configuration request |
| CPANEL.02 | Additional domains have approved document roots. Resolve aliases to the approved account directory. | Account domain map with dated outcomes for addon domain and primary domain |
| CPANEL.03 | Delegated panel access has an expiry and owner. Check active delegates against owner and expiry records. | Redacted team records with dated outcomes for current and expired team assignments |
| CPANEL.04 | Effective PHP profiles match each application's requirements. Compare resolved interpreter and modules for each domain. | MultiPHP settings excerpt with dated outcomes for primary domain and inherited subdomain |
| CPANEL.05 | Scheduled tasks target the active application version. Resolve scheduled commands to the approved release and interpreter. | Account cron register with dated outcomes for scheduled execution after rollout and rollback |
| CPANEL.06 | Automatic email forwarding uses approved destinations. Resolve chained forwards through their final recipients. | Forwarding rule register with dated outcomes for direct recipient and chained destination |
| CPANEL.07 | Space and file quotas have thresholds and owners. Monitor both bytes and inode usage with alert ownership. | Capacity alert confirmation with dated outcomes for byte threshold and inode threshold |
