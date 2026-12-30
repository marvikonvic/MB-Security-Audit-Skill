# WordPress installation

Suggested evidence — Installation inventory and redacted administrator confirmation.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| WP.01 | Every deployed component is within its documented support window on the review date | Deployment evidence required — installed versions joined to dated support records for each distribution |
| WP.02 | Each unused component is removed by its policy deadline or retained under a current scoped exception | Deployment evidence required — activation inventory across sites and removal dates matched to retention decisions |
| WP.03 | Only assigned runtime and maintenance identities can read configuration secrets and only approved maintainers can change them | Deployment evidence required — redacted file and secret grants with inherited access and serving exclusions |
| WP.04 | Production blocks PHP file editing through every site and network administration interface | Deployment evidence required — resolved editor restrictions and denial results for privileged roles |
| WP.05 | Uploaded content stays outside executable application paths or every serving mapping treats it as non-executable data | Deployment evidence required — storage mappings and effective handler decisions for each upload origin |
| WP.06 | Every effective capability including direct user grants maps to an approved duty for that site or network | Deployment evidence required — effective role and direct grants compared with the approved duty matrix |
| WP.07 | Each enabled debug destination excludes public access, limits readers and expires records within policy | Deployment evidence required — effective logging destinations joined to access decisions and deletion timestamps |
