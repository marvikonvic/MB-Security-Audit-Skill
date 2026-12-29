# Cloud & Infrastructure

## Planning

Select individual profiles or INFRA-ALL. Combine with base profiles and M2-ALL as needed. The planner writes infrastructure-scope.json with field names, evidence requests and control IDs. An ID selected more than once has one evidence row. Record coverage of each resource separately. The [profile register](../standards/infrastructure.json) uses 99 existing controls and 60 configuration fields across 20 profiles.

```sh
python mb-audit plan --reviewer QA --project demo --env staging --revision release-2 --scope infrastructure --profiles INFRA-ALL --out ../infra-plan
```

| Key | Area | Expected setting fingerprints | Example evidence |
|---|---|---|---|
| INFRA-AWS | Amazon Web Services | iam_roles, bucket_policy, trail_delivery | IAM role review, S3 policy and CloudTrail destination record |
| INFRA-AZURE | Microsoft Azure | role_assignments, network_groups, vault_access | Entra roles, network security groups and Key Vault grants |
| INFRA-GCP | Google Cloud | service_accounts, org_policy, audit_sinks | Service account bindings, organization constraints and log sinks |
| INFRA-HETZNER | Hetzner Cloud | project_members, firewalls, snapshots | Project membership, firewall assignment and snapshot register |
| INFRA-DIGITALOCEAN | DigitalOcean | team_roles, droplet_rules, volume_backups | Team roles, Droplet firewall associations and volume recovery evidence |
| INFRA-CFZT | Cloudflare Zero Trust | access_policies, device_posture, tunnel_routes | Access policies, device posture decisions and Tunnel routing approvals |
| INFRA-COMPOSE | Docker Compose | image_pins, volume_mounts, network_members | Redacted resolved service image, volume and network definitions |
| INFRA-K8S | Kubernetes | admission_policy, workload_roles, namespace_limits | Admission decisions, role bindings and namespace quotas |
| INFRA-TERRAFORM | Terraform | state_access, provider_lock, plan_approval | Remote state permissions, provider lock digest and approved plan record |
| INFRA-ANSIBLE | Ansible | inventory_groups, vault_policy, role_pins | Inventory groups, vault custody and collection revisions |
| INFRA-GHE | GitHub Enterprise | rulesets, runner_groups, app_grants | Organization rulesets, runner assignments and app permissions |
| INFRA-GITLAB | GitLab | protected_refs, runner_scope, variable_scope | Protected branches, runner assignments and scoped variable metadata |
| INFRA-JENKINS | Jenkins | plugin_locks, agent_labels, credential_scope | Plugin support records, agent isolation and credential bindings |
| INFRA-LINUX | Linux services | unit_overrides, service_users, log_policy | Redacted unit overrides, execution identities and journal retention |
| INFRA-POSTGRES | PostgreSQL | role_grants, hba_rules, wal_archive | Role grants, authentication policy and WAL recovery test |
| INFRA-MONGODB | MongoDB | database_roles, replica_set, transport_policy | Database roles, replica set membership and transport evidence |
| INFRA-CDN | Content delivery networks | cache_rules, origin_policy, purge_roles | Cache exclusions, origin authentication and purge authorization |
| INFRA-DNS | Domain name services | zone_records, dnssec_state, registrar_roles | Zone revision, delegation and registrar role records |
| INFRA-TLS | Certificates | issuer_policy, domain_set, renewal_alerts | Certificate inventory, domain coverage and renewal rehearsal |
| INFRA-STORAGE | Storage policies | public_access, encryption_policy, retention_rules | Visibility approvals, encryption policy and retention decisions |

## Reproduce a review

Use the pinned [synthetic approval](../assets/infrastructure/approval.json) and the six adjacent files. Save the printed TRAIL digest independently. Replace SAVED_DIGEST below with that output anchor.

