# RabbitMQ

Suggested evidence — Virtual host and service permission matrix.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| QUEUE.01 | Producers and consumers have justified permissions | Producer and consumer grants |
| QUEUE.02 | Unprocessed messages have a deadline and an owner | Dead letter ownership and age report |
