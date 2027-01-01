# Distribution and verification

## Verify a release before extraction

Download mb-security-audit-3.1.11.zip, release-public.pem, SHA256SUMS and SHA256SUMS.sig. Compare the public key file's SHA-256 with a value received through a trusted independent channel. The initial pinned value for the LF-encoded file is A42AD22D30B0E9F2A51C84D89BFEBE474710801F0C56A6B00B09B923CD3D914E. Obtaining all files from one untrusted source does not establish the signer's identity.

With OpenSSL on Windows, Linux or macOS run the following command. Continue only after Verified OK. This is a detached RSA signature over the exact bytes of the checksum list.

~~~sh
openssl dgst -sha256 -verify release-public.pem -signature SHA256SUMS.sig SHA256SUMS
~~~

Compare the archive digest with its signed entry using the [platform commands](../README.md#supported-versions-and-release-verification). To check every listed file with GNU tools, download all assets and run sha256sum -c SHA256SUMS. The extra .zip.sha256 file is a convenience copy. Validate sbom.cdx.json and provenance.json against the signed list as well.

## Build and signing

From a reviewed clean checkout run python ci/distribution.py ../dist-201 with Python 3.11+ and a fresh destination. It reads committed blobs only. Review all filenames, permissions, licenses, metadata, synthetic fixtures and history independently. Repeat the build into a second empty directory and compare digests. Extract and run SELF_TEST using pinned dependencies. The CycloneDX inventory describes required Python packages and optional build and browser test dependencies. The local provenance record identifies the Git commit, tree and package. It is a maintainer statement, not an independent build attestation.

Sign SHA256SUMS with the dedicated release key using RSA PKCS#1 v1.5 and SHA-256. Verify the signature before uploading. The private key remains in the maintainer's local certificate store. A replacement key requires publishing its fingerprint separately. Never commit keys granting signing access.

## Publication checklist

- Keep the old repository private. Never import its pull requests, workflow logs or raw backup. Use a fresh clone of the sanitized repository.
- Confirm the release contents, independent digest and attribution. Only distribute release ZIP files that contain both licenses. Old tags are historical snapshots, not reissued packages.
- Upon publication enable private vulnerability reporting, secret scanning and push protection where available. Verify the reporting link in SECURITY.md. Verify Dependabot alerts and security updates. Version update PRs are disabled.
- Enable hosted Actions only when approved. Keep read-only permissions, review external contributions and isolate private runners. Enable CodeQL default setup for Python and JavaScript after Actions is available.
- Protect main against deletion and force pushes. Require pull requests and successful checks after the first green run. Confirm that a solo maintainer can merge and that no required check is disabled.
- Review releases, issue forms and security settings from a signed-out browser after publication.

### Package inventory

Prepare the staged inventory as described in [Contributing](../CONTRIBUTING.md). The package contains integrity.json. Compare its SHA-256 with manifest_sha256 in the verified provenance and run [Doctor and local CI](readiness.md) from a clean extraction before switching installations.

## Verified bundling in 2.2.0

Follow the [Engine verification procedure](engine.md). Verify the source pair, module pin and recorded decisions before accepting a new bundle. The release inventory uses format 2 with separate runtime and Engine digests.

See the [SDK and portable installation guide](sdk.md) for verification, supported systems and rollback.
