# Supply Chain

**Control owner** — Build process owner

**Applicability** — Artifact provenance and integrity. DEP covers package inventories and CI covers workflow permissions.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| SUPPLY.01 | Each distribution channel has a verified publisher | Approved source register |
| SUPPLY.02 | Download rules separate internal and public packages | Approved registry map |
| SUPPLY.03 | Input artifact integrity is verified before building | Digest verification record |
| SUPPLY.04 | Builds link revisions, tools and environment origins | Build provenance attestation |
| SUPPLY.05 | Published packages link to the correct component inventory | SBOM reference and package digest |
| SUPPLY.06 | Promotion across environments preserves artifact identity | Published digest comparison |
| SUPPLY.07 | Package withdrawal has an owner and list of notified recipients | Recall drill record |
