# AI Application

**Control owner** — Model feature owner

**Applicability** — Features using models and connected tools. See PRIV for general retention periods.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| AI.01 | Data allowed in model inputs is classified by purpose | Input class and provider matrix |
| AI.02 | Training data use matches approved terms | Provider settings confirmation |
| AI.03 | Context document access respects the original user's permissions | Source permission review |
| AI.04 | Retrieved content remains separate from operating instructions | Description of instruction and data boundaries |
| AI.05 | Permitted tool actions have separately approved scopes | Tool and service permission matrix |
| AI.06 | Consequential decisions require confirmation by a responsible person | Redacted action approval |
| AI.07 | Model or instruction changes include quality assessments and rollback options | Evaluation results by version |
