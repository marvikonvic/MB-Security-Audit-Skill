# Cross-platform reliability and performance

The [workflow](../.github/workflows/ci.yml) runs Python 3.11, 3.12, 3.13 and 3.14 on Ubuntu, Windows and macOS 15 Intel. Manual dispatch can select macOS ARM64. Each of the 12 jobs runs source and installed CI, the launcher, migration with exact restoration, a temporary signing key and a tampered signature check. The temporary proof stays in disposable storage. Only the independently pinned publisher key authenticates a real release. See [distribution verification](distribution.md).

The signed strict assessment must succeed on unprivileged Linux with libseccomp. Windows, macOS and root must refuse strict operation and create no output. This does not provide native strict isolation on those systems. The [filesystem suite](../scripts/test_portability.py) checks Unicode, long and oversized names, private permissions, links, interrupted writes and publication races. Windows accounts without symlink privileges exercise simulated reparse attributes plus a real hard link.

## Reproduction

Use an otherwise idle machine, the same power settings and locked environment for both runs. Run the same [harness](../ci/performance.py) from each checkout. To measure an earlier release, put a copy in its ci directory. Keep results outside both checkouts. Choose new output files.

```sh
python -B ci/performance.py --out ../before.json
# Switch to the candidate checkout with the same environment.
python -B ci/performance.py --baseline ../before.json --out ../after.json
```

Protocol 1 measures wall time through process exit including the measurement wrapper. Cold means the first version invocation in this run. Warm means the median of three more fresh processes with OS caches available. No system cache flush is attempted. Report and import each use three new output directories. Each report must retain its three rows, BLOCK gate and HTML output. Import must retain 10,000 distinct CycloneDX observations in a valid record. Missing work fails the run.

Peak memory is the maximum process working set on Windows and peak RSS on Linux and macOS. It excludes descendants. JSON contains all samples, host details and a fixture digest. The comparison rejects mismatched profiles. Review increases above 20% on either metric. Repeat on the same host, inspect individual samples and investigate sustained changes before accepting a regression. Hosted runners log raw measurements for each combination. Compare like environments only. Never shorten the suite or workload to meet a threshold.

## Windows reference measurements

Windows 11 AMD64, Intel family 6 model 191, 20 logical processors, Python 3.13.14. Recorded with the same workload on the development host. Raw [3.1.10 samples](performance-v3.1.10.json) and [3.1.11 samples](performance-v3.1.11.json) include peak bytes.

| Workload | 3.1.10 ms | 3.1.11 ms | Time change | Peak MiB before / after |
| --- | ---: | ---: | ---: | ---: |
| First startup | 267.6 | 272.4 | +1.8% | 26.1 / 25.9 |
| Repeat startup | 266.2 | 293.0 | +10.1% | 26.0 / 26.0 |
| Full report | 2575.9 | 2597.4 | +0.8% | 146.6 / 146.7 |
| Evidence import | 3148.1 | 3021.3 | −4.0% | 136.5 / 136.6 |

Repeat startup increased by about 27 ms. The version command bypasses the changed installer. The sample is too small to establish a cause or claim a general speed improvement. No metric crossed the review threshold. Recheck this path in the next release.
