# RabbitMQ

**Control owner** — Messaging owner

**Applicability** — Deployments using RabbitMQ. Retain [QUEUE](../profiles/QUEUE.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| AMQP.01 | Virtual hosts isolate business domains | Vhost register |
| AMQP.02 | Exchange bindings match intended recipients | Binding map |
| AMQP.03 | Dead letter queues have approved retention | Queue policy |
| AMQP.04 | Message replay requires operator approval | Replay log |
| AMQP.05 | Consumer acknowledgement timing matches the documented persistence point | Consumer contract |
| AMQP.06 | Federation links have identified peers | Peer roster |
| AMQP.07 | Queue growth triggers capacity review | Alert history |
