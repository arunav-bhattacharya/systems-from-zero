# dist-04 Process pauses: when your own program stops the world (format 2)

Generator: `brief/gen/dist04.py`. Record: `content/lessons/dist-04.json`. Old record (format 1): 5 sections, an opening
and a closing, flashcards. No stage.

## What changed

- 6 parts, 1,729 words of prose (310, 307, 301, 311, 224, 276). The old section 1 became two parts: the late write
  (naive worker), and the second check that only moves the gap (careful worker). The old sections 2 to 4 stay in order.
  The old section 5 (hard real-time systems) is gone (no source read); its last idea, that the store must refuse the
  write, is now part 6 "Only the ledger can refuse it", with the 10-second lease and the property tests.
- Part 1 (index 0) keeps the subject of the video `process-pause`: the check, the 3-second stop, the write at 4,530 ms.
- Analogy: the frozen video call, the picture of the video and of the old opening. A daily scene; no other lesson uses it.
- New: `format`, `before` (dist-02, dist-03), `analogy`, `in_your_world`, `mistake`, one figure per part.
  Removed: `opening`, `closing`, `flashcards`.
- The freeze try no longer runs `PauseMeter.java`: LESSON2.md says the labs are Kotlin only. The new try is a bash
  script with an inline Python lease holder (like the TCP script of dist-01), run in the lab box. `PauseMeter.java`
  is still in `labs/sim/src/demo/java/` and nothing in the lesson cites it now; the coordinator can delete it.
- Lab: 6 steps became 5 (the experiment moved to Go deeper). Step 3 now says "6 of the 7 tests of `DamageTest` pass"
  (measured; the old text said the first three). No lab code, test or solution changed.
- Minutes: 60, an estimate: 1,729 words at 130 a minute (13), try boxes (18), lab (15), quiz 5, drill 5, video 5.5.
  Total 62, rounded to 60.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 A check, a pause, a late write | A checks, stops 3 s, and writes on B's lease | Sequence | Q4: A, the lease service, the ledger and B in turns; the order of check, stop, new lease and late write is the point |
| 2 A second check moves the gap | A second check catches a stop in the work only | Compare | Q3: the same worker, two moments of the stop |
| 3 The collector stops each thread | ZGC paused under 0.1 ms; a thread stalled 58 ms | Chart (bars) | Q1: three collectors, one number each |
| 4 The machine can stop a program | 1.47 s of a 1.59 s GC pause was a log write | Chart (bars) | Q1: two parts of one pause (source, not run) |
| 5 Careful workers: 14 times fewer | 3 s pauses: 1,282 stale writes, then 88 | Chart (bars) | Q1: five workers |
| 6 Only the ledger can refuse it | A 10 s lease is safe only until pauses pass 5 s | Chart (bars) | Q1: four lease and pause pairs |

No isometric scene: the parts are about order and numbers. `figshot.cjs dist-04`: 0 problems. Light and dark, wide and
phone, looked at.

## Measured facts (test Mac: Apple M2 Max, 12 cores, OpenJDK 25.0.5)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-dist-01/d4/`.

| Fact in the text | Command |
|---|---|
| Naive timeline: stop at 1,520, lease 1 ends 3,105, B's 12 + 1 updates, A's write at 4,530 | `TimelineDemoKt` |
| Careful: dropped at 4,520; with `careful 1562` the write lands at 4,567 | `-Pargs='careful'`, `-Pargs='careful 1562'` |
| Sweep table: 1,282 / 88 / 88 / 88 / 0 at 3 s; 2 at 500 ms; 24 at 8 s with a 10 s lease; 64 of 88 clobbers | `DamageDemoKt`, three runs, same md5 |
| GC: Serial 331 to 437 ms; G1 log 78 to 114, thread 89 to 137; ZGC log 0.016 to 0.030, thread 6.8 to 58.5 | `GcPauseDemoKt`, three runs. Six Cassandra containers of other lessons were running; the text says so |
| Freeze: stale write first, then a loop gap of 4,042 to 4,106 ms, then lease lost; `PID 1 ignored SIGSTOP` | the box script, three runs with `docker compose -p dist-04 -f env/labbox.yml run --rm -T box bash < freeze.sh`, then `down -v` |
| Reference answer: 15 tests, 0 failures (DamageTest 7, MitigationTest 6, PausePropertyTest 2) | `./gradlew -q :sim:solutionTest --tests 'sfz.dist.l04.*'` |
| Stubs: 15 of 15 fail with `NotImplementedError`; after staleWrites and clobbers 6 of 7 DamageTest pass; after sweep all 7 | the stub with solution parts copied in, then restored (diff clean) |

Facts from sources read in this session:

| Fact | Source |
|---|---|
| G1 is the default; concurrent marking; copies in stop-the-world pauses; `MaxGCPauseMillis=200` is a goal | JDK 25 GC tuning guide, G1 |
| ZGC does expensive work concurrently, no stop over a millisecond, pauses independent of heap size, up to 16 TB | JDK 25 GC tuning guide, ZGC |
| 4.17 s G1 pause on 8 GB; 1.59 s = 0.12 s collection + 1.47 s blocked `write()`; fix: faster disk or tmpfs | LinkedIn engineering post |
| Live migration usually much less than 1 s; clock can jump forward up to about 5 s | Google Compute Engine docs |
| `cpu.cfs_period_us` default 100 ms; throttled threads wait for the next period | Linux kernel docs, CFS bandwidth control |
| `st`: "time stolen from this vm by the hypervisor" | top(1) |
| PID 1 of a namespace gets from inside only signals that it handles | pid_namespaces(7) |

## Changed facts against the old lesson

- GC numbers: old "Serial 360 to 570 ms, G1 67 to 93 ms, ZGC thread 5 to 65 ms"; new runs give 331 to 437, 78 to 114
  (log), and 6.8 to 58.5 ms. The old "12-core MacBook" is now named: Apple M2 Max.
- LinkedIn: the old "11.45 s with an older collector" is cut for length (confirmed in the post, not needed).
- `docker pause` from outside is out; the freeze is `kill -STOP` inside the box (same lesson, Kotlin-only rule).

## Removed claims, with the reason

| Claim | Reason |
|---|---|
| Hard real-time systems: guaranteed slices, worst-case times, bounded collectors, lower throughput | No source read |
| Swapping: database and JVM servers usually run with swap off | No source read |
| Ctrl-Z, debuggers stop a program | Cut for length |
| ZGC allocation stalls in its log | The JDK page read does not use the term |
| "13 stale writes in a row" when the naive worker counts from the reply | Not measured; the text gives the test bound (10 or more) |
| Shenandoah | No source read |

## Spoken lines of the old video

Video `process-pause` (`videos/captions/ProcessPause.vtt`, 5 min 28 s). The numbers of the trace (1,500, 1.6 s,
1,520, 3,105, 3,155, 3,320, 4,520, 4,530, 1.4 s, 13 updates, 1,562, 4,567, fourteen times) agree with the new runs.
No line names a wrong fact. Two lines have no new source: "On a laptop, the check and the write run a millionth of a
second apart" (not measured), and the sleepwalker line (a picture, not a fact).

## Checks

- `python3 site/validate.py content/lessons/dist-04.json`: 0 errors, 1 warning (the info line).
- `figshot.cjs dist-04`: 0 problems.

## Not tested

- The causes of part 4 other than `SIGSTOP` (VM steal, live migration, CPU quota, a blocked disk write): sources only.
- GcPauseDemo on Linux or on a quiet machine.
- The page in the site build.
