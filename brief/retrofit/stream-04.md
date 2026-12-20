# stream-04 Time in streams: event time, windows and watermarks (format 2)

Generator: `brief/gen/stream04.py`. Record: `content/lessons/stream-04.json`. Old record (format 1): 4 sections with an
aside, a stepper, flashcards, an opening and a closing. Ids, title and the order of the parts stay the same. Part 3
(index 2) keeps the subject of the video `watermarks`.

## What changed

- 4 parts, 1,500 words of prose (388, 363, 371, about 380). Each part starts with the answer and ends with "Next action:".
- Each part now has a figure. The old lesson had one figure and a stepper. The sequence figure the brief asks for is in
  part 3: a watermark closes a window while late events arrive.
- New measured fact: a check against Kafka Streams 4.4.0 (`TopologyTestDriver`, scratch program
  `ks04/src/GraceCheck.java`, same three stragglers, one payment a second). It dropped 3, 2 and 1 events with grace
  0, 10 and 60 s, read from `dropped-records-total`. Without `suppress` it emitted one result per counted event (297,
  298, 299). With `suppress(untilWindowCloses)` it emitted one result for each closed window.
- The Flink facts are now sourced from the Flink 2.3 docs, read now: allowed lateness 0 by default, `sideOutputLateData`,
  sliding = size and slide, an operator takes the minimum of its inputs, `withIdleness`. The Dataflow facts (four
  questions, too fast and too slow, three accumulation modes) come from the VLDB 2015 PDF, read now.
- Dropped (no run, no source read now): the phone app that records three times and corrects its clock, Spark's
  watermark formula (Go deeper now only links the Spark lesson), the aside about end markers from each till, the
  daily batch job that fixes stragglers at night, "Kafka keeps every event for days", and "batch jobs always worked
  this way".
- Lab: same files, same 16 tests, 4 steps, 3 hints. No lab code, test or solution changed.
- Minutes: 50, an estimate: 1,500 words (11.5), try boxes (13), lab 4 steps (12), quiz 5, drill 5, video about 5.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Spike | A redeploy turns 100 a second into 2,000 | Bars | Q3: counts per second, compared; the accent is the first spike second |
| 2 Windows | Tumbling windows split two taps 110 s apart | Timeline (Svg) | Q3 no, Q4 no; the events have a place on a time axis, and window edges decide which share a count |
| 3 Watermark | 10 s of grace keeps one straggler, drops one | Sequence | Q4: the tills, the counter and the chart take turns; the order of events, close and emit is the point (watermark and late event, as the brief asks) |
| 4 Late events | Adding running totals counts 57 events as 232 | Bars | Q3: four totals from one window, compared. The six results per mode are a Markdown table in the text |

No isometric scene: the windows and the watermark live on a time axis, not in a place.
figshot: 0 problems. Wide and phone, light and dark, all looked at.

## Analogy

Café branches post their paper receipts to head office: the time printed on a receipt is the event time, and the day
it lands at head office is the processing time. The latest printed time plus a few days is the watermark with its
grace. A receipt already stands for a payment row in this course. The writer first chose postcards, but net-06 uses
postcards for UDP, so the coordinator changed the picture (one picture per idea). The old video `watermarks` still
uses postcards. The picture breaks at triggers, and the text says so.

## Measured facts

Test Mac: Apple M2 Max. Demos run from `labs` with `./gradlew -q :sim:demo -Pmain=sfz.stream.l04.demo.<Name>Kt`. They
use a pretend clock, so no timings. Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-stream-01/r04_demos.txt`
and `r04_ks.txt`.

| Fact | Result |
|---|---|
| SpikeDemo | 100, 0 for 60 s, 2000, 2000, 2000, 400, 100; by event time 100 |
| WindowsDemo | output as in the try box (tumbling split at 09:15, 5 hopping windows, sliding holds 2, two sessions) |
| WatermarkDemo grace 0 / 10 / 60 | dropped 3 / 2 / 1; with grace 10, window 0 to 60 final at 70 s with 61; with grace 60, final at 120 s |
| TriggerDemo | discarding sum 57, accumulating added 232, kept last 57 |
| Kafka Streams 4.4.0 check | drops 3 / 2 / 1 in `dropped-records-total`; 297 / 298 / 299 results; with suppress 4 / 4 / 3 results |
| Lab | solutionTest 16 pass (WindowsTest 5, TimeTest 11); stubs 16 completed, 16 failed |

Sources read now: Flink 2.3 windows, timely stream processing, generating watermarks; the Dataflow Model (VLDB 2015).

## Not tested

- Flink itself, including idleness and side outputs. Those facts come from the docs only.
- Kafka Streams against a broker (the check used the test driver), and `SlidingWindows` and `SessionWindows` in Kafka
  Streams. Their names and boundaries come from the demo labels only.
- No Docker was needed for this lesson, so ports 56330 to 56339 were not used.

## Video `watermarks` (section 2): spoken lines that are now wrong or not in the lesson

- "It's like refusing to add up July until every friend has sent a card, including the one who never writes." This
  is fine as a picture, but the lesson now names the Flink fix, `withIdleness`, from the docs.
- "In Kafka Streams, in Java and Kotlin, it's one line." stream-04 is not a pairs lesson, and the lab is Kotlin only.
- All the numbers spoken in the video match `WatermarkDemo`: 61 at 70 s, 60 at 130 s, the drop at 150 s, two drops
  with 10 s, one with 60 s, and the quick check with 115 s counted.
