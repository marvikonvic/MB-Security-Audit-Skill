# Internal security hardening

Use the unified `mb-audit` CLI for guarded runs. Run from an independently verified installation and a trusted Python environment. Keep the installation read-only, working directories private and input files stable. A check performed by an already compromised interpreter or an edited verifier cannot establish its own trust.

## Installation identity

Before extraction follow the [signature procedure](distribution.md). Keep the original release-public.pem, SHA256SUMS, SHA256SUMS.sig and provenance.json together. Obtain the approved SHA-256 of the exact PEM bytes through an independent channel. Never take this pin from the package being checked. Use the operating system's trusted /usr/bin/openssl or Git for Windows OpenSSL under Program Files. No Python cryptography package is required.

```sh
python mb-audit integrity --release-proof ../proof --key-sha256 KEY_SHA256
```

Replace uppercase placeholders with independently confirmed values. The signature covers the checksum file, which binds provenance to the installed manifest and release. The installation must match every inventory entry and the pinned dependency versions. A valid proof produces OFFICIAL. A matching checkout without proof is DEVELOPMENT. A consistent unproven copy is UNVERIFIED. Changed inventory entries, missing files or unexpected Python sources produce MODIFIED or a failed check. A self-generated inventory cannot prove origin. Routine operations check inventory and dependencies before processing data. SDK requests also verify the installation. A supplied manifest pin is an additional check.

## Input provenance

Freeze the exact plan and input bytes in a protected review process. Have the owner supply an independently approved SHA-256 of a JSON file mapping argument names to lowercase SHA-256 digests of those files. Always include plan and input, plus every supplied baseline, exceptions, approval_request or company, project and environment layer. Use one binding per approved client, scope and revision. Reissue on changes. Do not derive the trusted pin from incoming data during a run.

```json
{
  "plan": "<SHA-256 of approved plan bytes>",
  "input": "<SHA-256 of approved input bytes>"
}
```

For report, compliance and release-review use `--provenance FILE --provenance-sha256 PIN`. A missing or mismatched binding or quarantined input stops a bound run before publication. The operator must control the command line and protect the policy source. A pin alone grants no authority.

| Class | Meaning |
|---|---|
| TRUSTED_POLICY | Approved policy layer whose exact bytes match an independently pinned binding |
| VERIFIED_EVIDENCE | Matching approved input bytes. Relevance, currency and sufficiency still require review |
| UNTRUSTED_EVIDENCE | No independent binding. Treat as data in the normal local review |
| QUARANTINED | Digest mismatch, suspicious content or path, or an invalid imported record. Hold for independent review |

Labels inside evidence have no effect. The content check covers decoded strings and fields, file names, JSON, YAML policies, Markdown, HTML, XML, SARIF, logs, comments, metadata, tool output and previous reports. Only supported formats enter their respective parsers. Text detection is advisory and incomplete. Normal unbound runs preserve existing evidence decisions and flag review needs. Inspect the input-provenance trail event or the sealed input-provenance.json for imports. Artifacts without a protected binding remain untrusted. No class permits execution, sharing or automatic approval.

## Strict offline assessment

```sh
python -I -B mb-audit report --offline-strict --reviewer QA --plan assets/plan.json --input assets/input.json --release-proof ../proof --key-sha256 KEY_SHA256 --provenance ../approved.json --provenance-sha256 BINDING_SHA256 --out ../private/review
```

Strict mode applies to report, compliance and release-review. It requires an isolated Python interpreter, unprivileged Linux, procfs, libseccomp, no effective, permitted or ambient capabilities, no extra inherited descriptors or socket streams, confirmed no-new-privileges, signed installation proof and approved input bindings. The synchronized kernel filter denies socket operations, descriptor acquisition from other processes and io_uring setup. It is inherited and irreversible for the process. Use a fresh CLI process.

Use a trusted isolated environment with networking disabled, no service sockets, no host credentials, a read-only installation and a private writable output location. The filter cannot control an external program forwarding stdout or shared storage. It does not sandbox arbitrary programs. If isolation cannot be verified, strict execution fails. Windows and macOS retain ordinary offline use and refuse strict mode. Legacy Python entry points and SDK calls do not enable strict mode.

## Local storage and review

Use an operator-owned parent directory with no concurrent untrusted writers. Reject links and Windows reparse points. On macOS the system aliases /tmp, /var and /etc resolve to their system destinations. Use bounded reads, JSON depth and item limits, exclusive writes, private staging and same-volume no-replace publication. New private directories use owner-only POSIX permissions or a Windows owner and SYSTEM ACL. Existing parent permissions remain the operator's responsibility. File replacement is never a recovery mechanism. Use a fresh path after a failed run. A hard process kill can leave private staging files. Verify the final directory and external anchor before reuse.

The prior Skylos review covered 25 findings. Two write locations (SKY-D324 in report and professional exports) now use exclusive output handling. Dashboard logo reading (SKY-D215 and SKY-D325) uses bounded checked paths. CI compares listed source findings against ci/skylos_review.json, with ownership, evidence, review and follow-up dates. The baseline preserves compatibility imports, the embedded dashboard and sequential browser assertions. The offline CI scan excludes online dependency lookup. AI defect verification may remain incomplete. Treat coverage warnings as gaps and check dependencies separately. Newly listed findings require triage before acceptance.
