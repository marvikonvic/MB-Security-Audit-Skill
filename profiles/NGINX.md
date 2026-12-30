# Nginx

Suggested evidence — Approved virtual host description.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| NGINX.01 | Virtual hosts isolate applications. Resolve each host to its assigned root and upstream. | Host to root and upstream map with dated outcomes for two tenant names on the same listener |
| NGINX.02 | Forwarding rules respect trust boundaries and private paths. Accept forwarded identity only from approved intermediaries and exclude private paths. | Forwarding rules and private path rejection records with dated outcomes for trusted proxy traffic and direct private path denial |
