"""Lesson stream-04, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/stream04.py

The running example: the payments of a café chain, counted per second and per minute. The demos in
labs/sim/src/demo/kotlin/sfz/stream/l04 run on a pretend clock, so their output is the same on each computer.
Each number comes from a run on the test Mac (Apple M2 Max) or from a source that the text names.
The runs are listed in brief/retrofit/stream-04.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, figure

lab = "labs/sim/src"
read = lambda p: (ROOT / p).read_text()


def kt(name, args=None):
    path = f"{lab}/demo/kotlin/sfz/stream/l04/demo/{name}.kt"
    run = f"./gradlew :sim:demo -Pmain=sfz.stream.l04.demo.{name}Kt" + (f" -Pargs={args}" if args is not None else "")
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(path), "file": path, "run": run}


def kt_part(path, start):
    lines = read(path).splitlines()
    i = next(n for n, l in enumerate(lines) if l.strip().startswith(start))
    ind = len(lines[i]) - len(lines[i].lstrip())
    j = next(n for n, l in enumerate(lines) if n > i and l == " " * ind + "}")
    return {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": "\n".join(l[ind:] for l in lines[i:j + 1]) + "\n", "file": path}


FLINK_WIN = "https://nightlies.apache.org/flink/flink-docs-stable/docs/dev/datastream/operators/windows/"
FLINK_TIME = "https://nightlies.apache.org/flink/flink-docs-stable/docs/concepts/time/"
FLINK_WM = "https://nightlies.apache.org/flink/flink-docs-stable/docs/dev/datastream/event-time/generating_watermarks/"
DATAFLOW = "https://research.google/pubs/the-dataflow-model-a-practical-approach-to-balancing-correctness-latency-and-cost-in-massive-scale-unbounded-out-of-order-data-processing/"
KS_DSL = "https://kafka.apache.org/documentation/streams/developer-guide/dsl-api.html"

# ------------------------------------------------------------------ part 1
S0 = """Count each event by the time stamped in it, its event time, and not by the clock of the program that reads it. A redeploy shows why.

Each tap at a till of the café chain writes an event to Kafka. It holds the card, the shop, the amount and the time of the tap. A consumer counts the payments per second for a chart. The numbers here come from `SpikeDemo`, which runs on a pretend clock:

- The cafés take 100 payments a second.
- The consumer stops at 60 s for a redeploy, and starts again at 120 s.
- Kafka keeps the 6,000 payments of that minute, and the new consumer reads them at 2,000 a second.

The demo counts the same events two ways. By the clock of the consumer, the chart shows 100, then 0 for 60 seconds, then 2,000, 2,000, 2,000, 400, and 100 again. By the time in each event, each second shows 100. The first chart measured the consumer, not the cafés. An alarm at five times the normal rate fires, and a rule that blocks a shop above 1,000 payments a second blocks the chain.

Two clocks are mixed here:

- Event time: when the thing happened. The till stamped it into the event.
- Processing time: when the code reads the event, by the clock of the consumer.

On a quiet day, the two are close, and the mistake costs nothing. They come apart each time events wait. Causes: a redeploy, a slow link, a broker that fails over, a replay, a phone that was offline.

Picture the café branches. Each one posts its paper receipts to head office once a day. A van breaks down for a week, and then seven days of receipts arrive on one morning. Count by the day a receipt lands at head office, and the branch sold nothing for a week. The time printed on each receipt tells the truth: that time is the event time.

Event time has two costs. The stamp comes from the clock of the till. The lesson on wall clocks, monotonic clocks and NTP showed how far such clocks drift. And the clock of the program no longer says when a count is final: a payment of 10:01:07 can arrive a minute later.

Next action: run `SpikeDemo`, and predict the counts by processing time for seconds 120 to 123."""

ROWS0 = [("59 s", 100, "100", "lilac"), ("60 to 119 s", 0, "0 each", "lilac"), ("120 s", 2000, "2,000", "lilac"),
         ("121 and 122 s", 2000, "2,000 each", "lilac"), ("123 s", 400, "400", "lilac"),
         ("124 s", 100, "100", "lilac")]
L0 = ("Bar chart of payments counted per second by processing time around a redeploy: 100 at 59 s, 0 for each second "
      "from 60 to 119 s, 2,000 at 120 s and at 121 and 122 s, 400 at 123 s and 100 at 124 s. By event time, each second is 100.")
FIG0 = figure(
    "A redeploy turns 100 a second into 2,000",
    "Payments counted per second by the clock of the consumer, around one redeploy.",
    bars(ROWS0, 2000, L0, 2), bars(ROWS0, 2000, L0, 2, wide=False),
    "`SpikeDemo` on a pretend clock. Counted by event time, each of these seconds holds 100.")

# ------------------------------------------------------------------ part 2
S1 = """Put each event into windows by its event time. A window is a stretch of event time with a start and an end, and the kind of window decides which events share a count.

