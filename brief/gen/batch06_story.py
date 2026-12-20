#!/usr/bin/env python3
"""The story video of batch-06, "The Spark execution model": writes content/story/batch-06.json (rules: brief/STORY.md).
It continues the stage of the lesson (brief/gen/batch06_stage.py): the same coffee counter at closing time, the same
people and the same objects, and it plays alone.

The plan:
- The place: your coffee chain at closing time. Omar wants the total of each shop from 400,000 payments in 4 files, and the baristas work from order slips on a rail.
- The people: Omar, the manager (the driver), who writes the order list (the plan, and the lineage). Anna and Ben, two baristas (two task slots), who sort partial sums into labelled trays (the shuffle files).
- The stake: the nightly report takes about two times as long as it must, and no error says why: a count() for a log line is a second action, and the full plan runs again.
- Steps 1 to 3 (part 1): four lines run nothing, collect() takes 1,317 to 1,818 ms; transformations and actions; Catalyst drops payment_id and pushes the filter; each action runs the full plan again.
- Steps 4 to 7 (part 2): the driver, the executors and their slots; one task for each partition (128 MiB); a sequence diagram of slots that take the next task when free; SlotsDemo: 4 waves on local[2], 2 on local[4], 3 waves with 9 tasks; idle cores, one long task, 2 to 3 tasks for each core, waves() of the lab.
- Steps 8 to 10 (part 3): narrow steps in one pass and *(1) in the plan; the wide groupBy and the labelled trays, the Exchange, job, stage and task; one Exchange plus one is two stages: 1 job, 2 stages, 8 tasks with AQE off, 2 jobs and 5 tasks with AQE on.
- Steps 11 to 13 (part 4): Ben drops slip 2 and makes it again from the order list (the lineage, toDebugString); partition 2 ran two times, 8,000 for each key; 4 attempts by default, local[2] aborts; only a deterministic task is safe to retry; DataFrames because Catalyst reads columns, not lambdas.
- Steps 14 to 18 (part 5): Ben goes home with his trays; FetchFailed; a sequence diagram of the stage attempts; the output of LostExecutorDemo; all 4 tasks in local mode, the tasks of one executor on a cluster; the external shuffle service, off by default; speculation for a slow slip; how to do it.
- The first fix that fails: run the failed slip of Anna again. That works for a dropped slip, but not after Ben goes home: the retry needs the trays, and only the slips of stage 1 make them.
- The turn: Omar sends the slips of stage 1 back to work, then only the one failed slip of stage 2. The order list (the lineage) makes each lost tray again.
- The real thing: LazyDemo, SlotsDemo, StagesDemo, RetryDemo and LostExecutorDemo with their measured output, the plans of explain(), and StageModel and SettlementReport of the lab, in code panels.
- The cost or the limit: each action runs the full plan again; too few partitions leave cores idle; one copy of the shuffle files; a retry or a speculative copy that writes outside writes two times.
- The return: the next night, the report has one action at the end. In your code, look for the actions of each job, count the Exchange nodes and add one, and read a stage attempt 1 after a fetch failure as a lost executor.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from batch06_stage import STAGE          # noqa: E402
from flat import seq                     # noqa: E402

LAB = ROOT / "labs/bigdata/src"
RUN = ROOT / "brief/gen/runs/batch-06"
LESSON = json.loads((ROOT / "content/lessons/batch-06.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "") + "\n" + (t.get("code", {}) or {}).get("run", "")


# ---- the sources of the code panels: each line of a panel is cut from one of them, never typed again
SRC = {
    "box0": _try_text(0), "box1": _try_text(1), "box2": _try_text(2), "box3": _try_text(3), "box4": _try_text(4),
    "model": (LAB / "solution/kotlin/sfz/batch/l06/StageModel.kt").read_text(),
    "anatomy": (LAB / "solution/kotlin/sfz/batch/l06/JobAnatomy.kt").read_text(),
    "lab": LESSON["lab"]["run"] + "\n" + "\n".join(LESSON["lab"]["files"]),
}
for f in RUN.glob("*.txt"):
    SRC["run_" + f.stem.replace(".", "_")] = f.read_text()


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


RA, RB, AT, BT = "ra", "rb", "at", "bt"
ALL = ["omar", "card", "watch", "rail", "anna", "ben", "trays"]
SLIPS = ["3", "4", "5", "6", "7", "8"]
FULL = [{"n": 3}, {"n": 2}, {"n": 3}, {"n": 2}]
EMPTY = [{"n": 0}, {"n": 0}, {"n": 0}, {"n": 0}]
ONE = [{"n": 4}, {"n": 0}, {"n": 0}, {"n": 0}]
NOTRAY = {AT: "hide", BT: "hide"}
HOME = {"ben": {"clerk": False}, "trays": {"bins": EMPTY}}

SEQ_WAVES = seq(["Omar", "Anna", "Ben"], [
    {"from": "Omar", "to": "Anna", "label": "task 0"},
    {"from": "Omar", "to": "Ben", "label": "task 1"},
    {"from": "Anna", "to": "Omar", "label": "done", "kind": "reply"},
    {"from": "Omar", "to": "Anna", "label": "task 2"},
    {"from": "Ben", "to": "Omar", "label": "done", "kind": "reply"},
    {"from": "Omar", "to": "Ben", "label": "task 3"},
    {"from": "Anna", "to": "Omar", "label": "done", "kind": "reply"},
    {"from": "Omar", "to": "Anna", "label": "task 4"},
], label="Two slots: each slot takes the next task only when it reports done")

SEQ_LOST = seq(["Omar", "Stage 0", "Stage 1"], [
    {"from": "Omar", "to": "Stage 0", "label": "4 tasks, attempt 0"},
    {"from": "Stage 0", "to": "Omar", "label": "4 ok, files written", "kind": "reply"},
    {"from": "Omar", "to": "Stage 1", "label": "4 tasks, attempt 0"},
    {"from": "Stage 1", "to": "Omar", "label": "partition 0: FetchFailed", "kind": "reply"},
    {"from": "Omar", "to": "Omar", "label": "drop the lost output"},
    {"from": "Omar", "to": "Stage 0", "label": "4 tasks, attempt 1"},
    {"from": "Stage 0", "to": "Omar", "label": "4 ok, files written", "kind": "reply"},
    {"from": "Omar", "to": "Stage 1", "label": "partition 0, attempt 1"},
], label="A lost executor: a fetch failure in stage 1 sends stage 0 back to work, then one stage 1 task runs again")

STORY = {
    "slug": "batch-06", "lesson": "batch-06", "section": 0,
    "title": "Slips, slots and trays: how Spark runs a job",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": STAGE["slots"],
    "things": json.loads(json.dumps(STAGE["things"])),
    "links": STAGE["links"],
    "steps": [
        # ================= part 0: nothing runs until the action
        {"part": 0, "title": "Omar needs the total of each shop tonight",
         "chips": ["A Spark report with `groupBy`", "400,000 payments in 4 files", "The report takes two times too long"],
         "show": ALL, "links": NOTRAY,
         "beats": [
             {"say": "It is the end of the day at your coffee chain. Omar, the manager, wants the total of each shop from 400,000 payments.",
              "voice": "It is the end of the day at your coffee chain. Omar, the manager, wants the total of each shop from four hundred thousand payments.",
              "mark": ["omar"], "notes": [["top", "400,000 payments in 4 files", "sand"]]},
             {"say": "Anna and Ben, two baristas, do the work. They take order slips from a rail, one slip at a time.",
              "mark": ["anna", "ben"], "move": [[RA, "req", 0], [RB, "req", 300]],
              "notes": [["left", "Anna, barista", "sand"], ["right", "Ben, barista", "sand"]]},
             {"say": "Omar writes the steps of the report on his order list. In the code, the report is a Spark job over four Parquet files.",
              "mark": ["card"], "notes": [["top", "a Spark job", "sand"]]},
             {"say": "But each night, the report takes about two times as long as it must. No error tells Omar why.",
              "mark": ["watch"], "set": {"watch": {"value": .9}}, "notes": [["top", "two times too slow", "danger"]]},
             {"say": "Make a guess: which step of the report takes the most time?",
              "mark": ["card"]},
         ]},
        {"part": 0, "title": "Four lines run nothing, and collect runs all",
         "chips": ["`where`, `withColumn`, `groupBy`, `collect()`", "Transformations plan, an action runs", "All the time is in one line"],
         "show": ALL, "links": NOTRAY,
         "code": {"title": "Output of LazyDemo", "lines": cut("box0 run_LazyDemo_2",
             "read the Parquet files              56.4 ms",
             "where(status = CAPTURED)            44.8 ms",
             "withColumn(amount_eur)              18.1 ms",
             "groupBy(merchant_id).agg(sum)       77.3 ms",
             "collect()  <- the action          1546.5 ms",
             "so far: 1 job(s), 1 stage(s), 1 tasks [1]",
             "so far: 2 job(s), 3 stage(s), 9 tasks...")},
         "beats": [
             {"say": "Omar writes four steps: read the files, keep the captured payments, compute the euros, and group by shop.",
              "mark": ["card"], "line": [0, 1, 2, 3]},
             {"say": "On the test Mac, each step took 18 to 90 ms. No barista moved.",
              "voice": "On the test Mac, each step took eighteen to ninety milliseconds. No barista moved.",
              "mark": ["rail"], "line": [0, 1, 2, 3], "notes": [["top", "each step: 18-90 ms", "plain"]]},
             {"say": "Before the action, Spark ran only one small job. It read a Parquet footer to learn the schema.",
              "mark": ["omar"], "line": [5]},
             {"say": "Then Omar asks for the totals with `collect()`. That one line took 1,317 to 1,818 ms in three runs.",
              "voice": "Then Omar asks for the totals with collect. That one line took one thousand three hundred seventeen to one thousand eight hundred eighteen milliseconds in three runs.",
              "mark": ["watch"], "line": [4, 6], "set": {"watch": {"value": .9}},
              "move": [[RA, "req", 0], [RB, "req", 300]], "notes": [["top", "collect(): 1,317 to 1,818 ms", "plain"]]},
             {"say": "In the code, the order list is a DataFrame plan. A DataFrame is the table of Spark, with its rows cut into partitions.",
              "mark": ["card"], "notes": [["top", "order list = the plan", "sand"]]},
         ]},
        {"part": 0, "title": "Spark waits, rewrites the plan, then runs it",
         "chips": ["`explain(\"extended\")`", "Catalyst drops a column, pushes a filter", "Each action runs the full plan"],
         "show": ALL, "links": NOTRAY,
         "code": {"title": "Output of LazyDemo, cut", "lines": cut("box0 run_LazyDemo_2",
             "== Optimized Logical Plan ==",
             "Aggregate [merchant_id#5], ...",
             "+- Project [merchant_id#5, ...",
             "   +- Filter (isnotnull(status#6) AND ...",
             "      +- Relation [payment_id#4L,...",
             "== Physical Plan ==",
             "...PushedFilters: [IsNotNull(status), ...",
             "...ReadSchema: struct<merchant_id:int,...")},
         "beats": [
             {"say": "`where` and `groupBy` are transformations: each returns a new plan and reads no rows. `collect` is an action, so Spark runs the full plan.",
              "voice": "Where and group by are transformations: each returns a new plan and reads no rows. Collect is an action, so Spark runs the full plan.",
              "mark": ["omar"]},
             {"say": "Why does Spark wait? At the action, it sees the full query, and its optimizer, Catalyst, rewrites it.",
              "mark": ["card"], "line": [0], "notes": [["top", "Catalyst rewrites the plan", "plain"]]},
             {"say": "In the optimized plan, the column `payment_id` is gone, because nothing uses it.",
              "voice": "In the optimized plan, the column payment I D is gone, because nothing uses it.",
              "mark": ["card"], "line": [2, 4]},
             {"say": "In the physical plan, the scan shows pushed filters and a read schema of three columns. So Spark reads less from Parquet.",
              "mark": ["card"], "line": [5, 6, 7]},
             {"say": "The price: each action runs the full plan again, from the files. A `count()` for a log line before the `write()` reads all input two times.",
              "voice": "The price: each action runs the full plan again, from the files. A count for a log line before the write reads all input two times.",
              "mark": ["watch"], "notes": [["top", "two actions, two full runs", "danger"]]},
         ]},
        # ================= part 1: one task per partition, in waves
        {"part": 1, "title": "Omar plans, and each barista is one slot",
         "chips": ["`local[2]`, `local[4]`", "One task for each partition", "The data sets the tasks"],
         "show": ALL, "links": NOTRAY,
         "code": {"title": "SlotsDemo.kt", "lines": cut("box1",
             "val tasks = 8",
             "for (slots in listOf(2, 4)) {",
             "  val spark = demoSpark(\"local[$slots]\")",
             "  ... MapPartitionsFunction<Long, String>",
             "    Thread.sleep(300)",
             "  spark.range(0, tasks.toLong(), 1, tasks)")},
         "beats": [
             {"say": "Omar makes no drinks. He reads the order list, cuts the work into slips, and hands them out.",
              "mark": ["omar"], "move": [[RA, "req", 0], [RB, "req", 300]]},
             {"say": "In the code, Omar is the driver: the JVM that runs your main function. It builds the plans and hands out the work.",
              "mark": ["omar"], "notes": [["top", "Omar is the driver", "sand"]]},
             {"say": "Each barista is a slot. In the code, a slot is one core of an executor, a JVM on a worker machine.",
              "mark": ["anna", "ben"], "line": [1, 2], "notes": [["left", "Anna: one slot", "sand"], ["right", "Ben: one slot", "sand"]]},
             {"say": "A slip is a task: one partition of data through a chain of steps. For files, a partition holds at most 128 MiB.",
              "voice": "A slip is a task: one partition of data through a chain of steps. For files, a partition holds at most one hundred twenty-eight mebibytes.",
              "mark": ["rail"], "line": [5], "notes": [["top", "maxPartitionBytes: 128 MiB", "plain"]]},
             {"say": "So the data sets the number of tasks, and the cluster sets the number of slots. The demo runs eight tasks of 300 ms each.",
              "voice": "So the data sets the number of tasks, and the cluster sets the number of slots. The demo runs eight tasks of three hundred milliseconds each.",
              "mark": ["rail"], "line": [0, 4]},
         ]},
        {"part": 1, "title": "A barista takes a new slip only when free",
         "chips": ["The driver hands out tasks", "A free slot takes the next task", "Tasks wait for a free slot"],
         "flat": {"svg": SEQ_WAVES},
         "beats": [
             {"say": "Watch two slots and eight tasks, from near. Omar gives task zero to Anna and task one to Ben.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Each task takes three hundred milliseconds. Task two waits on the rail, because no slot is free.",
              "n": 2, "hi": ["p:Anna", "p:Ben"]},
             {"say": "Anna reports done. Only then does Omar give her task two.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "Ben reports done, and he gets task three. Tasks that start together are one wave.",
              "n": 6, "hi": ["m4", "m5"]},
             {"say": "The scheduler hands out tasks in this way on a laptop and on a cluster. It is the same scheduler.",
              "n": 8, "hi": ["m6", "m7"]},
         ]},
        {"part": 1, "title": "Eight slips: four waves on two, two on four",
         "chips": ["`SlotsDemo`, three runs", "Waves times 300 ms", "A ninth task makes a third wave"],
         "show": ALL, "links": NOTRAY,
         "code": {"title": "Output of SlotsDemo", "lines": cut("box1 run_SlotsDemo_1 run_Slots9",
             "local[2]: 8 tasks of 300 ms each",
             "  ... took 1294 ms",
             "  wave 4 starts at  944 ms: partitions 6, 7",
             "local[4]: 8 tasks of 300 ms each",
             "  ... took 664 ms",
             "  wave 2 starts at  309 ms: ...",
             "local[4]: 9 tasks of 300 ms each",
             "  ... took 969 ms")},
         "beats": [
             {"say": "Make a guess: how long do eight slips of 300 ms take on two baristas? And on four?",
              "voice": "Make a guess: how long do eight slips of three hundred milliseconds take on two baristas? And on four?",
              "mark": ["rail"], "set": {"rail": {"orders": ["1", "2", "3", "4", "5", "6"]}}},
             {"say": "With `local[2]`, the eight tasks ran in four waves. The three runs took 1,294 to 1,337 ms.",
              "voice": "With local two, the eight tasks ran in four waves. The three runs took one thousand two hundred ninety-four to one thousand three hundred thirty-seven milliseconds.",
              "mark": ["anna", "ben"], "line": [0, 1, 2], "set": {"watch": {"value": .8}},
              "move": [[RA, "req", 0], [RB, "req", 200]], "notes": [["top", "local[2]: 4 waves, 1,294-1,337 ms", "plain"]]},
             {"say": "With `local[4]`, they ran in two waves: 655 to 664 ms, about half the time.",
              "voice": "With local four, they ran in two waves: six hundred fifty-five to six hundred sixty-four milliseconds, about half the time.",
              "mark": ["watch"], "line": [3, 4, 5], "set": {"watch": {"value": .4}},
              "notes": [["top", "local[4]: 2 waves, 655-664 ms", "mint"]]},
             {"say": "A ninth task made a third wave of one task. It took 969 ms, and three slots waited.",
              "voice": "A ninth task made a third wave of one task. It took nine hundred sixty-nine milliseconds, and three slots waited.",
              "mark": ["rail"], "line": [6, 7], "set": {"rail": {"orders": ["9"]}, "watch": {"value": .6}},
              "notes": [["top", "9 tasks: 3 waves", "danger"]]},
             {"say": "So the total is the waves times 300 ms, plus a little time to hand out each wave.",
              "voice": "So the total is the waves times three hundred milliseconds, plus a little time to hand out each wave.",
              "mark": ["watch"]},
         ]},
        {"part": 1, "title": "Too few slips leave baristas with no work",
         "chips": ["`StageModel.waves`", "2-3 tasks per core", "One big partition, one long task"],
         "show": ALL, "links": NOTRAY,
         "code": {"title": "StageModel.kt, the answer", "lines": cut("model",
             "fun waves(tasks: Int, slots: Int): Int {",
             "    require(slots > 0) ...",
             "    return (tasks + slots - 1) / slots",
             "}")},
         "beats": [
             {"say": "Two rules follow. Fewer partitions than slots leave cores idle: a table of 4 partitions uses 4 cores of a cluster of 64.",
              "voice": "Two rules follow. Fewer partitions than slots leave cores idle: a table of four partitions uses four cores of a cluster of sixty-four.",
              "mark": ["rail"], "set": {"rail": {"orders": []}}, "notes": [["top", "4 partitions, 64 cores", "danger"]]},
             {"say": "And one partition much bigger than the others makes one long task. The full stage waits for it.",
              "mark": ["ben"], "set": {"ben": {"sign": "slip 8"}}},
             {"say": "The Spark guide on performance recommends two to three tasks for each CPU core.",
              "voice": "The Spark guide on performance recommends two to three tasks for each C P U core.",
              "mark": ["rail"], "notes": [["top", "2-3 tasks per core", "mint"]]},
             {"say": "In the lab, you write `waves`: the tasks divided by the slots, rounded up.",
              "voice": "In the lab, you write the waves function: the tasks divided by the slots, rounded up.",
              "mark": ["anna", "ben"], "line": [0, 2]},
             {"say": "Shop 42 needs receipts from each slip. How does one barista get them all?",
              "voice": "Shop forty-two needs receipts from each slip. How does one barista get them all?",
              "mark": ["trays"]},
         ]},
        # ================= part 2: a shuffle ends a stage
        {"part": 2, "title": "Narrow steps run in one pass, in one task",
         "chips": ["`where`, `withColumn`: narrow", "One task chains them, `*(1)`", "A wide step needs every partition"],
         "show": ALL, "set": {"rail": {"orders": SLIPS[:2]}}, "links": NOTRAY,
         "code": {"title": "Physical plan of StagesDemo", "lines": cut("box2 run_StagesDemo_1",
             "*(2) HashAggregate(keys=[merchant_id#1]...",
             "Exchange hashpartitioning(merchant_id#1, 4)",
             "  *(1) HashAggregate(keys=[merchant_id#1]...",
             "   *(1) Project [merchant_id#1, ...",
             "    *(1) Filter (isnotnull(status#2)...",
             "     *(1) ColumnarToRow",
             "      +- FileScan parquet ...")},
         "beats": [
             {"say": "Anna takes slip one. She keeps the captured receipts and adds each one to the sum of its shop, in one pass.",
              "mark": ["anna"], "move": [[RA, "req", 0]], "notes": [["left", "one slip, one pass", "plain"]]},
             {"say": "In the code, the filter and the euros are narrow steps. Each output partition needs only one input partition.",
              "mark": ["anna"], "line": [3, 4]},
             {"say": "Spark chains narrow steps inside one task, with no result written in between.",
              "mark": ["anna"], "line": [2, 3, 4, 5]},
             {"say": "In the plan, a star and a one before an operator mean one thing. Spark compiled those steps into one function.",
              "mark": ["card"], "line": [2, 3, 4, 5], "notes": [["top", "*(1): one compiled function", "plain"]]},
             {"say": "But the total of shop 42 needs rows from each slip. That is a wide step, and it needs a new move.",
              "voice": "But the total of shop forty-two needs rows from each slip. That is a wide step, and it needs a new move.",
              "mark": ["trays"], "line": [0, 1]},
         ]},
        {"part": 2, "title": "The trays cut the work into two stages",
         "chips": ["`groupBy` makes an `Exchange`", "Files on the local disk", "No stage 2 task before stage 1 ends"],
         "show": ALL, "set": {"rail": {"orders": []}},
         "code": {"title": "Plan, then StageModel.kt", "lines": cut("box2 model",
             "Exchange hashpartitioning(merchant_id#1, 4)",
             "is Narrow -> steps += step.name",
             "is Wide -> {",
             "  stages += Stage(steps, tasks)",
             "  steps = mutableListOf(step.name)",
             "  tasks = step.partitions")},
         "beats": [
             {"say": "So each barista sorts the partial sums into labelled trays, one tray for each barista of the next round.",
              "mark": ["trays"], "set": {"trays": {"bins": FULL}}, "move": [[AT, "write", 0], [BT, "write", 300]]},
             {"say": "A hash of the shop number picks the tray. In the code, each task writes its parts to its own local disk.",
              "mark": ["trays"], "line": [0], "notes": [["top", "a hash picks the tray", "plain"]]},
             {"say": "That move is the shuffle, and a plan calls it an exchange. Nobody reads a tray before each slip is done.",
              "mark": ["trays"], "line": [0], "notes": [["top", "the trays are the shuffle", "sand"]]},
             {"say": "Then each barista fetches one tray from each counter and adds it up. Three words now fit: a job is the work of one action.",
              "mark": ["anna", "ben"], "move": [[AT, "back", 0, "back"], [BT, "back", 300, "back"]]},
             {"say": "A stage is a run of narrow steps between shuffles. A task is one partition through one stage.",
              "mark": ["trays"], "line": [1, 2, 3, 4, 5], "notes": [["top", "job, stage, task", "plain"]]},
         ]},
        {"part": 2, "title": "One exchange plus one gives two stages",
         "chips": ["`StagesDemo`, AQE off and on", "1 job, 2 stages, 8 tasks", "200 shuffle partitions by default"],
         "show": ALL, "set": {"trays": {"bins": FULL}, "rail": {"orders": []}},
         "code": {"title": "Output of StagesDemo", "lines": cut("box2 run_StagesDemo_1 run_conf",
             "Exchange hashpartitioning(merchant_id#1, 4)",
             "AQE off:  1 job(s), 2 stage(s), 8 tasks...",
             "AQE on:   2 job(s), 2 stage(s), 5 tasks...",
             "spark.sql.shuffle.partitions = 200",
             "spark.sql.adaptive.enabled = true")},
         "beats": [
             {"say": "Make a guess: the plan has one exchange. How many stages does the report run, and how many tasks?",
              "mark": ["card"], "line": [0]},
             {"say": "Count the exchanges and add one: two stages. Stage one has four tasks, one for each file.",
              "mark": ["rail"], "line": [0]},
             {"say": "Stage two has one task for each shuffle partition: four in the demo, and two hundred by default.",
              "mark": ["trays"], "line": [3], "notes": [["top", "default: 200 shuffle partitions", "plain"]]},
             {"say": "With adaptive query execution, A Q E, off, Spark printed one job, two stages and eight tasks. That feature is on by default since Spark three point two.",
              "mark": ["watch"], "line": [1, 4], "notes": [["top", "AQE off: 8 tasks", "plain"]]},
             {"say": "With it on, the report ran as two jobs and five tasks. Spark saw four small trays and merged them into one.",
              "mark": ["trays"], "line": [2], "set": {"trays": {"bins": ONE}},
              "notes": [["top", "AQE on: 5 tasks", "mint"]]},
         ]},
        # ================= part 3: a failed task reruns from lineage
        {"part": 3, "title": "A dropped slip is made again from the list",
         "chips": ["`toDebugString()`", "The lineage makes one partition again", "Only the failed task runs again"],
         "show": ALL, "set": {"rail": {"orders": []}}, "links": NOTRAY,
         "code": {"title": "Output of RetryDemo: the lineage", "lines": cut("box3 run_RetryDemo_1",
             "lineage:",
             "(4) ShuffledRDD[3] at reduceByKey",
             " +-(4) MapPartitionsRDD[2] at mapToPair",
             "  |  MapPartitionsRDD[1] at map",
             "  |  ParallelCollectionRDD[0] at parallelize")},
         "beats": [
             {"say": "Then, one night, Ben drops slip two on its first try. Only that slip goes back on the rail.",
              "mark": ["rail"], "set": {"rail": {"orders": [{"n": "2", "kind": "late"}]}, "ben": {"bad": True}},
              "notes": [["right", "partition 2: attempt 0 fails", "danger"]]},
             {"say": "Ben makes it again from the same order list, and the other seven slips stay done.",
              "mark": ["ben"], "set": {"rail": {"orders": []}, "ben": {"bad": False}}, "move": [[RB, "req", 0]],
              "notes": [["right", "partition 2 runs again", "mint"]]},
             {"say": "In the code, the order list is the lineage: the recorded steps that make a partition again.",
              "mark": ["card"], "notes": [["top", "order list = the lineage", "sand"]]},
             {"say": "Under each DataFrame is a chain of RDDs, the first data model of Spark. Each RDD knows its parent and its function.",
              "voice": "Under each DataFrame is a chain of R D Ds, the first data model of Spark. Each R D D knows its parent and its function.",
              "mark": ["card"], "line": [1, 2, 3, 4]},
             {"say": "`toDebugString` prints the chain, from the bottom: parallelize, map, map to pair, reduce by key. The plus and the dash mark the shuffle.",
              "voice": "To debug string prints the chain, from the bottom: parallelize, map, map to pair, reduce by key. The plus and the dash mark the shuffle.",
              "mark": ["card"], "line": [2]},
         ]},
        {"part": 3, "title": "Partition 2 ran two times, the others once",
         "chips": ["`RetryDemo`, three runs", "9 tasks, partition 2 two times", "The order of the ok lines changes"],
         "show": ALL, "set": {"rail": {"orders": []}}, "links": NOTRAY,
         "code": {"title": "Output of RetryDemo", "lines": cut("box3 run_RetryDemo_1",
             "running:",
             "  stage 0, partition 0, attempt 0: ok",
             "  stage 0, partition 2, attempt 0: FAILED...",
             "  stage 0, partition 2, attempt 1: ok",
             "  stage 1, partition 0, attempt 0: ok",
             "result: {0=8000, 1=8000, 2=8000, ...")},
         "beats": [
             {"say": "Make a guess: how many tasks run, and is the result exact?",
              "mark": ["ben"]},
             {"say": "Partition two of stage zero failed on attempt zero, and passed on attempt one. The other seven tasks ran one time.",
              "mark": ["ben"], "line": [2, 3], "move": [[RB, "req", 0]], "notes": [["right", "9 tasks, not 8", "plain"]]},
             {"say": "Spark counts stages from zero, so its stage zero is our stage one.",
              "mark": ["rail"], "line": [1, 4]},
             {"say": "The result was exact: forty thousand values, eight thousand for each of the five keys.",
              "mark": ["trays"], "line": [5], "notes": [["top", "8,000 for each key", "mint"]]},
         ]},
        {"part": 3, "title": "Four attempts, and only for a safe slip",
         "chips": ["`local[2,4]`: 2 slots, 4 attempts", "`local[2]` aborts at once", "A retry writes outside two times"],
         "show": ALL, "set": {"rail": {"orders": []}}, "links": NOTRAY,
         "code": {"title": "RetryDemo.kt, and a local[2] run", "lines": cut("box3 run_Retry_local2",
             "val spark = demoSpark(\"local[2,4]\")",
             "if (TaskContext.getPartitionId() == 2 &&...",
             "  ...attemptNumber() == 0)",
             "...failed 1 times; aborting job",
             "SparkException: Job aborted...")},
         "beats": [
             {"say": "The scheduler gives each task four attempts by default. The option is spark dot task dot max failures.",
              "mark": ["omar"], "notes": [["top", "spark.task.maxFailures: 4", "plain"]]},
             {"say": "The demo uses the master local two comma four: two slots and four attempts. Its partition two fails on attempt zero.",
              "mark": ["omar"], "line": [0, 1, 2]},
             {"say": "With plain local two, a task gets one attempt. The job stopped at the first failure, and collect threw a Spark exception.",
              "mark": ["ben"], "line": [3, 4], "set": {"ben": {"bad": True}}, "notes": [["top", "local[2]: aborting job", "danger"]]},
             {"say": "A retry is safe only if the task is deterministic: the same input gives the same rows. A task that calls a payment service pays two times.",
              "mark": ["ben"], "set": {"ben": {"bad": False}}, "notes": [["right", "outside writes: two times", "danger"]]},
             {"say": "Lineage is also why you write DataFrames. Catalyst reads column expressions, but it cannot see inside a lambda.",
              "mark": ["card"]},
         ]},
        # ================= part 4: a lost executor reruns stage 1
        {"part": 4, "title": "Ben goes home, and his trays go too",
         "chips": ["`FetchFailedException`", "One copy of the shuffle files", "A task retry has no input"],
         "show": ALL, "set": {"trays": {"bins": FULL}, "rail": {"orders": []}},
         "code": {"title": "LostExecutorDemo.kt", "lines": cut("box4",
             "if (ctx.partitionId() == 0 &&",
             "    ctx.stageAttemptNumber() == 0) {",
             "  throw FetchFailedException(...",
             "    \"shuffle files of map task 0 are gone\",")},
         "beats": [
             {"say": "One night, Ben goes home after stage one, and his trays go with him.",
              "mark": ["trays"], "set": HOME, "links": {RB: "hide", BT: "hide"},
              "notes": [["right", "Ben and his trays: gone", "danger"]]},
             {"say": "Spark keeps the shuffle files on the local disk of the executor that wrote them, in one copy. In the code, Ben is a lost executor.",
              "mark": ["trays"], "notes": [["top", "one copy of the files", "danger"]]},
             {"say": "Anna cannot fetch her tray, so she reports a fetch failure. The demo throws the fetch failed exception on purpose.",
              "mark": ["anna"], "set": {"anna": {"bad": True}}, "line": [0, 1, 2, 3],
              "notes": [["left", "FetchFailed", "danger"]]},
             {"say": "Omar tries a first fix: run the slip of Anna again. Make a guess: does it work?",
              "mark": ["omar"], "move": [[RA, "req", 0]]},
             {"say": "It fails again. The retry needs the trays, and only the slips of stage one make them.",
              "mark": ["anna"], "notes": [["top", "first fix fails: no trays", "danger"]]},
         ]},
        {"part": 4, "title": "The first stage runs again, then one task",
         "chips": ["`LostExecutorDemo`", "Stage 0 attempt 1, stage 1 attempt 1", "Stage 1 waits for stage 0"],
         "flat": {"svg": SEQ_LOST},
         "beats": [
             {"say": "Here is the order of the demo, from top to bottom. Omar runs the four tasks of stage zero, our first stage, and they write their files.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Then stage one starts. Its partition zero reports the fetch failure.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "Omar drops the lost shuffle output, and he runs stage zero again, as attempt one.",
              "n": 6, "hi": ["m4", "m5"]},
             {"say": "The order list makes each lost tray again. That is the turn: the lineage of the trays, not of the one slip.",
              "n": 7, "hi": ["m6"]},
             {"say": "Last, only partition zero of stage one runs again, as attempt one. The result was exact: eight thousand for each key.",
              "n": 8, "hi": ["m7"]},
         ]},
        {"part": 4, "title": "On a cluster, only the lost slips run again",
         "chips": ["`LostExecutorDemo`, 3 runs of 3", "Local mode: all 4 tasks again", "Shuffle service off by default"],
         "show": ALL, "set": {"trays": {"bins": FULL}},
         "code": {"title": "Output of LostExecutorDemo", "lines": cut("box4 run_Lost_1",
             "stage 0 (attempt 0), partition 0: ok",
             "stage 1 (attempt 0), partition 0: FAILED...",
             "stage 1 (attempt 0), partition 1: ok",
             "stage 0 (attempt 1), partition 0: ok",
             "stage 0 (attempt 1), partition 3: ok",
             "stage 1 (attempt 1), partition 0: ok",
             "result: {0=8000, 1=8000, 2=8000, ...")},
         "beats": [
             {"say": "The demo gave the same attempts in three runs out of three. Stage one, attempt one, ran only partition zero.",
              "mark": ["anna"], "line": [1, 5], "move": [[AT, "back", 0, "back"]]},
             {"say": "Why did all four tasks of stage zero run again? In local mode, one executor wrote all four files.",
              "mark": ["rail"], "line": [3, 4], "set": {"rail": {"orders": ["1", "2", "3", "4"]}},
              "move": [[RA, "req", 0], [AT, "write", 900]]},
             {"say": "The scheduler drops the shuffle output of the executor in the failed fetch. On a cluster with 50 executors, only the tasks of the dead executor run again.",
              "voice": "The scheduler drops the shuffle output of the executor in the failed fetch. On a cluster with fifty executors, only the tasks of the dead executor run again.",
              "mark": ["omar"], "notes": [["top", "cluster: only the dead executor", "mint"]]},
             {"say": "A shuffle service keeps the trays apart from the barista. In the code, the external shuffle service keeps the files outside the executor.",
              "mark": ["trays"], "notes": [["top", "external shuffle service", "sand"]]},
             {"say": "Then the fetches go on after an executor dies. But the service is off by default.",
              "mark": ["trays"], "notes": [["top", "off by default", "danger"]]},
         ]},
        {"part": 4, "title": "A slow slip gets a second copy",
         "chips": ["`spark.speculation`", "3x the median, after 90%", "A copy writes outside two times"],
         "show": ALL, "set": {"ben": {"clerk": True}, "rail": {"orders": []}}, "links": NOTRAY,
         "beats": [
             {"say": "Now a different problem. No barista goes home, but Anna takes far longer on one slip than the others take.",
              "mark": ["anna"], "set": {"anna": {"sign": "slow"}}},
             {"say": "With speculation, Omar gives a second copy of that slip to Ben, and he keeps the first result.",
              "mark": ["ben"], "move": [[RB, "req", 0]], "notes": [["right", "a second copy", "plain"]]},
             {"say": "Spark starts a copy of a task that is three times slower than the median. It waits until ninety percent of the stage is done.",
              "mark": ["watch"], "notes": [["top", "3x the median, after 90%", "plain"]]},
             {"say": "In Spark four point one point four, speculation is off by default. Its multiplier is three point zero, and its quantile is zero point nine.",
              "mark": ["omar"], "notes": [["top", "spark.speculation: false", "plain"]]},
             {"say": "A copy that writes to an outside system writes two times. So speculation is off for a reason.",
              "mark": ["ben"], "notes": [["right", "two copies, two writes", "danger"]]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["JDK 21 and Gradle", "8 tests fail, then pass", "The milliseconds change with load"],
         "flat": {"code": {"title": "Terminal, from the labs folder", "lines": cut("box0 box2 box4 run_LazyDemo_2 run_StagesDemo_1 run_Lost_1 lab run_stubtest run_soltest",
             "./gradlew :bigdata:demo -Pmain=sfz.batch.l06.demo.LazyDemoKt",
             "collect()  <- the action          1546.5 ms",
             "...-Pmain=sfz.batch.l06.demo.StagesDemoKt",
             "AQE off:  1 job(s), 2 stage(s), 8 tasks [4, 4]",
             "...-Pmain=sfz.batch.l06.demo.LostExecutorDemoKt",
             "  stage 1 (attempt 1), partition 0: ok",
             "./gradlew :bigdata:test --tests 'sfz.batch.l06.*'",
             "8 tests completed, 8 failed",
             "labs/bigdata/src/main/kotlin/sfz/batch/l06/StageModel.kt",
             "labs/bigdata/src/main/kotlin/sfz/batch/l06/JobAnatomy.kt",
             "./gradlew -q :bigdata:solutionTest --tests 'sfz.batch.l06.*'")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run `LazyDemo` with Gradle, and guess the slow line first.",
              "voice": "Now do it on your own computer. From the labs folder, run the lazy demo with Gradle, and guess the slow line first.",
              "line": [0, 1]},
             {"say": "Run `StagesDemo`, count the exchanges, and check the line for AQE off.",
              "voice": "Run the stages demo, count the exchanges, and check the line for A Q E off.",
              "line": [2, 3]},
             {"say": "Run `LostExecutorDemo`, and write the stage attempts that you expect before you read them.",
              "voice": "Run the lost executor demo, and write the stage attempts that you expect before you read them.",
              "line": [4, 5]},
             {"say": "Then run the lab tests. On the test Mac, all 8 tests failed at first.",
              "voice": "Then run the lab tests. On the test Mac, all eight tests failed at first.",
              "line": [6, 7]},
             {"say": "Write the stage model and the job anatomy. With the reference answer, the quiet run printed no failure.",
              "line": [8, 9, 10]},
         ]},
        {"part": 4, "title": "The next night, the report has one action",
         "chips": ["`SettlementReport.build`", "Transformations only, one action", "A second action runs it all again"],
         "show": ALL, "set": {"rail": {"orders": SLIPS}},
         "code": {"title": "JobAnatomy.kt, the answer", "lines": cut("anatomy",
             "fun build(payments: Dataset<Row>)...",
             "  return payments",
             " .where(col(\"status\").equalTo(\"CAPTURED\"))",
             "  .groupBy(\"merchant_id\")",
             "  .agg(sum(\"amount_cents\")...")},
         "beats": [
             {"say": "The next night, Omar builds the report with transformations only, and asks for the totals one time, at the end.",
              "mark": ["omar"], "line": [0, 1, 2, 3, 4], "set": {"watch": {"value": .5}},
              "notes": [["top", "one action, at the end", "mint"]]},
             {"say": "Anna and Ben fill the trays in stage one and empty them in stage two. Nothing runs two times.",
              "mark": ["anna", "ben"], "set": {"trays": {"bins": FULL}},
              "move": [[AT, "write", 0], [BT, "write", 300], [AT, "back", 1500, "back"], [BT, "back", 1800, "back"]]},
             {"say": "In your code, look for the actions of each job. A count for a log line before a write is a second action.",
              "mark": ["card"], "notes": [["top", "count the actions", "sand"]]},
             {"say": "Count the exchanges in the plan and add one for the stages. Then compare the tasks of a stage with your cores.",
              "mark": ["rail"]},
             {"say": "And in the Spark UI, a stage attempt one after a fetch failure means a lost executor.",
              "mark": ["trays"], "notes": [["top", "attempt 1: a lost executor", "plain"]]},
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
                if w.lower() not in {"morning", "nothing", "thing", "string"}:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5 or len(n[1]) > 44:
                    bad.append(f"step {s + 1} beat {b + 1}: a long note: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/batch-06.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
