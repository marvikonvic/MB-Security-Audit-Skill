# Local drafts and delivery migration

Starting in v3.0.2, the standalone Skill prepares local drafts only. There is no provider transport, credential configuration or switch that enables delivery. External ticket creation, webhook calls and sending messages are outside this package. This restriction also applies when the reviewer is the owner.

## Preview and export

Use a trusted, approved final report in a private local directory. These commands use a synthetic report.

```sh
python mb-audit draft --provider github --source assets/portfolio/Atlas/sample-1.json --reviewer QA --preview
python mb-audit draft --provider github --source assets/portfolio/Atlas/sample-1.json --reviewer QA --out ../private-draft
```

Choose exactly one output option. Preview prints the provider, assessment gate and count of open controls. It writes no draft or trail. Export creates a fresh directory with draft.json and trail.json. Store the printed TRAIL digest independently. Inspect the payload locally. Use the existing verify command with the saved anchor to check the files before review.

| Provider | Local draft format |
|---|---|
| github | GitHub Issues title and body |
| gitlab | GitLab Issues title and description |
| jira | Jira task with a project key supplied by --jira-key DEMO |
| slack | Plain text with markup disabled |
| teams | Microsoft Teams adaptive card |

Drafts contain a summary and open FAIL or WARN control IDs. The Jira payload also contains the selected project key. Protect these identifiers, counts, reviewer information and trail as private. Empty findings do not establish coverage. Avoid synced or mounted network folders. Explicit URL and UNC paths are rejected. The host administrator controls storage, mounts and runner log access.

## Migrate existing automation

1. Stop scheduled delivery steps. Remove MB_ENDPOINT and MB_AUTHORIZATION from the Skill environment. Review prior secret access and rotate exposed credentials through the owner. Do not copy credentials into the draft.
2. Replace calls to send with draft --preview for local inspection or draft --out for a private export. Keep --source, --provider and the Jira key where applicable. Supply the initiating --reviewer. Remove --approve. Existing draft.json structures, export commands and archived trails remain readable.
3. Treat exit code 3 from send as a disabled operation. Do not retry or fall back to older binaries or a shell transport. Except for help, send rejects every invocation before reading input, credentials or an approval digest. Old delivery calls fail closed immediately. Only the deprecated command name and Python compatibility stubs remain through the 3.x line. Removal may occur in v4.0.0 or later.
4. A payload and destination digest identifies bytes. Anyone with the same inputs can recompute it. The legacy approval import aliases destination_digest for comparing historical records only. The deliver function rejects all calls, including correct digests. Never treat a checksum, audit anchor, reviewer string or CLI flag as human authorization.
5. Keep CI runners isolated and free of provider credentials. Restrict artifact access and avoid uploading private drafts to job logs, repository issues or public artifact stores. Do not convert a rejected send into a successful delivery status.

## Proposed separate delivery service

No delivery service ships with this release. The Skill would export only a reviewed local draft. The Engine would evaluate policy independently. The Platform would own user identity, authorization, approval history and provider integrations. Any future delivery service would be separately installed, disabled by default and provisioned with narrowly scoped credentials unavailable to the Skill, agent shell and assessment runners.

A human would review the exact client, action, provider, destination and content in an independent authenticated session. The service would check authorization, expiry, revocation and single use before any dispatch. Changes to destination or content would invalidate the decision. Record the outcome without credentials or private payloads. Reconcile ambiguous outcomes before retrying. These are design requirements for a future service.
