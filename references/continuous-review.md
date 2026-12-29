# Continuous Review

Use one schedule for one comparable project, environment and review scope. Run it locally when you need a calendar or want to evaluate due evidence. No service, OS task or external notification is installed. Only the built-in assessment runs. The scheduler accepts no shell commands or network destinations.

## Try the offline example

Use new output paths. The [demo schedule](../assets/schedule.json) includes a completed historical review, a pinned plan and input, an evidence expiry and a remediation deadline. The date below replays a synthetic example.

```sh
python mb-audit continuous-review --schedule assets/schedule.json --reviewer QA --as-of 2026-12-27 --out ../preview
python mb-audit continuous-review --schedule assets/schedule.json --reviewer QA --as-of 2026-12-27 --run-due --out ../first
python mb-audit verify --folder ../first --anchor FIRST_HASH
python mb-audit continuous-review --schedule assets/schedule.json --reviewer QA --as-of 2026-12-27 --run-due --previous ../first --anchor FIRST_HASH --out ../second
```

Replace FIRST_HASH with the TRAIL value printed by the first execution. Keep anchors outside the run folders. The example executes one partial review with a BLOCK gate and five notifications. Its 30-day window shows one additional finding and a 33.33 percentage point drop in coverage. The repeated run reports ALREADY_RUN and no new notifications.

## Configure a schedule

Create a trusted local JSON file using the [schedule schema](../schemas/schedule.schema.json). Use pseudonymous IDs and owners. Set enabled to false to pause reminders and execution. Choose a start date, DAILY, WEEKLY or MONTHLY frequency, a positive interval, warning_days and lookahead_days. Monthly dates use the original day or the last day of shorter months. Set lookahead_days at least as high as warning_days to see the full reminder period. The calendar includes at most 3,662 occurrences from the start.

- Without --run-due the command previews scheduled checks. The default date is today in UTC. Use --as-of only for an explicitly dated replay. The existing evidence freshness and release policies still apply.
- To run a check, enable the schedule, set job.plan and job.input, then pass --run-due. Optional job.baseline and job.exceptions use the standard assessment contracts. Pin each relative file with its exact lowercase SHA-256. Refresh the trusted pins after updating evidence. Every input must stay inside the schedule folder. Each file is limited to 4 MiB and referenced inputs to 32 MiB in total.
- The latest due date opens a review period until the next occurrence. Only this period can run. Prior missed reviews stay visible. Evidence must have the selected run date. Older evidence yields STALE_INPUT. An incomplete review can be retried with fresh evidence on another day. A completed review with a BLOCK or REVIEW gate retains that gate and does not run again for that period.
- To automate invocation, explicitly configure your local task runner to call the same command at the desired cadence, with a fresh output directory, the latest trusted --previous folder and its --anchor. Serialize invocations per schedule. A standalone invocation starts a new history. Carry forward only the latest verified run you intend to use. Preview also writes state and records its generated notifications.
- Supply approved historical final.json reports via history. Use one snapshot per day. The command rejects conflicting snapshots, future dates, cross-project reports and incomparable scopes. Start a new series when the schedule ID, cadence or scope changes. Trend windows include the selected day. The delta compares the first and last samples in each window. Findings count FAIL and WARN rows. Fewer than two samples yields a null delta.
- Add dated EVIDENCE and REMEDIATION entries under deadlines. Set resolved to true to retire a manual entry. Optional registry and risk references accept a pinned evidence registry.json and risk.json respectively. Imported identifiers are hashed and assigned to the schedule owner. Evidence expires on the listed day. Remediation is due on that UTC day and overdue on the next. This date-only view does not replace hourly SLA decisions.

## Read a sealed run

Open calendar.ics in a calendar application that supports all-day events. Treat each file as a snapshot. No alarm or delivery instructions are embedded. continuous-review.json contains the scheduler state, latest assessment metrics, calendar events and trend windows. notifications.json contains new local reminders. The console shows the first 20. Identical schedule, event, date, status and owner combinations are suppressed across the verified chain. Status changes create a new reminder. schedule-state.json retains history, attempted inputs and notification IDs.

Exit 0 means the calendar and review were generated. Inspect the scheduler and latest gate independently before making a release decision. Invalid inputs and untrusted prior runs are rejected. Keep the entire output directory private and retain the original local evidence. A pinned hash protects the chosen bytes only when the schedule itself is trusted.
