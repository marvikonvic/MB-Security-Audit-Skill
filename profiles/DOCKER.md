# Docker

Suggested evidence — Image manifest and runtime policy confirmation.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| DOCKER.01 | Each running image resolves to an immutable digest approved for its release and platform, including replicas | Approved artifact digests joined to runtime image identities and platform manifests |
| DOCKER.02 | Runtime user, capabilities, devices and host namespace access stay within the authorized minimum or a signed, scoped and unexpired exception | Effective runtime grants compared with workload needs and exception validity periods |
| DOCKER.03 | Only approved management identities can reach the daemon through socket grants, mounts or delegated endpoints | Effective socket groups, mount inventory and management endpoint authorization records |
| DOCKER.04 | Build credentials use transient inputs and no secret values persist in distributable layers, metadata or retained build artifacts | Redacted build input map and layer, history and artifact review for the exact digest |
| DOCKER.05 | Every network attachment and volume mount is owner-scoped or explicitly authorized for sharing with bounded access | Owner inventory joined to actual network attachments, mount modes and approved sharing records |
