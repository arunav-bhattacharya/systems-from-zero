# batch-06 The Spark execution model (format 2)

Generator: `brief/gen/batch06.py`. Record: `content/lessons/batch-06.json`. No stage (not asked for this batch).
Test Mac: Apple M2 Max (`sysctl -n machdep.cpu.brand_string`), 32 GB, Spark 4.1.4 in local mode (printed by
`spark.version()`), Gradle toolchain JDK 21.0.13. Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-batch-06/b06/`.

## What changed

- 5 parts (old: 4), 1,682 words of prose. The old part "lineage" is now two parts: a failed task (index 3) and a
  lost executor that sends stage 1 back (index 4, new, with a new demo).
- Part index 2 keeps the subject of the video `spark-stages`: narrow and wide steps, the shuffle, jobs, stages, tasks.
- New keys: `format`, `before` (batch-03, batch-05), `analogy`, `in_your_world`, `mistake`, one figure in each part.
  Removed: the opening, the closing, the stepper, the aside, the flashcards.
- New demo: `labs/bigdata/src/demo/kotlin/sfz/batch/l06/demo/LostExecutorDemo.kt`. A stage 2 task throws Spark's
  `FetchFailedException` on its first stage attempt, and the scheduler reruns stage 1, then the failed stage 2 task.
  No test, stub or solution changed.
- Dropped from the text (no run, no source read now): "Spark 4.3.0, from October 2026, is the newest release"; "Iceberg
  supports Spark only up to 4.1"; the Spark UI step with `-Pargs=ui` (its default port 4040 is a fixed default port,
  so it was not run; the UI is now named only with the Web UI docs as source, in the refs and Go deeper).
- Minutes: 60, an estimate: 1,682 words at 130 a minute (13), try boxes 19, lab 5 steps (15), quiz 5, drill 4,
  video 4.4 (rounded to 5). Total 61, rounded to 60.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 0 Nothing runs until the action | collect() takes 1.5 s, and no other line takes 0.1 s | Chart (bars) | Q1: five measured times to compare; the point is that one bar dwarfs four |
| 1 One task per partition, in waves | A slot takes the next task only when it is free | Sequence | Q1 no (two totals only); Q2, Q3 no; Q4 yes: the driver and two slots in turns, and the order (task 2 waits for a done) is the point |
| 2 A shuffle ends a stage | One Exchange cuts the report into two stages | Flow | Q1 to Q4 no (the plan itself is code in the try box); Q5 yes: one job moves through stage 1, the Exchange, stage 2 |
| 3 A failed task reruns from lineage | With 4 attempts, one failed task costs one rerun | Compare | Q3: the same failure with `local[2,4]` and `local[2]`; the path stops at a different place |
| 4 A lost executor reruns stage 1 | A missing shuffle file sends stage 1 back to work | Sequence | Q4: driver, stage 1 executor and stage 2 task in turns; the order fetch, FetchFailed, stage 1 again, stage 2 again is the point (the brief's "stage retry after a lost executor") |

No isometric scene: Q6 is not the first yes for any part. `figshot.cjs batch-06`: 0 problems; light and dark looked at,
wide and phone.

## Measured facts

| Fact in the text | Result | Command |
|---|---|---|
| Lab: stubs fail 8 of 8 | `8 tests completed, 8 failed` | `./gradlew -q :bigdata:test --tests 'sfz.batch.l06.*'` |
| Lab: solutions pass 8 of 8 | StageModelTest 4/0, JobAnatomyTest 4/0 | `./gradlew -q :bigdata:solutionTest --tests 'sfz.batch.l06.*'` |
| LazyDemo: build lines 18 to 90 ms, collect 1,317 to 1,818 ms, 1 job before the action, `2 job(s), 3 stage(s), 9 tasks [1, 4, 4]`, `payment_id` gone, PushedFilters | runs 2, 3, 4: collect 1546.5, 1818.3, 1316.8 ms (run 1 failed with NoClassDefFoundError while another writer compiled the demo source set; run again) | LazyDemo |
| SlotsDemo: local[2] 1,294 to 1,337 ms, 4 waves, wave 2 at 306 to 316 ms; local[4] 655 to 664 ms, 2 waves | 3 runs | SlotsDemo |
| SlotsDemo with `tasks = 9`: local[4] 3 waves, 969 ms | 1 run (file edited, run, restored) | SlotsDemo |
| StagesDemo plan and `AQE off: 1 job(s), 2 stage(s), 8 tasks [4, 4]`, `AQE on: 2 job(s), 2 stage(s), 5 tasks [4, 1]` | same in 3 runs | StagesDemo |
| RetryDemo lineage and attempts, result 8000 per key | 3 runs | RetryDemo |
| RetryDemo with `local[2]`: `Task 2 in stage 0.0 failed 1 times; aborting job`, SparkException | 1 run (edited, restored) | RetryDemo |
| LostExecutorDemo: stage 0 attempt 1 reruns 4 tasks, stage 1 attempt 1 reruns partition 0 | same in 3 runs | LostExecutorDemo |
| Defaults: shuffle.partitions 200, adaptive.enabled true, files.maxPartitionBytes 134217728b, task.maxFailures 4, speculation false, multiplier 3.0, quantile 0.9 | printed by Spark 4.1.4 (`spark.conf().get`, config entries) | a scratch demo, deleted after the run |

Facts from sources read in this session:

| Fact | Source |
|---|---|
| transformations "do not compute their results right away"; datasets "may be recomputed each time you run an action" | Spark 4.1 RDD programming guide |
| executors "run tasks in multiple threads" and stay up for the application | Spark 4.1 cluster overview |
| "2-3 tasks per CPU core" | Spark 4.1 tuning guide |
| AQE on by default since 3.2.0 | Spark 4.1 performance tuning |
| external shuffle service lets "shuffle fetches continue in the event of executor failure", off by default | Spark 4.1 configuration |
| on FetchFailed the scheduler unregisters the shuffle output of the one executor in the failed fetch | DAGScheduler.scala, branch-4.1, the `case FetchFailed` block |
| the Web UI lists a "skipped" stage state | Spark 4.1 Web UI docs |

## Not tested

- A real lost executor on a cluster: the demo throws the fetch failure itself; "on a cluster it reruns only the tasks
  of the dead executor" stays with the DAGScheduler source.
- The worked example (1 TB, 7,451 tasks, 38 waves) is arithmetic, not a run.
- The Spark UI was not opened.

## Old video `spark-stages` (section 2)

No spoken line is wrong with the facts of the new lesson (8 tasks, 200 default, AQE on since 3.2, 2 jobs and 5 tasks with
AQE). Different from the new lesson: the video uses a restaurant kitchen ("the pass") as the picture; the lesson now
uses the coffee counter with slips on a rail and labelled trays (the pictures of the course for a work queue and a
group). The video line "four times four, sixteen blocks" is not in the lesson, and it is still correct.

## Analogy

The coffee counter with slips on a rail (the course's picture for a work queue and its retries) for tasks waiting for
slots and a task retry; the labelled trays (the picture of the lesson on GROUP BY for a group) for the shuffle. Both
are reused for the same idea.
