# Contributing

Use a short-lived branch. Describe the business requirement, behavior before and after the change, compatibility with older inputs, test results and limitations in the pull request. Use synthetic examples.

Write every new Markdown file in English. Maintain Serbian and English together in the root README.md. Preserve stable control IDs and link targets when editing documentation.

From the project root run `python -m unittest discover -s scripts -p "test_*.py"` and `python scripts/self_test.py`. Update the catalog when changing a control and explain any ID change. Include a previous-version test when changing a format. Exclude private records and generated results.

## Professional reports

Run the [portfolio examples](references/portfolio.md) in separate directories. Verify all nine outputs and the sample HOLD passport. Check the single-client exports for other client IDs, including XML, workbook strings, PDF text and the HTML source. The browser fixture also exercises client, technology and environment filters.

## Risk checks

Run all three [risk examples](references/risk.md). Verify the 62.5 incomplete score, the unchanged BLOCK gate and the overdue item. Use fixed UTC times in event tests. Cover deadline and expiry boundaries, invalid transitions and revision mismatches.

## Evidence Automation checks

Run both [synthetic examples](references/evidence.md) from the repository root. Expect two imported records and a STALE pip alert. Repeat the import with --previous pointing at its registry and a new output path. Unchanged entries must retain one history event. Never use production reports in fixtures.

## Dashboard checks

Run these commands from the project root with the Python environment active, Node.js 24 and local Chrome available. To use Edge, set MB_BROWSER to msedge. Choose a new output directory. The Node dependencies are for testing only.

```sh
npm ci --prefix ci/browser --ignore-scripts --no-audit --no-fund
python ci/browser/fixture.py ../mb-browser-test
node ci/browser/test.cjs ../mb-browser-test
```
