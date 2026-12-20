#!/usr/bin/env python3
"""The story video of stream-07, "Fault tolerance in stream processing: checkpoints and exactly-once": writes
content/story/stream-07.json (rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/stream07_stage.py):
the same back office, the same people and the same objects, and it plays alone.

The plan:
- The place: the back office of your coffee shop. Ivy counts the payments of each card from two notebooks onto the whiteboard, writes a row to the outbox for each payment, and sends a letter when a count reaches 10.
- The people: Ivy, the clerk who counts (the operator and its state). Omar, the manager who puts coloured slips into the notebooks and takes the photo (the checkpoint coordinator).
- The stake: Ivy faints and starts again. Rows go out two times (1,051 rows for 1,000 payments), counts go too high, and 135 or 150 letters go out where 90 were due.
- Steps 1 to 3 (part 1): a batch runs again, a stream job must restart in agreement; record at a time writes 51 rows twice; micro-batches save the rows and the offset together, and a row waits 50.5 ms.
- Steps 4 to 7 (part 2): a photo of the board and both bookmarks; the coloured slip (a barrier) never passes a line; a sequence diagram of barrier, block, save and acknowledge; the output of SnapshotDemo: records counted equal the sum of the offsets, checkpoint 3 is missing.
- Steps 8 to 11 (part 3): alignment blocks the fast notebook (68.5 ms a run), and backpressure makes a checkpoint last minutes; no alignment counts lines after the slip (152 of 178 snapshots, 23 of 30 runs too high); the unaligned checkpoint keeps the waiting lines; checkpointing is off by default.
- Steps 12 to 14 (part 4): rows in the outbox go out twice after a restore; an idempotent sink and a transactional sink; the output of SinkDemo; letters: 135 or 150 sent of 90; write the letter as an output record with an idempotency key.
- Step 15 (part 5): where the board lives sets the restart: a changelog replay in Kafka Streams, a download from the safe in Flink 1.x, remote state in Flink 2.0; a replay needs the log.
- Step 16: how to do it on your computer: the lab tests, the two files, the demos.
- Step 17: the return.
- The first fix that fails: move the bookmark after each 100 rows, then take the photo while Ivy keeps reading both notebooks. Rows come twice, and 23 of 30 crashed runs count too high.
- The turn: a coloured slip in each notebook, and Ivy waits for both slips (barriers and alignment), so the photo and the two bookmarks describe one moment. A sink by key or a transactional sink keeps the outbox right.
- The real thing: CountingTask and TransactionalSink of the lab, the record-at-a-time loop of MicroBatchDemo, and the output of MicroBatchDemo, SnapshotDemo, AlignmentDemo and SinkDemo, in code panels.
- The cost or the limit: alignment costs a wait, an unaligned checkpoint saves more data, a transactional sink makes each result wait up to one checkpoint interval, a restore can take minutes, and a letter that left the shop cannot come back.
- The return: the next morning Ivy faints again; the board and the bookmarks agree, and each cardholder gets one letter. In your code, look for checkpoints that are on, and for each call inside the job to a mail service, a bank or a database that is not the sink.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from stream07_stage import STAGE, A_I, B_I, I_W, I_O, C_W, O_P, W_S, BOARD0, BOARD2   # noqa: E402
from flat import seq                                                                     # noqa: E402

LAB = ROOT / "labs/sim/src"
RUN = ROOT / "brief/gen/runs/stream-07"
LESSON = json.loads((ROOT / "content/lessons/stream-07.json").read_text())


def _box(i):
    t = LESSON["sections"][i].get("try", {})
    c = t.get("code", {}) or {}
    a = c.get("alt", {}) or {}
    return "\n".join([c.get("src", ""), c.get("run", ""), a.get("src", ""), a.get("run", ""), t.get("expect", ""),
                      *[x.replace("`", "") for x in t.get("steps", [])]])


SRC = {
    "chk": (LAB / "solution/kotlin/sfz/stream/l07/Checkpointing.kt").read_text(),
    "flow": (LAB / "solution/kotlin/sfz/stream/l07/Dataflow.kt").read_text(),
    "micro": (LAB / "demo/kotlin/sfz/stream/l07/demo/MicroBatchDemo.kt").read_text(),
    "test": (LAB / "test/kotlin/sfz/stream/l07/CheckpointingTest.kt").read_text(),
    "box0": _box(0), "box1": _box(1), "box2": _box(2), "box3": _box(3), "box4": _box(4),
    "text": ("\n".join(s["body"] for s in LESSON["sections"]) + "\n" + json.dumps(LESSON["lab"])).replace("`", ""),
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


BASE = ["ivy", "board", "bookA", "bookB", "bmA", "bmB", "camera", "outbox", "omar"]
ALL = BASE + ["post", "safe"]
START = {"board": {"rows": BOARD0, "torn": False}, "outbox": {"letters": 0}, "bmA": {"text": "4"}, "bmB": {"text": "5"},
         "ivy": {"sleep": False}, "camera": {"flash": False}, "bookA": {"rows": 4, "fresh": False},
         "bookB": {"rows": 4, "fresh": False}}
AT2 = dict(START, board={"rows": BOARD2, "torn": False}, bmA={"text": "9"}, bmB={"text": "7"})
NO_CAM = {C_W: "hide"}

things = json.loads(json.dumps(STAGE["things"]))

SEQ_BARRIER = seq(["Notebook A", "Notebook B", "Ivy", "Outbox"], [
    {"from": "Notebook A", "to": "Ivy", "label": "slip 2"},
    {"from": "Ivy", "to": "Ivy", "label": "block A"},
    {"from": "Notebook B", "to": "Ivy", "label": "a line"},
    {"from": "Notebook B", "to": "Ivy", "label": "slip 2"},
    {"from": "Ivy", "to": "Ivy", "label": "save the photo"},
    {"from": "Ivy", "to": "Outbox", "label": "slip 2"},
    {"from": "Outbox", "to": "Ivy", "label": "acknowledge 2", "kind": "reply"},
], label="Aligned barriers: block the first input, wait for the second barrier, save the state, send the barrier on")

STORY = {
    "slug": "stream-07", "lesson": "stream-07", "section": 0,
    "title": "Two notebooks, one board, one photo: checkpoints and exactly-once",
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
        # ================= part 1: a stream job restarts in agreement
        {"part": 0, "title": "Ivy counts each card from two notebooks",
         "chips": ["Input: two logs, each with an offset", "State: a count for each card", "No end to wait for"],
         "show": BASE, "set": START, "links": NO_CAM,
         "beats": [
             {"say": "It is the back office of your coffee shop. Ivy counts the payments of each card from two notebooks.",
              "mark": ["ivy"], "move": [[A_I, "msg", 0], [B_I, "msg", 500], [I_W, "write", 1200]],
              "notes": [["top", "Ivy: the counter", "sand"]]},
             {"say": "The counts go on the whiteboard. For each payment, she also puts a row in the outbox.",
              "mark": ["board"], "set": {"outbox": {"letters": 1}}, "move": [[I_O, "write", 0]],
              "notes": [["top", "the whiteboard: the state", "sand"]]},
             {"say": "A red bookmark in each notebook shows her place. In the code, each notebook is a log, and the bookmark is an offset.",
              "mark": ["bmA", "bmB"], "notes": [["left", "a bookmark: the offset", "sand"]]},
             {"say": "Omar is the manager of the office. If Ivy faints, she must start again with no row and no count twice.",
              "mark": ["omar"], "notes": [["right", "Omar: the manager", "sand"]]},
             {"say": "A batch job only runs again. But these notebooks have no end, so what must Ivy bring back?",
              "mark": ["ivy"]},
         ]},
        {"part": 0, "title": "After a faint, Ivy writes rows again",
         "chips": ["Commit the offset after each 100", "1,051 rows for 1,000 payments", "51 rows twice"],
         "show": BASE, "set": START, "links": NO_CAM,
         "code": {"title": "MicroBatchDemo.kt, record at a time", "lines": cut("micro",
             "while (p < payments) {",
             "  if (!crashed && p > crashAfter) {",
             "    crashed = true; p = committed",
             "    continue }",
             "  rows += p",
             "  if ((p + 1) % 100 == 0)",
             "    committed = p + 1",
             "  p++")},
         "beats": [
             {"say": "First, Ivy writes each row at once. She moves her bookmark after each one hundred payments.",
              "mark": ["outbox"], "line": [4, 5, 6], "set": {"outbox": {"letters": 2}},
              "move": [[I_O, "write", 0], [I_O, "write", 700]], "notes": [["left", "commit after each 100", "plain"]]},
             {"say": "Then Ivy faints after row nine hundred fifty. Make a guess: how many rows go out twice?",
              "mark": ["ivy"], "line": [1], "set": {"ivy": {"sleep": True}}},
             {"say": "She starts again at her bookmark, nine hundred, and writes rows nine hundred to nine hundred fifty again.",
              "mark": ["outbox"], "line": [2], "set": {"ivy": {"sleep": False}, "outbox": {"letters": 3}},
              "move": [[I_O, "poison", 0], [I_O, "poison", 600]], "notes": [["right", "51 rows twice", "danger"]]},
             {"say": "On the test Mac, this version wrote one thousand fifty-one rows for one thousand payments. Fifty-one rows came twice.",
              "mark": ["outbox"], "notes": [["top", "1,051 rows for 1,000", "danger"]]},
             {"say": "So a stream job must bring back three things that agree: its input position, its state, and the output.",
              "mark": ["board"], "notes": [["top", "offset, state, output agree", "mint"]]},
         ]},
        {"part": 0, "title": "A micro-batch saves rows and offset together",
         "chips": ["Rows and end offset in one step", "1,000 rows, 0 duplicates", "A row waits 50.5 ms"],
         "flat": {"code": {"title": "Output of MicroBatchDemo", "lines": cut("box0 run_MicroBatchDemo",
             "record at a time: 1051 rows for 1000 payments, 51 duplicates",
             "crash in the batch [900, 1000): ...",
             "  ... 51 rows in memory are lost",
             "  ... rerun the batch from offset 900",
             "micro-batches:    1000 rows for 1000 payments, 0 duplicates",
             "  ... a row is visible 50.5 ms after its payment on average")}},
         "beats": [
             {"say": "Here is the first version on the test Mac: fifty-one duplicates.",
              "line": [0]},
             {"say": "The second version keeps the rows of one hundred offsets in memory. At the end, it saves the rows and the end offset together.",
              "line": [4]},
             {"say": "A crash in the batch loses only memory: fifty-one rows. The batch runs again from offset nine hundred.",
              "line": [1, 2, 3]},
             {"say": "It wrote one thousand rows, with zero duplicates. Some records ran twice, but each effect shows once: effectively once.",
              "line": [4]},
             {"say": "The price is the wait. A row waited fifty point five milliseconds on average, and Spark gives latencies as low as one hundred milliseconds.",
              "line": [5]},
             {"say": "And a count over five minutes spans many batches. So the board must still go from batch to batch.",
              "line": []},
         ]},
        # ================= part 2: barriers take a snapshot in flight
        {"part": 1, "title": "A photo needs the board and both bookmarks",
         "chips": ["A snapshot: state and offsets", "Each counted record before the offsets", "A restore rewinds each source"],
         "show": BASE, "set": AT2,
         "code": {"title": "Dataflow.kt", "lines": cut("flow",
             "/** A completed checkpoint:",
             "  each source's offset ...",
             "  ... and the counter's state at [id]. */",
             "data class Snapshot(",
             "  val id: Int,",
             "  val offsets: List<Int>,",
             "  val counts: Map<String, Int>)")},
         "beats": [
             {"say": "Omar wants a photo of the board and both bookmarks, taken at one moment.",
              "mark": ["camera"], "line": [3], "notes": [["top", "the photo: a snapshot", "sand"]]},
             {"say": "The photo agrees when each line on the board comes before the bookmarks, and no line comes after them.",
              "mark": ["board"], "line": [5, 6]},
             {"say": "Then a restart loads the board from the photo, and it moves each bookmark back to its place. Each line counts once.",
              "mark": ["bmA", "bmB"], "move": [[C_W, "heavy", 0, "back"]]},
             {"say": "In the code, a saved snapshot is a checkpoint: the offsets of the sources and the counts of the counter.",
              "mark": ["camera"], "line": [0, 1, 2, 3, 4, 5, 6], "notes": [["top", "a saved photo: a checkpoint", "plain"]]},
             {"say": "But Ivy reads on while Omar takes the photo. How does he get one moment with no stop?",
              "mark": ["omar"]},
         ]},
        {"part": 1, "title": "A coloured slip splits each notebook",
         "chips": ["Barriers from the sources", "Barriers never overtake records", "Two inputs: align"],
         "show": BASE, "set": dict(START, board={"rows": BOARD0, "torn": False}),
         "code": {"title": "Checkpointing.kt, CountingTask", "lines": cut("chk",
             "fun canTake(input: Int): Boolean =",
             "  !aligned || !seen[input]",
             "is Barrier -> {",
             "  seen[input] = true",
             "  if (seen.all { it }) {",
             "    onSnapshot(item.id, counts)",
             "    seen.fill(false)",
             "    listOf(item)")},
         "beats": [
             {"say": "So Omar puts a coloured slip into each notebook, and he notes the place of each bookmark.",
              "mark": ["omar"], "move": [[A_I, "ping", 0], [B_I, "ping", 300]],
              "notes": [["top", "the coloured slip: a barrier", "sand"]]},
             {"say": "A slip never passes a line. So the slip splits each notebook into before and after.",
              "mark": ["bookA"], "notes": [["left", "barriers never overtake records", "plain"]]},
             {"say": "Ivy reaches the slip in notebook A, and she reads no more lines of A. She waits for the slip in notebook B.",
              "mark": ["bookA"], "line": [0, 1, 2, 3], "move": [[A_I, "ping", 0]]},
             {"say": "When the slip in B comes, the camera takes the photo. Then Ivy sends the slip on to the outbox.",
              "mark": ["camera"], "line": [4, 5, 6, 7], "set": {"board": {"rows": BOARD2}, "bmA": {"text": "9"},
                                                                 "bmB": {"text": "7"}, "camera": {"flash": True}},
              "move": [[B_I, "ping", 0], [C_W, "heavy", 900], [I_O, "ping", 1600]]},
             {"say": "In the code, the slip is a barrier. Chandy and Lamport showed this method in nineteen eighty-five, and Flink uses it.",
              "voice": "In the code, the slip is a barrier. Chandy and Lamport showed this method in nineteen eighty-five, and Flink uses it.",
              "mark": ["camera"], "set": {"camera": {"flash": False}}, "notes": [["top", "Flink: Chandy-Lamport, 1985", "plain"]]},
         ]},
        {"part": 1, "title": "Block A, wait for B, save, send on",
         "chips": ["Align, then snapshot", "The sink acknowledges", "Then the checkpoint is complete"],
         "flat": {"svg": SEQ_BARRIER},
         "code": {"title": "Checkpointing.kt, CountingTask", "lines": cut("chk",
             "fun canTake(input: Int): Boolean =",
             "  !aligned || !seen[input]",
             "is Barrier -> {",
             "  seen[input] = true",
             "  if (seen.all { it }) {",
             "    onSnapshot(item.id, counts)",
             "    seen.fill(false)",
             "    listOf(item)")},
         "beats": [
             {"say": "Here is the order. Slip two comes out of notebook A first, and Ivy reads no more lines of A.",
              "n": 2, "hi": ["m0", "m1"], "line": [0, 1, 3]},
             {"say": "Lines of notebook B still come in, and Ivy counts them. Then slip two comes out of B.",
              "n": 4, "hi": ["m2", "m3"], "line": [4]},
             {"say": "Now each line before the two slips is on the board, and no line after them. Ivy saves the photo.",
              "n": 5, "hi": ["m4"], "line": [5]},
             {"say": "She opens notebook A again, and she sends slip two on, before any later row.",
              "n": 6, "hi": ["m5"], "line": [6, 7]},
             {"say": "When the outbox acknowledges slip two, the checkpoint is complete.",
              "n": 7, "hi": ["m6"]},
         ]},
        {"part": 1, "title": "Each photo counts the sum of its bookmarks",
         "chips": ["Two sources of 50 records", "Checkpoint 2: [9, 7], 16 records", "Checkpoint 3 never completed"],
         "flat": {"code": {"title": "Output of SnapshotDemo", "lines": cut("box1 run_SnapshotDemo",
             "checkpoint  source offsets  ...  records counted",
             "1           [4, 5]          ...  9",
             "2           [9, 7]          ...  16",
             "4           [9, 7]          ...  16",
             "5           [14, 12]        ...  26",
             "7           [50, 50]        ...  100",
             "crashed at 160 ms; restarted from checkpoint 2",
             "finished at 424 ms: 100 updates written, 0 duplicates",
             "final counts {card-1=17, card-2=42, card-3=41}, ...",
             "  ... truth {card-1=17, card-2=42, card-3=41}")}},
         "beats": [
             {"say": "The demo `SnapshotDemo` runs the lab model: two sources of fifty records, and a checkpoint each twenty milliseconds.",
              "voice": "The demo, snapshot demo, runs the lab model: two sources of fifty records, and a checkpoint each twenty milliseconds.",
              "line": [0]},
             {"say": "Check one rule on each line. Checkpoint one had offsets four and five, and nine records counted.",
              "line": [1]},
             {"say": "Checkpoint two had offsets nine and seven, and sixteen records. Each line obeys the rule.",
              "line": [2, 3, 4, 5]},
             {"say": "The job crashed at one hundred sixty milliseconds and restarted from checkpoint two. Checkpoint three was not complete, so it did not count.",
              "line": [6, 3]},
             {"say": "It ended with one hundred updates and zero duplicates, and the final counts matched the truth.",
              "line": [7, 8, 9]},
         ]},
        # ================= part 3: alignment: a wait, or a double count
        {"part": 2, "title": "The wait for a slip blocks notebook A",
         "chips": ["Aligned: blocked 68.5 ms a run", "Backpressure delays the barrier", "A checkpoint can last minutes"],
         "show": BASE, "set": dict(AT2, bookA={"rows": 8, "fresh": False}),
         "beats": [
             {"say": "Alignment has a price. While Ivy waits for the slip in B, the lines of A wait in front of her.",
              "mark": ["bookA"], "move": [[B_I, "ping", 0]], "notes": [["left", "lines of A wait", "danger"]]},
             {"say": "The demo `AlignmentDemo` ran the job in thirty orders, with a crash in each. Each aligned run waited sixty-eight point five milliseconds.",
              "voice": "The demo, alignment demo, ran the job in thirty orders, with a crash in each. Each aligned run waited sixty-eight point five milliseconds.",
              "mark": ["ivy"], "notes": [["top", "blocked 68.5 ms a run", "plain"]]},
             {"say": "On a busy day, a slow clerk makes lines pile up, and the work before her slows down. That is backpressure.",
              "mark": ["bookB"], "set": {"bookB": {"rows": 12, "fresh": False}}, "notes": [["right", "backpressure", "plain"]]},
             {"say": "The slip then waits behind the pile, so a checkpoint can last minutes. The Flink docs say hours, on some paths.",
              "mark": ["bookB"], "notes": [["top", "a checkpoint can take minutes", "danger"]]},
             {"say": "So Omar tells Ivy: do not wait for the slip of B.",
              "mark": ["omar"]},
         ]},
        {"part": 2, "title": "Skip the wait, and counts go too high",
         "chips": ["Alignment off: no wait", "The photo holds lines after the slip", "A restore counts them again"],
         "show": BASE, "set": dict(AT2, bookA={"rows": 8, "fresh": False}),
         "code": {"title": "CheckpointingTest.kt", "lines": cut("test",
             "fun `a snapshot taken without alignment",
             "  can count records past its offsets`() {",
             "  ...job(aligned = false, append, seed)...",
             "    .completed.filter {",
             "      it.counts.values.sum() >",
             "      it.offsets.sum() }")},
         "beats": [
             {"say": "With no alignment, Ivy reads on in A after its slip, and she counts those lines.",
              "mark": ["ivy"], "move": [[A_I, "msg", 0], [A_I, "msg", 500], [I_W, "write", 1000]],
              "notes": [["top", "no alignment: no wait", "plain"]]},
             {"say": "Then the slip of B comes, and the camera takes the photo. The board now holds lines from after the slip of A.",
              "mark": ["board"], "set": {"camera": {"flash": True}}, "move": [[B_I, "ping", 0], [C_W, "heavy", 800]]},
             {"say": "But bookmark A in the photo is still before those lines. The counts are larger than the sum of the offsets.",
              "mark": ["bmA"], "line": [3, 4, 5], "set": {"camera": {"flash": False}, "board": {"torn": True}},
              "notes": [["left", "counts above the offsets", "danger"]]},
             {"say": "Ivy faints and restarts from that photo. She reads those lines again, and she counts them a second time.",
              "mark": ["board"], "set": {"ivy": {"sleep": False}}, "move": [[A_I, "poison", 0], [I_W, "poison", 600]]},
             {"say": "The lab test with this name finds such snapshots: alignment off, an append sink, thirty seeds.",
              "mark": ["board"], "line": [0, 1, 2]},
         ]},
        {"part": 2, "title": "Alignment on and off, 30 crashed runs each",
         "chips": ["30 seeds, alignment on and off", "On: 0 inconsistent", "Off: 23 of 30 runs too high"],
         "flat": {"code": {"title": "Output of AlignmentDemo", "lines": cut("box2 run_AlignmentDemo",
             "alignment  snapshots  inconsistent  runs overcounting  ...",
             "on         195        0             0 of 30            68.5",
             "off        178        152           23 of 30           0.0")}},
         "beats": [
             {"say": "Make a guess. With alignment off, is each snapshot wrong, and does each crashed run count too high?",
              "line": [0]},
             {"say": "With alignment on: one hundred ninety-five snapshots, zero wrong, and zero runs too high. Each run waited sixty-eight point five milliseconds.",
              "line": [1]},
             {"say": "With alignment off: one hundred fifty-two of one hundred seventy-eight snapshots were wrong. Twenty-three of thirty runs counted too high.",
              "line": [2]},
             {"say": "Not each snapshot and not each run. Some orders let no line pass a slip.",
              "line": [2]},
         ]},
        {"part": 2, "title": "An unaligned photo keeps the waiting lines",
         "chips": ["Unaligned checkpoint", "Waiting records join the state", "More I/O, and off by default"],
         "show": BASE, "set": dict(AT2, bookA={"rows": 8, "fresh": False}),
         "beats": [
             {"say": "There is a second way. The slip jumps over the lines that wait in front of Ivy.",
              "mark": ["bookA"], "move": [[A_I, "ping", 0]], "notes": [["top", "the slip jumps the line", "plain"]]},
             {"say": "The photo then keeps those lines too. A restart puts them back first, so the board stays exactly once.",
              "mark": ["camera"], "set": {"camera": {"flash": True}}, "move": [[C_W, "heavy", 0]],
              "notes": [["left", "waiting lines join the photo", "mint"]]},
             {"say": "In the code, that is an unaligned checkpoint. The Flink docs warn that it adds input and output pressure.",
              "mark": ["camera"], "set": {"camera": {"flash": False}}, "notes": [["right", "unaligned: more data saved", "danger"]]},
             {"say": "One default catches people: in Flink, checkpoints are off by default.",
              "mark": ["camera"], "notes": [["top", "checkpointing: off by default", "danger"]]},
             {"say": "A job with no checkpoint interval restarts with an empty board, and each count starts at zero.",
              "mark": ["board"], "set": {"board": {"rows": BOARD0}}},
         ]},
        # ================= part 4: exactly-once stops at the sink
        {"part": 3, "title": "Rows in the outbox go out twice",
         "chips": ["Idempotent sink or transactional sink", "Prepare at the barrier, commit at the end", "Each result waits"],
         "show": BASE, "set": dict(AT2, outbox={"letters": 2}),
         "code": {"title": "Checkpointing.kt, TransactionalSink", "lines": cut("chk",
             "is Update -> { open += item; null }",
             "is Barrier -> {",
             "  prepared[item.id] = open.toList()",
             "  open.clear()",
             "  item.id",
             "override fun onCheckpointComplete(id: Int) {",
             "  for (updates in ready.values)",
             "    external += updates")},
         "beats": [
             {"say": "Between the photo and the faint, rows already went from the outbox to the world.",
              "mark": ["outbox"], "set": {"outbox": {"letters": 3}}, "move": [[I_O, "write", 0]]},
             {"say": "After the restore, Ivy reads those lines again, and she writes their rows again. The board is exactly once, but the outbox is not.",
              "mark": ["outbox"], "move": [[I_O, "poison", 0]], "notes": [["left", "rows twice", "danger"]]},
             {"say": "Fix one: write each row by its card key, so a second write puts the same value again. That is an idempotent sink.",
              "mark": ["outbox"], "notes": [["top", "idempotent: by key", "mint"]]},
             {"say": "Fix two: a transactional sink. Rows go into an open transaction, and at the slip, the sink prepares it.",
              "mark": ["outbox"], "line": [0, 1, 2, 3, 4], "notes": [["top", "transactional sink", "mint"]]},
             {"say": "When the checkpoint is complete, the sink commits, and the world sees the rows. So each result waits up to one checkpoint interval.",
              "mark": ["camera"], "line": [5, 6, 7], "notes": [["right", "waits one interval", "plain"]]},
         ]},
        {"part": 3, "title": "Only alignment and a transactional sink gave 0",
         "chips": ["Four setups, 30 crashed runs each", "Aligned and transactional: 0", "Off: 23 runs wrong"],
         "flat": {"code": {"title": "Output of SinkDemo", "lines": cut("box3 run_SinkDemo",
             "alignment  sink ... duplicates ... runs with wrong counts",
             "on         append ... 318 ... 0 of 30",
             "on         transactional ... 0 ... 0 of 30",
             "off        append ... 460 ... 23 of 30",
             "off        transactional ... 75 ... 23 of 30")}},
         "beats": [
             {"say": "The demo `SinkDemo` runs four setups, thirty crashed runs each, three thousand records in all.",
              "voice": "The demo, sink demo, runs four setups, thirty crashed runs each, three thousand records in all.",
              "line": [0]},
             {"say": "Aligned, with a sink that appends: three hundred eighteen duplicates, but the counts stayed right.",
              "line": [1]},
             {"say": "Aligned, with a transactional sink: zero duplicates, and zero runs with wrong counts.",
              "line": [2]},
             {"say": "With no alignment, both sinks wrote duplicates, and twenty-three runs had wrong counts. A good sink cannot fix a wrong board.",
              "line": [3, 4]},
             {"say": "Kafka Streams has no barriers. The Kafka design note KIP-129 puts its output, state and offsets in one transaction.",
              "voice": "Kafka Streams has no barriers. The Kafka design note K I P one hundred twenty-nine puts its output, state and offsets in one transaction.",
              "line": []},
         ]},
        {"part": 3, "title": "No photo calls a letter back",
         "chips": ["90 letters due", "A replay sends them again", "An output record with a key"],
         "show": ALL, "set": dict(AT2, outbox={"letters": 2}),
         "callout": ["warn", "Rule", "Write each side effect as an output record, and send it outside the job."],
         "beats": [
             {"say": "Now the letters: Ivy sends one when the count of a card reaches ten. Ninety letters were due.",
              "mark": ["post"], "move": [[O_P, "write", 0]], "notes": [["top", "90 letters due", "plain"]]},
             {"say": "Make a guess: does any setup send exactly ninety?",
              "mark": ["post"]},
             {"say": "No: each setup sent one hundred thirty-five or one hundred fifty. A letter inside the job goes again on each replay.",
              "mark": ["post"], "move": [[O_P, "poison", 0], [O_P, "poison", 600]],
              "notes": [["top", "135 or 150 sent", "danger"]]},
             {"say": "A letter leaves the shop, and no photo calls it back. The same holds for an email, a bank call, or a write to another database.",
              "mark": ["post"]},
             {"say": "So Ivy writes each letter as a row in the outbox. Another program sends it, with an idempotency key.",
              "mark": ["outbox"], "notes": [["top", "a letter: a keyed row", "mint"]]},
         ]},
        # ================= part 5: where the state lives sets the restart
        {"part": 4, "title": "Where the board lives sets the restart",
         "chips": ["Local RocksDB, or remote state", "1,000 records for 10 accounts", "A replay needs the log"],
         "show": ALL, "set": AT2,
         "beats": [
             {"say": "A correct restart can still be slow. Ivy must get the board back first, and the time depends on where it lives.",
              "mark": ["board"], "set": {"board": {"rows": BOARD0}}},
             {"say": "Kafka Streams keeps the board on local disk, with a changelog topic. Ten accounts restored one thousand records.",
              "mark": ["board"], "notes": [["right", "1,000 records, 10 accounts", "plain"]]},
             {"say": "Flink version one also keeps the board on local disk. At each checkpoint, it copies the board to the safe, and a restart downloads it back.",
              "mark": ["safe"], "set": {"board": {"rows": BOARD2}}, "move": [[W_S, "heavy", 0], [W_S, "heavy", 1400, "back"]],
              "notes": [["right", "Flink 1.x: copies to safe", "plain"]]},
             {"say": "Flink two keeps the main board in the safe, and the local disk is a cache. Its authors report recovery up to forty-nine times faster.",
              "mark": ["safe"], "notes": [["right", "their numbers, no run here", "plain"]]},
             {"say": "A board of the last five minutes needs none of this. But each repair reads the notebooks again, so it works only while they keep their lines.",
              "mark": ["bookA", "bookB"], "notes": [["top", "a replay needs the log", "danger"]]},
         ]},
        # ================= how to do it, and the return
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Only the JDK, no Flink", "9 tests fail, then pass", "A model, not Flink"],
         "flat": {"code": {"title": "Terminal, from the labs folder", "lines": cut("text box0 box1 box2 box3 run_stub",
             "./gradlew :sim:test --tests 'sfz.stream.l07.*'",
             "9 tests completed, 9 failed",
             "labs/sim/src/main/kotlin/sfz/stream/l07/Dataflow.kt",
             "labs/sim/src/main/kotlin/sfz/stream/l07/Checkpointing.kt",
             "canTake is one line: !aligned || !seen[input].",
             "./gradlew :sim:test --tests 'sfz.stream.l07.*'",
             "./gradlew :sim:demo -Pmain=...l07.demo.SnapshotDemoKt",
             "./gradlew :sim:demo -Pmain=...l07.demo.SinkDemoKt")}},
         "beats": [
             {"say": "Now do it on your own computer: from the `labs` folder, run the tests of the lab with Gradle. You need only the JDK.",
              "voice": "Now do it on your own computer: from the labs folder, run the tests of the lab with Gradle. You need only the J D K.",
              "line": [0]},
             {"say": "On the test Mac, all 9 tests failed at first, on the open tasks in `Checkpointing.kt`.",
              "voice": "On the test Mac, all nine tests failed at first, on the open tasks in checkpointing dot K T.",
              "line": [1, 3]},
             {"say": "Read `Dataflow.kt`, which is complete. Then write `CountingTask` and `TransactionalSink` in `Checkpointing.kt`.",
              "voice": "Read dataflow dot K T, which is complete. Then write the task that counts and the transactional sink in checkpointing dot K T.",
              "line": [2, 3, 4]},
             {"say": "Run the tests until all 9 pass. One test shows exactly-once state with duplicate output.",
              "voice": "Run the tests until all nine pass. One test shows exactly-once state with duplicate output.",
              "line": [5]},
             {"say": "Then run `SnapshotDemo` and `SinkDemo`, and check the numbers of each line.",
              "voice": "Then run snapshot demo and sink demo, and check the numbers of each line.",
              "line": [6, 7]},
         ]},
        {"part": 4, "title": "Ivy faints again, and each card gets one letter",
         "chips": ["Checkpoints on, interval set", "A sink by key or a transaction", "No side effect inside the job"],
         "show": ALL, "set": AT2,
         "beats": [
             {"say": "The next morning, Ivy faints again in the middle of the rush.",
              "mark": ["ivy"], "set": {"ivy": {"sleep": True}}},
             {"say": "She starts from the last photo. The board and the two bookmarks agree, so no count goes too high.",
              "mark": ["camera"], "set": {"ivy": {"sleep": False}}, "move": [[C_W, "heavy", 0, "back"]],
              "notes": [["top", "board and bookmarks agree", "mint"]]},
             {"say": "The outbox writes by key, and each cardholder gets one letter.",
              "mark": ["outbox"], "move": [[I_O, "write", 0], [O_P, "write", 700]]},
             {"say": "In your code, check that checkpoints are on, and that the interval fits your latency.",
              "mark": ["camera"], "notes": [["top", "are checkpoints on?", "mint"]]},
             {"say": "Then look inside the job for each call to a mail service or a bank. Also look for a write to a database that is not the sink.",
              "mark": ["post"], "notes": [["top", "which call runs inside?", "mint"]]},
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
                if w.lower() not in {"morning", "nothing", "thing", "string", "pending", "setting", "checkpointing", "bring"}:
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
    out = ROOT / "content/story/stream-07.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
