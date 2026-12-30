# RabbitMQ

Suggested evidence — Virtual host and service permission matrix.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| QUEUE.01 | Producers and consumers have justified permissions. Separate publishing rights from consumption and administration. | Producer and consumer grants with dated outcomes for authorized publication and unrelated consumption |
| QUEUE.02 | Unprocessed messages have a deadline and an owner. Track unresolved message age against assigned deadlines. | Dead letter ownership and age report with dated outcomes for new failure and overdue unresolved message |
