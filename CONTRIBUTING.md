# Contributing

Use a short-lived branch. Describe the business requirement, behavior before and after the change, compatibility with older inputs, test results and limitations in the pull request. Use synthetic examples.

Write Markdown in English except for README-sr.md. Keep the default README.md and its Serbian translation README-sr.md in sync. Preserve stable control IDs and link targets.

From the project root run `python -m unittest discover -s scripts -p "test_*.py"` and `python scripts/self_test.py`. Update the catalog when changing a control and explain any ID change. Include a previous-version test when changing a format. Exclude private records and generated results.

## Platform checks

Run the synthetic [CLI walkthrough](docs/platform.md) with fresh output paths. Check the externally saved anchor, verify a dry run made no writes and compare a restored baseline byte for byte. Run the complete matrix of 455 controls, 36 frameworks and 238 selected references. Exercise the draft providers only with mocked HTTP. Do not dispatch remote jobs or publish test artifacts.

## Professional reports

Run the [portfolio examples](references/portfolio.md) in separate directories. Verify all nine outputs and the sample HOLD passport. Check the single-client exports for other client IDs, including XML, workbook strings, PDF text and the HTML source. The browser fixture also exercises client, technology and environment filters.

## Risk checks

Run all three [risk examples](references/risk.md). Verify the 62.5 incomplete score, the unchanged BLOCK gate and the overdue item. Use fixed UTC times in event tests. Cover deadline and expiry boundaries, invalid transitions and revision mismatches.

## Evidence Automation checks

Run both [synthetic examples](references/evidence.md) from the repository root. Expect two imported records and a STALE pip alert. Repeat the import with --previous pointing at its registry and a new output path. Unchanged entries must retain one history event. Never use production reports in fixtures.

## Regression checks

Run `python -B ci/mutations.py` from the project root. Follow the [regression guide](docs/regression.md). Every confirmed defect needs a minimal offline reproducer, its expected outcome, a permanent test and an entry in the fixture register. Obtain a separate review of any changed golden decision. Document the reason and keep prior fixtures reproducible.

## Incremental context checks

Run the [cache benchmark](docs/cache.md#reproduce-the-measurement) with the same tokenizer as the route checks. Compare the complete decision artifacts before reporting savings. Use synthetic grants only.

## Dashboard checks

Run these commands from the project root with the Python environment active, Node.js 24 and local Chrome available. To use Edge, set MB_BROWSER to msedge. Choose a new output directory. The Node dependencies are for testing only.

```sh
npm ci --prefix ci/browser --ignore-scripts --no-audit --no-fund
python ci/browser/fixture.py ../mb-browser-test
node ci/browser/test.cjs ../mb-browser-test
```

## Distribution

Follow the [release checklist](docs/distribution.md) and [code of conduct](CODE_OF_CONDUCT.md). Use [private security reporting](SECURITY.md) for vulnerabilities.

## Release inventory

Stage only reviewed files. Run python -B ci/distribution.py --refresh-inventory against the staged Git tree, review the new integrity.json and stage it. Repeat after any edit. Do not refresh the inventory as a workaround on an installed package. Run python mb-audit ci locally and follow the separate browser and packaging checks. The release builder rejects stale inventories.

## Verified bundling in 2.2.0

Follow the [Engine verification procedure](docs/engine.md). Verify the source pair, module pin and recorded decisions before accepting a new bundle. The release inventory uses format 2 with separate runtime and Engine digests.
