# RabbitMQ

**Control owner** — Messaging owner

**Applicability** — Deployments using RabbitMQ. Retain [QUEUE](../profiles/QUEUE.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| AMQP.01 | Virtual hosts isolate business domains. Restrict effective grants to the assigned domain. | Vhost register with dated outcomes for own-domain and unrelated queue reads |
| AMQP.02 | Exchange bindings match intended recipients. Reconcile active routing keys with approved destination queues. | Binding map with dated outcomes for matching and nonmatching routing keys |
| AMQP.03 | Dead letter queues have approved retention. Apply limits to every dead letter destination. | Queue policy with dated outcomes for messages immediately before and after expiry |
| AMQP.04 | Message replay requires operator approval. Bind consent to the replay batch and destination. | Replay log with dated outcomes for approved batch and a different destination |
| AMQP.05 | Consumer acknowledgement timing matches the documented persistence point. Acknowledge only at the agreed durable processing point. | Consumer contract with dated outcomes for successful commit and interrupted processing |
| AMQP.06 | Federation links have identified peers. Reconcile each remote endpoint with its approved domain. | Peer roster with dated outcomes for active peer and retired endpoint |
| AMQP.07 | Queue growth triggers capacity review. Associate backlog thresholds with named responders and review receipts. | Alert history with dated outcomes for a transient spike and sustained growth |
