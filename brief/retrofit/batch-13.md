# batch-13 Orchestrating batch work: DAGs, retries and backfills (format 2)

Generator: `brief/gen/batch13.py`. Record: `content/lessons/batch-13.json`. No stage.

## What changed

- 5 parts, 1,698 words of prose. The old part 0 (DAG plus the three layers) is now two parts: the DAG against cron
  (index 0) and the three layers (index 2). The retry part keeps index 1, where the video `idempotent-backfill` sits.
  Speculation and backfills follow, in the old order.
- New keys: `format`, `before` (batch-04, batch-08), `analogy`, `in_your_world`, `worked`, `drill`, `explain_back`, `deeper`,
  a figure or `no_figure` per part. Removed: the stepper, `opening`, `closing`, flashcards.
- Analogy: the coffee counter with order slips on a rail. The course picture for a work queue and retries, and the slip
  number is the idempotency key, the same idea here (a replace at the place of the slip). The old kitchen expediter is
  gone. The picture breaks at the backfill, and the text says so.
- Lab: same task, same 13 tests, 5 steps (was 6), 3 hints (was 4). No test, solution or demo changed.
- Minutes: 55, an estimate (1,698 words at 130 a minute, try boxes 13, lab 15, quiz 5, drill 4, video 4).

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 DAG vs cron | On a late night, cron reports before the import ends | Compare (two timelines) | Q3: one night, two plans side by side. Q1 no: times on a clock, not amounts |
| 2 Retry | The retry of an append adds a second row | Compare | Q3: the same partition after the same crash, two loads |
| 3 Layers | no figure | - | Three layers with three equal properties: a table in the text |
| 4 Speculation | A copy rescues a slow machine, not a skewed task | Chart (bars) | Q1: five stage times to compare |
| 5 Backfill | Sixteen runs at a time finish a year in 7.7 hours | Chart (bars) | Q1: three wall times to compare |

No sequence: the retry order (crash, wait, retry) is in the try output line by line; the figure shows the end state,
which is the claim. No isometric scene: Q6 is not the first yes for any part. figshot: 0 problems; light and dark looked at.

## Measured facts (test Mac, Apple M2 Max)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-batch-11/b13/`. All demos are simulations with fixed
seeds on virtual time, so each run prints the same lines; one run each (timings are simulated, not wall time).

| Fact | Result | Command |
|---|---|---|
| Solution passes 13 tests | BackfillTest 7, DagRunnerTest 6, 0 failures | `:sim:solutionTest --tests 'sfz.batch.l13.*'` |
| Stubs fail | `13 tests completed, 13 failed` | `:sim:test --tests 'sfz.batch.l13.*'` |
| Cron 2 of 30 wrong (nights 4, 25), DAG 0, median 01:52, latest 03:33 | as in the text | `CronVsDagDemo` |
| 235 payments; append 2 rows, 11,949,314; overwrite 1 row, 5,974,657; 90 nights, 21 hit, +28.0% | as in the text | `RetryDemo` |
| 40 s healthy; slow machine 120 s / 48 s (2 copies); skew 144 s / 144 s (1 copy) | as in the text | `SpeculationDemo` |
| 365 runs: 121.7 h, 30.7 h, 7.7 h; backwards newest week 2.3, 0.7, 0.3 h; twice: 2.00 and 1.00 | as in the text | `BackfillDemo` |

The old numbers all agree with the new runs.

## Facts with a source and no run

| Fact | Source (read in this session) |
|---|---|
| Airflow docs version 3.4.1; `backfill create` flags; none/failed/completed; `--max-active-runs`; `--run-backwards`; the scheduler does not lower backfill task priority | Airflow docs, Backfill |
| "Replace it with UPSERT"; read "from a specific partition"; `data_interval_start`; never `now()` | Airflow docs, Best practices |
| spark.speculation false, interval 100ms, quantile 0.9, multiplier 3, minTaskRuntime 100ms, efficiency.enabled true since 3.4.0, task.maxFailures 4 (retries = value minus 1) | Spark 4.1.0 docs, Configuration |
| Straggler causes (30 to 1 MB/s disk, caches off, over a factor of one hundred), backups cost a few percent, sort 1,283 s, 44% longer, 891 s normal, 200 of 1,746 killed, 933 s, 5% | Dean and Ghemawat, OSDI 2004 (PDF read) |

## Removed claims

| Claim | Reason |
|---|---|
| Borg: preemption killed tasks more often than broken hardware | No source read |
| Prefect 3.9 current; Prefect transactions and keys | No source read |
| Airflow 3 assets; Dagster software-defined assets and materialize | No source read (cut from the deeper box) |
| Spark reruns a task "from its lineage" | Not in the page read; the text says the driver runs the task again |
| A cluster of 160 cores, two jobs of 100 | An example with no run; cut for length |

## Spoken lines of the old video `idempotent-backfill`

No line is wrong by fact; the numbers 235, 5,974,657, 11,949,314, 21 nights and 28 percent agree with the runs.

1. "The appending table gains a third row: 17,923,971 cents." Not printed by a demo (it is three times 5,974,657, by arithmetic).
2. The kitchen lines (the expediter, two steaks on a plate, "she calls the steak again"): the lesson now uses the coffee counter with slips.

## Checks

- `python3 site/validate.py content/lessons/batch-13.json`: 0 errors.
- `figshot.cjs batch-13`: 0 problems.

## Not tested

- A real Airflow, Spark or Kubernetes run: the demos are simulations; the `airflow backfill create` command is from the docs.
- The `INSERT OVERWRITE` statement of the worked example on a real warehouse.
