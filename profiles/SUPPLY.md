# Supply Chain

**Control owner** — Build process owner

**Applicability** — Artifact provenance and integrity. DEP covers package inventories and CI covers workflow permissions.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| SUPPLY.01 | Each distribution channel has a verified publisher. Bind each package namespace and channel to an authorized publisher. | Approved source register with dated outcomes for primary channel and alternate mirror |
| SUPPLY.02 | Download rules separate internal and public packages. Resolve private names exclusively through authorized internal sources. | Approved registry map with dated outcomes for private package and similarly named public dependency |
| SUPPLY.03 | Input artifact integrity is verified before building. Compare build inputs against independently approved artifact identities. | Digest verification record with dated outcomes for approved artifact and changed artifact rejection |
| SUPPLY.04 | Builds link revisions, tools and environment origins. Bind output to source revision, tool versions and build environment. | Build provenance attestation with dated outcomes for clean rebuild and alternate builder |
| SUPPLY.05 | Published packages link to the correct component inventory. Verify the inventory identifies the exact distributed package digest. | SBOM reference and package digest with dated outcomes for current package and superseded inventory |
| SUPPLY.06 | Promotion across environments preserves artifact identity. Compare the same artifact identity at every promotion boundary. | Published digest comparison with dated outcomes for staging candidate and production receipt |
| SUPPLY.07 | Package withdrawal has an owner and list of notified recipients. Trace affected package versions to owners and recipient notifications. | Recall drill record with dated outcomes for direct distribution and downstream mirror |