```sh
python mb-audit infrastructure-review --reviewer QA --bundle assets/infrastructure/approval.json --anchor c6bef68fa4f6df0dd946fef16c09b73b7b79ffc6a5946c63ec732f0707f54491 --out ../infra-review
python mb-audit verify --folder ../infra-review --anchor SAVED_DIGEST
```

Expect REVIEW in infrastructure.json. The log_policy fingerprint changed, the SBOM matches one component, support ends in 24 days and the VEX statement is under investigation. The demo uses historical dates. Use a fresh output path for every run. Normal exit 0 means the report was written. With --ci, REVIEW returns 1 and a date other than today in UTC adds NOT_CURRENT_UTC_DAY. Invalid input or integrity failure returns 3. NO_FLAGS describes the supplied evidence only. No result authorizes deployment or closes an alert.

## Prepare an approved bundle

Use redacted exports from a trusted source. The command reads local files only. It never queries a cloud account, package registry or support service. Keep each JSON file within 4 MiB and the six supporting files together within 16 MiB. Use UTF-8. Hash the exact bytes including line endings with SHA-256 and record lowercase hex digests. Keep the approval digest outside the bundle in a trusted channel. Check approver identity, source signatures and artifact bytes separately. The command checks alias separation and consistency of supplied digests. It cannot authenticate a self-supplied anchor.

1. Prepare baseline.json and current.json using the [inventory schema](../schemas/inventory.schema.json). Match project and environment. Supply the corresponding revision, capture date, selected profile and stable pseudonymous resource ID. Hash only non-secret configuration projections using a consistent canonical representation on both sides. Never include raw credentials, private addresses or reusable hashes of secrets. For each setting use its name and a digest. For each component provide name, version and an exact versioned package URL without qualifiers or subpaths.
2. Supply sbom.json from the current revision. Supported JSON projections are CycloneDX 1.4–1.7 components, including nested components, and SPDX 2.2 or 2.3 packages, optionally under sbom. CycloneDX group/name and version or SPDX name and versionInfo must match inventory values exactly. Include purl or an externalRefs entry with referenceType purl. Missing identifiers flag review even when the name and version resolve uniquely. The limit is 10,000 entries. Only inventory fields are compared. Full specification validation, license classification and dependency graph traversal remain separate.
3. Prepare support.json using the [lifecycle schema](../schemas/lifecycle.schema.json). Use a source alias for a retained vendor record. Provide the exact product, checked date, refresh deadline and first unsupported day. Use null for unknown EOL. Missing or stale records require review. The refresh and EOL boundaries are inclusive, as is the warning threshold.
4. Provide vex.json using the [OpenVEX v0.2.0 context](https://github.com/openvex/spec/blob/main/OPENVEX-SPEC.md) and the [sample structure](../assets/infrastructure/vex.json). This subset uses vulnerability.name and exact product @id values. Supply an action for affected and a justification or impact statement for not_affected. Conflicting or duplicate product and issue pairs, unknown products and nested subcomponents are rejected. Affected, under_investigation and missing product coverage trigger review. A statement describes one issue and never establishes complete vulnerability coverage.
5. In provenance.json record [builder, commit, build date, deployment artifact and SBOM digests](../schemas/infra-provenance.schema.json). The build must predate or coincide with capture. A mismatch with the approval rejects the bundle. MATCHED indicates record consistency only.
6. Have a separate owner approve the [manifest](../schemas/infrastructure.schema.json), including the file digests, builder, expected commit and artifact, ticket, scope, warning window and dates. Review must fall on or after approval and before expiry. Supply the independently retained manifest digest with --anchor. Retain the input bundle and generated report under appropriate access controls.

Compare drift.changes, drift.gaps and missing_profiles. Added and removed resources are separate from changed settings. Components with new versions appear as removed and added product identities. A resource ID cannot change profiles. Additional setting names are compared too. The output retains field names and approved component IDs, excluding raw configuration values and VEX free text.