"Payments per minute" needs to say which minutes. `WindowsDemo` puts four payments of one card, at 09:10:30, 09:14:20, 09:16:10 and 09:52:00, into four kinds of window:

- Tumbling: fixed size, end to end, lined up with the clock. With 5 minutes, 09:14:20 goes into `[09:10:00, 09:15:00)`. The start is in, the end is out, so each event lands in one window.
- Hopping: fixed size, and a new window each advance. With 5 minutes and an advance of 1 minute, 09:14:20 is in 5 windows.
- Sliding, as Kafka Streams names it: one window for each record, from 5 minutes before it up to it, both ends in. The window `[09:11:10, 09:16:10]` holds 2 payments.
- Session: for each key, a window that goes on while events come and ends after a gap. With a gap of 30 minutes, the demo gave two sessions: 3 events from 09:10:30 to 09:16:10, and 1 event at 09:52:00.

A rule against stolen cards says "two payments on one card within 5 minutes". The taps at 09:14:20 and 09:16:10 are 110 seconds apart, but tumbling windows put them in two windows, so no window sees both. Hopping and sliding windows catch the pair. Hopping pays with 5 counts for each event.

Watch the names. Kafka Streams calls the overlapping kind of fixed size hopping, and keeps "sliding" for the kind with one window for each record. Flink 2.3 calls the overlapping kind of fixed size sliding, with a size and a slide. When somebody says "sliding window", ask which one.

The kinds also differ in what they keep. A tumbling count keeps one number for each key and open window. Hopping keeps one for each overlapping window. Sliding and session windows keep more, and a late event in a gap can join two sessions into one. The lesson "Kafka Streams: tables, state and windows" builds these in a real engine.

Next action: run `WindowsDemo`, and find the two taps that tumbling windows split."""

def timeline(wide):
    W = 700 if wide else 340
    x0, x1 = (60, 640) if wide else (30, 310)
    k = (x1 - x0) / 600                                # 09:10:00 to 09:20:00, in seconds
    at = lambda sec: x0 + sec * k
    sm = "lbl" if wide else "lbl sm"
    s = Svg(W, 214, "Time line from 09:10 to 09:20 with three taps of one card, at 09:10:30, 09:14:20 and 09:16:10. "
                    "Two tumbling windows of 5 minutes split at 09:15: the first holds 2 taps, the second 1 tap, so the "
                    "taps at 09:14:20 and 09:16:10 share no tumbling window. The Kafka Streams sliding window from "
                    "09:11:10 to 09:16:10 holds both.")
    for sec, name, y in [(30, "09:10:30", 22), (260, "09:14:20", 22 if wide else 22), (370, "09:16:10", 22 if wide else 38)]:
        s.text(at(sec), y, name, "cap")
        s.rect(at(sec) - 4, 46, 8, 8, "card peach", rx=4)
    s.line(x0, 60, x1, 60, "axis")
    for sec, name in [(0, "09:10"), (300, "09:15"), (600, "09:20")]:
        s.text(at(sec), 76, name, "cap sm mute")
    s.card(at(0), 86, at(300) - at(0) - 2, 32, "tumbling: 2 taps", "lilac", sm)
    s.card(at(300) + 2, 86, at(600) - at(300) - 2, 32, "tumbling: 1 tap", "lilac", sm)
    s.card(at(300) - 62, 128, 124, 28, "split at 09:15", "acc", "lbl sm")
    s.card(at(71), 168, at(370) - at(71), 32, "sliding: 2 taps", "mint", sm)
    return s.svg()

FIG1 = figure(
    "Tumbling windows split two taps 110 s apart",
    "Three taps of one card, the two tumbling windows of 5 minutes, and one sliding window.",
    timeline(True), timeline(False),
    "From the output of `WindowsDemo`. The fourth tap, at 09:52:00, is off the right edge.")

# ------------------------------------------------------------------ part 3 (the video "watermarks" sits here)
S2 = """A watermark tells the program when a window is complete enough to emit its count. It is a claim in event time: "no more events older than W will come".

