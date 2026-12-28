# RabbitMQ

**Control owner** — Messaging owner

**Applicability** — Deployments using RabbitMQ. Retain [QUEUE](../profiles/QUEUE.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

| ID | PASS criterion | Suggested evidence |
|---|---|---|
| AMQP.01 | Virtual hosts isolate business domains | Vhost register |
| AMQP.02 | Exchange bindings match intended recipients | Binding map |
| AMQP.03 | Dead letter queues have approved retention | Queue policy |
| AMQP.04 | Message replay requires operator approval | Replay log |
| AMQP.05 | Consumer acknowledgements match durability needs | Consumer contract |
| AMQP.06 | Federation links have identified peers | Peer roster |
| AMQP.07 | Queue growth triggers capacity review | Alert history |
