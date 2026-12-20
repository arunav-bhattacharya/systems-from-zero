#!/usr/bin/env python3
"""The story video of derive-01, "Data integration: systems of record, lambda and kappa": writes
content/story/derive-01.json (rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/derive01_stage.py):
the same back office, the same people and the same objects, and it plays alone.

The plan:
- The place: the back office of Omar's coffee shops. Each sale goes on the next line of one notebook (PostgreSQL, the system of record), and clerks keep copies of it.
- The people: Nina keeps the takings sheet on the wall (a derived table), Ben keeps his cards (the search index, later the speed layer and the shop notifier), and Omar, the owner, reads the numbers.
- The stake: if each sale must reach every copy in one step, Ben steps out for 3 minutes and 9,000 of 30,000 sales fail. Later Omar wants the net takings, so the method of the sheet must change while he reads it.
- Steps 1 to 3 (part 1): one record and many copies; one write to every copy turns 9,000 sales away; CDC reads each commit from the write-ahead log (the logical decoding lines of pay-77) and keeps its bookmark.
- Steps 4 to 6 (part 2): one notebook gives one order (pay-77, state machine replication, partitions); a sequence diagram of a refund that overtakes its dispute decision; 76 of 1,000 refunds early, 1,140.00 of fees, the fix with the offset of the cause and its wait.
- Steps 7 and 8 (part 3): lambda: Nina recounts in batch runs, Ben keeps a running count, Omar adds the two (Marz, 13 October 2011); the two versions in code differ in refunds, rates and time, and the number jumps (Kreps, 2 July 2014).
- Steps 9 to 13 (part 4): kappa: a fresh sheet v2 from page one (Migration.startV2); retention.ms of 7 days and the command for 30; processing time puts 554,322.25 on day 30 (ReplayDemo); the one line of DailyNet.apply; the size of the replay (395 a minute, 16 minutes, 6,080 records).
- Steps 14 to 18 (part 5): move nobody at a lag above 0, then 5%, 25%, 100% by a hash bucket (Migration.shift); rollback is one assignment, retireV1 has no way back; two jobs, repeated side effects and ReplayPropertyTest; how to do it; the return.
- The first fix that fails: two clerks and two methods for one number (lambda). The number jumps at each batch run, and each fix happens two times. Before it, the first idea fails too: one all-or-nothing write to every copy.
- The turn: one method. Nina takes a fresh sheet and starts again at page one of the notebook, by the date in each line (event time), and Omar moves the readers in shares while sheet v1 still runs.
- The real thing: the pg logical decoding lines, the output of ContainmentDemo, CausalityDemo and ReplayDemo, the two versions of the fraud feature, Migration.kt, Views.kt and ReplayPropertyTest, in code panels.
- The cost or the limit: order exists only inside one log or one partition, and a fix across logs costs a wait; two jobs and two tables during the cutover; a replay repeats side effects; the last step has no way back; Kafka deletes after 7 days by default.
- The return: next morning Omar reads the net takings on sheet v2. In your code, look for the system of record, for the way each copy gets its changes, and for retention.ms against your longest replay.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from derive01_stage import STAGE, book  # noqa: E402
from flat import seq                    # noqa: E402

ID = "derive-01"
LAB = ROOT / "labs/sim/src"
LESSON = json.loads((ROOT / f"content/lessons/{ID}.json").read_text())


def _try(i, part):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") if part == "src" else t.get("expect", "")


SRC = {
    "mig": (LAB / "solution/kotlin/sfz/derive/l01/Migration.kt").read_text(),
    "views": (LAB / "solution/kotlin/sfz/derive/l01/Views.kt").read_text(),
    "world": (LAB / "solution/kotlin/sfz/derive/l01/World.kt").read_text(),
    "prop": (LAB / "test/kotlin/sfz/derive/l01/ReplayPropertyTest.kt").read_text(),
    "box1": _try(0, "expect"), "box2": _try(1, "expect"), "lam": _try(2, "src"),
    "box4": _try(3, "src") + "\n" + _try(3, "expect").replace("`", ""),
    "text": ("\n".join(s["body"] for s in LESSON["sections"]) + "\n" + json.dumps(LESSON["lab"])).replace("`", ""),
    # the measured runs of the lesson writer, as brief/retrofit/derive-01.md gives them
    "note": (ROOT / f"brief/retrofit/{ID}.md").read_text().replace("`", ""),
    "task": "cd labs\n" + "\n".join((sec.get("try", {}).get("code") or {}).get("run", "") for sec in LESSON["sections"]),
}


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


B_N, B_B, N_1, B_C, N_2, D_B = "bn", "bb", "n1", "bc", "n2", "db"
ALL = ["book", "nina", "ben", "v1", "cards", "omar"]

SEQ_RACE = seq(["Support", "Disputes", "Ben", "Payments"], [
    {"from": "Support", "to": "Disputes", "label": "decide dispute"},
    {"from": "Support", "to": "Payments", "label": "refund, 1 to 6 s later"},
    {"from": "Payments", "to": "Ben", "label": "refund: 50-300 ms", "kind": "async"},
    {"from": "Ben", "to": "Ben", "label": "fee 15.00"},
    {"from": "Disputes", "to": "Ben", "label": "decision: 0.1-2.5 s", "kind": "async"},
], label="Two logs: the refund reaches the notifier before the decision that caused it")

STORY = {
    "slug": ID, "lesson": ID, "section": 0,
    "title": "One notebook, many copies, and a fresh sheet for a new method",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"], "alt": STAGE["alt"], "legend": STAGE["legend"], "view": STAGE["view"],
    "slots": STAGE["slots"], "things": STAGE["things"], "links": STAGE["links"],
    "steps": [
        # ================= part 1: one record, many derived copies
        {"part": 0, "title": "One notebook, and two clerks copy it",
         "chips": ["One system of record", "Four derived stores", "A copy can fall behind"],
         "show": ALL, "set": {"book": book(6, new=5)},
         "beats": [
             {"say": "It is a busy day at Omar's coffee shops. Each sale goes on the next line of one notebook.",
              "mark": ["book"], "notes": [["top", "each sale: the next line", "sand"]]},
             {"say": "Nina copies the takings sheet from the notebook, and Ben copies his search cards.",
              "mark": ["nina", "ben"],
              "move": [[B_N, "msg", 0], [B_B, "msg", 300], [N_1, "write", 1300], [B_C, "write", 1600]]},
             {"say": "In the code, the notebook is PostgreSQL, the system of record. A fact goes there first, and it wins when two stores disagree.",
              "voice": "In the code, the notebook is Postgres, the system of record. A fact goes there first, and it wins when two stores disagree.",
              "mark": ["book"], "notes": [["top", "the system of record", "sand"]]},
             {"say": "The sheet and the cards are derived data. You can throw a copy away and build it again from the notebook.",
              "mark": ["v1", "cards"], "notes": [["left", "sheet v1: a derived table", "sand"], ["right", "cards: a search index", "sand"]]},
             {"say": "The real company has four copies: a search index, a cache, fraud features and a warehouse table. How does each copy get each sale?",
              "mark": ["cards"]},
         ]},
        {"part": 0, "title": "One write to every copy turns sales away",
         "chips": ["All or nothing, or a log", "Search is down for 3 minutes", "9,000 of 30,000 sales fail"],
         "show": ALL,
         "code": {"title": "Output of ContainmentDemo", "lines": cut("box1",
             "async (log + consumers):",
             "  30,000 payments accepted, 0 failed",
             "  search     max lag  9,000 records",
             "  cache      max lag      0 records",
             "  search caught up 5 s after it came back",
             "sync (all-or-nothing):",
             "  21,000 payments accepted, 9,000 failed")},
         "beats": [
             {"say": "First idea: each sale goes to the notebook and to every copy in one step, all or nothing.",
              "mark": ["book"], "move": [[B_N, "msg", 0], [B_B, "msg", 200]],
              "notes": [["top", "first idea: one step", "plain"]]},
             {"say": "Then Ben steps out for three minutes. Each sale needs Ben, so the sales stop.",
              "mark": ["ben"], "dim": ["cards"], "notes": [["right", "Ben out: 3 minutes", "danger"]]},
             {"say": "In ten minutes of sales, 9,000 of 30,000 fail. Each other copy was healthy the whole time.",
              "voice": "In ten minutes of sales, nine thousand of thirty thousand fail. Each other copy was healthy the whole time.",
              "mark": ["ben"], "line": [5, 6], "notes": [["top", "9,000 sales fail", "danger"]]},
             {"say": "So each sale goes only to the notebook. Each clerk copies from it later.",
              "mark": ["book"], "move": [[B_N, "msg", 0], [N_1, "write", 900]],
              "notes": [["top", "the notebook first", "mint"]]},
             {"say": "Now no sale fails. Ben falls 9,000 lines behind, and he catches up 5 seconds after he comes back.",
              "voice": "Now no sale fails. Ben falls nine thousand lines behind, and he catches up five seconds after he comes back.",
              "mark": ["ben"], "line": [0, 1, 2, 3, 4],
              "move": [[B_B, "msg", 0], [B_B, "msg", 400], [B_B, "msg", 800]],
              "notes": [["right", "9,000 behind, then caught up", "mint"]]},
         ]},
        {"part": 0, "title": "CDC copies each commit from the write-ahead log",
         "chips": ["Logical decoding of PostgreSQL", "One line for each change", "A dual write fails quietly"],
         "show": ALL, "set": {"book": book(6, new=5)},
         "code": {"title": "Output of logical decoding", "lines": cut("text",
             "BEGIN 857",
             "table public.payments: INSERT:",
             "  ...status[text]:'CAPTURED'",
             "COMMIT 857",
             "BEGIN 858",
             "table public.payments: UPDATE:",
             "  ...status[text]:'REFUNDED'",
             "COMMIT 858")},
         "beats": [
             {"say": "Why not let the payment code write each store itself? Two writes can arrive in two orders, and a crash between them loses one.",
              "mark": ["nina", "ben"], "notes": [["top", "two writes, two faults", "danger"]]},
             {"say": "No error tells you. That design is a dual write.",
              "mark": ["cards"], "notes": [["top", "a dual write", "danger"]]},
             {"say": "Change data capture, or CDC, removes the second write. It reads each committed change from the write-ahead log of PostgreSQL.",
              "voice": "Change data capture, or C D C, removes the second write. It reads each committed change from the write-ahead log of Postgres.",
              "mark": ["book"], "line": [0, 1, 2, 3], "notes": [["top", "CDC reads the log", "sand"]]},
             {"say": "It appends each change to a log, such as a Kafka topic. Here, payment `pay-77` is captured, and then refunded.",
              "voice": "It appends each change to a log, such as a Kafka topic. Here, payment pay seven seven is captured, and then refunded.",
              "mark": ["book"], "line": [4, 5, 6, 7], "move": [[B_N, "msg", 0], [B_B, "msg", 300]]},
             {"say": "A transaction that rolls back gives no line. A second read gives 0 rows, because the reader keeps its bookmark, as a consumer keeps its offset.",
              "voice": "A transaction that rolls back gives no line. A second read gives zero rows, because the reader keeps its bookmark, as a consumer keeps its offset.",
              "mark": ["book"], "set": {"book": dict(book(6, new=5), mark=6)},
              "notes": [["top", "the bookmark: an offset", "sand"]]},
         ]},
        # ================= part 2: one log gives one order, to a limit
        {"part": 1, "title": "One notebook gives each line one number",
         "chips": ["An offset for each record", "Same start, same order", "Order stops at four places"],
         "show": ALL, "set": {"book": book(6, new=3)},
         "beats": [
             {"say": "In which order does a copy apply the lines? Order matters: `pay-77` has a capture, and then a refund.",
              "voice": "In which order does a copy apply the lines? Order matters: pay seven seven has a capture, and then a refund.",
              "mark": ["book"], "notes": [["top", "capture, then refund", "plain"]]},
             {"say": "A copy that applies the two lines in the other order ends with a captured payment, and it stays wrong.",
              "mark": ["v1"], "notes": [["left", "wrong order: stays wrong", "danger"]]},
             {"say": "Give each copy the same start, the same lines in the same order, and deterministic code. Then each copy ends the same.",
              "mark": ["v1", "cards"], "move": [[B_N, "msg", 0], [B_B, "msg", 0]],
              "notes": [["top", "state machine replication", "sand"]]},
             {"say": "A log gives each record one number, its offset. Past the speed of one leader, order exists only inside one partition.",
              "mark": ["book"], "notes": [["top", "order inside one partition", "mint"]]},
             {"say": "So the payment id is the key, and one payment stays in one partition. Order also stops at regions, teams and phones that go offline.",
              "mark": ["book"], "notes": [["top", "also: regions, teams, phones", "danger"]]},
         ]},
        {"part": 1, "title": "Two notebooks, and the refund comes first",
         "chips": ["Two services, two logs", "Disputes arrive 0.1 to 2.5 s late", "A wrong fee of 15.00"],
         "flat": {"svg": SEQ_RACE},
         "beats": [
             {"say": "Teams are the third place. A support agent decides a dispute, and the disputes service writes it in its own notebook.",
              "n": 1, "hi": ["m0"]},
             {"say": "One to six seconds later, the agent issues the refund in the payments service.",
              "n": 2, "hi": ["m1"]},
             {"say": "Ben reads both notebooks to tell each shop about refunds. The refund reaches him in fifty to three hundred milliseconds.",
              "n": 3, "hi": ["m2"]},
             {"say": "Ben sees no decision, so he counts a refund of the shop itself. The shop pays a fee of 15.00.",
              "voice": "Ben sees no decision, so he counts a refund of the shop itself. The shop pays a fee of fifteen.",
              "n": 4, "hi": ["m3"]},
             {"say": "The decision comes through CDC, up to 2.5 seconds late. No offset orders two notebooks.",
              "voice": "The decision comes through C D C, up to two point five seconds late. No offset orders two notebooks.",
              "n": 5, "hi": ["m4"]},
         ]},
        {"part": 1, "title": "The refund waits for the offset of its cause",
         "chips": ["The cause goes into the event", "76 early refunds, then 0", "A wait of 364 ms at the median"],
         "show": ALL + ["disp"],
         "code": {"title": "Output of CausalityDemo", "lines": cut("box2",
             "no link between the logs:",
             "  ...that caused them: 76 of 1000",
             "  refund fees charged by mistake: 1,140.00",
             "refund carries the offset of its decision",
             "  ...before their decision: 0 of 1000",
             "  refunds held back: 76, median hold 364 ms",
             "  ...longest 1255 ms")},
         "beats": [
             {"say": "On the test Mac, 76 of 1,000 refunds beat their decision. The shops paid 1,140.00 of wrong fees.",
              "voice": "On the test Mac, seventy-six of one thousand refunds beat their decision. The shops paid one thousand one hundred forty of wrong fees.",
              "mark": ["ben"], "line": [0, 1, 2], "move": [[D_B, "slow", 0], [B_B, "msg", 300]],
              "notes": [["right", "76 early, 1,140.00 of fees", "danger"]]},
             {"say": "The fix puts the cause into the event. Each refund carries the offset of its decision in the disputes notebook.",
              "mark": ["disp"], "line": [3], "notes": [["top", "the cause in the event", "mint"]]},
             {"say": "Ben holds a refund until his bookmark in the disputes notebook passes that offset. Then 0 refunds come early.",
              "voice": "Ben holds a refund until his bookmark in the disputes notebook passes that offset. Then zero refunds come early.",
              "mark": ["ben"], "line": [4], "move": [[D_B, "slow", 0], [B_B, "msg", 900]]},
             {"say": "The price is a wait. 76 refunds waited 364 ms at the median, and 1,255 ms at most.",
              "voice": "The price is a wait. Seventy-six refunds waited three hundred sixty-four milliseconds at the median, and one thousand two hundred fifty-five at most.",
              "mark": ["ben"], "line": [5, 6], "notes": [["right", "1,255 ms at most", "plain"]]},
             {"say": "No library adds that field for you. Now Omar wants fresher numbers.",
              "mark": ["omar"]},
         ]},
        # ================= part 3: lambda, two code paths
        {"part": 2, "title": "Two clerks compute one number two ways",
         "chips": ["A batch layer and a speed layer", "Marz, 13 October 2011", "Omar adds two numbers"],
         "show": ALL,
         "beats": [
             {"say": "Omar wants the spend of each card in the last 24 hours. Nina recounts the full notebook in each batch run, so her number is hours old.",
              "voice": "Omar wants the spend of each card in the last twenty-four hours. Nina recounts the full notebook in each batch run, so her number is hours old.",
              "mark": ["nina"], "move": [[B_N, "msg", 0], [N_1, "write", 900]],
              "notes": [["left", "batch: hours old", "plain"]]},
             {"say": "So Ben keeps a live count of the last hours. Omar adds the two numbers when he reads.",
              "mark": ["omar"], "move": [[B_B, "msg", 0], [B_C, "write", 700]],
              "notes": [["right", "speed: the last hours", "plain"]]},
             {"say": "In the code, this design is the Lambda Architecture. Nathan Marz described it on 13 October 2011.",
              "voice": "In the code, this design is the lambda architecture. Nathan Marz described it on the thirteenth of October, twenty eleven.",
              "mark": ["nina", "ben"], "notes": [["top", "the Lambda Architecture", "sand"]]},
             {"say": "Nina is the batch layer, on Hadoop. Ben is the speed layer, with Storm and a store such as Cassandra.",
              "mark": ["nina", "ben"], "notes": [["left", "batch layer: Hadoop", "sand"], ["right", "speed layer: Storm", "sand"]]},
             {"say": "Two ideas stay good. A bug cannot destroy input that never changes, and the next batch run replaces the errors of the speed layer.",
              "mark": ["book"], "notes": [["top", "keep the input unchanged", "mint"]]},
         ]},
        {"part": 2, "title": "The two versions drift, and the number jumps",
         "chips": ["Spark SQL and a Kotlin job", "Refunds, rates and time differ", "Each fix happens two times"],
         "show": ALL,
         "code": {"title": "one feature, two layers", "lines": cut("lam",
             "-- batch layer, Spark SQL",
             "SELECT card_id, sum(amount * r.eur)...",
             "WHERE p.status IN ('CAPTURED', 'REFUNDED')",
             "  AND p.event_time >= current_timestamp...",
             "// speed layer, a stream job",
             "  if (p.status != \"CAPTURED\") return",
             "  val eur = p.amount * liveRates...",
             "  spend.merge(p.cardId, eur, Double::plus)")},
         "beats": [
             {"say": "Here are the two versions of that one number. Nina's is SQL in Spark, and Ben's is Kotlin in a stream job.",
              "voice": "Here are the two versions of that one number. Nina's is S Q L in Spark, and Ben's is Kotlin in a stream job.",
              "mark": ["nina", "ben"], "line": [0, 4]},
             {"say": "Nina adds refunds into the spend, and Ben skips them.",
              "mark": ["nina", "ben"], "line": [2, 5],
              "notes": [["left", "refunds in", "danger"], ["right", "refunds out", "danger"]]},
             {"say": "Nina converts with the rates of yesterday, and Ben with live rates. Nina filters on the time of the sale, and Ben on its arrival.",
              "mark": ["nina", "ben"], "line": [1, 3, 6],
              "notes": [["left", "old rates, sale time", "danger"], ["right", "live rates, arrival", "danger"]]},
             {"say": "At each batch run, the number jumps for each card where the two disagree. No customer caused the jump.",
              "mark": ["omar"], "notes": [["top", "a jump each batch run", "danger"]]},
             {"say": "Jay Kreps answered on 2 July 2014. To keep code in two systems in step is, in his words, \"exactly as painful as it seems\".",
              "voice": "Jay Kreps answered on the second of July, twenty fourteen. To keep code in two systems in step is, in his words, exactly as painful as it seems.",
              "mark": ["nina", "ben"], "notes": [["top", "each fix happens two times", "danger"]]},
         ]},
        # ================= part 4: kappa, replay the log into a new table
        {"part": 3, "title": "One method replays the notebook into sheet v2",
         "chips": ["A second job from offset 0", "Sheet v1 still serves", "Two tables for a while"],
         "show": ALL + ["v2"], "set": {"v2": {"total": "net", "marks": 0}},
         "code": {"title": "Migration.kt", "lines": cut("mig",
             "fun startV2(view: View, batch: Int): Job {",
             "  check(v2 == null)...",
             "  val job = Job(\"v2\", log, view, batch)",
             "  // a new Job starts at position 0",
             "  v2 = job",
             "fun tick(now: Long) {",
             "  if (!v1Retired) v1.poll(now)",
             "  v2?.poll(now)")},
         "beats": [
             {"say": "So keep one method and one codebase. Now Omar wants the net takings, with refunds taken off.",
              "mark": ["omar"], "notes": [["top", "one method only", "mint"]]},
             {"say": "Nina takes a fresh sheet, v2, and starts at page one of the notebook with the new method.",
              "voice": "Nina takes a fresh sheet, v two, and starts at page one of the notebook with the new method.",
              "mark": ["v2"], "line": [0, 1, 2], "set": {"v2": {"total": "net", "marks": 1}},
              "move": [[B_N, "msg", 0], [N_2, "write", 800]], "notes": [["left", "sheet v2: from page one", "sand"]]},
             {"say": "Sheet v1 stays on the wall, and Omar still reads it. Kreps called this design the Kappa Architecture.",
              "voice": "Sheet v one stays on the wall, and Omar still reads it. Kreps called this design the kappa architecture.",
              "mark": ["v1"], "line": [5, 6, 7], "move": [[N_1, "write", 0]],
              "notes": [["top", "the Kappa Architecture", "sand"]]},
             {"say": "His four steps: keep the log, and start a second job at offset 0. Switch the readers when it catches up, then delete the old table.",
              "voice": "His four steps: keep the log, and start a second job at offset zero. Switch the readers when it catches up, then delete the old table.",
              "mark": ["v2"], "line": [2, 3]},
             {"say": "In the code, the new job is v2, and it starts at position 0 in its own table.",
              "voice": "In the code, the new job is v two, and it starts at position zero in its own table.",
              "mark": ["nina"], "line": [2, 3, 4], "set": {"v2": {"total": "net", "marks": 2}}},
         ]},
        {"part": 3, "title": "The notebook must keep the whole month",
         "chips": ["`retention.ms`", "7 days by default", "Deleted weeks cannot come back"],
         "show": ALL + ["v2"], "set": {"v2": {"total": "net", "marks": 2}},
         "code": {"title": "Kafka 4.4.0, on the test Mac", "lines": cut("text",
             "retention.ms=604800000",
             "/opt/kafka/bin/kafka-configs.sh",
             "  --bootstrap-server localhost:9092",
             "  --alter --entity-type topics",
             "  --entity-name payments",
             "  --add-config retention.ms=2592000000")},
         "beats": [
             {"say": "Step one is a setting. Kafka deletes old records, and a new topic keeps them for 7 days.",
              "voice": "Step one is a setting. Kafka deletes old records, and a new topic keeps them for seven days.",
              "mark": ["book"], "line": [0], "notes": [["top", "7 days by default", "danger"]]},
             {"say": "To redo 30 days, keep 30 days. This command sets `retention.ms` to 30 days in milliseconds.",
              "voice": "To redo thirty days, keep thirty days. This command sets retention dot M S to thirty days in milliseconds.",
              "mark": ["book"], "line": [1, 2, 3, 4, 5], "notes": [["top", "keep 30 days", "mint"]]},
             {"say": "A log that deleted its first weeks cannot rebuild them.",
              "mark": ["v2"]},
             {"say": "Now Nina starts the replay. Make a guess: on which day does each old sale land?",
              "mark": ["v2"], "move": [[B_N, "msg", 0], [N_2, "write", 700]]},
         ]},
        {"part": 3, "title": "By her own clock, the month lands today",
         "chips": ["Processing time or event time", "554,322.25 on day 30", "Correct live, wrong in a replay"],
         "flat": {"code": {"title": "ReplayDemo.kt and its output", "lines": cut("box4",
             "...v2Processing.merge(log[i].merchant to now / DAY...",
             "...v2Event.merge(log[i].merchant to log[i].eventTime...",
             "net revenue, all merchants, by day:",
             "  day   v2 by processing time   v2 by event time",
             "    0                    0.00          19,684.20",
             "    1                    0.00          19,139.78",
             "    2                    0.00          19,609.06",
             "  ...",
             "   28                    0.00          17,678.19",
             "   29                    0.00          19,785.49",
             "   30              554,322.25           6,846.18")}},
         "beats": [
             {"say": "First try: Nina files each sale on the day that she copies it. The demo replays 30 days in two copies of v2.",
              "voice": "First try: Nina files each sale on the day that she copies it. The demo replays thirty days in two copies of v two.",
              "line": [0]},
             {"say": "The result: day 30, today, gets 554,322.25. Each day before it gets 0.00.",
              "voice": "The result: day thirty, today, gets about five hundred fifty-four thousand. Each day before it gets zero.",
              "line": [3, 4, 5, 6, 10]},
             {"say": "Her clock is processing time: the clock of the job when it handles a record. In a replay, the job handles each record today.",
              "line": [0, 10]},
             {"say": "Live, a sale is copied within a second, so this bug looks correct for months.",
              "line": [3]},
             {"say": "The date in each line is the event time. By event time, day 0 gets 19,684.20, and day 1 gets 19,139.78.",
              "voice": "The date in each line is the event time. By event time, day zero gets about nineteen thousand seven hundred, and day one about nineteen thousand one hundred.",
              "line": [1, 4, 5]},
         ]},
        {"part": 3, "title": "One line of DailyNet picks the day",
         "chips": ["`DailyNet.apply`", "`dayOf(e.eventTime)`", "`processedAt` is today"],
         "show": ALL + ["v2"], "set": {"v2": {"total": "net", "marks": 2}},
         "code": {"title": "Views.kt", "lines": cut("views",
             "class DailyGross : View {",
             "  ...to dayOf(processedAt)...",
             "class DailyNet : View {",
             "  val delta = if (e.kind == Kind.CAPTURED)",
             "    e.cents else -e.cents",
             "  // event time: the minute the payment",
             "  totals.merge(e.merchant to",
             "    dayOf(e.eventTime), delta, Long::plus)")},
         "beats": [
             {"say": "In the code, sheet v1 is the table `DailyGross`. It counts captures only, on the day of `processedAt`.",
              "voice": "In the code, sheet v one is the table daily gross. It counts captures only, on the day of processed at.",
              "mark": ["v1"], "line": [0, 1]},
             {"say": "Sheet v2 is `DailyNet`. A capture adds its cents, and a refund takes its cents off.",
              "voice": "Sheet v two is daily net. A capture adds its cents, and a refund takes its cents off.",
              "mark": ["v2"], "line": [2, 3, 4]},
             {"say": "The fix is one line: the day comes from `e.eventTime`, the time inside the record.",
              "voice": "The fix is one line: the day comes from e dot event time, the time inside the record.",
              "mark": ["v2"], "line": [5, 6, 7], "set": {"v2": {"total": "net", "marks": 3}},
              "notes": [["left", "the day of the sale", "mint"]]},
             {"say": "Now each old sale lands on its own day, also in a replay a month later. How long does that replay take?",
              "mark": ["v2"], "move": [[B_N, "msg", 0], [N_2, "write", 700]]},
         ]},
        {"part": 3, "title": "A replay must read faster than sales arrive",
         "chips": ["400 a minute in, 5 new", "6,000 lines in 16 minutes", "A slow replay never catches up"],
         "show": ALL + ["v2"], "set": {"v2": {"total": "net", "marks": 3}},
         "code": {"title": "Output of ReplayDemo", "lines": cut("box4 text",
             "v2 read 6,080 records in 16 minutes",
             "(400 a minute, 5 new a minute)",
             "6,000 / 395 = 15.2 minutes",
             "With -Pargs=100,",
             "the replay takes 64 minutes",
             "and reads 6,320 records")},
         "beats": [
             {"say": "Nina reads 400 lines a minute, while 5 new sales arrive. So she gains 395 lines a minute.",
              "voice": "Nina reads four hundred lines a minute, while five new sales arrive. So she gains three hundred ninety-five lines a minute.",
              "mark": ["nina"], "line": [1], "move": [[B_N, "msg", 0], [N_2, "write", 300], [B_N, "msg", 600], [N_2, "write", 900]]},
             {"say": "6,000 old lines divided by 395 is 15.2, so the replay needs 16 minutes.",
              "voice": "Six thousand old lines divided by three hundred ninety-five is fifteen point two, so the replay needs sixteen minutes.",
              "mark": ["v2"], "line": [2], "set": {"v2": {"total": "net", "marks": 4}}},
             {"say": "The run read 6,080 lines in 16 minutes, because new sales arrive while the replay runs.",
              "voice": "The run read six thousand eighty lines in sixteen minutes, because new sales arrive while the replay runs.",
              "mark": ["v2"], "line": [0]},
             {"say": "At 100 lines a minute, the replay took 64 minutes and read 6,320 lines.",
              "voice": "At one hundred lines a minute, the replay took sixty-four minutes and read six thousand three hundred twenty lines.",
              "mark": ["nina"], "line": [3, 4, 5]},
             {"say": "A replay that reads slower than lines arrive never catches up. When can Omar move his readers?",
              "mark": ["omar"], "set": {"v2": {"total": "net", "marks": 5}},
              "notes": [["top", "slower than arrivals: never", "danger"]]},
         ]},
        # ================= part 5: cut over with a way back
        {"part": 4, "title": "Nobody moves while sheet v2 is behind",
         "chips": ["`Migration.shift`", "5%, then 25%, then 100%", "A half-built sheet has holes"],
         "show": ALL + ["v2"], "set": {"v2": {"total": "net", "marks": 5}},
         "code": {"title": "Migration.kt and World.kt", "lines": cut("mig world",
             "fun shift(percent: Int): Boolean {",
             "  val job = v2 ?: return false",
             "  if (job.lag > 0) return false",
             "// still replaying: recent days are missing",
             "  percentOnV2 = percent",
             "  return true",
             "fun bucketOf(merchant: String): Int =",
             "  Math.floorMod(merchant.hashCode() * 31...")},
         "beats": [
             {"say": "Sheet v2 is ready at lag 0, when its bookmark reaches the last line. Before that, Omar moves nobody.",
              "voice": "Sheet v two is ready at lag zero, when its bookmark reaches the last line. Before that, Omar moves nobody.",
              "mark": ["v2"], "line": [1, 2], "notes": [["left", "lag above 0: wait", "plain"]]},
             {"say": "A half-built sheet misses the recent days, so an owner sees a month with holes.",
              "voice": "A half built sheet misses the recent days, so an owner sees a month with holes.",
              "mark": ["v2"], "line": [3]},
             {"say": "At lag 0, Omar moves 5% of the shops, then 25%, then all of them.",
              "voice": "At lag zero, Omar moves five percent of the shops, then twenty-five percent, then all of them.",
              "mark": ["omar"], "line": [4, 5], "notes": [["top", "5%, 25%, then 100%", "mint"]]},
             {"say": "A hash of the shop id gives each shop a bucket from 0 to 99. So each shop stays on one sheet.",
              "voice": "A hash of the shop id gives each shop a bucket from zero to ninety-nine. So each shop stays on one sheet.",
              "mark": ["omar"], "line": [6, 7], "notes": [["right", "one shop, one sheet", "plain"]]},
             {"say": "For the moved shops, Omar compares the two sheets. The only differences must be the refunds and the late uploads.",
              "mark": ["v1", "v2"]},
         ]},
        {"part": 4, "title": "Sheet v1 stays up until the last step",
         "chips": ["`rollback` and `retireV1`", "A rollback is one assignment", "The last step has no way back"],
         "callout": ["warn", "Rule", "Keep sheet v1 running until the last step."],
         "show": ALL + ["v2"], "set": {"v2": {"total": "net", "marks": 5}},
         "code": {"title": "Migration.kt", "lines": cut("mig",
             "fun rollback() {",
             "  check(!v1Retired)...",
             "  percentOnV2 = 0",
             "  // v1 kept polling, so it is current",
             "fun retireV1() {",
             "  check(percentOnV2 == 100)...",
             "  v1.stop()",
             "  v1Retired = true")},
         "beats": [
             {"say": "If v2 has a bug, a rollback is one assignment: each reader goes back to sheet v1.",
              "voice": "If v two has a bug, a rollback is one assignment: each reader goes back to sheet v one.",
              "mark": ["v1"], "line": [0, 2], "move": [[N_1, "write", 0]],
              "notes": [["left", "a way back", "mint"]]},
             {"say": "Sheet v1 never stopped, so its numbers are current.",
              "voice": "Sheet v one never stopped, so its numbers are current.",
              "mark": ["v1"], "line": [3], "move": [[B_N, "msg", 0], [N_1, "write", 700]]},
             {"say": "At 100%, Nina stops the v1 job and drops its table.",
              "voice": "At one hundred percent, Nina stops the v one job and drops its table.",
              "mark": ["v1"], "dim": ["v1"], "line": [4, 5, 6, 7]},
             {"say": "This step has no way back. After it, a rollback is a new replay.",
              "mark": ["v1"], "dim": ["v1"], "notes": [["top", "no way back", "danger"]]},
         ]},
        {"part": 4, "title": "Two jobs cost more, and side effects repeat",
         "chips": ["Two jobs, two tables", "A replay sends emails again", "`ReplayPropertyTest`: 30 worlds"],
         "show": ALL + ["v2"], "set": {"v2": {"total": "net", "marks": 5}},
         "code": {"title": "ReplayPropertyTest.kt", "lines": cut("prop",
             "@Property(tries = 30)",
             "fun `for any seed and replay batch size,",
             "  the caught-up v2 is the batch answer`(",
             "  @ForAll seed: Long,",
             "  @ForAll @IntRange(min = 20, max = 3_000)",
             "  assertThat(v2.view.cents(m, day))",
             "    .isEqualTo(truth[m to day] ?: 0)")},
         "beats": [
             {"say": "Two costs stay. While both sheets run, Omar pays for two jobs and two tables.",
              "mark": ["v1", "v2"], "notes": [["top", "two jobs, two tables", "plain"]]},
             {"say": "And a replay repeats each side effect. If v1 emails each owner at a target, a replay of v2 sends a month of emails again.",
              "voice": "And a replay repeats each side effect. If v one emails each owner at a target, a replay of v two sends a month of emails again.",
              "mark": ["omar"], "notes": [["top", "a month of emails again", "danger"]]},
             {"say": "Keep side effects out of the job, or give each one an id.",
              "mark": ["nina"], "notes": [["top", "an id for each effect", "mint"]]},
             {"say": "The lab checks the fix with a property test. It replays 30 random worlds in random chunk sizes.",
              "voice": "The lab checks the fix with a property test. It replays thirty random worlds in random chunk sizes.",
              "mark": ["v2"], "line": [0, 1, 2, 3, 4]},
             {"say": "In each world, sheet v2 must equal a batch count of the same log.",
              "voice": "In each world, sheet v two must equal a batch count of the same log.",
              "mark": ["v2"], "line": [5, 6]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Gradle, no Docker", "10 tests fail, then pass", "One line of event time"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text note box4",
             "cd labs",
             "./gradlew :sim:test --tests 'sfz.derive.l01.*'",
             "On the test Mac, all 10 tests failed.",
             "sim/src/main/kotlin/sfz/derive/l01/Migration.kt",
             "  startV2, shift, rollback, retireV1 and read",
             "expected 686395L but was 55446347L",
             "sim/src/main/kotlin/sfz/derive/l01/Views.kt",
             "  Use dayOf(e.eventTime), not dayOf(processedAt).",
             "./gradlew :sim:test --tests 'sfz.derive.l01.*'",
             "Reference answers: 10 tests, 0 failures",
             "./gradlew :sim:demo -Pmain=sfz.derive.l01.demo.ReplayDemoKt",
             "v2 read 6,080 records in 16 minutes")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the lab tests with Gradle.",
              "voice": "Now do it on your own computer. From the labs folder, run the lab tests with Gradle.",
              "line": [0, 1]},
             {"say": "On the test Mac, all 10 tests failed at first. In `Migration.kt`, write the five functions from their comments.",
              "voice": "On the test Mac, all ten tests failed at first. In migration dot K T, write the five functions from their comments.",
              "line": [2, 3, 4]},
             {"say": "Then one test still fails. It expected 686,395 cents, and the table held 55,446,347.",
              "voice": "Then one test still fails. It expected about six hundred eighty-six thousand cents, and the table held about fifty-five million.",
              "line": [5]},
             {"say": "Fix the one line of `DailyNet.apply` in `Views.kt`: use the event time.",
              "voice": "Fix the one line of daily net apply in views dot K T: use the event time.",
              "line": [6, 7]},
             {"say": "Run the tests again: with the reference answer, all 10 passed. Then run the replay demo.",
              "voice": "Run the tests again: with the reference answer, all ten passed. Then run the replay demo.",
              "line": [8, 9, 10, 11]},
         ]},
        {"part": 4, "title": "Next morning, Omar reads the net takings",
         "chips": ["One record, a log, a replay", "Event time, a stable cutover", "A log that keeps too few days"],
         "show": ALL + ["v2"], "set": {"v2": {"total": "net", "marks": 5}}, "links": {N_1: "hide"},
         "beats": [
             {"say": "The next morning, Omar reads the net takings on sheet v2. Each sale sits on its own day.",
              "voice": "The next morning, Omar reads the net takings on sheet v two. Each sale sits on its own day.",
              "mark": ["v2"], "dim": ["v1"], "move": [[B_N, "msg", 0], [N_2, "write", 800]],
              "notes": [["top", "the net takings, correct", "mint"]]},
             {"say": "No owner saw a half-built sheet, and no sale failed.",
              "voice": "No owner saw a half built sheet, and no sale failed.",
              "mark": ["omar"], "dim": ["v1"]},
             {"say": "In your code, ask which store is the system of record. Then ask how each copy gets its changes: from CDC, or from a second write.",
              "voice": "In your code, ask which store is the system of record. Then ask how each copy gets its changes: from C D C, or from a second write.",
              "mark": ["book"], "dim": ["v1"], "notes": [["top", "which store is the record?", "sand"]]},
             {"say": "For each topic of a derived table, check `retention.ms` against the longest replay that you plan.",
              "voice": "For each topic of a derived table, check retention dot M S against the longest replay that you plan.",
              "mark": ["book"], "dim": ["v1"], "notes": [["top", "enough days for a replay?", "sand"]]},
             {"say": "Before you change a derived table, plan a second table and a cutover, not an update in place.",
              "mark": ["v2"], "dim": ["v1"], "notes": [["left", "a second table first", "mint"]]},
         ]},
    ],
}

OK_ING = {"streaming", "processing", "morning", "nothing", "thing", "string", "pending", "setting", "blocking"}


def checks(story):
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad, words, code = [], 0, 0
    for s, st in enumerate(story["steps"]):
        if len(st["title"].split()) > 9:
            bad.append(f"step {s + 1}: title of {len(st['title'].split())} words")
        if st.get("code") or (st.get("flat") or {}).get("code"):
            code += 1
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            if re.search(r"[^\x00-\x7f]", t):
                bad.append(f"step {s + 1} beat {b + 1}: a letter that is not ASCII")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in OK_ING:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5 or len(n[1]) > 44:
                    bad.append(f"step {s + 1} beat {b + 1}: a long note: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []) + bt.get("dim", []):
                if k not in story["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
    return bad, words, code


if __name__ == "__main__":
    bad, words, code = checks(STORY)
    for b in bad:
        print("CHECK", b)
    out = ROOT / f"content/story/{ID}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {code} with code, {words} spoken words, "
          f"about {words / 150:.1f} min")
