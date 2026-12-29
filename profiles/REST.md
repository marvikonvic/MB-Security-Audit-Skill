# REST API

**Control owner** — API contract owner

**Applicability** — REST interfaces. AUTH covers basic user and object permissions.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| REST.01 | Published specifications match approved service versions | OpenAPI document version and release |
| REST.02 | Public contract changes have compatibility decisions | Version change record |
| REST.03 | Each operation documents required client permissions | Operation and scope matrix |
| REST.04 | Pagination specifies a maximum response size | List contract confirmation |
| REST.05 | Supported content types and error responses have approved examples | Contract test results |
| REST.06 | Concurrent resource updates have a version conflict policy | Concurrent write decision |
| REST.07 | Version retirement includes a deadline and records of notified users | Client migration plan |
