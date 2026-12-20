#!/usr/bin/env python3
"""The story video of stream-04, "Time in streams: event time, windows and watermarks": writes
content/story/stream-04.json (rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/stream04_stage.py):
the same head office, the same clerk and the same objects, and it plays alone.

The plan:
- The place: the head office of your coffee chain. The branches post their paper receipts by van, and Omar counts the payments per second for the chart on the wall.
- The people: Omar, the head-office clerk who counts (the stream program). The branches and their van bring the receipts (the producers, Kafka and the network).
- The stake: Omar steps out for one minute (a redeploy), then reads the backlog at 2,000 a second. The chart shows a spike that never was, the alarm rings, and a rule at 1,000 a second blocks the chain.
- Steps 1 to 4 (part 1): 100 payments a second; the redeploy from 60 s to 120 s and the counts 2000, 2000, 2000, 400 (SpikeDemo); event time against processing time (Event and countPerWindow); the costs of event time: a drifting till clock, and no clock that says when a count is final.
- Steps 5 to 8 (part 2): tumbling trays of 5 minutes (Windows.tumbling); two taps 110 s apart land in two trays; hopping (5 windows), sliding and session windows (WindowsDemo); the names differ in Kafka Streams and Flink, and the state that each kind keeps.
- Steps 9 to 12 (part 3): the first fix closes a tray by Omar's own clock and sends zero; the watermark: the latest printed time minus an allowance, stream time plus grace in Kafka Streams (WindowedCounter); three stragglers and grace 0, 10 and 60: 3, 2 and 1 dropped, the same in Kafka Streams 4.4.0; too fast (a late event) or too slow (an idle input in Flink).
- Steps 13 to 15 (part 4): drop and count, or wait; early results and corrections: a sequence diagram of six results, discarding, accumulating, retracting, and 232 for 57; Kafka Streams gives 298 results, suppress gives one for each window; pick by the cost of a wrong answer.
- Step 16: how to do it on your computer (16 tests fail, then pass).
- The first fix that fails: close each tray when Omar's own clock passes its end plus 10 s. After a redeploy, his clock says the minute is over before he reads the backlog, so the count goes out as zero.
- The turn: count by the printed time, and close a tray when the latest printed time passes its end plus a grace (the watermark).
- The real thing: SpikeDemo, WindowsDemo, WatermarkDemo and TriggerDemo output, Event and countPerWindow, Windows.tumbling and hopping, WindowedCounter.onEvent, and the Kafka Streams check, in code panels.
- The cost or the limit: grace delays each result and holds state; a late event after the grace is dropped; early results need a sink that knows the mode; a quiet input holds a watermark back.
- The return: at the next redeploy, the chart stays at 100 a second. In your code, look for the clock of each chart, the grace of each window, and an alarm on dropped-records-total.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from stream04_stage import STAGE, ALL, rate, FLAT, GAP, SPIKE, WM   # noqa: E402
from flat import seq                                                  # noqa: E402

LAB = ROOT / "labs/sim/src"
RUN = ROOT / "brief/gen/runs/stream-04"
LESSON = json.loads((ROOT / "content/lessons/stream-04.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    c = t.get("code", {}) or {}
    return c.get("src", "") + "\n" + c.get("run", "") + "\n" + t.get("expect", "")


SRC = {
    "st": (LAB / "solution/kotlin/sfz/stream/l04/Streams.kt").read_text(),
    "win": (LAB / "solution/kotlin/sfz/stream/l04/Windows.kt").read_text(),
    "wc": (LAB / "solution/kotlin/sfz/stream/l04/WindowedCounter.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    "task": "cd labs && ./gradlew :sim:test --tests 'sfz.stream.l04.*'",
}
for f in RUN.glob("*.txt"):
    SRC["run_" + f.stem] = f.read_text()


def cut(where, *lines):
    """A panel: each line, without its indent and without a "..." at either end, is in one of the sources `where`."""
    keys = where.split()
    for l in lines:
        core = l.strip()
        core = core[3:].strip() if core.startswith("...") else core
        core = core[:-3].strip() if core.endswith("...") else core
        if core and not any(core in SRC.get(k, "") for k in keys):
            raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


VO, OA, OB, AC, BC = "vo", "oa", "ob", "ac", "bc"
BASE = ["van", "omar", "chart", "alarm", "bin"]
TRAYS = ["van", "omar", "trayA", "trayB", "chart", "card"]
EMPTY = {"trayA": {"total": "", "receipts": 1}, "trayB": {"total": "", "receipts": 1}}

things = json.loads(json.dumps(STAGE["things"]))

SEQ_TRIGGER = seq(["Window", "Omar", "Chart"], [
    {"from": "Omar", "to": "Chart", "label": "10:01 early: 14"},
    {"from": "Omar", "to": "Chart", "label": "10:02 early: 25"},
    {"from": "Omar", "to": "Chart", "label": "10:03 early: 34"},
    {"from": "Omar", "to": "Chart", "label": "10:04 early: 46"},
    {"from": "Window", "to": "Omar", "label": "watermark passes 10:05"},
    {"from": "Omar", "to": "Chart", "label": "10:05 on time: 56"},
    {"from": "Omar", "to": "Chart", "label": "10:06 late: 57"},
], label="One window of five minutes sends six accumulating results: four early, one on time, one late")

STORY = {
    "slug": "stream-04", "lesson": "stream-04", "section": 0,
    "title": "Printed time, trays and a watermark: time in streams",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": STAGE["slots"],
    "things": things,
    "links": STAGE["links"],
    "steps": [
        # ================= part 1: a restart invents a spike
        {"part": 0, "title": "Omar counts receipts for the chart",
         "chips": ["Each tap is an event in Kafka", "100 payments a second", "A chart per second"],
         "show": BASE, "set": {"chart": FLAT},
         "beats": [
             {"say": "This is the head office of your coffee chain. Each tap at a till writes a receipt: the card, the shop, the amount and the time.",
              "mark": ["van"], "move": [[VO, "req", 0], [VO, "req", 600]]},
             {"say": "The van brings the receipts to Omar. In the code, each receipt is an event in Kafka, and Omar is the consumer that counts them.",
              "mark": ["omar"], "notes": [["top", "Omar: the consumer", "sand"]]},
             {"say": "Omar counts the payments in each second for the chart on the wall. The branches take 100 payments a second.",
              "voice": "Omar counts the payments in each second for the chart on the wall. The branches take one hundred payments a second.",
              "mark": ["chart"], "move": [[VO, "req", 0], [VO, "req", 500]], "notes": [["top", "100 payments a second", "plain"]]},
             {"say": "An alarm rings at five times the normal rate. A rule blocks a shop above 1,000 payments a second.",
              "voice": "An alarm rings at five times the normal rate. A rule blocks a shop above one thousand payments a second.",
              "mark": ["alarm"]},
             {"say": "Today, Omar must step out for one minute. What can a short break do to a chart?",
              "mark": ["omar"]},
         ]},
        {"part": 0, "title": "A one-minute break draws a spike",
         "chips": ["`SpikeDemo`, a pretend clock", "6,000 receipts wait", "2,000 a second, then the alarm"],
         "show": BASE, "set": {"chart": FLAT},
         "code": {"title": "SpikeDemo, test Mac", "lines": cut("box1",
             "second | by processing time | by event time",
             "    59 |                100 |           100",
             "    60 |                  0 |           100",
             "   119 |                  0 |           100",
             "   120 |               2000 |           100",
             "   122 |               2000 |           100",
             "   123 |                400 |           100",
             "   124 |                100 |           100")},
         "beats": [
             {"say": "Omar stops at 60 seconds for a redeploy, and starts again at 120 seconds. The chart shows 0 for that minute.",
              "voice": "Omar stops at sixty seconds for a redeploy, and starts again at one hundred twenty seconds. The chart shows zero for that minute.",
              "mark": ["omar"], "dim": ["omar"], "set": {"chart": GAP}, "line": [2, 3], "notes": [["top", "away for 60 s", "plain"]]},
             {"say": "Kafka keeps the 6,000 payments of that minute. Make a guess: what does the chart show when Omar comes back?",
              "voice": "Kafka keeps the six thousand payments of that minute. Make a guess: what does the chart show when Omar comes back?",
              "mark": ["van"], "set": {"chart": GAP, "van": {"load": True}}},
             {"say": "Omar reads the backlog at 2,000 a second. The chart shows 2,000, 2,000, 2,000, then 400.",
              "voice": "Omar reads the backlog at two thousand a second. The chart shows two thousand, two thousand, two thousand, then four hundred.",
              "mark": ["chart"], "set": {"chart": SPIKE}, "line": [4, 5, 6], "move": [[VO, "heavy", 0]]},
             {"say": "The alarm rings, and the rule at 1,000 a second blocks the whole chain.",
              "voice": "The alarm rings, and the rule at one thousand a second blocks the whole chain.",
              "mark": ["alarm"], "set": {"chart": SPIKE, "alarm": {"ringing": True}},
              "notes": [["top", "a spike that never was", "danger"]]},
             {"say": "But by the printed time, each second shows 100. The chart measured Omar, not the coffee shops.",
              "voice": "But by the printed time, each second shows one hundred. The chart measured Omar, not the coffee shops.",
              "mark": ["chart"], "set": {"chart": SPIKE, "alarm": {"ringing": True}}, "line": [0, 7]},
         ]},
        {"part": 0, "title": "Each receipt carries its own time",
         "chips": ["`eventTime` and `processingTime`", "Event time: when it happened", "The clocks part when events wait"],
         "show": BASE, "set": {"chart": FLAT},
         "code": {"title": "Streams.kt", "lines": cut("st",
             "data class Event(val key: String,",
             "  val eventTime: Long,",
             "  val processingTime: Long)",
             "fun countPerWindow(events: List<Event>,",
             "  sizeMs: Long, clock: (Event) -> Long)",
             "  events.groupingBy {",
             "    Windows.tumbling(clock(it), sizeMs) }")},
         "beats": [
             {"say": "Two clocks are mixed here. Event time is when the thing happened: the till printed it on the receipt.",
              "mark": ["van"], "line": [1], "notes": [["top", "event time: printed", "sand"]]},
             {"say": "Processing time is when the code reads the event, by the clock of the consumer.",
              "mark": ["omar"], "line": [2], "notes": [["top", "processing time: read", "sand"]]},
             {"say": "In the lab, each event carries both times, and the count takes the clock as a parameter.",
              "mark": ["omar"], "line": [0, 3, 4, 5, 6]},
             {"say": "On a quiet day, the two are close. They come apart each time events wait: a redeploy, a slow link, a replay, or a phone that was offline.",
              "mark": ["van"]},
             {"say": "Picture a van that breaks down for a week. Count by the day of arrival, and the branch sold nothing for a week.",
              "mark": ["van"], "set": {"van": {"load": True}}, "move": [[VO, "heavy", 0]], "notes": [["left", "count by the printed time", "mint"]]},
         ]},
        {"part": 0, "title": "Event time is true, but never final",
         "chips": ["The stamp is from the till", "Till clocks drift", "A payment can come late"],
         "show": BASE, "set": {"chart": FLAT},
         "beats": [
             {"say": "So Omar counts by the printed time, and each second shows 100. Event time has two costs.",
              "voice": "So Omar counts by the printed time, and each second shows one hundred. Event time has two costs.",
              "mark": ["chart"], "notes": [["top", "100 in each second", "mint"]]},
             {"say": "First, the stamp comes from the clock of the till, and such clocks drift.",
              "mark": ["van"]},
             {"say": "Second, the clock of Omar no longer says when a count is final. A payment of 10:01:07 can arrive a minute later.",
              "voice": "Second, the clock of Omar no longer says when a count is final. A payment of seven seconds past ten oh one can arrive a minute later.",
              "mark": ["omar"], "move": [[VO, "req", 0]], "notes": [["top", "a receipt a minute late", "danger"]]},
             {"say": "So Omar needs two things: places for the counts, and a rule for when a count is done.",
              "mark": ["omar"]},
         ]},
        # ================= part 2: windows cut a stream into counts
        {"part": 1, "title": "Trays of five minutes, end to end",
         "chips": ["Tumbling windows", "Start in, end out", "One window for each event"],
         "show": TRAYS, "set": dict(EMPTY, chart=FLAT, card=WM("max -", "grace -")),
         "code": {"title": "Windows.kt", "lines": cut("win",
             "fun tumbling(t: Long, sizeMs: Long)",
             "  val start = t - t % sizeMs",
             "  // round down: 59,999 -> 0, ...",
             "  return Window(start, start + sizeMs)",
             "  // start included, end excluded")},
         "beats": [
             {"say": "Omar sorts the receipts into trays by printed time. In the code, each tray is a window: a stretch of event time with a start and an end.",
              "mark": ["trayA", "trayB"], "move": [[VO, "req", 0], [OA, "write", 600]], "notes": [["top", "a tray is a window", "sand"]]},
             {"say": "The simple kind is tumbling: a fixed size, end to end, lined up with the clock. His trays are five minutes long.",
              "mark": ["trayA"], "line": [0]},
             {"say": "The lab rounds the time down to the start of its window. So 59,999 milliseconds goes to the window at 0.",
              "voice": "The lab rounds the time down to the start of its window. So a time just under sixty thousand milliseconds goes to the window at zero.",
              "mark": ["trayA"], "line": [1, 2]},
             {"say": "The start is in, and the end is out. So each receipt lands in exactly one tray.",
              "mark": ["trayB"], "line": [3, 4], "move": [[OB, "write", 0]]},
         ]},
        {"part": 1, "title": "Two taps 110 seconds apart land in two trays",
         "chips": ["`09:14:20` and `09:16:10`", "Two taps on one card", "No tray sees the pair"],
         "show": TRAYS, "set": dict(EMPTY, chart=FLAT, card=WM("max -", "grace -")),
         "code": {"title": "WindowsDemo, test Mac", "lines": cut("box2",
             "tumbling, 5 minutes (aligned to 00:00:00,",
             "  ... start included, end excluded):",
             "  09:10:30 -> [09:10:00, 09:15:00)",
             "  09:14:20 -> [09:10:00, 09:15:00)",
             "  09:16:10 -> [09:15:00, 09:20:00)",
             "  09:52:00 -> [09:50:00, 09:55:00)")},
         "beats": [
             {"say": "A rule against stolen cards says: two payments on one card within five minutes.",
              "mark": ["omar"], "notes": [["top", "two taps in five minutes", "plain"]]},
             {"say": "One card taps at 09:14:20, and again at 09:16:10. Make a guess: does a tray see both taps?",
              "voice": "One card taps at fourteen minutes twenty past nine, and again at sixteen minutes ten past nine. Make a guess: does a tray see both taps?",
              "mark": ["trayA", "trayB"], "line": [3, 4], "set": {"trayA": {"total": "1"}, "trayB": {"total": "1"}},
              "move": [[OA, "write", 0], [OB, "write", 800]]},
             {"say": "No. The first tap goes to the tray that ends at 09:15, the second to the next tray.",
              "voice": "No. The first tap goes to the tray that ends at a quarter past nine, the second to the next tray.",
              "mark": ["trayA"], "line": [3, 4], "set": {"trayA": {"total": "1", "bad": True}, "trayB": {"total": "1", "bad": True}}},
             {"say": "The taps are 110 seconds apart, but no tray holds both. So the rule sees no pair.",
              "voice": "The taps are one hundred ten seconds apart, but no tray holds both. So the rule sees no pair.",
              "mark": ["trayB"], "set": {"trayA": {"total": "1", "bad": True}, "trayB": {"total": "1", "bad": True}},
              "notes": [["top", "the stolen card gets through", "danger"]]},
         ]},
        {"part": 1, "title": "Overlapping trays catch the pair, at a price",
         "chips": ["Hopping: 5 windows an event", "Sliding: one window a record", "Session: ends after a gap"],
         "show": TRAYS, "set": dict(EMPTY, chart=FLAT, card=WM("max -", "grace -")),
         "code": {"title": "WindowsDemo, test Mac", "lines": cut("box2",
             "hopping, 5 minutes, advancing by 1 minute",
             "  09:14:20 is in 5 windows: ...",
             "sliding, 5 minutes (Kafka Streams: ...",
             "  [09:11:10, 09:16:10]  holds 2: ...",
             "session, 30-minute inactivity gap:",
             "  09:10:30 to 09:16:10: 3 events",
             "  09:52:00 to 09:52:00: 1 event")},
         "beats": [
             {"say": "Hopping trays have a fixed size, and a new tray starts each advance. With an advance of one minute, a receipt is in five trays.",
              "mark": ["trayA", "trayB"], "line": [0, 1], "set": {"trayA": {"total": "2"}, "trayB": {"total": "2"}},
              "move": [[OA, "write", 0], [OB, "write", 300]]},
             {"say": "Hopping trays catch the pair. The price is five counts for each receipt.",
              "mark": ["trayA"], "set": {"trayA": {"total": "2"}, "trayB": {"total": "2"}}, "notes": [["top", "5 counts a receipt", "plain"]]},
             {"say": "A sliding window, as Kafka Streams names it, is one window for each record, from five minutes before it. One of them held both taps.",
              "mark": ["trayB"], "line": [2, 3], "set": {"trayA": {"total": "2"}, "trayB": {"total": "2"}}},
             {"say": "A session window goes on while receipts come, and ends after a gap. With a gap of thirty minutes, the card had two sessions.",
              "mark": ["trayA", "trayB"], "line": [4, 5, 6], "set": {"trayA": {"total": "3"}, "trayB": {"total": "1"}}},
         ]},
        {"part": 1, "title": "Ask which window a sliding window is",
         "chips": ["Kafka Streams: hopping", "Flink 2.3: sliding", "Sessions keep the most"],
         "show": TRAYS, "set": dict(EMPTY, chart=FLAT, card=WM("max -", "grace -")),
         "code": {"title": "Windows.kt, hopping", "lines": cut("win",
             "fun hopping(t: Long, sizeMs: Long,",
             "  advanceMs: Long): List<Window> {",
             "  val last = t - t % advanceMs",
             "  return generateSequence(last) {",
             "    it - advanceMs }",
             "    .takeWhile { it >= 0 &&",
             "      it + sizeMs > t }")},
         "beats": [
             {"say": "Watch the names: Kafka Streams calls overlapping trays of fixed size hopping. Flink 2.3 calls the same kind sliding.",
              "voice": "Watch the names: Kafka Streams calls overlapping trays of fixed size hopping. Flink two point three calls the same kind sliding.",
              "mark": ["trayA", "trayB"], "notes": [["top", "sliding? ask which one", "danger"]]},
             {"say": "In the lab, `hopping` starts at the latest window start. It steps back one advance while the window still holds the time.",
              "voice": "In the lab, hopping starts at the latest window start. It steps back one advance while the window still holds the time.",
              "mark": ["trayA"], "line": [0, 1, 2, 3, 4, 5, 6]},
             {"say": "The kinds also differ in what they keep. A tumbling count keeps one number for each key and open tray.",
              "mark": ["trayA"]},
             {"say": "Hopping keeps one for each overlapping tray. Sessions keep more, and a late receipt in a gap can join two sessions.",
              "mark": ["trayB"]},
             {"say": "Now the real question: when is a tray done, so that Omar can send its count?",
              "mark": ["card"]},
         ]},
        # ================= part 3: a watermark says when to emit
        {"part": 2, "title": "Omar's own clock closes a tray too early",
         "chips": ["Close at the end plus 10 s", "By processing time", "The count goes out as 0"],
         "show": ALL, "set": dict(EMPTY, chart=FLAT, card=WM("max -", "grace -")),
         "beats": [
             {"say": "Omar tries a first fix: close each one-minute tray when his own clock passes its end, plus 10 seconds.",
              "voice": "Omar tries a first fix: close each one-minute tray when his own clock passes its end, plus ten seconds.",
              "mark": ["trayA"], "notes": [["top", "first fix: Omar's clock", "plain"]]},
             {"say": "Then comes the next redeploy. Omar is away for 60 seconds.",
              "voice": "Then comes the next redeploy. Omar is away for sixty seconds.",
              "mark": ["omar"], "dim": ["omar"]},
             {"say": "He comes back, and his clock says that the minute is over. So he closes the tray before he reads the backlog.",
              "mark": ["trayA"], "set": {"trayA": {"total": "0", "bad": True}}, "move": [[AC, "msg", 0]]},
             {"say": "The count goes out as zero, and the receipts of that minute come after it.",
              "mark": ["chart"], "set": {"trayA": {"total": "0", "bad": True}, "chart": GAP}, "move": [[VO, "heavy", 0]],
              "notes": [["top", "first fix fails: a zero", "danger"]]},
             {"say": "Processing time cannot say when a tray is done. Only the printed times can.",
              "mark": ["van"], "set": {"trayA": {"total": "0", "bad": True}}},
         ]},
        {"part": 2, "title": "The latest printed time closes the tray",
         "chips": ["The watermark", "Stream time plus grace", "The watermark never goes back"],
         "show": ALL, "set": dict(EMPTY, chart=FLAT, card=WM("max -", "grace -")),
         "code": {"title": "WindowedCounter.kt", "lines": cut("wc",
             "fun onEvent(e: Event) {",
             "  if (e.eventTime > watermark)",
             "    watermark = e.eventTime",
             "  val w = Windows.tumbling(e.eventTime,",
             "    sizeMs)",
             "  if (isClosed(w)) {",
             "    lateDropped++",
             "w.end + graceMs <= watermark")},
         "beats": [
             {"say": "The turn: Omar watches the latest printed time that he has seen, minus an allowance for a slow van.",
              "mark": ["card"], "set": {"card": WM("max 65 s", "grace 10 s")}, "notes": [["top", "the card: the watermark", "sand"]]},
             {"say": "In the code, that is the watermark: a claim that no receipt older than it will come.",
              "mark": ["card"], "set": {"card": WM("max 65 s", "grace 10 s")}},
             {"say": "Kafka Streams has no separate watermark. Each task tracks its stream time, the largest timestamp that it saw.",
              "mark": ["card"], "line": [0, 1, 2], "set": {"card": WM("max 65 s", "grace 10 s")}},
             {"say": "Each window gets a grace period. A window closes when the stream time reaches its end plus the grace.",
              "mark": ["trayA"], "line": [3, 4, 7], "set": {"card": WM("max 70 s", "grace 10 s")}},
             {"say": "A receipt for a closed window is late. The lab drops it and counts the drop.",
              "mark": ["bin"], "line": [5, 6], "set": {"card": WM("max 70 s", "grace 10 s")}},
         ]},
        {"part": 2, "title": "More grace, fewer drops: 3, 2, then 1",
         "chips": ["Three stragglers: 5, 30, 90 s late", "Grace 10 s: window 0 to 60 is 61", "More grace, later results"],
         "show": ALL, "set": dict(EMPTY, chart=FLAT, card=WM("max 65 s", "grace 10 s")),
         "code": {"title": "WatermarkDemo, grace 10 s", "lines": cut("box3",
             "watermark  65 s: event at  59 s counted",
             "watermark  70 s: window   0- 60 s",
             "  ... is final, count = 61",
             "watermark 150 s: event at 100 s DROPPED",
             "watermark 270 s: event at 130 s DROPPED",
             "dropped as late: 2")},
         "beats": [
             {"say": "The demo sends one receipt a second for five minutes. Three stragglers come 5, 30 and 90 seconds after their window ended.",
              "voice": "The demo sends one receipt a second for five minutes. Three stragglers come five, thirty and ninety seconds after their window ended.",
              "mark": ["van"], "move": [[VO, "req", 0], [VO, "req", 500]]},
             {"say": "Make a guess: with a grace of 0, 10 and 60 seconds, how many stragglers are dropped?",
              "voice": "Make a guess: with a grace of zero, ten and sixty seconds, how many stragglers are dropped?",
              "mark": ["card"]},
             {"say": "With 10 seconds, the straggler of 59 seconds came at 65 and counted. The window 0 to 60 closed at 70 with 61.",
              "voice": "With ten seconds, the straggler of fifty-nine seconds came at sixty-five and counted. The window from zero to sixty closed at seventy with sixty-one.",
              "mark": ["trayA"], "line": [0, 1, 2], "set": {"card": WM("max 70 s", "grace 10 s"), "trayA": {"total": "61"}},
              "move": [[OA, "write", 0], [AC, "msg", 900]]},
             {"say": "The other two went in the bin. With grace 0, all three were dropped, and with grace 60, only the last one.",
              "voice": "The other two went in the bin. With grace zero, all three were dropped, and with grace sixty, only the last one.",
              "mark": ["bin"], "line": [3, 4, 5], "set": {"card": WM("max 70 s", "grace 10 s"), "trayA": {"total": "61"}, "bin": {"ticket": "2"}},
              "notes": [["left", "dropped: 3, 2, 1", "danger"]]},
             {"say": "Kafka Streams 4.4.0 gave the same drops: 3, 2 and 1 in its metric of dropped records.",
              "voice": "Kafka Streams four point four gave the same drops: three, two and one in its metric of dropped records.",
              "mark": ["omar"], "set": {"card": WM("max 70 s", "grace 10 s"), "trayA": {"total": "61"}, "bin": {"ticket": "2"}}},
         ]},
        {"part": 2, "title": "A watermark guesses: too fast or too slow",
         "chips": ["Too fast: a late event", "Too slow: an idle input", "Flink: `withIdleness`"],
         "show": ALL, "set": dict(EMPTY, chart=FLAT, card=WM("max 70 s", "grace 10 s"), bin={"ticket": "2"}),
         "code": {"title": "WindowedCounter.kt", "lines": cut("wc",
             "if (e.eventTime > watermark)",
             "  watermark = e.eventTime",
             "// the watermark never goes back",
             "lateDropped++",
             "// its result is already out: too late")},
         "beats": [
             {"say": "A watermark is a guess, and it fails in two ways.",
              "mark": ["card"]},
             {"say": "Too fast: an older receipt still arrives, from a phone that was offline. That is a late event, and its count is already out.",
              "mark": ["bin"], "line": [3, 4], "move": [[VO, "req", 0]]},
             {"say": "Too slow: in Flink, an operator with several inputs takes the smallest of their event times. One quiet input holds each window open.",
              "mark": ["card"], "line": [0, 1, 2]},
             {"say": "Flink can mark a quiet input as idle with `withIdleness`. So what does Omar do with the bin?",
              "voice": "Flink can mark a quiet input as idle, with the method with idleness. So what does Omar do with the bin?",
              "mark": ["bin"]},
         ]},
        # ================= part 4: drop, wait or correct a late event
        {"part": 3, "title": "Drop it and count it, or wait longer",
         "chips": ["`dropped-records-total`", "Flink: `allowedLateness` is 0", "Grace costs time and memory"],
         "show": ALL, "set": dict(EMPTY, chart=FLAT, card=WM("max 70 s", "grace 10 s"), bin={"ticket": "2"}),
         "code": {"title": "Kafka Streams 4.4.0, test Mac", "lines": cut("run_r04_ks",
             "grace  0 s, suppress false: 297 results,",
             "  ... dropped-records-total 3",
             "grace 10 s, suppress false: 298 results,",
             "  ... dropped-records-total 2",
             "grace 60 s, suppress false: 299 results,",
             "  ... dropped-records-total 1")},
         "beats": [
             {"say": "A late receipt has three answers. The first: drop it, and count the drop.",
              "mark": ["bin"], "notes": [["left", "1: drop and count", "plain"]]},
             {"say": "Kafka Streams counts each drop in the metric `dropped-records-total`. Put an alarm on it: more drops mean a till or a partition is in trouble.",
              "voice": "Kafka Streams counts each drop in the metric dropped records total. Put an alarm on it: more drops mean a till or a partition is in trouble.",
              "mark": ["alarm"], "line": [1, 3, 5]},
             {"say": "Flink 2.3 drops late elements unless you set an allowed lateness, which is 0 by default. It can also send them to a side output.",
              "voice": "Flink two point three drops late elements unless you set an allowed lateness, which is zero by default. It can also send them to a side output.",
              "mark": ["bin"]},
             {"say": "The second answer: wait, with a longer grace. Each tray stays open longer, so its result comes later and it stays in memory longer.",
              "mark": ["card"], "set": {"card": WM("max 120 s", "grace 60 s")}, "notes": [["left", "2: wait with grace", "plain"]]},
             {"say": "The third answer: send an early count, and correct it later.",
              "mark": ["trayB"], "notes": [["left", "3: early, then correct", "plain"]]},
         ]},
        {"part": 3, "title": "One window sends six results",
         "chips": ["A trigger fires early", "Discarding, accumulating, retracting", "232 counted for 57"],
         "flat": {"svg": SEQ_TRIGGER},
         "code": {"title": "TriggerDemo, test Mac", "lines": cut("box4",
             "a sink that adds up what it receives gets",
             "  the right total from discarding: 57",
             "a sink that adds up accumulating panes",
             "  counts the same events again: 232",
             "a sink that upserts by window keeps the",
             "  last accumulating pane: 57")},
         "beats": [
             {"say": "A trigger is the rule for when a window sends a result, also before it closes. Here, the window from ten to five past ten fires each minute.",
              "voice": "A trigger is the rule for when a window sends a result, also before it closes. Here, the window from ten to five past ten fires each minute.",
              "n": 4, "hi": ["m0", "m1", "m2", "m3"]},
             {"say": "Then it fires when the watermark passes five past ten, and once more for a late receipt inside the grace.",
              "n": 7, "hi": ["m4", "m5", "m6"]},
             {"say": "Each accumulating result is the total so far: 14, 25, 34, 46, 56, 57. Make a guess: what does a sink get that adds them up?",
              "voice": "Each accumulating result is the total so far, up to fifty-seven. Make a guess: what does a sink get that adds them up?",
              "n": 7, "hi": ["m0", "m6"]},
             {"say": "It counted 232 for 57 receipts. A sink that keeps the last result for the window got 57.",
              "voice": "It counted two hundred thirty-two for fifty-seven receipts. A sink that keeps the last result for the window got fifty-seven.",
              "n": 7, "hi": ["m6"], "line": [2, 3, 4, 5]},
             {"say": "In discarding mode, each result holds only the new receipts, and a sink adds them. A retracting mode sends minus the old total, plus the new.",
              "n": 7, "line": [0, 1]},
         ]},
        {"part": 3, "title": "Pick by the cost of a wrong answer",
         "chips": ["298 results for 298 events", "`suppress` sends one final", "Early for fraud, final for payouts"],
         "show": ALL, "set": dict(EMPTY, chart=FLAT, card=WM("max 70 s", "grace 10 s"), bin={"ticket": "2"}),
         "code": {"title": "Kafka Streams 4.4.0, test Mac", "lines": cut("run_r04_ks",
             "grace 10 s, suppress false: 298 results,",
             "grace 10 s, suppress true: 4 results,",
             "  ... last per window {0-60=60, ...")},
         "beats": [
             {"say": "Kafka Streams sends a new count for each event unless you tell it otherwise. With a grace of 10 seconds, it gave 298 results.",
              "voice": "Kafka Streams sends a new count for each event unless you tell it otherwise. With a grace of ten seconds, it gave two hundred ninety-eight results.",
              "mark": ["chart"], "line": [0], "move": [[AC, "msg", 0], [AC, "msg", 300], [AC, "msg", 600]]},
             {"say": "With `suppress` until the window closes, it gave one final result for each closed window.",
              "voice": "With suppress until the window closes, it gave one final result for each closed window.",
              "mark": ["trayA"], "line": [1, 2], "move": [[AC, "msg", 0]]},
             {"say": "Pick by the cost of a wrong answer. The stolen-card rule wants an early number and accepts a correction.",
              "mark": ["alarm"]},
             {"say": "The daily payout to each shop needs the final number.",
              "mark": ["chart"], "notes": [["top", "fraud: early; payouts: final", "mint"]]},
         ]},
        {"part": 3, "title": "How to do it on your own computer",
         "chips": ["Gradle, no Docker", "16 tests fail, then pass", "A pretend clock"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text run_stubTest run_solutionTest box1 box3",
             "cd labs",
             "./gradlew :sim:test --tests 'sfz.stream.l04.*'",
             "16 tests completed, 16 failed",
             "sim/src/main/kotlin/sfz/stream/l04/Windows.kt",
             "sim/src/main/kotlin/sfz/stream/l04/WindowedCounter.kt",
             "./gradlew :sim:test --tests 'sfz.stream.l04.*'",
             "... with no grace all three late events are dropped() PASSED",
             "BUILD SUCCESSFUL in 2s",
             "./gradlew :sim:demo -Pmain=sfz.stream.l04.demo.SpikeDemoKt",
             "./gradlew :sim:demo",
             "  -Pmain=sfz.stream.l04.demo.WatermarkDemoKt -Pargs=0")}},
         "beats": [
             {"say": "Now do it on your own computer: the lab runs on a pretend clock, with no Docker. From the `labs` folder, run the tests.",
              "voice": "Now do it on your own computer: the lab runs on a pretend clock, with no Docker. From the labs folder, run the tests.",
              "line": [0, 1]},
             {"say": "On the test Mac, all 16 tests failed at first.",
              "voice": "On the test Mac, all sixteen tests failed at first.",
              "line": [2]},
             {"say": "Write `tumbling`, `hopping` and `sessions` in `Windows.kt`. Then write `onEvent` and `flush` in `WindowedCounter.kt`.",
              "voice": "Write tumbling, hopping and sessions in windows dot K T. Then write on event and flush in windowed counter dot K T.",
              "line": [3, 4]},
             {"say": "Run the tests again. With the reference answer, all 16 tests passed in 2 seconds.",
              "voice": "Run the tests again. With the reference answer, all sixteen tests passed in two seconds.",
              "line": [5, 6, 7]},
             {"say": "Then run the demos. Run the watermark demo three times, with a grace of 0, 10 and 60.",
              "voice": "Then run the demos. Run the watermark demo three times, with a grace of zero, ten and sixty.",
              "line": [8, 9, 10]},
         ]},
        {"part": 3, "title": "At the next redeploy, the chart stays flat",
         "chips": ["Count by event time", "Close by the watermark", "Watch the drop metric"],
         "show": ALL, "set": dict(EMPTY, chart=FLAT, card=WM("max 70 s", "grace 10 s"), bin={"ticket": ""}),
         "beats": [
             {"say": "The next week, Omar steps out for another redeploy. He comes back and reads the backlog at 2,000 a second.",
              "voice": "The next week, Omar steps out for another redeploy. He comes back and reads the backlog at two thousand a second.",
              "mark": ["omar"], "move": [[VO, "heavy", 0]]},
             {"say": "He counts by printed time and closes each tray by the watermark. The chart stays at 100 a second, and the alarm stays quiet.",
              "voice": "He counts by printed time and closes each tray by the watermark. The chart stays at one hundred a second, and the alarm stays quiet.",
              "mark": ["chart"], "move": [[OA, "write", 0], [AC, "msg", 700]], "notes": [["top", "100 a second, no alarm", "mint"]]},
             {"say": "In your code, look at each dashboard that counts per minute, and ask which clock it uses. A spike after each deploy is the mark of processing time.",
              "mark": ["chart"], "notes": [["top", "which clock does it use?", "sand"]]},
             {"say": "In a Kafka Streams app, find the grace of each window. Then put an alarm on the metric of dropped records.",
              "mark": ["alarm"], "notes": [["left", "what grace? which alarm?", "sand"]]},
         ]},
    ],
}

OK_ING = {"tumbling", "hopping", "sliding", "overlapping", "accumulating", "discarding", "retracting", "morning", "nothing", "thing", "string", "pending", "setting", "during", "something", "processing"}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    for s, st in enumerate(STORY["steps"]):
        if len(st["title"].split()) > 9:
            bad.append(f"step {s + 1}: title of {len(st['title'].split())} words")
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if len(re.split(r"(?<=[.!?])\s+", bt["say"])) != len(re.split(r"(?<=[.!?])\s+", t)):
                bad.append(f"step {s + 1} beat {b + 1}: say and voice differ in sentences")
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in OK_ING:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5:
                    bad.append(f"step {s + 1} beat {b + 1}: a note of {len(n[1].split())} words: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/stream-04.json"
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
