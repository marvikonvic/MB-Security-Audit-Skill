# Docker

Suggested evidence — Image manifest and runtime policy confirmation.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| DOCKER.01 | Images use approved versions and recorded digests | Image digest and approved release list |
| DOCKER.02 | Containers run with minimal privileges and justified exceptions | Runtime capabilities and signed exceptions |
| DOCKER.03 | Docker socket access is restricted | Socket grants and mount list |
| DOCKER.04 | Secrets stay out of images and build layers | Redacted layer review and build configuration |
| DOCKER.05 | Networks and volumes are separated by owner | Network and volume ownership matrix |
