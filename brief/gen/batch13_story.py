#!/usr/bin/env python3
"""The story video of batch-13, "Orchestrating batch work: DAGs, retries and backfills": writes
content/story/batch-13.json (rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/batch13_stage.py):
the same coffee counter, the same people and the same objects, and it plays alone.

The plan:
- The place: your coffee counter at the breakfast rush, with order slips on a rail. The sandwich needs its toast first. In the code, three nightly jobs settle the payments of the day: extract, load, report.
- The people: Leo, the expediter (the orchestrator); Anna makes the toast (the import, extract); Ben makes the sandwich and the latte (the load and the report).
- The stake: the accountants read the report each morning. A timer starts the report at a fixed time, and on 2 of 30 nights it reads half an import. Later, a retry doubles a day, and each run is green.
- Steps 1 to 4 (part 1, a DAG against cron): the three jobs as a DAG in PaymentTasks.kt; the kitchen timer at 00:30 and 02:00, 2 of 30 wrong; Leo calls each step when its inputs end, 0 of 30 wrong, median 01:52, Kahn's order; the logical date stays 6 November, and an orchestrator keeps a record of each run.
- Steps 5 to 8 (part 2, a retry needs an idempotent task): Ben puts the latte down and is called away before done; a sequence diagram of the night (write, death, 5 minutes, attempt 2); add a cup: 2 rows, 11,949,314; replace at the slip number: 1 row, 5,974,657; 90 nights, 21 hit, +28.0%, all green; the three rules and overwriteDailyTotal.
- Steps 9 and 10 (part 3, three layers): Leo reruns a step, Ben remakes a shot himself, the shop manager takes a barista away; a UML picture of Airflow, Spark and Kubernetes, and which layer to look at first.
- Steps 11 to 13 (part 4, speculation): one slow grinder holds the stage, 40 s to 120 s; a copy on a free place wins, 48 s, Spark's rule; the office order under one name is skew, 144 s with or without a copy, so split the key.
- Steps 14 to 16 (part 5, backfills): the fee bug of 90 days and airflow backfill create; 365 runs in waves, 16 at once 7.7 hours, backwards 0.3 hours for the newest week; run twice, append 2.00 and overwrite 1.00, and the three faults.
- Step 17: how to do it: the lab command, 13 of 13 tests fail, the exercises, the demo.
- Step 18: the return.
- The first fix that fails: a plain retry. Leo calls the latte again, and a barista who adds a cup leaves two lattes (INSERT INTO).
- The turn: the barista replaces the cup at the place of the slip number. In the code, the task reads the partition of its logical date and replaces that partition, so a second run leaves what one run leaves.
- The real thing: PaymentTasks.kt (the DAG, overwriteDailyTotal, latestDailyTotal), Dag.kt (Kahn), RunContext, the output of CronVsDagDemo, RetryDemo, SpeculationDemo and BackfillDemo, the Spark settings, the airflow backfill command, in code panels.
- The cost or the limit: retries come from three layers, so each task must be safe to run twice; a copy does not help skew; a backfill needs each day's input still stored and a cap on runs at once; the orchestrator cannot tell if a backfill is safe.
- The return: the next morning, each slip gives one latte. In your code, look for a task with retries that runs INSERT INTO, or reads now().
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from batch13_stage import STAGE        # noqa: E402
from flat import seq, uml              # noqa: E402

LAB = ROOT / "labs/sim/src"
RUN = ROOT / "brief/gen/runs/batch-13"
LESSON = json.loads((ROOT / "content/lessons/batch-13.json").read_text())


def _try(i):
    t = LESSON["sections"][i].get("try") or {}
    c = t.get("code", {}) or {}
    return c.get("src", "") + "\n" + c.get("run", "") + "\n" + t.get("expect", "")


SRC = {
    "tasks": (LAB / "solution/kotlin/sfz/batch/l13/PaymentTasks.kt").read_text(),
    "dag": (LAB / "solution/kotlin/sfz/batch/l13/Dag.kt").read_text(),
    "spec": (LAB / "demo/kotlin/sfz/batch/l13/demo/SpeculationDemo.kt").read_text(),
    "box0": _try(0), "box1": _try(1), "box3": _try(3), "box4": _try(4),
    "worked": "\n".join(s["code"] for s in LESSON["worked"]["steps"]),
    "text": ("\n".join(s["body"] for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]).replace("`", ""),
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


L_A, L_B, T_A, B_T = "la", "lb", "ta", "bt"
ALL = ["rail", "leo", "anna", "ben", "timer", "tray"]
SLIPS6 = ["11", "12", "13", "14", "15", "16"]
START = {"tray": {"cups": 0}, "anna": {"state": "idle"}, "ben": {"state": "idle"}}
ONE = {"tray": {"cups": 1}, "anna": {"state": "idle"}, "ben": {"state": "idle"}}

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: an hourglass for the wait before a retry, and a stopwatch for the measured stage and backfill times.
# A mirror pair at the front: node (13, 4) mirrors node (-4, -13).
things["glass"] = {"kind": "Hourglass", "at": [-4, -13], "phone": None, "name": "retry wait"}
things["watch"] = {"kind": "Stopwatch", "at": [13, 4], "phone": None, "name": "stage time", "opts": {"value": .3}}

# ---- flat pictures
SEQ_RETRY = seq(["Scheduler", "extract", "load", "daily_totals"], [
    {"from": "Scheduler", "to": "extract", "label": "run 6 November"},
    {"from": "extract", "to": "Scheduler", "label": "ok: 235 payments", "kind": "reply"},
    {"from": "Scheduler", "to": "load", "label": "attempt 1"},
    {"from": "load", "to": "daily_totals", "label": "write: 1 row"},
    {"from": "load", "to": "Scheduler", "label": "worker died: failed", "kind": "reply"},
    {"from": "Scheduler", "to": "Scheduler", "label": "wait 5 minutes"},
    {"from": "Scheduler", "to": "load", "label": "attempt 2"},
    {"from": "load", "to": "daily_totals", "label": "write again"},
], label="One night: load writes its row, its worker dies before done, the scheduler waits five minutes and runs load again")

LAYERS = uml([
    {"id": "orch", "name": "Orchestrator: Airflow", "x": 235, "y": 70, "role": "context",
     "fields": ["schedules: tasks of a DAG, per day", "reruns: a failed task", "limit: retries"]},
    {"id": "eng", "name": "Engine: Spark", "x": 400, "y": 220,
     "fields": ["schedules: stages and tasks of one job", "reruns: a failed Spark task", "limit: spark.task.maxFailures, 4"]},
    {"id": "res", "name": "Resource manager", "x": 560, "y": 375,
     "fields": ["examples: Kubernetes, YARN", "schedules: programs on machines", "reruns: a lost container", "preempts: cores of low-priority jobs"]},
], [
    {"id": "l_job", "from": "orch", "to": "eng", "kind": "uses", "label": "starts a job"},
    {"id": "l_exe", "from": "eng", "to": "res", "kind": "uses", "label": "asks for executors"},
], label="Three layers: the orchestrator starts a Spark job, Spark asks the resource manager for executors, and each layer reruns its own unit of work")

STORY = {
    "slug": "batch-13", "lesson": "batch-13", "section": 0,
    "title": "One slip, one latte: DAGs, safe retries and backfills",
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
        # ================= part 1: start each job when its inputs end
        {"part": 0, "title": "The sandwich needs its toast first",
         "chips": ["`extract`, `load`, `report`", "Each job needs the one before", "A report from half a day"],
         "show": ALL, "set": START, "links": {L_A: "dashed", L_B: "dashed"},
         "code": {"title": "PaymentTasks.kt", "lines": cut("tasks",
             "task(\"extract\", emptyList(), 5, ::extract),",
             "task(\"load\", listOf(\"extract\"), 10, load),",
             "task(\"report\", listOf(\"load\"), 5) { ctx ->")},
         "beats": [
             {"say": "It is the breakfast rush at your coffee counter. The order slips hang on a rail.",
              "mark": ["rail"], "notes": [["top", "the breakfast rush", "sand"]]},
             {"say": "Anna makes the toast. Ben makes the sandwich from that toast, and then the latte.",
              "mark": ["anna", "ben"]},
             {"say": "Your payments company has the same kind of night. Three jobs settle the payments of the day with the shops.",
              "mark": ["rail"]},
             {"say": "`extract` imports the settlement file of the bank. `load` adds up the payments and writes the total of the day.",
              "voice": "Extract imports the settlement file of the bank. Load adds up the payments and writes the total of the day.",
              "mark": ["anna"], "line": [0, 1]},
             {"say": "`report` reads that total for the accountants. In the story, the toast is the import, and the sandwich is the report.",
              "voice": "Report reads that total for the accountants. In the story, the toast is the import, and the sandwich is the report.",
              "mark": ["ben"], "line": [2], "notes": [["top", "toast: import; sandwich: report", "sand"]]},
         ]},
        {"part": 0, "title": "A kitchen timer guesses, and two nights fail",
         "chips": ["cron at 00:30 and 02:00", "2 of 30 reports from half an import", "No run fails"],
         "show": ALL, "set": START, "links": {L_A: "dashed", L_B: "dashed"},
         "code": {"title": "Output of CronVsDagDemo", "lines": cut("run_CronVsDagDemo",
             "night  file lands  import done",
             "    4       02:09        03:01",
             "   25       02:41        03:23",
             "cron: 2 of 30 reports built",
             "  from a partial import",
             "every report ready at 02:10")},
         "beats": [
             {"say": "The plain plan is a kitchen timer: toast at 00:30, sandwich at 02:00. In the code, that timer is cron.",
              "voice": "The plain plan is a kitchen timer: toast at half past twelve at night, sandwich at two in the morning. In the code, that timer is cron.",
              "mark": ["timer"], "move": [[T_A, "ping", 0]], "set": {"anna": {"state": "work"}},
              "notes": [["left", "cron: 00:30 and 02:00", "plain"]]},
             {"say": "The file of the bank usually lands near 00:30, but some nights it is hours late. The import takes 40 to 80 minutes.",
              "voice": "The file of the bank usually lands near half past twelve, but some nights it is hours late. The import takes forty to eighty minutes.",
              "mark": ["anna"], "set": {"anna": {"state": "work"}}, "line": [0]},
             {"say": "The demo plays 30 nights. Make a guess: on how many nights does the report read half an import?",
              "voice": "The demo plays thirty nights. Make a guess: on how many nights does the report read half an import?",
              "mark": ["timer"], "set": {"anna": {"state": "work"}}},
             {"say": "Cron built 2 of 30 reports from a partial import, on night 4 and night 25.",
              "voice": "Cron built two of thirty reports from a partial import, on night four and night twenty-five.",
              "mark": ["timer"], "set": {"timer": {"ringing": True}, "anna": {"state": "work"}, "ben": {"state": "work"}},
              "move": [[T_A, "ping", 0]], "line": [1, 2, 3, 4],
              "notes": [["left", "cron: 2 of 30 wrong", "danger"]]},
             {"say": "No run failed, so nobody saw it. The accountants read a wrong total, and nothing told them.",
              "mark": ["ben"], "line": [5]},
         ]},
        {"part": 0, "title": "Leo calls each step when its inputs end",
         "chips": ["A DAG: jobs and arrows", "0 of 30 wrong, median 01:52", "A cycle has no order"],
         "show": ALL, "set": START,
         "code": {"title": "Output of CronVsDagDemo, and Dag.kt", "lines": cut("run_CronVsDagDemo dag",
             "DAG:  0 of 30 wrong;",
             "reports ready at a median 01:52,",
             "the latest at 03:33",
             "val ready = sortedSetOf<String>()",
             "while (ready.isNotEmpty()) {",
             "val id = ready.first()",
             "order += byId.getValue(id)",
             "require(order.size == tasks.size)")},
         "beats": [
             {"say": "So Leo, the expediter, takes the timer away. He calls each step when its inputs are ready.",
              "mark": ["leo"], "move": [[L_A, "msg", 0], [L_A, "back", 1100, "back"]]},
             {"say": "When Anna says done, Leo calls Ben. In the code, Leo is a workflow orchestrator.",
              "mark": ["leo"], "set": {"ben": {"state": "work"}}, "move": [[L_B, "msg", 0]],
              "notes": [["top", "Leo: the orchestrator", "sand"]]},
             {"say": "His plan is a DAG, a directed acyclic graph. Each job is a node, and each arrow means: must finish before.",
              "mark": ["leo"], "notes": [["top", "arrow: must finish before", "plain"]]},
             {"say": "No chain of arrows comes back to its start. So an order exists that runs each job after its inputs.",
              "mark": ["leo"], "line": [3, 4, 5, 6, 7]},
             {"say": "The DAG was wrong on 0 of 30 nights. Its median report came at 01:52, earlier than cron.",
              "voice": "The DAG was wrong on zero of thirty nights. Its median report came at one fifty-two, earlier than cron.",
              "mark": ["ben"], "line": [0, 1, 2], "set": {"ben": {"state": "work"}},
              "notes": [["right", "DAG: 0 of 30 wrong", "mint"]]},
         ]},
        {"part": 0, "title": "Each slip keeps its logical date",
         "chips": ["`RunContext(logicalDate, attempt, ...)`", "The run for 6 November", "Cron keeps no record"],
         "show": ALL, "set": START,
         "code": {"title": "Dag.kt", "lines": cut("dag",
             "data class RunContext(",
             "val logicalDate: LocalDate,",
             "val attempt: Int,",
             "val warehouse: Warehouse)")},
         "beats": [
             {"say": "Each slip number names one day of data. In the code, the slip number is the logical date of the run.",
              "mark": ["rail"], "line": [0, 1], "notes": [["top", "slip number: logical date", "sand"]]},
             {"say": "The run for 6 November starts in the early hours of 7 November.",
              "voice": "The run for the sixth of November starts in the early hours of the seventh of November.",
              "mark": ["rail"]},
             {"say": "After a crash, it can run at noon, and in a backfill months later. The logical date stays 6 November.",
              "voice": "After a crash, it can run at noon, and in a backfill months later. The logical date stays the sixth of November.",
              "mark": ["rail"], "notes": [["top", "logical date: 6 November", "plain"]]},
             {"say": "Apache Airflow, Dagster and Prefect keep a record of each run: its logical date, its tasks and their attempts.",
              "mark": ["leo"], "line": [2]},
             {"say": "Cron keeps no record, and it does not retry a job that died. So what happens when a job dies?",
              "mark": ["timer"]},
         ]},
        # ================= part 2: a retry needs a task that is safe to run twice
        {"part": 1, "title": "Ben is called away before he says done",
         "chips": ["`load` writes, then its worker dies", "The scheduler sees a failure", "It cannot undo the write"],
         "show": ALL + ["glass"], "set": START,
         "code": {"title": "Output of RetryDemo", "lines": cut("run_RetryDemo",
             "extract   attempt 1:",
             "  staging has 235 payments, ok",
             "load      attempt 1:",
             "  daily_totals now has 1 row(s),",
             "  then the worker died",
             "scheduler retries load after 5 minutes")},
         "beats": [
             {"say": "It is the night of 6 November. Anna copies the 235 payments of the day.",
              "voice": "It is the night of the sixth of November. Anna copies the two hundred thirty-five payments of the day.",
              "mark": ["anna"], "set": {"anna": {"state": "work"}}, "move": [[L_A, "back", 0, "back"]], "line": [0, 1]},
             {"say": "Ben puts the latte on the tray. Then he is called away before he says done.",
              "mark": ["ben"], "set": {"tray": {"cups": 1}, "ben": {"state": "work"}},
              "move": [[B_T, "write", 0], [L_B, "kill", 1300, "back"]], "line": [2, 3, 4]},
             {"say": "In the code, the load wrote its total, and then its worker died. The machine was taken back, or the network lost the done.",
              "mark": ["tray"], "set": {"tray": {"cups": 1}}, "notes": [["right", "a write, then no done", "danger"]]},
             {"say": "Leo sees only a failed attempt. He cannot undo a write in another system.",
              "mark": ["leo"], "set": {"tray": {"cups": 1}}},
             {"say": "So Leo waits five minutes, and calls the latte again. That is a retry.",
              "mark": ["glass"], "set": {"tray": {"cups": 1}}, "line": [5],
              "notes": [["left", "wait 5 minutes, then retry", "plain"]]},
         ]},
        {"part": 1, "title": "The scheduler sees a failure, not the write",
         "chips": ["Attempt 1 writes and dies", "5 minutes, then attempt 2", "Two writes for one day"],
         "show": ALL, "set": ONE,
         "flat": {"svg": SEQ_RETRY},
         "beats": [
             {"say": "Here is the same night in order. The scheduler runs extract for 6 November, and extract reports 235 payments.",
              "voice": "Here is the same night in order. The scheduler runs extract for the sixth of November, and extract reports two hundred thirty-five payments.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Then it runs load, attempt 1. The load writes one row into the table of daily totals.",
              "voice": "Then it runs load, attempt one. The load writes one row into the table of daily totals.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "The worker dies before it reports success. The scheduler marks attempt 1 as failed.",
              "voice": "The worker dies before it reports success. The scheduler marks attempt one as failed.",
              "n": 5, "hi": ["m4"]},
             {"say": "It waits five minutes and runs load again. Attempt 2 writes the total of the day a second time.",
              "voice": "It waits five minutes and runs load again. Attempt two writes the total of the day a second time.",
              "n": 8, "hi": ["m5", "m6", "m7"]},
             {"say": "Make a guess: what does the report say now? The answer depends on how load writes.",
              "n": 8, "hi": ["m7"]},
         ]},
        {"part": 1, "title": "Add a cup, and the day doubles",
         "chips": ["`INSERT INTO` or overwrite the day", "2 rows against 1 row", "28.0% too high, all green"],
         "show": ALL, "set": ONE,
         "code": {"title": "Output of RetryDemo", "lines": cut("run_RetryDemo",
             "load = append (INSERT INTO)",
             "daily_totals now has 2 row(s), ok",
             "reports the day as 11,949,314 cents",
             "load = overwrite the partition",
             "daily_totals now has 1 row(s), ok",
             "reports the day as 5,974,657 cents",
             "21 nights hit",
             "+28.0% against the source, 21 wrong days")},
         "beats": [
             {"say": "A barista who adds a cup leaves two lattes. In the code, `INSERT INTO` appended a second row.",
              "voice": "A barista who adds a cup leaves two lattes. In the code, insert into appended a second row.",
              "mark": ["tray"], "set": {"tray": {"cups": 2}, "ben": {"state": "work"}}, "move": [[B_T, "write", 0]],
              "line": [0, 1], "notes": [["right", "append: 2 rows", "danger"]]},
             {"say": "The report said 11,949,314 cents. The source says 5,974,657 cents.",
              "voice": "The report said almost twelve million cents. The source says almost six million cents.",
              "mark": ["tray"], "set": {"tray": {"cups": 2}}, "line": [2]},
             {"say": "A barista who replaces the cup at the place of the slip number leaves one. The overwrite gave 1 row and the true total.",
              "voice": "A barista who replaces the cup at the place of the slip number leaves one. The overwrite gave one row and the true total.",
              "mark": ["tray"], "set": {"tray": {"cups": 1}}, "move": [[B_T, "write", 0]], "line": [3, 4, 5],
              "notes": [["right", "overwrite: 1 row, true total", "mint"]]},
             {"say": "A task that you can run twice with the result of one run is idempotent.",
              "mark": ["ben"], "notes": [["top", "safe to run twice: idempotent", "sand"]]},
             {"say": "Over 90 nights, 21 nights had a crash after the write. The pipeline that appends ended 28.0% too high, and each run was green.",
              "voice": "Over ninety nights, twenty-one nights had a crash after the write. The pipeline that appends ended twenty-eight point zero percent too high, and each run was green.",
              "mark": ["leo"], "line": [6, 7], "notes": [["top", "append: 28.0% high, all green", "danger"]]},
         ]},
        {"part": 1, "title": "Three rules make a task safe to retry",
         "chips": ["Read the day, replace the day", "One changed line", "`now()` breaks the rule"],
         "show": ALL, "set": ONE,
         "code": {"title": "PaymentTasks.kt", "lines": cut("tasks",
             "fun overwriteDailyTotal(ctx: RunContext) {",
             "// keyed by the logical date",
             "val total = ctx.warehouse.read(\"staging\",",
             "  ctx.logicalDate).sum()",
             "// replace the partition",
             "ctx.warehouse.overwrite(\"daily_totals\",",
             "  ctx.logicalDate, listOf(total))",
             "}")},
         "beats": [
             {"say": "Rule one: read a fixed input, the partition of the logical date. Never the latest data, and never `now()`.",
              "voice": "Rule one: read a fixed input, the partition of the logical date. Never the latest data, and never now.",
              "mark": ["rail"], "line": [1, 2, 3]},
             {"say": "Rule two: replace that day when you write. Use `INSERT OVERWRITE` of the partition, a `MERGE` on the day, or one Iceberg commit.",
              "voice": "Rule two: replace that day when you write. Use insert overwrite of the partition, a merge on the day, or one Iceberg commit.",
              "mark": ["tray"], "line": [4, 5, 6]},
             {"say": "Rule three: make the output appear in one step. Then a crash leaves the old result or the new one.",
              "mark": ["tray"], "notes": [["right", "old result or new result", "mint"]]},
             {"say": "The Airflow guide says the same: replace it with upsert, and read from a specific partition.",
              "mark": ["leo"], "line": [0]},
             {"say": "Leo is not the only one who reruns work. Who else does?",
              "mark": ["leo"]},
         ]},
        # ================= part 3: three layers, three kinds of retry
        {"part": 2, "title": "Three people rerun three kinds of work",
         "chips": ["A step, a shot, a barista", "Leo never sees a remade shot", "A barista taken away"],
         "show": ALL, "set": ONE,
         "beats": [
             {"say": "Leo reruns a whole step. In the code, Airflow retries a failed task.",
              "mark": ["leo"], "move": [[L_B, "msg", 0]], "notes": [["top", "Leo: a failed task", "plain"]]},
             {"say": "Inside one order, Ben remakes a bad shot himself. Leo never sees it.",
              "mark": ["ben"], "set": {"ben": {"state": "work"}},
              "notes": [["right", "Ben: a failed shot", "plain"]]},
             {"say": "In the code, the shot is a Spark task, and Spark gives it four attempts. Airflow sees only that the Spark job ended, or failed.",
              "mark": ["ben"], "set": {"ben": {"state": "work"}}},
             {"say": "Then the shop manager moves Anna to another counter, and her order stops. In the code, the manager is Kubernetes.",
              "mark": ["anna"], "move": [[L_A, "kill", 0, "back"]],
              "notes": [["left", "manager: a barista taken away", "plain"]]},
             {"say": "So a write can happen twice in more than one way. The task, not the layer, decides what a second run does.",
              "mark": ["tray"]},
         ]},
        {"part": 2, "title": "Airflow, Spark and Kubernetes each retry",
         "chips": ["`retries`, `spark.task.maxFailures`, a lost pod", "Default 4: three retries", "Preemption kills batch tasks"],
         "show": ALL, "set": ONE,
         "flat": {"svg": LAYERS},
         "beats": [
             {"say": "The orchestrator schedules the tasks of a DAG for a logical date. It reruns a failed task, up to its retries.",
              "hi": ["orch", "orch.reruns", "orch.limit"]},
             {"say": "The Spark driver cuts a job into stages, and each stage into tasks. It reruns a failed task on an executor.",
              "hi": ["l_job", "eng", "eng.reruns"]},
             {"say": "The Spark docs give `spark.task.maxFailures` a default of 4. That allows 3 retries of one task.",
              "voice": "The Spark docs give spark dot task dot max failures a default of four. That allows three retries of one task.",
              "hi": ["eng.limit"]},
             {"say": "The resource manager places programs on machines. When jobs ask for too many cores, it can take cores back from a low-priority job.",
              "hi": ["l_exe", "res", "res.preempts"]},
             {"say": "That is preemption, and it kills the tasks of that job. Batch work is a common victim, because it can run again.",
              "hi": ["res.preempts", "res.reruns"]},
             {"say": "When a run goes wrong, find the layer first. A failed task is Airflow, a long stage is Spark, and a pod that waited for a machine is Kubernetes.",
              "hi": ["orch", "eng", "res"]},
         ]},
        # ================= part 4: speculation, a slow machine or skew
        {"part": 3, "title": "One slow grinder holds back the whole stage",
         "chips": ["200 tasks on 20 slots", "40 s healthy, 120 s with one slow machine", "The slowest task ends the stage"],
         "show": ALL + ["watch"], "set": dict(ONE, rail={"orders": SLIPS6}),
         "code": {"title": "Output of SpeculationDemo", "lines": cut("run_SpeculationDemo",
             "stage of 200 tasks, 20 slots",
             "a healthy stage takes 40.0 s",
             "one slow machine (2 slots, 30x)",
             "...  120.0 s")},
         "beats": [
             {"say": "One morning, a big batch of orders comes in: 200 orders for 20 places at the counter.",
              "voice": "One morning, a big batch of orders comes in: two hundred orders for twenty places at the counter.",
              "mark": ["rail"], "line": [0]},
             {"say": "In the code, that is one Spark stage of 200 tasks on 20 slots. A healthy stage takes 40 seconds.",
              "voice": "In the code, that is one Spark stage of two hundred tasks on twenty slots. A healthy stage takes forty seconds.",
              "mark": ["watch"], "line": [1], "notes": [["right", "healthy: 40 s", "plain"]]},
             {"say": "Then Anna's grinder runs 30 times slower. Her two places hold their orders long after the rest end.",
              "voice": "Then the grinder of Anna runs thirty times slower. Her two places hold their orders long after the rest end.",
              "mark": ["anna"], "set": {"anna": {"state": "work"}}, "line": [2]},
             {"say": "A stage ends when its slowest task ends, so the stage took 120 seconds. That slow task is a straggler.",
              "voice": "A stage ends when its slowest task ends, so the stage took one hundred twenty seconds. That slow task is a straggler.",
              "mark": ["watch"], "set": {"anna": {"state": "work"}, "watch": {"value": .9}}, "line": [3],
              "notes": [["left", "a straggler: 120 s", "danger"]]},
             {"say": "The MapReduce paper of 2004 names one cause: a bad disk at 1 MB/s, not 30.",
              "voice": "The MapReduce paper of two thousand four names one cause: a bad disk at one megabyte a second, not thirty.",
              "mark": ["anna"], "set": {"anna": {"state": "work"}, "watch": {"value": .9}}},
         ]},
        {"part": 3, "title": "A copy on a free place wins",
         "chips": ["`spark.speculation`, off by default", "48 s with 2 copies", "The first copy to end wins"],
         "show": ALL + ["watch"], "set": dict(ONE, rail={"orders": SLIPS6}),
         "code": {"title": "SpeculationDemo.kt and its output", "lines": cut("spec run_SpeculationDemo",
             "if (speculate && next == tasks &&",
             "  done.count { it } >= 0.9 * tasks) {",
             "  val median = durations.sorted()...",
             "  if (!alreadyCopied &&",
             "    t - c.start > 3 * median) {",
             "    running += Copy(c.task, free, t)",
             "one slow machine (2 slots, 30x)",
             "...  48.0 s   (2 speculative copies)")},
         "beats": [
             {"say": "So Leo gives a copy of each slow order to Ben. Whoever ends first wins, and Leo throws the other cup away.",
              "mark": ["ben"], "set": {"anna": {"state": "work"}, "ben": {"state": "work"}},
              "move": [[L_B, "msg", 0], [L_B, "back", 1200, "back"]]},
             {"say": "In the code, that is speculative execution. Spark waits until 90% of the tasks of the stage end.",
              "voice": "In the code, that is speculative execution. Spark waits until ninety percent of the tasks of the stage end.",
              "mark": ["leo"], "line": [0, 1], "notes": [["top", "a copy: speculation", "sand"]]},
             {"say": "Then it copies each task that runs more than 3 times the median time.",
              "voice": "Then it copies each task that runs more than three times the median time.",
              "mark": ["leo"], "line": [2, 3, 4, 5]},
             {"say": "The 2 copies ran on healthy slots and won. The stage took 48 seconds, not 120.",
              "voice": "The two copies ran on healthy slots and won. The stage took forty-eight seconds, not one hundred twenty.",
              "mark": ["watch"], "set": {"ben": {"state": "work"}, "watch": {"value": .4}}, "line": [6, 7],
              "notes": [["right", "with copies: 48 s", "mint"]]},
             {"say": "The MapReduce sort took 1,283 seconds without backup tasks, 44% longer than with them.",
              "voice": "The MapReduce sort took one thousand two hundred eighty-three seconds without backup tasks, forty-four percent longer than with them.",
              "mark": ["watch"], "set": {"watch": {"value": .4}}},
         ]},
        {"part": 3, "title": "A copy of a huge order is still huge",
         "chips": ["One key holds 30 times the data", "144 s with or without a copy", "Split the key: AQE or salt"],
         "show": ALL + ["watch"], "set": dict(ONE, rail={"orders": SLIPS6}),
         "code": {"title": "Output, and the Spark docs", "lines": cut("run_SpeculationDemo text",
             "one skewed task (30x the data)",
             "...  144.0 s   (1 speculative copy)",
             "",
             "spark.speculation: false",
             "spark.speculation.quantile: 0.9",
             "spark.speculation.multiplier: 3",
             "spark.speculation.efficiency.enabled: true")},
         "beats": [
             {"say": "Next, an office orders many coffees under one name. One slip holds thirty times the work of the others.",
              "mark": ["rail"], "notes": [["top", "one name, a huge order", "sand"]]},
             {"say": "Make a guess: does a copy help now?",
              "mark": ["leo"]},
             {"say": "No. The stage took 144 seconds with or without the copy, because the copy read the same large slice.",
              "voice": "No. The stage took one hundred forty-four seconds with or without the copy, because the copy read the same large slice.",
              "mark": ["watch"], "set": {"ben": {"state": "work"}, "anna": {"state": "work"}, "watch": {"value": 1}},
              "line": [0, 1], "notes": [["right", "skew: 144 s either way", "danger"]]},
             {"say": "That is skew. The fix is to split the key: let A Q E split a skewed join, or salt the key.",
              "mark": ["rail"], "set": {"watch": {"value": 1}}},
             {"say": "Speculation is off by default. And it runs one task twice at the same time, so the task must be idempotent first.",
              "mark": ["tray"], "set": {"watch": {"value": 1}}, "line": [3, 4, 5, 6],
              "notes": [["top", "a copy writes twice too", "danger"]]},
         ]},
        # ================= part 5: backfills
        {"part": 4, "title": "A fee bug needs ninety old days again",
         "chips": ["`airflow backfill create`", "From 9 August to 6 November", "Each day's input must still exist"],
         "show": ALL, "set": dict(ONE, rail={"orders": SLIPS6}),
         "code": {"title": "The backfill command of Airflow 3", "lines": cut("text",
             "airflow backfill create --dag-id settlement",
             "--from-date 2026-08-09 --to-date 2026-11-06",
             "  --reprocess-behavior completed",
             "  --max-active-runs 8")},
         "beats": [
             {"say": "Then a bug in the fee code comes to light. It was live for 90 days.",
              "voice": "Then a bug in the fee code comes to light. It was live for ninety days.",
              "mark": ["rail"], "notes": [["top", "a fee bug: 90 days", "danger"]]},
             {"say": "The fix corrects tonight. The 90 past days still need a new run each.",
              "voice": "The fix corrects tonight. The ninety past days still need a new run each.",
              "mark": ["rail"]},
             {"say": "Here the coffee counter stops: it cannot make last month's orders again. A pipeline can, if the input of each day is still stored.",
              "voice": "Here the coffee counter stops: it cannot make the orders of last month again. A pipeline can, if the input of each day is still stored.",
              "mark": ["leo"], "notes": [["top", "input of each day kept", "plain"]]},
             {"say": "In the code, this is a backfill. Airflow 3 creates one run for each logical date in the range.",
              "voice": "In the code, this is a backfill. Airflow three creates one run for each logical date in the range.",
              "mark": ["leo"], "line": [0, 1], "move": [[L_A, "msg", 0], [L_B, "msg", 300]]},
             {"say": "Reprocess behavior completed reruns each day. Max active runs caps how many runs go at once.",
              "mark": ["leo"], "line": [2, 3]},
         ]},
        {"part": 4, "title": "Sixteen at a time finish a year in hours",
         "chips": ["`--max-active-runs 16`", "23 waves, 7.7 hours", "No cap: it competes with tonight"],
         "show": ALL + ["watch"], "set": dict(ONE, rail={"orders": SLIPS6}),
         "code": {"title": "Output of BackfillDemo", "lines": cut("run_BackfillDemo",
             "365 daily runs of 20 minutes:",
             "max active runs  1: done after 121.7 h;",
             "max active runs  4: done after  30.7 h;",
             "max active runs 16: done after   7.7 h;",
             "...or   0.3 h with run backwards")},
         "beats": [
             {"say": "The demo backfills a year: 365 daily runs of 20 minutes each.",
              "voice": "The demo backfills a year: three hundred sixty-five daily runs of twenty minutes each.",
              "mark": ["rail"], "line": [0]},
             {"say": "Make a guess: with 16 runs at a time, how many waves does it take?",
              "voice": "Make a guess: with sixteen runs at a time, how many waves does it take?",
              "mark": ["watch"]},
             {"say": "It took 23 waves, 7.7 hours.",
              "voice": "It took twenty-three waves, seven point seven hours.",
              "mark": ["watch"], "line": [3], "set": {"watch": {"value": .5}},
              "notes": [["right", "16 at once: 7.7 h", "mint"]]},
             {"say": "With 4 at a time, it took 30.7 hours. With 1 at a time, 121.7 hours.",
              "voice": "With four at a time, it took thirty point seven hours. With one at a time, one hundred twenty-one point seven hours.",
              "mark": ["watch"], "line": [1, 2], "set": {"watch": {"value": .5}},
              "notes": [["right", "16 at once: 7.7 h", "mint"]]},
             {"say": "Run backwards with 16 at a time, the newest week was ready after 0.3 hours.",
              "voice": "Run backwards with sixteen at a time, the newest week was ready after zero point three hours.",
              "mark": ["watch"], "line": [4], "set": {"watch": {"value": .5}}},
             {"say": "Keep the cap. The scheduler gives backfill tasks no lower priority, so with no cap they compete with tonight's jobs.",
              "voice": "Keep the cap. The scheduler gives backfill tasks no lower priority, so with no cap they compete with the jobs of tonight.",
              "mark": ["leo"], "set": {"watch": {"value": .5}}, "notes": [["top", "no cap: tonight waits", "danger"]]},
         ]},
        {"part": 4, "title": "Run twice, a backfill that appends doubles each day",
         "chips": ["Append 2.00, overwrite 1.00", "The tasks decide, not Leo", "An email per shop repeats"],
         "show": ALL, "set": dict(ONE, rail={"orders": SLIPS6}),
         "code": {"title": "PaymentTasks.kt and BackfillDemo output", "lines": cut("tasks run_BackfillDemo",
             "fun latestDailyTotal(ctx: RunContext) {",
             "val newest = ctx.warehouse",
             "  .partitions(\"staging\").last()",
             "",
             "backfill run twice, load = append",
             "  total is 2.00 times the source",
             "backfill run twice, load = overwrite",
             "  total is 1.00 times the source")},
         "beats": [
             {"say": "Leo cannot tell if a backfill is safe. The tasks decide.",
              "mark": ["leo"]},
             {"say": "The demo ran the full backfill twice, as the completed mode does after a partial failure. The load that appends gave 2.00 times the source.",
              "voice": "The demo ran the full backfill twice, as the completed mode does after a partial failure. The load that appends gave two point zero zero times the source.",
              "mark": ["tray"], "set": {"tray": {"cups": 2}}, "move": [[B_T, "write", 0]], "line": [4, 5],
              "notes": [["right", "append: 2.00 times", "danger"]]},
             {"say": "The load that overwrites stayed at 1.00.",
              "voice": "The load that overwrites stayed at one point zero zero.",
              "mark": ["tray"], "set": {"tray": {"cups": 1}}, "line": [6, 7], "notes": [["right", "overwrite: 1.00 times", "mint"]]},
             {"say": "A task that reads the latest partition copies today into each past day. The lab has one.",
              "mark": ["rail"], "line": [0, 1, 2], "notes": [["top", "latest partition: wrong past", "danger"]]},
             {"say": "A task with an outside effect, such as an email to each shop, repeats it for each day. Put it in its own task that records what it sent.",
              "mark": ["ben"]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["`./gradlew :sim:test`", "13 tests fail, then pass", "A load that you can retry"],
         "show": ALL, "set": ONE,
         "flat": {"code": {"title": "Terminal, in the labs folder", "lines": cut("text run_stubtest box1",
             "./gradlew :sim:test --tests 'sfz.batch.l13.*'",
             "13 tests completed, 13 failed",
             "",
             "Write Dag.topologicalOrder with Kahn's algorithm.",
             "Write DagRunner.run: each attempt adds the task minutes",
             "Write DagRunner.backfill: give each day to the slot",
             "Write overwriteDailyTotal. Run all tests",
             "",
             "./gradlew :sim:test --tests 'sfz.batch.l13.*'",
             "All 13 tests in DagRunnerTest and BackfillTest pass.",
             "",
             "./gradlew :sim:demo -Pmain=sfz.batch.l13.demo.RetryDemoKt",
             "+0.0% against the source, 0 wrong days")}},
         "beats": [
             {"say": "From the labs folder, run the tests of the lab with Gradle. On the test Mac, all 13 failed.",
              "voice": "From the labs folder, run the tests of the lab with Gradle. On the test Mac, all thirteen failed.",
              "line": [0, 1]},
             {"say": "Write the order of the DAG with Kahn's algorithm, then the runner with its retries.",
              "voice": "Write the order of the DAG with the algorithm of Kahn, then the runner with its retries.",
              "line": [3, 4]},
             {"say": "Write the backfill, and the load that overwrites the day. Run the tests again, until all 13 pass.",
              "voice": "Write the backfill, and the load that overwrites the day. Run the tests again, until all thirteen pass.",
              "line": [5, 6, 8, 9]},
             {"say": "Last, run `RetryDemo` with the demo task. The load that overwrites has zero wrong days.",
              "voice": "Last, run retry demo with the demo task. The load that overwrites has zero wrong days.",
              "line": [11, 12]},
         ]},
        {"part": 4, "title": "Next morning, each slip gives one latte",
         "chips": ["Read the day, replace the day", "Retries and backfills are safe", "`retries` on an `INSERT INTO`"],
         "show": ALL, "set": ONE,
         "code": {"title": "The same fix in a warehouse", "lines": cut("worked",
             "INSERT OVERWRITE TABLE daily_totals",
             "  PARTITION (day = '2026-11-06')",
             "SELECT sum(amount_cents) FROM staging",
             "  WHERE day = '2026-11-06';")},
         "beats": [
             {"say": "The next morning, the breakfast rush comes again. Leo calls the toast first, and then the sandwich.",
              "mark": ["leo"], "move": [[L_A, "msg", 0], [L_B, "msg", 900]]},
             {"say": "Ben is called away once more, and Leo calls the latte again. Ben replaces the cup at the slip number.",
              "mark": ["tray"], "move": [[B_T, "write", 0]], "line": [0, 1]},
             {"say": "Each slip gives one latte, and the accountants read the true total.",
              "mark": ["tray"], "line": [2, 3], "notes": [["top", "one slip, one latte", "mint"]]},
             {"say": "In your code, look for a task with retries that runs `INSERT INTO`, or reads `now()`.",
              "voice": "In your code, look for a task with retries that runs insert into, or reads now.",
              "mark": ["leo"], "notes": [["top", "retries on INSERT INTO?", "sand"]]},
             {"say": "Make that task read its own logical date and replace its own day. Then switch on retries.",
              "mark": ["rail"]},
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
        code = (st.get("code") or (st.get("flat") or {}).get("code") or {}).get("lines", [])
        lim = 60 if "flat" in st else 44
        for l in code:
            if len(l) > lim:
                bad.append(f"step {s + 1}: code line of {len(l)} chars: {l}")
        if len(code) > (14 if "flat" in st else 8):
            bad.append(f"step {s + 1}: {len(code)} code lines")
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if re.search(r"\d", t):
                bad.append(f"step {s + 1} beat {b + 1}: a digit in the voice")
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\b(would|could|might|should)\b|n't|—|–", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal, contraction or dash")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in {"thing", "things", "nothing", "morning", "string"}:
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
                elif k not in st.get("show", []) + bt.get("add", []):
                    bad.append(f"step {s + 1} beat {b + 1}: {k} is not shown")
            for i in bt.get("line", []):
                if i >= len(code):
                    bad.append(f"step {s + 1} beat {b + 1}: line {i} out of range")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/batch-13.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
