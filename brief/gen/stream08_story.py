#!/usr/bin/env python3
"""The story video of stream-08, "Streaming in Spark: Structured Streaming and watermarks": writes
content/story/stream-08.json (rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/stream08_stage.py):
the same fraud desk of the coffee-shop app, the same people and the same objects, and it plays alone.

The plan:
- The place: the fraud desk of your coffee-shop app. A whiteboard counts the card payments of merchant 7, one column for each 5 minutes (the state store). The notebook holds the receipts (the input), and a card at the back is the checkpoint.
- The people: Nina takes the receipts from the notebook one page at a time (the micro-batch engine). Omar reads the counts for the fraud check and for the table of the analysts (the sink).
- The stake: the till was down from 10:10 to 10:20. Counted by arrival, the 10:20 column shows 45, and the rule "more than 30 in 5 minutes" fires on a good merchant. A crash can also write a batch twice.
- Steps 1 to 4 (part 1): one page is one micro-batch; the query reads like a batch groupBy, and Spark keeps the counts in state; the backlog counted by arrival time against event time; the output of EventTimeDemo.
- Steps 5 to 8 (part 2): the watermark, newest event time minus 10 minutes, on the event-time column before the count; a sequence diagram of the six batches of WatermarkDemo; its output; the guarantee in one direction; a quiet stream; the delay is a trade; numRowsDroppedByWatermark.
- Steps 9 to 11 (part 3): append, update and complete; the output of OutputModesDemo (10:00 went out 1, 2 and 4 times); the sink must agree with the mode.
- Steps 12 to 14 (part 4): the checkpoint folder (offsets before, commits after, state); a sequence diagram of the replay of batch 3; the output of ExactlyOnceDemo: Iceberg 2 rows, Parquet 4; foreachBatch must use the batch id.
- Steps 15 and 16 (part 5): real-time mode, long-running tasks and a checkpoint interval; the Kafka sink is at-least-once; the fine print and the sizing on paper; which engine to choose.
- Step 17: how to do it on your computer: the lab tests, the two files, the demos.
- Step 18: the return.
- The first fix that fails: count by the time that Nina reads a receipt (arrival time). The backlog makes a false spike of 45.
- The turn: count by the printed time, and wipe a column only when a receipt printed 10 minutes past its end comes in (the watermark); write each page in the checkpoint before the work, and give Omar a table that ignores a page that it already has (Iceberg).
- The real thing: AuthorizationCounts (withWatermark, groupBy, window, outputMode, checkpointLocation), the foreachBatch of ExactlyOnceDemo, the output of the four demos, in code panels.
- The cost or the limit: a longer delay keeps more state and writes later; a quiet stream leaves the last windows open; complete mode never removes a window; a plain append in foreachBatch writes a replayed batch twice; real-time mode writes before it commits, so its Kafka sink repeats alerts after a failure.
- The return: the till goes down again, each column shows 15, and no alarm fires. In your code, look for withWatermark on the column of the window, before the groupBy, and for a foreachBatch that uses the batch id.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from stream08_stage import STAGE, P_N, N_B, N_O, N_X, P_C, page   # noqa: E402
from flat import seq                                             # noqa: E402

LAB = ROOT / "labs/bigdata/src"
RUN = ROOT / "brief/gen/runs/stream-08"
LESSON = json.loads((ROOT / "content/lessons/stream-08.json").read_text())


def _box(i):
    t = LESSON["sections"][i].get("try", {})
    c = t.get("code", {}) or {}
    a = c.get("alt", {}) or {}
    return "\n".join([c.get("src", ""), c.get("run", ""), a.get("src", ""), a.get("run", ""), t.get("expect", ""),
                      *[x.replace("`", "") for x in t.get("steps", [])]])


SRC = {
    "auth": (LAB / "solution/kotlin/sfz/stream/l08/AuthorizationCounts.kt").read_text(),
    "wc": (LAB / "solution/kotlin/sfz/stream/l08/WindowedCounter.kt").read_text(),
    "once": (LAB / "demo/kotlin/sfz/stream/l08/demo/ExactlyOnceDemo.kt").read_text(),
    "modes": (LAB / "demo/kotlin/sfz/stream/l08/demo/OutputModesDemo.kt").read_text(),
    "box0": _box(0), "box1": _box(1), "box2": _box(2), "box3": _box(3), "box4": _box(4),
    "text": "\n".join(s["body"] for s in LESSON["sections"]) + "\n" + json.dumps(LESSON["lab"]).replace("`", ""),
}
for f in RUN.glob("*.txt"):
    SRC["run_" + f.stem] = f.read_text()


def cut(where, *lines):
    """A panel: each line, without its indent and without a "..." at either end, is in one of the sources `where`.
    A "..." in the middle cuts out a piece: the parts are in one line of one source, in order."""
    keys = where.split()

    def found(parts, text):
        for row in text.splitlines():
            at = 0
            for p in parts:
                at = row.find(p, at)
                if at < 0:
                    break
                at += len(p)
            else:
                return True
        return False

    for l in lines:
        parts = [p.strip() for p in l.strip().split("...") if p.strip()]
        if parts and not any(found(parts, SRC.get(k, "")) for k in keys):
            raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


BASE = ["nina", "board", "page", "omar", "bin", "clock"]
START = [":00 15", ":05 15"]
ARRIVAL = [":10 0", ":15 0", "!:20 45"]
EVENT = [":10 15", ":15 15", "!:20 15"]
CARD = {"title": "Batches", "rows": ["offsets 3", "commits 3", "state/"]}
NO_BIN = {N_X: "hide"}

things = json.loads(json.dumps(STAGE["things"]))

SEQ_WM = seq(["Notebook", "Nina", "Omar", "Bin"], [
    {"from": "Notebook", "to": "Nina", "label": "batch 2: 10:14"},
    {"from": "Nina", "to": "Nina", "label": "watermark 10:04"},
    {"from": "Notebook", "to": "Nina", "label": "batch 3: 10:03"},
    {"from": "Notebook", "to": "Nina", "label": "batch 4: 10:21"},
    {"from": "Nina", "to": "Nina", "label": "watermark 10:11"},
    {"from": "Nina", "to": "Omar", "label": "10:00 = 3, 10:05 = 1"},
    {"from": "Notebook", "to": "Nina", "label": "batch 5: 10:04 10:08"},
    {"from": "Nina", "to": "Bin", "label": "both dropped"},
], label="WatermarkDemo: the watermark moves after each batch, closes two windows, and a later batch drops two payments")

SEQ_REPLAY = seq(["Checkpoint", "Nina", "Iceberg", "Parquet"], [
    {"from": "Nina", "to": "Checkpoint", "label": "offsets/3"},
    {"from": "Nina", "to": "Iceberg", "label": "batch 3: 2 rows"},
    {"from": "Nina", "to": "Parquet", "label": "batch 3: 2 rows"},
    {"from": "Nina", "to": "Nina", "label": "crash: no commits/3"},
    {"from": "Checkpoint", "to": "Nina", "label": "offsets/3, no commit", "kind": "reply"},
    {"from": "Nina", "to": "Iceberg", "label": "batch 3 again: skip"},
    {"from": "Nina", "to": "Parquet", "label": "batch 3 again: append"},
    {"from": "Nina", "to": "Checkpoint", "label": "commits/3"},
], label="The replay: offsets before the batch, commits after it; a lost commit runs the batch again")

STORY = {
    "slug": "stream-08", "lesson": "stream-08", "section": 0,
    "title": "One board of columns, one late receipt: Structured Streaming and watermarks",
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
        # ================= part 1: Spark runs the query on each micro-batch
        {"part": 0, "title": "Nina counts the payments one page at a time",
         "chips": ["Spark Structured Streaming", "One page: one micro-batch", "A count by the wrong time"],
         "show": BASE, "set": {"board": {"rows": START}, "page": page(["10:01", "10:02", "10:06"])}, "links": NO_BIN,
         "beats": [
             {"say": "Welcome to the fraud desk of your coffee-shop app. A whiteboard counts the card payments of merchant 7.",
              "voice": "Welcome to the fraud desk of your coffee-shop app. A whiteboard counts the card payments of merchant seven.",
              "mark": ["board"], "notes": [["top", "the whiteboard: the counts", "sand"]]},
             {"say": "The board has one column for each 5 minutes. More than 30 payments in one column look like fraud.",
              "voice": "The board has one column for each five minutes. More than thirty payments in one column look like fraud.",
              "mark": ["board"], "notes": [["top", "over 30 in 5 min", "plain"]]},
             {"say": "Nina takes the receipts from the notebook one page at a time, and adds each one to its column.",
              "mark": ["page"], "move": [[P_N, "req", 0], [N_B, "write", 900]],
              "notes": [["left", "Nina: a page at once", "sand"]]},
             {"say": "Omar reads the counts. He runs the fraud check, and he keeps a table for the analysts.",
              "mark": ["omar"], "move": [[N_O, "msg", 0]], "notes": [["left", "Omar: reads the counts", "sand"]]},
             {"say": "One bad count stops a good shop. Make a guess: which time does Nina use for a receipt?",
              "mark": ["nina"], "notes": [["top", "a bad count: false alarm", "danger"]]},
         ]},
        {"part": 0, "title": "Spark runs one query on each micro-batch",
         "chips": ["A batch `groupBy` on a DataFrame", "Each trigger reads only new offsets", "The counts wait in state"],
         "show": BASE, "set": {"board": {"rows": START}, "page": page(["10:01", "10:02", "10:06"])}, "links": NO_BIN,
         "code": {"title": "The count, as a batch query", "lines": cut("text auth",
             "events.groupBy(",
             "  window(col(\"event_time\"), \"5 minutes\"),",
             "  col(\"merchant_id\")).count()")},
         "beats": [
             {"say": "In the code, Nina is Spark Structured Streaming. A page is a micro-batch: a small batch job for each slice of new input.",
              "mark": ["page"], "notes": [["top", "one page: one micro-batch", "sand"]]},
             {"say": "You write the count as a batch `groupBy` on a DataFrame, a table of rows with named columns.",
              "voice": "You write the count as a batch group by on a DataFrame, a table of rows with named columns.",
              "mark": ["nina"], "line": [0, 1, 2]},
             {"say": "At each trigger, Spark asks the source for the rows since the last batch. With Kafka, those are the new offsets.",
              "mark": ["page"], "move": [[P_N, "req", 0]]},
             {"say": "Spark runs the plan on those rows only. It adds the result to its state store: one count for each window and merchant.",
              "mark": ["board"], "line": [1, 2], "move": [[N_B, "write", 0]],
              "notes": [["right", "the board: the state store", "sand"]]},
             {"say": "The Spark guide gives end-to-end latencies as low as one hundred milliseconds for this engine.",
              "mark": ["nina"], "notes": [["top", "as low as 100 ms", "plain"]]},
         ]},
        {"part": 0, "title": "The outage makes a false spike of 45",
         "chips": ["Window on `arrival_time`", "The till down 10:10 to 10:20", "The rule fires on a good shop"],
         "show": BASE, "set": {"board": {"rows": START}, "page": page(["10:10", "10:11", "10:12"])}, "links": NO_BIN,
         "beats": [
             {"say": "One payment comes each 20 seconds. But the till was down from 10:10 to 10:20.",
              "voice": "One payment comes each twenty seconds. But the till was down from ten ten to ten twenty.",
              "mark": ["page"], "notes": [["top", "till down 10:10 to 10:20", "danger"]]},
             {"say": "Then the backlog arrives in about a minute. Nina counts each receipt by the time that she reads it.",
              "mark": ["nina"], "set": {"board": {"rows": ARRIVAL}},
              "move": [[P_N, "req", 0], [P_N, "req", 300], [P_N, "req", 600], [N_B, "write", 400], [N_B, "write", 800]]},
             {"say": "The columns of 10:10 and 10:15 show 0. The column of 10:20 shows 45.",
              "voice": "The columns of ten ten and ten fifteen show zero. The column of ten twenty shows forty-five.",
              "mark": ["board"], "notes": [["top", "by arrival_time: 0, 0, 45", "danger"]]},
             {"say": "So the fraud rule of Omar fires on a good merchant. Counting by arrival is the first fix, and it fails.",
              "voice": "So the fraud rule of Omar fires on a good merchant. A count by arrival is the first fix, and it fails.",
              "mark": ["omar"], "move": [[N_O, "msg", 0]], "notes": [["left", "the rule fires: false alarm", "danger"]]},
             {"say": "Each receipt has its printed time. What does the board show if Nina uses that time?",
              "mark": ["page"]},
         ]},
        {"part": 0, "title": "The same payments, counted two ways",
         "chips": ["`EventTimeDemo`: 90 payments", "Two counts of one backlog", "A terminal with a wrong clock"],
         "flat": {"code": {"title": "Output of EventTimeDemo", "lines": cut("box0 run_EventTimeDemo_1",
             "window   by arrival time   by event time",
             "10:00            15                15",
             "10:05            15                15",
             "10:10             0                15",
             "10:15             0                15",
             "10:20            45                15",
             "10:25            15                15",
             "events: 90; rule \"more than 30 in 5 minutes\" fires ...",
             "... on arrival time: [10:20], on event time: []")}},
         "beats": [
             {"say": "The demo `EventTimeDemo` makes thirty minutes of payments, and counts them two ways.",
              "voice": "The demo, event time demo, makes thirty minutes of payments, and counts them two ways.",
              "line": [0]},
             {"say": "By arrival time, the windows of 10:10 and 10:15 have 0 payments, and 10:20 has 45.",
              "voice": "By arrival time, the windows of ten ten and ten fifteen have zero payments, and ten twenty has forty-five.",
              "line": [3, 4, 5]},
             {"say": "By event time, each window has 15 payments. The rule does not fire.",
              "voice": "By event time, each window has fifteen payments. The rule does not fire.",
              "line": [1, 2, 3, 4, 5, 6]},
             {"say": "So the column in the `window` matters. Count by `event_time`, the time on the receipt.",
              "voice": "So the column in the window matters. Count by event time, the time on the receipt.",
              "line": [7, 8]},
             {"say": "The same functions give other shapes: sliding windows, and a session window for each burst of activity.",
              "line": []},
             {"say": "One question is still open: when is a column finished? Until Spark knows, it keeps each count in state.",
              "line": []},
         ]},
        # ================= part 2: a watermark closes each window
        {"part": 1, "title": "A column closes 10 minutes behind",
         "chips": ["`withWatermark(\"event_time\", ...)`", "Newest event time minus the delay", "It never moves back"],
         "show": BASE, "set": {"board": {"rows": [":00 2", ":05 1"]}, "page": page(["10:01", "10:02", "10:06"])},
         "code": {"title": "AuthorizationCounts.kt", "lines": cut("auth",
             "events",
             "  .withWatermark(\"event_time\", \"10 minutes\")",
             "  .groupBy(window(col(\"event_time\"),",
             "    \"5 minutes\"), col(\"merchant_id\"))",
             "  .count()")},
         "beats": [
             {"say": "So Nina makes a rule. She keeps a column until a receipt printed 10 minutes past its end comes in.",
              "voice": "So Nina makes a rule. She keeps a column until a receipt printed ten minutes past its end comes in.",
              "mark": ["nina"], "notes": [["top", "newest stamp minus 10 min", "sand"]]},
             {"say": "In the code, that line is a watermark: the newest event time so far, minus a delay that you choose.",
              "mark": ["nina"], "line": [1], "notes": [["top", "the watermark", "plain"]]},
             {"say": "Put it on the event-time column, before the count.",
              "mark": ["board"], "line": [1, 2, 3, 4]},
             {"say": "After each micro-batch, Spark takes the newest event time and subtracts the delay. The watermark never moves back.",
              "mark": ["nina"], "line": [1]},
             {"say": "When the watermark reaches the end of a window, Spark writes its final count and deletes it.",
              "mark": ["board"], "move": [[N_O, "msg", 0]], "set": {"board": {"rows": [":05 1"]}},
              "notes": [["right", "final count, then wiped", "plain"]]},
         ]},
        {"part": 1, "title": "Six batches: two windows close, two payments drop",
         "chips": ["`WatermarkDemo`, delay 10 minutes", "Batch 3 sends a late 10:03", "10:04 and 10:08 drop"],
         "flat": {"svg": SEQ_WM},
         "beats": [
             {"say": "The demo `WatermarkDemo` feeds six pages to the count. Batch 2 sends a payment of 10:14.",
              "voice": "The demo, watermark demo, feeds six pages to the count. Batch two sends a payment of ten fourteen.",
              "n": 1, "hi": ["m0"]},
             {"say": "After the batch, the watermark moves to 10:04: ten minutes behind the newest payment.",
              "voice": "After the batch, the watermark moves to four minutes past ten: ten minutes behind the newest payment.",
              "n": 2, "hi": ["m1"]},
             {"say": "Batch 3 sends 10:03, eleven minutes behind the newest payment. Make a guess: does it count?",
              "voice": "Batch three sends three minutes past ten, eleven minutes behind the newest payment. Make a guess: does it count?",
              "n": 3, "hi": ["m2"]},
             {"say": "It counts. Its window ends at 10:05, after the watermark of 10:04.",
              "voice": "It counts. Its window ends at five past ten, after the watermark of four minutes past ten.",
              "n": 3, "hi": ["m2"]},
             {"say": "Batch 4 sends 10:21. The watermark moves to 10:11, and Spark writes two final windows: 3 and 1.",
              "voice": "Batch four sends ten twenty-one. The watermark moves to ten eleven, and Spark writes two final windows: three and one.",
              "n": 6, "hi": ["m3", "m4", "m5"]},
             {"say": "Batch 5 sends 10:04 and 10:08. Their windows are gone, so Spark drops both.",
              "voice": "Batch five sends four minutes past ten and eight minutes past ten. Their windows are gone, so Spark drops both.",
              "n": 8, "hi": ["m6", "m7"]},
         ]},
        {"part": 1, "title": "Spark judges a late payment by its window",
         "chips": ["The end of the window decides", "Less late than the delay: counted", "Later: not sure to drop"],
         "flat": {"code": {"title": "Output of WatermarkDemo", "lines": cut("box1 run_WatermarkDemo_1",
             "batch 2: sent 10:14",
             "   watermark 09:56 -> 10:04; append wrote nothing; ...",
             "batch 3: sent 10:03",
             "   watermark 10:04 -> 10:04; append wrote nothing; ...",
             "batch 4: sent 10:21",
             "   watermark 10:04 -> 10:11; append wrote ...",
             "      ... [10:00, 10:05) = 3, [10:05, 10:10) = 1; ...",
             "batch 5: sent 10:04 10:08",
             "   watermark 10:11 -> 10:11; ... dropped so far: 2")}},
         "beats": [
             {"say": "Here is the real output. The window of ten o'clock has the count 3, with the late payment inside.",
              "voice": "Here is the real output. The window of ten o'clock has the count three, with the late payment inside.",
              "line": [2, 3, 5, 6]},
             {"say": "So Spark judges a late payment by the end of its window, not by its age.",
              "line": [6]},
             {"say": "The guide gives a guarantee in one direction only. Data less late than the delay is always counted.",
              "line": [2, 3]},
             {"say": "Later data is not sure to be dropped. Batch 3 shows it: eleven minutes late, and still counted.",
              "voice": "Later data is not sure to be dropped. Batch three shows it: eleven minutes late, and still counted.",
              "line": [2]},
             {"say": "The demo reads its number of drops from the progress report of each batch.",
              "line": [7, 8]},
         ]},
        {"part": 1, "title": "A quiet stream leaves the last columns open",
         "chips": ["The watermark moves on new data", "A longer delay: more state", "`numRowsDroppedByWatermark`"],
         "show": BASE, "set": {"board": {"rows": [":10 1", ":20 1"]}, "page": page(["10:21", "10:04", "10:08"], mark=3)},
         "callout": ["insight", "Rule", "Choose the delay from the measured gap between arrival and event time."],
         "beats": [
             {"say": "Nina never looks at the wall clock. Her watermark moves only when new receipts come in.",
              "mark": ["clock"], "notes": [["top", "she never reads the clock", "sand"]]},
             {"say": "So on a quiet afternoon, the last columns stay on the board, and nobody gets their final counts.",
              "mark": ["board"], "notes": [["top", "quiet stream: windows wait", "danger"]]},
             {"say": "The delay is a trade. A longer delay counts more late payments, keeps more columns, and writes each count later.",
              "mark": ["board"]},
             {"say": "Choose it from the measured gap between arrival and event time.",
              "mark": ["nina"]},
             {"say": "Then watch `numRowsDroppedByWatermark` in the progress report of each batch. Now, who gets each count, and when?",
              "voice": "Then watch the number of rows dropped by watermark in the progress report of each batch. Now, who gets each count, and when?",
              "mark": ["bin"], "move": [[N_X, "empty", 0]], "notes": [["right", "numRowsDroppedByWatermark", "plain"]]},
         ]},
        # ================= part 3: the output mode
        {"part": 2, "title": "The output mode says what Omar gets",
         "chips": ["`outputMode(\"append\")`", "Append, update or complete", "The sink must agree"],
         "show": BASE, "set": {"board": {"rows": [":00 2", ":05 1", ":10 1"]}, "page": page(["10:01", "10:06", "10:02", "10:14"])},
         "links": NO_BIN,
         "code": {"title": "AuthorizationCounts.kt", "lines": cut("auth",
             "counts.writeStream()",
             "  .format(\"iceberg\")",
             "  // append: a window is written once, ...",
             "  .outputMode(\"append\")")},
         "beats": [
             {"say": "Omar wants the counts. In the code, the output mode says which rows each micro-batch gives to the sink.",
              "mark": ["omar"], "line": [0, 3], "notes": [["left", "Omar: the sink", "sand"]]},
             {"say": "With append, Nina sends a column once, when it can no longer change. That is when the watermark closes it.",
              "mark": ["board"], "line": [2, 3], "move": [[N_O, "msg", 0]], "notes": [["left", "append: once, after the close", "plain"]]},
             {"say": "Append needs a watermark, and the price is the wait.",
              "mark": ["board"], "line": [3]},
             {"say": "With update, she sends each column that changed in this batch. Omar must overwrite each count by its key.",
              "mark": ["omar"], "move": [[N_O, "msg", 0], [N_O, "msg", 600]], "notes": [["left", "update: each change", "plain"]]},
             {"say": "With complete, she sends the whole board after each batch. It is for small results, such as a top ten.",
              "mark": ["board"], "move": [[N_O, "msg", 0], [N_O, "msg", 400], [N_O, "msg", 800]],
              "notes": [["left", "complete: the whole board", "plain"]]},
         ]},
        {"part": 2, "title": "Append sends 10:00 once; complete, four times",
         "chips": ["`OutputModesDemo`: four batches", "Complete never removes a window", "A late 10:04 made it 3"],
         "flat": {"code": {"title": "Output of OutputModesDemo", "lines": cut("box2 run_OutputModesDemo_1",
             "batch 1: sent 10:01 10:06; watermark after it 09:56",
             "   append   writes nothing",
             "   update   writes 10:00=1 10:05=1",
             "batch 2: sent 10:02 10:14; watermark after it 10:04",
             "   update   writes 10:00=2 10:10=1",
             "batch 3: sent 10:21; watermark after it 10:11",
             "   append   writes 10:00=2 10:05=1",
             "batch 4: sent 10:23 10:04; watermark after it 10:13",
             "   complete writes 10:00=3 10:05=1 10:10=1 10:20=2",
             "late events dropped by append mode: 1",
             "late events dropped by complete mode: 0")}},
         "beats": [
             {"say": "The demo `OutputModesDemo` feeds the same four batches to the three modes. Make a guess: which mode writes nothing after batch 1?",
              "voice": "The demo, output modes demo, feeds the same four batches to the three modes. Make a guess: which mode writes nothing after batch one?",
              "line": [0]},
             {"say": "Append writes nothing, because no window is closed yet. Update writes the two new counts at once.",
              "line": [1, 2]},
             {"say": "The ten o'clock window went out one time in append mode, after batch 3. Update sent it two times.",
              "voice": "The ten o'clock window went out one time in append mode, after batch three. Update sent it two times.",
              "line": [4, 6]},
             {"say": "Complete sent it in each of the four batches. In batch 4, a late payment of 10:04 met the watermark of 10:11.",
              "voice": "Complete sent it in each of the four batches. In batch four, a late payment of four minutes past ten met the watermark of ten eleven.",
              "line": [7, 8]},
             {"say": "Append and update dropped it. Complete counted it, and its window became 3, because complete never removes a window from state.",
              "voice": "Append and update dropped it. Complete counted it, and its window became three, because complete never removes a window from state.",
              "line": [8, 9, 10]},
         ]},
        {"part": 2, "title": "Fraud takes update; the analysts take append",
         "chips": ["File sink: append, exactly-once", "Kafka and `foreach`: at-least-once", "`foreachBatch`: your code decides"],
         "show": BASE, "set": {"board": {"rows": [":00 3", ":05 1", ":10 1", ":20 2"]}}, "links": NO_BIN,
         "beats": [
             {"say": "The sink of Omar must agree with the mode. The Spark guide lists the file sink for append only, with exactly-once.",
              "mark": ["omar"], "notes": [["left", "file sink: append only", "plain"]]},
             {"say": "The Iceberg docs list append and complete for its streaming writes.",
              "mark": ["omar"], "notes": [["left", "Iceberg: append, complete", "plain"]]},
             {"say": "The Kafka sink and `foreach` take all three modes, at least once. For `foreachBatch`, the guarantee depends on your code.",
              "voice": "The Kafka sink and for each take all three modes, at least once. For for each batch, the guarantee depends on your code.",
              "mark": ["omar"], "notes": [["left", "foreachBatch: your code", "danger"]]},
             {"say": "So the fraud check takes update mode, into a store keyed by merchant and window.",
              "mark": ["omar"], "move": [[N_O, "msg", 0]], "notes": [["top", "fraud: update, by key", "mint"]]},
             {"say": "The table for the analysts takes append mode, into Iceberg. But what if Nina stops in the middle of a page?",
              "mark": ["omar"], "notes": [["top", "analysts: append into Iceberg", "mint"]]},
         ]},
        # ================= part 4: exactly-once needs an idempotent sink
        {"part": 3, "title": "Nina notes each page before the work",
         "chips": ["`checkpointLocation`", "`offsets/`, `commits/` and `state/`", "A lost tick runs the page again"],
         "show": BASE + ["card"], "set": {"board": {"rows": [":00 3", ":05 1"]}, "card": dict(CARD), "page": page(["10:01", "10:02", "10:06"])},
         "links": NO_BIN,
         "code": {"title": "AuthorizationCounts.kt", "lines": cut("auth",
             "  .outputMode(\"append\")",
             "  // offsets, commit log and ... state ...",
             "  .option(\"checkpointLocation\",",
             "    checkpoint.absolutePath)",
             "  .toTable(table)")},
         "beats": [
             {"say": "Before each page, Nina notes its lines on the checkpoint card. When Omar has the rows, she ticks the page.",
              "mark": ["card"], "set": {"card": dict(CARD, mark="ok")}, "move": [[P_C, "ping", 0], [N_O, "msg", 900]],
              "notes": [["top", "the card: the checkpoint", "sand"]]},
             {"say": "In the code, the card is the checkpoint folder. Before a batch runs, Spark writes its offset ranges to the offsets folder.",
              "mark": ["card"], "line": [1, 2, 3], "notes": [["top", "offsets/<batch id> first", "plain"]]},
             {"say": "After the sink wrote the batch, Spark writes a file in the commits folder. The state folder keeps the versions of the state store.",
              "mark": ["card"], "line": [1], "notes": [["top", "commits/<batch id> after", "plain"]]},
             {"say": "On a restart, Spark finds the last batch with an offsets file and no commits file.",
              "mark": ["card"], "set": {"card": dict(CARD, mark="bad")}},
             {"say": "It runs that batch again with the same offsets and state, so it makes the same rows. Make a guess: what does Omar get?",
              "mark": ["page"], "move": [[P_N, "req", 0], [N_O, "msg", 900]]},
         ]},
        {"part": 3, "title": "A lost commit runs batch 3 again",
         "chips": ["`offsets/3` with no `commits/3`", "The same offsets, the same rows", "One sink appends twice"],
         "flat": {"svg": SEQ_REPLAY},
         "code": {"title": "ExactlyOnceDemo.kt", "lines": cut("once",
             "// a sink that is NOT idempotent: ...",
             ".foreachBatch(VoidFunction2<Dataset<Row>,",
             "  Long> { df, _ ->",
             "  df.write().mode(\"append\")",
             "    .parquet(folder.absolutePath) })")},
         "beats": [
             {"say": "The demo `ExactlyOnceDemo` writes one count with two queries. Before batch 3, each query writes its offsets file.",
              "voice": "The demo, exactly once demo, writes one count with two queries. Before batch three, each query writes its offsets file.",
              "n": 1, "hi": ["m0"]},
             {"say": "One query writes to an Iceberg table. The other one appends to a plain Parquet folder, and it ignores the batch id.",
              "n": 3, "hi": ["m1", "m2"], "line": [1, 2, 3, 4]},
             {"say": "Then the demo deletes the commits file of batch 3, as a crash between the write and the commit does.",
              "voice": "Then the demo deletes the commits file of batch three, as a crash between the write and the commit does.",
              "n": 4, "hi": ["m3"]},
             {"say": "On the restart, Spark finds the offsets of batch 3 with no commit. It runs batch 3 again.",
              "voice": "On the restart, Spark finds the offsets of batch three with no commit. It runs batch three again.",
              "n": 5, "hi": ["m4"]},
             {"say": "Iceberg sees a batch id that it already has. The Parquet folder appends the same rows a second time.",
              "n": 8, "hi": ["m5", "m6"], "line": [0, 3]},
         ]},
        {"part": 3, "title": "Iceberg keeps 2 rows; Parquet gets 4",
         "chips": ["Epoch 3 added rows once", "`batchWatermarkMs` in `offsets/3`", "A plain append is at-least-once"],
         "flat": {"code": {"title": "Output of ExactlyOnceDemo", "lines": cut("box3 run_ExactlyOnceDemo_1",
             "before the crash: Iceberg table 2 rows, Parquet folder ...",
             "checkpoint: offsets [0, 1, 2, 3], commits [0, 1, 2, 3], ...",
             "offsets/3 starts with: {\"batchWatermarkMs\": ...",
             "deleted commits/3 in both checkpoints; restarting",
             "after the restart, Spark ran batch 3 again: ...",
             "  ... Iceberg table 2 rows, Parquet folder 4 rows",
             "Iceberg snapshots by epoch: 0:+0, 1:+0, 2:+0, 3:+2")}},
         "beats": [
             {"say": "Before the crash, both sinks had two rows. Batch 3 had no new payments: Spark ran it to move the watermark.",
              "voice": "Before the crash, both sinks had two rows. Batch three had no new payments: Spark ran it to move the watermark.",
              "line": [0, 1]},
             {"say": "After the restart, the Iceberg table still had two rows. The Parquet folder had four.",
              "line": [4, 5]},
             {"say": "Each Iceberg snapshot carries the batch id as its epoch, and only epoch 3 added rows.",
              "voice": "Each Iceberg snapshot carries the batch id as its epoch, and only epoch three added rows.",
              "line": [6]},
             {"say": "The offsets file of batch 3 also stores the watermark, so the replay closes the same windows.",
              "voice": "The offsets file of batch three also stores the watermark, so the replay closes the same windows.",
              "line": [2]},
             {"say": "In your own `foreachBatch`, use the batch id. Use a `MERGE` keyed by window, or store the batch id with the rows.",
              "voice": "In your own for each batch, use the batch id. Use a merge keyed by window, or store the batch id with the rows.",
              "line": [5]},
             {"say": "Each batch into Iceberg is one commit. The Iceberg docs advise a trigger interval of one minute or more.",
              "line": []},
         ]},
        # ================= part 5: real-time mode
        {"part": 4, "title": "Real-time mode is fast, and can repeat",
         "chips": ["`Trigger.RealTime(\"5 minutes\")`", "A few ms, not the ~100 ms floor", "The Kafka sink is at-least-once"],
         "show": BASE + ["card"], "set": {"board": {"rows": [":00 3", ":05 1"]}, "card": dict(CARD, mark="ok")}, "links": NO_BIN,
         "code": {"title": "From the Spark 4.3.0 docs", "lines": cut("text",
             "counts.writeStream()",
             "    .format(\"kafka\")",
             "    .outputMode(\"update\")",
             "    .trigger(Trigger.RealTime(\"5 minutes\"))",
             "    .option(\"checkpointLocation\", ...",
             "    .start()")},
         "beats": [
             {"say": "Can Nina skip the wait for a page? In real-time mode, she takes each receipt as it comes, and tells Omar at once.",
              "mark": ["nina"], "move": [[P_N, "req", 0], [N_O, "msg", 700], [P_N, "req", 1200], [N_O, "msg", 1900]],
              "notes": [["top", "real-time mode", "sand"]]},
             {"say": "In the code, Spark starts long tasks, one for each input partition. The labs have no run of this mode: the facts come from the docs.",
              "mark": ["nina"], "line": [3], "notes": [["top", "from the docs, no run", "plain"]]},
             {"say": "The wait drops from about one hundred milliseconds to a few milliseconds. Update is the only mode that it accepts.",
              "mark": ["omar"], "line": [2]},
             {"say": "But Nina ticks the card only at the end of a batch. A batch lasts five minutes by default, and five seconds at least.",
              "mark": ["card"], "line": [3, 4], "notes": [["top", "a checkpoint interval", "plain"]]},
             {"say": "The sink writes during the batch. After a failure, Nina does the batch again from the last tick, so Omar gets some alerts two times.",
              "mark": ["omar"], "move": [[N_O, "msg", 0], [N_O, "msg", 500]], "notes": [["left", "Kafka sink: at-least-once", "danger"]]},
         ]},
        {"part": 4, "title": "A real-time query holds a core per partition",
         "chips": ["Kafka in; no `foreachBatch`", "24 + 8 partitions: 32 cores", "Drop repeats by merchant and window"],
         "show": BASE + ["card"], "set": {"board": {"rows": [":00 3", ":05 1"]}, "card": dict(CARD, mark="ok")}, "links": NO_BIN,
         "beats": [
             {"say": "So Omar drops repeats, for example by merchant and window. No exactly-once sink ships yet.",
              "mark": ["omar"], "notes": [["left", "the reader drops repeats", "mint"]]},
             {"say": "The source must be Kafka. The sinks have no `foreachBatch`, so a real-time query cannot write to Iceberg.",
              "voice": "The source must be Kafka. The sinks have no for each batch, so a real-time query cannot write to Iceberg.",
              "mark": ["page"], "notes": [["top", "no foreachBatch: no Iceberg", "danger"]]},
             {"say": "A stateful query needs a core for each source partition plus each shuffle partition, all the time.",
              "mark": ["nina"]},
             {"say": "On paper: a topic of 24 partitions and 8 shuffle partitions need at least 32 cores.",
              "voice": "On paper: a topic of twenty-four partitions and eight shuffle partitions need at least thirty-two cores.",
              "mark": ["nina"], "notes": [["top", "24 + 8: 32 cores", "plain"]]},
             {"say": "Kafka Streams fits a program that lives on Kafka, and Flink fits when streaming is the product. Spark fits a team that runs it for batch work and lakehouse tables.",
              "mark": ["board"]},
         ]},
        # ================= how to do it, and the return
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Gradle and JDK 21, no Kafka", "11 tests fail, then pass", "Spark in local mode"],
         "flat": {"code": {"title": "Terminal, from the labs folder", "lines": cut("text box0 box1 box2 box3 run_stub",
             "./gradlew :bigdata:test --tests 'sfz.stream.l08.*'",
             "11 tests completed, 11 failed",
             "labs/bigdata/src/main/kotlin/sfz/stream/l08/...",
             "    ... WindowedCounter.kt",
             "labs/bigdata/src/main/kotlin/sfz/stream/l08/...",
             "    ... AuthorizationCounts.kt",
             "./gradlew :bigdata:test --tests 'sfz.stream.l08.*'",
             "./gradlew :bigdata:demo ...EventTimeDemoKt",
             "./gradlew :bigdata:demo ...WatermarkDemoKt",
             "./gradlew :bigdata:demo ...OutputModesDemoKt",
             "./gradlew :bigdata:demo ...ExactlyOnceDemoKt")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the tests of the lab with Gradle.",
              "voice": "Now do it on your own computer. From the labs folder, run the tests of the lab with Gradle.",
              "line": [0]},
             {"say": "On the test Mac, all 11 tests failed at first. Spark runs in local mode, so you need no cluster and no Kafka.",
              "voice": "On the test Mac, all eleven tests failed at first. Spark runs in local mode, so you need no cluster and no Kafka.",
              "line": [1]},
             {"say": "In `WindowedCounter.kt`, write the model: the window of a time, the watermark, and the closed windows.",
              "voice": "In windowed counter dot K T, write the model: the window of a time, the watermark, and the closed windows.",
              "line": [2, 3]},
             {"say": "In `AuthorizationCounts.kt`, write the Spark query: watermark, window, count, and append into Iceberg.",
              "voice": "In authorization counts dot K T, write the Spark query: watermark, window, count, and append into Iceberg.",
              "line": [4, 5]},
             {"say": "Run the tests until all 11 pass. Then run the four demos, and compare each output with this video.",
              "voice": "Run the tests until all eleven pass. Then run the four demos, and compare each output with this video.",
              "line": [6, 7, 8, 9, 10]},
         ]},
        {"part": 4, "title": "The till goes down again, and no alarm fires",
         "chips": ["`withWatermark` on the window column", "Before the `groupBy`", "`foreachBatch` uses the batch id"],
         "show": BASE + ["card"], "set": {"board": {"rows": EVENT}, "card": dict(CARD, mark="ok"), "page": page(["10:20", "10:21", "10:22"])},
         "callout": ["warn", "Rule", "Make the sink ignore a batch id that it already has."],
         "beats": [
             {"say": "The next week, the till goes down again from 10:10 to 10:20.",
              "voice": "The next week, the till goes down again from ten ten to ten twenty.",
              "mark": ["page"], "move": [[P_N, "req", 0], [P_N, "req", 400]]},
             {"say": "Nina counts by the printed time, so each column shows 15. No alarm fires on the good merchant.",
              "voice": "Nina counts by the printed time, so each column shows fifteen. No alarm fires on the good merchant.",
              "mark": ["board"], "move": [[N_B, "write", 0]], "notes": [["top", "each window: 15", "mint"]]},
             {"say": "A crash comes, and Omar still has each row only once.",
              "mark": ["omar"], "move": [[N_O, "msg", 0]], "notes": [["left", "each row once", "mint"]]},
             {"say": "In your code, look for `withWatermark` on the column of the window, before the `groupBy`.",
              "voice": "In your code, look for with watermark on the column of the window, before the group by.",
              "mark": ["nina"]},
             {"say": "Then look at each `foreachBatch`. Does it use the batch id, or does it append a replayed batch twice?",
              "voice": "Then look at each for each batch. Does it use the batch id, or does it append a replayed batch twice?",
              "mark": ["card"], "notes": [["top", "does your sink skip replays?", "mint"]]},
         ]},
    ],
}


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
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in {"morning", "nothing", "thing", "string", "pending", "setting", "streaming", "sliding", "during"}:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            if len(re.split(r"(?<=[.!?])\s+", bt["say"].strip())) != len(re.split(r"(?<=[.!?])\s+", t.strip())):
                bad.append(f"step {s + 1} beat {b + 1}: say and voice have a different number of sentences")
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
    out = ROOT / "content/story/stream-08.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