The first idea uses processing time: close the minute when the clock of the program passes its end, plus 10 seconds. A redeploy breaks it. The program comes back after 60 seconds, and its clock says that the minute is over. So the window closes before the program reads the backlog. The count goes out as zero.

So the watermark follows event time. The simplest one is the largest event time seen so far, minus an allowance. In receipts: the latest printed time you have, minus a few days for a slow van. When that passes the end of July, you add up July.

Kafka Streams has no separate watermark. Each task tracks its stream time, the largest timestamp it saw, and each window gets a grace period. A window closes when the stream time reaches its end plus the grace. `WatermarkDemo` and the lab use this model. The demo sends one payment a second for 5 minutes, with three stragglers that come 5, 30 and 90 seconds after their window ended. On the test Mac:

- Grace 0: each window closes at its end, and all three stragglers were dropped.
- Grace 10 s: the straggler of 59 s came at 65 s and was counted. Window 0 to 60 closed at 70 s with 61. Two were dropped.
- Grace 60 s: only the straggler 90 s late was dropped, and each count came out a minute later.

A check with Kafka Streams 4.4.0 itself, `TimeWindows.ofSizeAndGrace` in the test driver, gave the same drops: 3, 2 and 1 in its metric `dropped-records-total`.

A watermark is a guess, and it fails in two ways:

- Too fast: an older event still arrives, from a phone that was offline. That is a late event.
- Too slow: in Flink, an operator with several inputs takes the smallest of their event times. One quiet input holds each window open. Flink can mark an input as idle with `withIdleness`.

Next action: run `WatermarkDemo` three times, with grace 0, 10 and 60, and count the drops."""

def fig2(wide):
    return sequence(
        "Sequence with three parties, with 10 seconds of grace: the tills send the events up to 64 seconds. The event of 59 "
        "seconds comes at 65 seconds, and the counter keeps it, because window 0 to 60 stays open until 70. At the event "
        "of 70 seconds, the counter emits 61 for window 0 to 60 to the chart. At 130 it emits 60 for window 60 to 120. "
        "The event of 100 seconds comes at 150 and is dropped.",
        [("Tills", "peach"), ("Counter", "mint"), ("Chart", "sky")],
        [("call", 0, 1, ("events 0 to 64 s", "0 to 64 s")),
         ("call", 0, 1, ("event of 59 s, at 65 s", "59 s, at 65 s")),
         ("note", 1, ("open until 70: counted", "counted")+(), "stone"),
         ("call", 0, 1, ("event of 70 s", "70 s")),
         ("reply*", 1, 2, ("window 0-60: 61", "0-60: 61")),
         ("reply", 1, 2, ("at 130 s, window 60-120: 60", "60-120: 60")),
         ("call", 0, 1, ("event of 100 s, at 150 s", "100 s, at 150 s")),
         ("note", 1, ("closed at 130: dropped", "dropped"), "stone")], wide=wide)

FIG2 = figure(
    "10 s of grace keeps one straggler, drops one",
    "The first 150 seconds of `WatermarkDemo` with grace 10, from the top to the bottom.",
    fig2(True), fig2(False),
    "The run with `-Pargs=10` on the test Mac. The third straggler, 90 s late, is dropped at 270 s.")

# ------------------------------------------------------------------ part 4
S3 = """A late event has three answers: drop it and count the drop, wait for it with a grace period, or emit early and correct later.

A late event arrives after the watermark passed the end of its window plus the grace. The count of that window is already out.

1. Drop it, and count the drop. Kafka Streams does this and counts it in `dropped-records-total`. Flink 2.3 drops late elements unless you set `allowedLateness`, which is 0 by default, and it can send them to a side output with `sideOutputLateData`. Put an alarm on the count: a rising number means a till or a partition is in trouble.
2. Wait, with a grace period. Each window stays open longer, so the result comes later and each window stays in memory longer.
3. Emit early, and correct. A trigger is the rule for when a window emits, which can be before it closes.

`TriggerDemo` shows option 3 for the window 10:00 to 10:05. It fires each minute, then when the watermark passes 10:05, then once for a late event inside the grace. One window gives six results, so the sink must know how they relate. The Dataflow paper (Akidau and others, 2015) names three accumulation modes:

