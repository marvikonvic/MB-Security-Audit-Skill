# AI Application

**Control owner** — Model feature owner

**Applicability** — Features using models and connected tools. See PRIV for general retention periods.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| AI.01 | Data allowed in model inputs is classified by purpose. Match input classes to approved purpose and destination. | Input class and provider matrix with dated outcomes for permitted and restricted data classes |
| AI.02 | Training data use matches approved terms. Verify effective settings for each provider account. | Provider settings confirmation with dated outcomes for current and newly provisioned accounts |
| AI.03 | Context document access respects the original user's permissions. Carry source entitlements through retrieval and caching. | Source permission review with dated outcomes for authorized retrieval and access after revocation |
| AI.04 | Retrieved content remains separate from operating instructions. Keep source text in data fields without instruction authority. | Description of instruction and data boundaries with dated outcomes for ordinary and instruction-like document excerpts |
| AI.05 | Permitted tool actions have separately approved scopes. Constrain each service action to its approved resources. | Tool and service permission matrix with dated outcomes for allowed reads and denied writes |
| AI.06 | Consequential decisions require confirmation by a responsible person. Require a named person's decision on the exact proposed action. | Redacted action approval with dated outcomes for approved action and changed proposal |
| AI.07 | Model or instruction changes include quality assessments and rollback options. Retain versioned acceptance results and a recoverable prior configuration. | Evaluation results by version with dated outcomes for candidate evaluation and prior version restoration |