| Mode | The six results | Correct sink |
|---|---|---|
| Discarding | 14, 11, 9, 12, 10, 1 | adds them: 57 |
| Accumulating | 14, 25, 34, 46, 56, 57 | keeps the last for the window: 57 |
| Accumulating and retracting | +14, then -14 +25, up to -56 +57 | applies each pair |

A sink that adds the accumulating results counted 232 for 57 events. Retractions matter when a later step groups again, such as the counts of each shop summed for a city.

Kafka Streams emits a new count for each event unless told otherwise. In the 4.4.0 check, a grace of 10 s gave 298 results for 298 counted events. With `suppress(Suppressed.untilWindowCloses(...))`, it gave one final result for each closed window.

Pick by the cost of a wrong answer. The stolen-card rule wants an early number and accepts a correction. The daily payout to each shop needs the final number.

Next action: run `TriggerDemo`, and predict the total of a sink that adds accumulating results."""

ROWS3 = [("discarding, added", 57, "57", "lilac"), ("accumulating, added", 232, "232", "lilac"),
         ("accumulating, last kept", 57, "57", "lilac"), ("accumulating and retracting", 57, "57", "lilac")]
L3 = ("Bar chart of the total that a sink gets from the six results of one window with 57 events: 57 when it adds "
      "discarding results, 232 when it adds accumulating results, 57 when it keeps the last accumulating result, and "
      "57 when it applies the retractions.")
FIG3 = figure(
    "Adding running totals counts 57 events as 232",
    "The total that a sink keeps from the six results of the window 10:00 to 10:05.",
    bars(ROWS3, 232, L3, 1), bars(ROWS3, 232, L3, 1, wide=False),
    "`TriggerDemo` on a pretend clock. The window holds 57 events.")

WC = f"{lab}/solution/kotlin/sfz/stream/l04/WindowedCounter.kt"
L = {
 "id": "stream-04",
 "format": 2,
 "title": "Time in streams: event time, windows and watermarks",
 "minutes": 50,
 "goal": "By the end, you can count a stream by event time, choose a kind of window, and say what a watermark claims. You can also choose what to do with a late event.",
 "before": [
  {"id": "dist-03", "idea": "A clock on a computer drifts, so a timestamp from another machine can be wrong."},
  {"id": "msg-02", "idea": "Kafka keeps each event in a log, so a consumer that stops reads the backlog when it starts again."}
 ],
 "warmup": {
  "q": "A consumer counts payments per second by its own clock. The cafés take 100 a second. The consumer stops for 60 seconds and then reads the backlog at 2,000 a second. What does the chart show for the first second after the restart?",
  "options": ["100, because each payment has a timestamp", "About 2,000, the speed of the consumer",
              "0, because that minute is over", "6,000, the full backlog at once"],
  "answer": 1,
  "why": "The chart counts what the consumer read in each second, so it shows the speed of the consumer. `SpikeDemo` printed 2,000 for seconds 120, 121 and 122, and 400 for 123. Counted by event time, each second shows 100."
 },
 "sections": [
  {"h": "A restart invents a spike", "body": S0, "figure": FIG0,
   "try": {"title": "Count one redeploy both ways", "minutes": 3,
    "steps": ["Read `SpikeDemo.kt`. It runs on a pretend clock and needs no Docker.",
              "Write the counts by processing time that you expect for seconds 120 to 123.",
              "Run it from the `labs` folder with the command of the box."],
    "code": kt("SpikeDemo"),
    "expect": "```text\nsecond | by processing time | by event time\n    58 |                100 |           100\n    59 |                100 |           100\n    60 |                  0 |           100\n    61 |                  0 |           100\n   119 |                  0 |           100\n   120 |               2000 |           100\n   121 |               2000 |           100\n   122 |               2000 |           100\n   123 |                400 |           100\n   124 |                100 |           100\n   125 |                100 |           100\nmax per second: by processing time 2000, by event time 100\nseconds with zero by processing time: 60\n```\n\nSecond 123 holds the rest of the backlog plus the new payments."}},
  {"h": "Windows cut a stream into counts", "body": S1, "figure": FIG1,
   "try": {"title": "Put four payments into windows", "minutes": 3,
    "steps": ["Read `WindowsDemo.kt`. It puts four payments of one card into four kinds of window.",
              "Write which tumbling windows split two payments less than 5 minutes apart.",
              "Run it with the command of the box."],
    "code": kt("WindowsDemo"),
    "expect": "```text\ntumbling, 5 minutes (aligned to 00:00:00, start included, end excluded):\n  09:10:30 -> [09:10:00, 09:15:00)\n  09:14:20 -> [09:10:00, 09:15:00)\n  09:16:10 -> [09:15:00, 09:20:00)\n  09:52:00 -> [09:50:00, 09:55:00)\nhopping, 5 minutes, advancing by 1 minute (Flink and Beam call this sliding):\n  09:14:20 is in 5 windows: [09:10:00, 09:15:00) [09:11:00, 09:16:00) [09:12:00, 09:17:00) [09:13:00, 09:18:00) [09:14:00, 09:19:00)\nsliding, 5 minutes (Kafka Streams: one window per record, both ends included):\n  [09:05:30, 09:10:30]  holds 1: 09:10:30\n  [09:09:20, 09:14:20]  holds 2: 09:10:30, 09:14:20\n  [09:11:10, 09:16:10]  holds 2: 09:14:20, 09:16:10\n  [09:47:00, 09:52:00]  holds 1: 09:52:00\nsession, 30-minute inactivity gap:\n  09:10:30 to 09:16:10: 3 events\n  09:52:00 to 09:52:00: 1 event\n```"}},
  {"h": "A watermark says when to emit", "body": S2, "figure": FIG2,
   "refs": [{"title": "Flink: timely stream processing", "url": FLINK_TIME, "kind": "docs"},
            {"title": "Flink: generating watermarks", "url": FLINK_WM, "kind": "docs"}],
   "try": {"title": "Close windows with three graces", "minutes": 4,
    "steps": ["Read `WatermarkDemo.kt`. It prints each window when it is final, and each straggler.",
              "Write how many stragglers you expect dropped with grace 0, 10 and 60.",
              "Run it with `-Pargs=0`, then `-Pargs=10`, then `-Pargs=60`."],
    "code": kt("WatermarkDemo", 0),
    "expect": "With `-Pargs=10`:\n\n```text\n1-minute windows, grace 10 s\n  watermark  65 s: event at  59 s counted, window   0- 60 s still open (late: 5 s past its window)\n  watermark  70 s: window   0- 60 s is final, count = 61\n  watermark 130 s: window  60-120 s is final, count = 60\n  watermark 150 s: event at 100 s DROPPED, window  60-120 s already closed (late: 30 s past its window)\n  watermark 190 s: window 120-180 s is final, count = 60\n  watermark 250 s: window 180-240 s is final, count = 60\n  watermark 270 s: event at 130 s DROPPED, window 120-180 s already closed (late: 90 s past its window)\n  end of input: still open [240-300 s]\ndropped as late: 2\n```\n\nWith `-Pargs=0`, the last line is `dropped as late: 3`. With `-Pargs=60`, it is `dropped as late: 1`, and window 0 to 60 is final at 120 s."}},
  {"h": "Drop, wait or correct a late event", "body": S3, "figure": FIG3,
   "refs": [{"title": "Flink: windows", "url": FLINK_WIN, "kind": "docs"},
            {"title": "The Dataflow Model (2015)", "url": DATAFLOW, "kind": "read"}],
   "try": {"title": "One window, six results", "minutes": 3,
    "steps": ["Read `TriggerDemo.kt`. The window 10:00 to 10:05 fires early, on time, and once late.",
              "Write the total of a sink that adds each accumulating result.",
              "Run it with the command of the box."],
    "code": kt("TriggerDemo"),
    "expect": "```text\nfires  why                                    discarding  accumulating  accumulating and retracting\n10:01  early (1 min of processing time)               14            14  +14\n10:02  early                                          11            25  -14, +25\n10:03  early                                           9            34  -25, +34\n10:04  early                                          12            46  -34, +46\n10:05  on time: the watermark passed 10:05            10            56  -46, +56\n10:06  late event, inside the grace period             1            57  -56, +57\n\na sink that adds up what it receives gets the right total from discarding: 57\na sink that adds up accumulating panes counts the same events again: 232\na sink that upserts by window keeps the last accumulating pane: 57\n```"}}
 ],
 "analogy": "Picture the café branches posting their paper receipts to head office. Each bundle travels alone, so receipts can arrive late and out of order. The time printed on a receipt is the event time, and the day it lands at head office is the processing time.\n\nTo add up July, head office waits until the latest printed time passes the end of July, plus a few days. That is the watermark with its grace. A July receipt that comes after July is added up is a late event. The picture breaks at triggers: nobody phones a running total of receipts each evening, but a stream program does.",
 "in_your_world": "Look at each dashboard that counts per minute and ask which clock it uses. A spike right after each deploy is the mark of processing time. In a Kafka Streams app, find the grace of each window and the metric `dropped-records-total`, and put an alarm on it.",
 "mistake": "The usual mistake is a window with no grace. In tests the events come in order, so nothing is dropped. With real traffic, each hiccup sends events after the watermark, and the totals are low with no error. Set a grace from the measured delay of your inputs, and watch the drop metric.",
 "compare": {
  "title": "One count per minute: two clocks",
  "a": {"label": "Processing time", "lang": "kotlin", "title": "the clock of the consumer",
        "src": "val second = clock.millis() / 1000          // when we read it\ncounts.merge(second, 1, Int::plus)\n// a redeploy shows 0, then 2,000 a second\n"},
  "b": {"label": "Event time", "lang": "kotlin", "title": "the stamp in the event",
        "src": "val second = event.eventTime / 1000         // when it happened\ncounts.merge(second, 1, Int::plus)\n// each second shows 100; now a watermark must say when it is final\n"},
  "note": "The code is the same except for one value. Processing time gives a final count at once and a wrong chart after each pause. Event time gives the true chart, and it needs a watermark and a grace."
 },
 "worked": {
  "title": "Choose a grace from the stragglers",
  "steps": [
   {"say": "List how late each straggler came, after the end of its window.", "lang": "text",
    "code": "59 s at 65 s   -> 5 s late\n100 s at 150 s -> 30 s late\n130 s at 270 s -> 90 s late"},
   {"say": "A straggler counts if its lateness is below the grace. Count the drops for each grace.", "lang": "text",
    "code": "grace 0  -> 3 dropped\ngrace 10 -> 2 dropped\ngrace 60 -> 1 dropped"},
   {"say": "Each grace also delays each result by the same amount. Weigh the drops against the delay.", "lang": "text",
    "code": "grace 10 -> window 0-60 final at 70 s\ngrace 60 -> window 0-60 final at 120 s"},
   {"say": "Choose 60 s if the counts pay the shops, and keep an alarm on the one drop. Choose 10 s for a dashboard.", "lang": "text",
    "code": "WatermarkDemo -Pargs=0, 10, 60: dropped as late 3, 2, 1"}
  ]
 },
 "lab": {
  "title": "Windows, a watermark and late events",
  "minutes": 12,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/stream/l04/Windows.kt", f"{lab}/main/kotlin/sfz/stream/l04/WindowedCounter.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.stream.l04.*'",
  "steps": [
   "Run the tests from the `labs` folder. They need no Docker. On the test Mac, all 16 tests failed.",
   "In `Windows.kt`, write `tumbling` and `hopping`. The redeploy tests then pass.",
   "Write `sessions`: sort the times, and start a new session after each gap above the limit.",
   "In `WindowedCounter.kt`, write `onEvent` and `flush`. Run until all 16 tests pass."
  ],
  "hints": [
   "A window is closed when `end + graceMs <= watermark`. Check it after you raise the watermark with this event.",
   "Keep the open counts in a `TreeMap` keyed by (window start, key), so the earliest windows close first.",
   "`hopping`: start at `t - t % advanceMs`, and step back by `advanceMs` while the window still holds `t`."
  ],
  "done_when": "All 16 tests in `WindowsTest` and `TimeTest` pass."
 },
 "drill": {
  "title": "Write onEvent from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write `onEvent` of the windowed counter. It raises the watermark, drops a late event, counts the event and closes each window that is due. Then compare it with the answer of the lab.",
  "answer": kt_part(WC, "fun onEvent(")
 },
 "recap": [
  "Count by event time, the stamp in each event; processing time measures the consumer, and a redeploy turns 100 a second into 2,000.",
  "A window is a stretch of event time; tumbling windows split two taps 110 s apart, and hopping or sliding windows catch them.",
  "A watermark claims that no older events will come; in Kafka Streams, a window closes at its end plus the grace.",
  "A late event is dropped, waited for with grace, or corrected by a trigger, and a sink must know the accumulation mode."
 ],
 "quiz": [
  {"q": "A program adds up the payments of each shop per day by its own clock. A batch of last night's payments arrives after midnight. Where do they count?",
   "options": ["In the day when they happened", "Nowhere, because they are late",
               "In both days", "In today, the day the program read them"],
   "answer": 3,
   "why": "By processing time, each payment counts in the second, minute or day that the program read it. So last night's payments count in today. Count by event time to put them in the day that they happened."},
  {"q": "A rule says \"two payments on one card within 5 minutes\". Taps come at 09:14:20 and 09:16:10. Which windows of 5 minutes see both?",
   "options": ["Tumbling windows only", "Hopping and sliding windows",
               "No kind of window", "Session windows only, with a gap of 1 minute"],
   "answer": 1,
   "why": "Tumbling windows split the taps at 09:15:00. Hopping windows of 5 minutes with an advance of 1 minute and the sliding window `[09:11:10, 09:16:10]` hold both. A session gap of 1 minute splits them, because they are 110 s apart."},
  {"q": "A Flink job reads 12 partitions. One partition gets no events for an hour. What happens to the windows?",
   "options": ["They stay open, because the operator takes the smallest event time", "They close on time",
               "They close early", "Flink drops the quiet partition"],
   "answer": 0,
   "why": "An operator with several inputs takes the minimum of their event times. A quiet input does not move, so it holds each window open. `withIdleness` marks it as idle, so it stops holding the watermark back."},
  {"q": "A projection rebuilds a read model by replaying old events. Which clock must a windowed count in it use?",
   "options": ["Processing time, the clock of the replay", "Event time, the time in each event",
               "The clock of the broker", "No clock, because a replay has no windows"],
   "answer": 1,
   "why": "A replay reads months of events in minutes. By processing time, the full history counts in a few windows of today. Event time puts each event in its own window, so the rebuild gives the same answer each time.",
   "from": "stream-03"},
  {"q": "With 1-minute tumbling windows in Kafka Streams, which change keeps events that come up to 20 s after their window ends?",
   "options": ["Windows of 2 minutes", "A hopping advance of 20 s",
               "A grace of 20 s or more", "`suppress` until the window closes"],
   "answer": 2,
   "why": "The grace keeps each window open after its end, so an event up to that late is still counted. `suppress` only holds back results until the window closes; it does not keep late events."}
 ],
 "terms": [
  {"term": "Event time", "plain": "When the thing happened, stamped into the event."},
  {"term": "Processing time", "plain": "When the program reads the event, by its own clock."},
  {"term": "Window", "plain": "A stretch of event time with a start and an end: tumbling, hopping, sliding or session."},
  {"term": "Watermark", "plain": "A claim that no events older than a time W will come. In Kafka Streams, the stream time with a grace."},
  {"term": "Grace period", "plain": "Extra time that a window stays open after its end, for stragglers."},
  {"term": "Late event", "plain": "An event that arrives after its window closed. Engines drop it by default."},
  {"term": "Trigger", "plain": "The rule for when a window emits a result, which can be before it closes."},
  {"term": "Accumulation mode", "plain": "How the results of one window relate: discarding, accumulating, or accumulating and retracting."}
 ],
 "explain_back": {
  "prompt": "A teammate asks why the payments chart spikes after each deploy, and how to fix it. Explain it.",
  "answer": "The chart counts by processing time, so it measures how fast the consumer reads. During the deploy nothing is read, and afterwards the backlog comes at full speed. Count by the event time in each payment, so each second shows what the cafés did. Then a watermark decides when each window is final: Kafka Streams closes a window at its end plus a grace, and it drops later events and counts them in a metric."
 },
 "deeper": {
  "minutes": 10,
  "body": "The Dataflow paper asks four questions. What is computed? Where in event time? When in processing time do results come out? How do later results relate to earlier ones? Each part of this lesson answers one of them.\n\nThe lesson \"Streaming in Spark: Structured Streaming and watermarks\" shows how another engine sets its watermark."
 },
 "sources": [
  {"title": "The Dataflow Model (Akidau and others, 2015)", "url": DATAFLOW},
  {"title": "Flink 2.3: windows", "url": FLINK_WIN},
  {"title": "Flink 2.3: timely stream processing", "url": FLINK_TIME},
  {"title": "Flink 2.3: generating watermarks", "url": FLINK_WM}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/stream04_stage.py), added by another agent
from stream04_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/stream-04.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
