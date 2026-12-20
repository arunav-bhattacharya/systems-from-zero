#!/usr/bin/env python3
"""The story video of enc-05, "Durable execution: workflows that survive crashes": writes content/story/enc-05.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/enc05_stage.py): the same shop with shifts,
the same people and the same objects, and it plays alone.

The plan:
- The place: your online bookshop works in shifts. Order 42 has an instruction sheet: charge, reserve, ship. The bank, the warehouse and the courier are outside the shop.
- The people: Mia works the first shift (worker-1). Ben takes the desk after her (worker-2). At most these two.
- The stake: the shift can end between two steps. Then the card is charged and the book never leaves, or the card is charged two times.
- Steps 1 to 4 (part 1): three calls to three systems; a deploy ends the shift after the charge; restart from the top charges 247 cards two times; a status column still charges 50; only a key on the charge closes the gap; the cost: each process builds the same machinery again.
- Steps 5 and 6 (part 2): the warehouse refuses (out of stock); a refusal is not a crash; a refund cancels the effect (a saga, 1987); three traps; ship goes last; the compensations in OrderWorkflowImpl.
- Steps 7 to 10 (part 3): the notebook is the event history; activities touch the world, the workflow decides; the server adds events at the end; a timer, and no thread waits; Mia is killed in the wait, Ben replays from the top and skips charge and reserve (0, 0, 1, one card, 28 events); a sequence diagram of record, kill, timer, replay; sticky execution.
- Steps 11 and 12 (part 4): the picture breaks: Mia charges and dies before she writes; the server retries (1 s, 2.0, 100 s, no limit); the activity ran 2 times, and only a key from the workflow id keeps the card at 1 charge; exactly once means written down once; no UUID.randomUUID().
- Steps 13 to 15 (part 5): workflow code must be deterministic; version 2 adds a fraud check, and an old order fails at event 5; getVersion keeps the old path; Worker Versioning; the Kotlin 2.4 trap; the history database.
- Step 16: how to do it on your own computer (the lab, 10 tests, the four demos).
- Step 17: the return.
- The first fix that fails: start again from the top (247 double charges), then a status column (still 50).
- The turn: write each finished step in the notebook, and replay the sheet against the notebook; each step keeps a key.
- The real thing: CrashBetweenStepsDemo, OrderWorkflowImpl of the lab, the history of KillWorkerDemo, AtLeastOnceDemo and ReplayDemo, in code panels and a sequence diagram.
- The cost or the limit: the gap between the work and the note stays (at least once); workflow code must be deterministic; a deploy can break old runs; the engine trusts its history database.
- The return: Ben ships order 42 on the old path of the new sheet. In your code, look for status columns and sweepers, for each outside call with no stable key, and for each change of workflow code with no version check.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from enc05_stage import STAGE, M_B, M_S, M_T, M_L, B_B, B_S, B_T, B_L   # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/flow/src"
LESSON = json.loads((ROOT / "content/lessons/enc-05.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "") + "\n" + (t.get("code", {}) or {}).get("run", "")


SRC = {
    "wf": (LAB / "solution/kotlin/sfz/enc/l05/OrderWorkflowImpl.kt").read_text(),
    "api": (LAB / "solution/kotlin/sfz/enc/l05/OrderApi.kt").read_text(),
    "orders": (LAB / "demo/kotlin/sfz/enc/l05/demo/DemoOrders.kt").read_text(),
    "box0": _try_text(0), "box2": _try_text(2), "box3": _try_text(3), "box4": _try_text(4),
    "text": ("\n".join(s["body"] for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake", "analogy"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    "note": (ROOT / "brief/retrofit/enc-05.md").read_text(),
    # the lesson says "from the labs folder"
    "task": "cd labs",
}


def _has(src, core):
    """core is in src; a "..." inside core leaves out a run of one source line, and the pieces keep their order."""
    if "..." not in core:
        return core in src
    parts = [p.strip() for p in core.split("...")]
    for line in src.splitlines():
        i = 0
        for p in parts:
            j = line.find(p, i)
            if j < 0:
                break
            i = j + len(p)
        else:
            return True
    return False


def cut(where, *lines):
    """A panel: each line, without its indent and without a "..." at either end, is in one of the sources `where`."""
    keys = where.split()
    for l in lines:
        core = l.strip()
        core = core[3:].strip() if core.startswith("...") else core
        core = core[:-3].strip() if core.endswith("...") else core
        if core and not any(_has(SRC.get(k, ""), core) for k in keys):
            raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


OUT = ["sheet", "bank", "shelf", "truck"]
MIA = ["mia"] + OUT
BEN = ["ben"] + OUT
V2 = {"title": "sheet v2", "rows": ["0 fraud", "1 charge", "2 reserve"]}

things = json.loads(json.dumps(STAGE["things"]))

SEQ_REPLAY = seq(["worker-1 (Mia)", "worker-2 (Ben)", "Server"], [
    {"from": "worker-1 (Mia)", "to": "Server", "label": "Charge: COMPLETED"},
    {"from": "worker-1 (Mia)", "to": "Server", "label": "Reserve: COMPLETED"},
    {"from": "worker-1 (Mia)", "to": "Server", "label": "TIMER_STARTED, 24 h"},
    {"from": "worker-1 (Mia)", "to": "worker-1 (Mia)", "label": "killed"},
    {"from": "Server", "to": "worker-2 (Ben)", "label": "TIMER_FIRED: a task", "kind": "async"},
    {"from": "worker-2 (Ben)", "to": "worker-2 (Ben)", "label": "replay: skip 2"},
    {"from": "worker-2 (Ben)", "to": "Server", "label": "schedule Ship"},
    {"from": "worker-2 (Ben)", "to": "Server", "label": "Ship: COMPLETED"},
], label="Replay: worker-1 records two steps and a timer and dies; worker-2 replays them and runs only ship")

STORY = {
    "slug": "enc-05", "lesson": "enc-05", "section": 0,
    "title": "A sheet, a notebook and a change of shift: durable execution",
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
        # ================= part 1: three calls, and the program can die between any two
        {"part": 0, "title": "One order needs three calls to three systems",
         "chips": ["Charge, reserve, ship", "Three outside systems", "Progress only in memory"],
         "show": MIA,
         "code": {"title": "The order, in plain Kotlin", "lines": cut("text",
             "val chargeId = bank.charge(order)",
             "val reservation = warehouse.reserve(order)",
             "courier.ship(order, reservation)")},
         "beats": [
             {"say": "Your online bookshop works in shifts. Mia works the first shift, and she has order 42 on her desk.",
              "voice": "Your online bookshop works in shifts. Mia works the first shift, and she has order forty-two on her desk.",
              "mark": ["mia"], "notes": [["top", "order 42", "sand"]]},
             {"say": "The instruction sheet of the order says: charge, reserve, ship.",
              "mark": ["sheet"]},
             {"say": "Each step goes to a different system outside the shop: the bank, the warehouse and the courier.",
              "mark": ["bank", "shelf", "truck"], "move": [[M_B, "req", 0], [M_S, "req", 500], [M_T, "req", 1000]]},
             {"say": "In the code, Mia is your program, and the sheet is three lines: a charge, a reservation and a shipment.",
              "mark": ["sheet"], "line": [0, 1, 2], "notes": [["top", "the sheet: the order code", "sand"]]},
             {"say": "Make a guess: what happens if the shift ends between two lines?",
              "voice": "Make a guess: what occurs if the shift ends between two lines?",
              "mark": ["mia"]},
         ]},
        {"part": 0, "title": "A deploy ends the shift after the charge",
         "chips": ["A restart after line 1", "Charged, not reserved", "No transaction holds the bank"],
         "show": MIA,
         "code": {"title": "The order, in plain Kotlin", "lines": cut("text",
             "val chargeId = bank.charge(order)",
             "val reservation = warehouse.reserve(order)",
             "courier.ship(order, reservation)")},
         "beats": [
             {"say": "Mia charges the card. Then a deploy restarts the program, and the shift ends.",
              "mark": ["bank"], "line": [0], "move": [[M_B, "req", 0]], "notes": [["top", "charged, not reserved", "danger"]]},
             {"say": "The only record of the progress was in memory, and memory is gone.",
              "mark": ["mia"], "dim": ["mia"], "line": [1]},
             {"say": "One database transaction cannot hold the three calls. The bank takes no part in your transactions.",
              "mark": ["bank"], "dim": ["mia"], "notes": [["top", "three systems, no shared transaction", "plain"]]},
             {"say": "So the card is charged, and the book is not reserved. How does the next shift continue?",
              "mark": ["shelf"], "dim": ["mia"]},
         ]},
        {"part": 0, "title": "Two first fixes still charge cards two times",
         "chips": ["`CrashBetweenStepsDemo`", "10,000 orders, six crash points", "Status column: 50 double charges"],
         "show": MIA,
         "code": {"title": "Output on the test Mac", "lines": cut("box0",
             "recovery           ...  double charges",
             "none               ...               0",
             "restart from top   ...             247",
             "status column      ...              50",
             "status column and keys ...          0")},
         "beats": [
             {"say": "A demo runs 10,000 orders. At six points, before and after each effect, the program can die.",
              "voice": "A demo runs ten thousand orders. At six points, before and after each effect, the program can die.",
              "mark": ["mia"], "line": [0], "notes": [["top", "10,000 orders, 6 crash points", "plain"]]},
             {"say": "With no recovery, 247 orders were charged and never shipped.",
              "voice": "With no recovery, two hundred forty-seven orders were charged and never shipped.",
              "mark": ["truck"], "line": [1]},
             {"say": "The first fix starts each order again from the top. Each order shipped, and 247 cards paid two times.",
              "voice": "The first fix starts each order again from the top. Each order shipped, and two hundred forty-seven cards paid two times.",
              "mark": ["bank"], "line": [2], "move": [[M_B, "req", 0], [M_B, "req", 600]], "notes": [["top", "restart: 247 double charges", "danger"]]},
             {"say": "The second fix is a status column: each step writes its status, and a sweeper job continues from it. How many double charges remain?",
              "mark": ["sheet"]},
             {"say": "The status column still charged 50 cards two times.",
              "voice": "The status column still charged fifty cards two times.",
              "mark": ["bank"], "line": [3], "notes": [["top", "status column: 50 double charges", "danger"]]},
         ]},
        {"part": 0, "title": "Only a key on the charge closes the gap",
         "chips": ["Key `order-42/charge`", "Status and keys: 0 problems", "Each process builds it again"],
         "show": MIA,
         "code": {"title": "CrashBetweenStepsDemo.kt", "lines": cut("box0",
             "\"charge\" -> {",
             "  val key = \"order-$n/charge\"",
             "  ... keysSeen.add(key)) ...",
             "}",
             "// died after it, before recording it",
             "status = i + 1 // UPDATE orders SET status")},
         "beats": [
             {"say": "The 50 are crashes after the bank charged, and before the status update was saved.",
              "voice": "The fifty are crashes after the bank charged, and before the status update was saved.",
              "mark": ["bank"], "line": [4, 5]},
             {"say": "No transaction of your database can include the bank, so that gap stays open.",
              "mark": ["bank"], "line": [4]},
             {"say": "Only an idempotency key on the charge closes it: a name for the request, such as `order-42/charge`.",
              "voice": "Only an idempotency key on the charge closes it: a name for the request, such as order forty-two slash charge.",
              "mark": ["bank"], "line": [0, 1, 2], "notes": [["top", "key: order-42/charge", "mint"]]},
             {"say": "The bank finds the repeat and charges one time. With the status column and keys, there were 0 problems.",
              "voice": "The bank finds the repeat and charges one time. With the status column and keys, there were zero problems.",
              "mark": ["bank"], "line": [2]},
             {"say": "But each process builds the same machinery again: a lock for the sweepers, retries, time limits and keys.",
              "mark": ["sheet"], "notes": [["top", "the same machinery, again", "danger"]]},
         ]},
        # ================= part 2: sagas and compensating steps
        {"part": 1, "title": "The book is out of stock, so Mia refunds",
         "chips": ["`reserve` fails for good", "A refund cancels the charge", "The charge cannot roll back"],
         "show": MIA,
         "beats": [
             {"say": "A new order. Mia charges the card, and then the warehouse says that the book is out of stock.",
              "mark": ["shelf"], "set": {"shelf": {"boxes": 0}}, "move": [[M_B, "req", 0], [M_S, "req", 600]],
              "notes": [["top", "out of stock", "danger"]]},
             {"say": "A crash is a step that did not finish. A refusal is different, because a retry does not change the answer.",
              "mark": ["shelf"], "set": {"shelf": {"boxes": 0}}},
             {"say": "The money moved, and the customer sees it in a banking app. Mia cannot roll it back as a database does.",
              "voice": "The money moved, and the customer sees it in the app of the bank. Mia cannot roll it back as a database does.",
              "mark": ["bank"], "set": {"shelf": {"boxes": 0}}},
             {"say": "So she runs a new step that cancels the effect: a refund. This new step is a compensation.",
              "mark": ["bank"], "set": {"shelf": {"boxes": 0}}, "move": [[M_B, "req", 0]],
              "notes": [["top", "reserve fails: refund", "mint"]]},
             {"say": "A paper of 1987 named this a saga. A saga is a sequence of local transactions, each with a compensation.",
              "voice": "A paper of nineteen eighty-seven named this a saga. A saga is a sequence of local transactions, each with a compensation.",
              "mark": ["sheet"], "set": {"shelf": {"boxes": 0}}, "notes": [["top", "a saga: steps and compensations", "sand"]]},
         ]},
        {"part": 1, "title": "A refund is a second action: ship goes last",
         "chips": ["Refund, then release and refund", "The first action stays on record", "No isolation between steps"],
         "show": MIA,
         "code": {"title": "OrderWorkflowImpl.kt", "lines": cut("wf",
             "} catch (e: ActivityFailure) {",
             "  activities.refund(\"$id/refund\", chargeId)",
             "  return \"REFUNDED\"",
             "}",
             "} catch (e: ActivityFailure) {",
             "  activities.release(\"$id/release\", ...",
             "  activities.refund(\"$id/refund\", chargeId)",
             "  return \"CANCELLED\"")},
         "beats": [
             {"say": "In the lab code, a failed reserve leads to a refund. A failed ship leads to a release of the book, then a refund.",
              "mark": ["sheet"], "line": [0, 1, 2, 4, 5, 6, 7]},
             {"say": "Three traps come with it. First, a compensation is a second action: the statement shows a charge and a refund.",
              "mark": ["bank"], "line": [1], "notes": [["top", "a charge and a refund", "plain"]]},
             {"say": "Second, a saga has no isolation. Between the charge and the refund, a fraud check sees a charged order with no book.",
              "mark": ["bank"], "set": {"shelf": {"boxes": 0}}, "notes": [["top", "no isolation", "danger"]]},
             {"say": "Third, a compensation must not fail for good. So retry the refund until it succeeds, and give it a key too.",
              "mark": ["bank"], "line": [6]},
             {"say": "Last, the step that is hardest to undo goes at the end. No program brings back a parcel from the van of a courier.",
              "mark": ["truck"], "notes": [["top", "ship goes last", "mint"]]},
         ]},
        # ================= part 3: durable execution and replay
        {"part": 2, "title": "Mia writes each finished step in a notebook",
         "chips": ["Activities and a workflow", "The notebook is the event history", "Memory dies with the worker"],
         "show": MIA + ["book"],
         "code": {"title": "OrderWorkflowImpl.kt", "lines": cut("wf",
             "// a stub, not the activities themselves:",
             "...each call becomes a ScheduleActivityTask",
             "val chargeId = activities.charge(...",
             "  activities.reserve(\"$id/reserve\", ...",
             "Workflow.sleep(PICKUP_WAIT)",
             "  activities.ship(\"$id/ship\", ...")},
         "beats": [
             {"say": "Now the shop changes the rule. Each order gets a notebook, and Mia writes each finished step in it.",
              "mark": ["book"], "set": {"book": {"rows": 2}}, "move": [[M_B, "req", 0], [M_L, "write", 700]],
              "notes": [["top", "charged the card: ch_1", "sand"]]},
             {"say": "An engine does this for your code, and Temporal is one engine. This is durable execution.",
              "mark": ["book"], "set": {"book": {"rows": 2}}, "notes": [["top", "durable execution", "sand"]]},
             {"say": "It splits the program in two. Activities do the work outside: charge, reserve, ship.",
              "mark": ["bank", "shelf", "truck"], "set": {"book": {"rows": 2}}, "line": [2, 3, 5]},
             {"say": "The workflow decides what comes next, and it never touches the outside world. A workflow call only asks for an activity.",
              "mark": ["sheet"], "set": {"book": {"rows": 2}}, "line": [0, 1]},
             {"say": "In the code, the sheet is the workflow code. The notebook is the event history, and each line is one event.",
              "mark": ["book"], "set": {"book": {"rows": 2}}, "notes": [["top", "notebook: the event history", "sand"]]},
         ]},
        {"part": 2, "title": "The server adds each event at the end",
         "chips": ["`ACTIVITY_TASK_SCHEDULED`", "A timer, and no waiting thread", "Work with no event leaves no trace"],
         "show": MIA + ["book", "clock"],
         "code": {"title": "History of order-42", "lines": cut("box2",
             "  5  ACTIVITY_TASK_SCHEDULED      Charge",
             "  6  ACTIVITY_TASK_STARTED ...",
             "  7  ACTIVITY_TASK_COMPLETED",
             " 17  TIMER_STARTED ...fires in 24 h",
             " 18  TIMER_FIRED")},
         "beats": [
             {"say": "A Temporal server keeps the history of each run. It only adds entries at the end.",
              "mark": ["book"], "set": {"book": {"rows": 2}}},
             {"say": "Workers are your programs, and Mia is one worker. A worker asks the server for tasks.",
              "mark": ["mia"], "set": {"book": {"rows": 2}}},
             {"say": "At the charge, the library does not call the bank. The server writes activity task scheduled.",
              "mark": ["book"], "set": {"book": {"rows": 3}}, "line": [0], "move": [[M_L, "write", 0]]},
             {"say": "Then a worker calls the bank, and the server writes activity task completed, with the result.",
              "mark": ["bank"], "set": {"book": {"rows": 4}}, "line": [1, 2], "move": [[M_B, "req", 0], [M_L, "write", 800]]},
             {"say": "The courier comes once a day, so the order sleeps 24 hours. The wait is a timer event, and no thread waits.",
              "voice": "The courier comes once a day, so the order sleeps twenty-four hours. The wait is a timer event, and no thread waits.",
              "mark": ["clock"], "set": {"book": {"rows": 5}}, "line": [3, 4], "notes": [["top", "a timer, no thread", "mint"]]},
         ]},
        {"part": 2, "title": "Ben reads the notebook and skips each finished step",
         "chips": ["`KillWorkerDemo`", "Charge 0, reserve 0, ship 1", "Only the notebook knows the progress"],
         "show": MIA + ["book", "clock"],
         "code": {"title": "Output of KillWorkerDemo", "lines": cut("box2",
             "worker-1 killed while order-42 sleeps;",
             "  it ran charge=1 reserve=1",
             "result: SHIPPED",
             "worker-2 ran charge=0 reserve=0 ship=1",
             "cards charged: 1",
             " 20  WORKFLOW_TASK_STARTED ...on worker-2",
             " 28  WORKFLOW_EXECUTION_COMPLETED")},
         "beats": [
             {"say": "In the wait, the worker of Mia is killed. She charged one time and reserved one time.",
              "mark": ["mia"], "set": {"book": {"rows": 5}}, "dim": ["mia"], "line": [0, 1],
              "notes": [["top", "worker-1 killed", "danger"]]},
             {"say": "The timer fires, and Ben takes the desk. He never saw order 42.",
              "voice": "The timer fires, and Ben takes the desk. He never saw order forty-two.",
              "mark": ["ben"], "remove": ["mia"], "add": ["ben"], "set": {"book": {"rows": 5}, "clock": {"ringing": True}},
              "line": [5]},
             {"say": "Ben reads the sheet from the top, with the notebook open. At the charge, the notebook has the result, so he skips the bank.",
              "mark": ["book"], "set": {"book": {"rows": 5}}, "move": [[B_L, "write", 0, "back"]],
              "notes": [["top", "charge: in the notebook", "mint"]]},
             {"say": "The same occurs for reserve and for the timer. At ship, there is no entry, so Ben does real work.",
              "mark": ["truck"], "set": {"book": {"rows": 6}, "truck": {"fill": 1}}, "line": [3],
              "move": [[B_T, "req", 0], [B_L, "write", 900]]},
             {"say": "Worker-2 ran charge zero times, reserve zero times and ship one time. One card was charged, and the history had 28 events.",
              "voice": "Worker two ran charge zero times, reserve zero times and ship one time. One card was charged, and the history had twenty-eight events.",
              "mark": ["bank"], "set": {"book": {"rows": 6}, "truck": {"fill": 1}}, "line": [3, 4, 6],
              "notes": [["top", "1 card, 28 events", "mint"]]},
         ]},
        {"part": 2, "title": "Replay is the notebook of the database again",
         "chips": ["Record, die, replay", "Worker-2 starts at event 20", "A dead worker loses its memory"],
         "flat": {"svg": SEQ_REPLAY},
         "beats": [
             {"say": "Here is the order of events. Worker-1 is Mia: it completes the charge and the reservation.",
              "voice": "Here is the order of events. Worker one is Mia: it completes the charge and the reservation.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "It starts the timer of 24 hours, and then it is killed.",
              "voice": "It starts the timer of twenty-four hours, and then it is killed.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "The timer fires, and the server gives the next task to worker-2, at event 20.",
              "voice": "The timer fires, and the server gives the next task to worker two, at event twenty.",
              "n": 5, "hi": ["m4"]},
             {"say": "Worker-2 replays the code. The library returns the recorded results of two steps, with no call outside.",
              "voice": "Worker two replays the code. The library returns the recorded results of two steps, with no call outside.",
              "n": 6, "hi": ["m5"]},
             {"say": "Only ship is new, so it goes to the server. It is the write-ahead log again: a database replays its log after a crash.",
              "n": 8, "hi": ["m6", "m7"]},
             {"say": "A healthy worker rarely replays. It keeps recent workflows in memory, and the server sends the next task back to it.",
              "n": 8},
         ]},
        # ================= part 4: at least once
        {"part": 3, "title": "Mia charges and dies before she writes the line",
         "chips": ["Activities run at least once", "The bank and the history: two writes", "Retry after 1 s, no limit"],
         "show": MIA + ["book", "clock"],
         "code": {"title": "Output of AtLeastOnceDemo", "lines": cut("box3",
             "bank honours keys=false: SHIPPED,",
             "  charge activity ran 2x, card charged 2x",
             "      5  ACTIVITY_TASK_SCHEDULED      Charge",
             "      6  ACTIVITY_TASK_STARTED ...",
             "  ...attempt 2 on worker-1",
             "      7  ACTIVITY_TASK_COMPLETED")},
         "beats": [
             {"say": "Here the picture breaks. On a new order, Mia charges the card and dies before she writes the line.",
              "mark": ["bank"], "set": {"book": {"rows": 2}}, "move": [[M_B, "req", 0]], "notes": [["top", "charged, no line", "danger"]]},
             {"say": "The notebook shows no trace. The server knows only that an attempt started and did not finish.",
              "mark": ["book"], "dim": ["mia"], "set": {"book": {"rows": 2}}},
             {"say": "After the timeout, it schedules one more attempt, and the card is charged again.",
              "mark": ["bank"], "set": {"book": {"rows": 3}}, "line": [2, 3, 4], "move": [[M_B, "req", 0]]},
             {"say": "Temporal retries an activity first after 1 second, with a backoff of 2.0. The wait grows to 100 seconds, and attempts have no limit.",
              "voice": "Temporal retries an activity first after one second, with a backoff of two. The wait grows to one hundred seconds, and attempts have no limit.",
              "mark": ["clock"], "set": {"book": {"rows": 3}}, "notes": [["top", "first retry after 1 s", "plain"]]},
             {"say": "No engine closes this gap. The charge at the bank and the line in the history are two writes in two systems.",
              "mark": ["bank"], "set": {"book": {"rows": 3}}, "line": [0, 1], "notes": [["top", "activity ran 2 times", "danger"]]},
         ]},
        {"part": 3, "title": "A key from the workflow id keeps one charge",
         "chips": ["Key `\"$id/charge\"`", "Ran 2 times, charged 1 time", "Never `UUID.randomUUID()`"],
         "show": MIA + ["book", "clock"],
         "code": {"title": "OrderWorkflowImpl.kt", "lines": cut("wf box3",
             "val id = Workflow.getInfo().workflowId",
             "val chargeId = activities.charge(",
             "  \"$id/charge\", ...)",
             "bank honours keys=true: SHIPPED,",
             "  charge activity ran 2x, card charged 1x")},
         "beats": [
             {"say": "The fix is a key again. The workflow id stays the same for the full run, on each retry and each replay.",
              "mark": ["sheet"], "set": {"book": {"rows": 3}}, "line": [0]},
             {"say": "So the key is the workflow id and the step name. Mia sends it to the bank with the charge.",
              "mark": ["mia"], "set": {"book": {"rows": 3}}, "line": [1, 2], "move": [[M_B, "req", 0]],
              "notes": [["top", "key: \"$id/charge\"", "mint"]]},
             {"say": "The charge activity ran 2 times with each bank. A bank with no key check charged 2 times, and a bank that honours keys charged 1 time.",
              "voice": "The charge activity ran two times with each bank. A bank with no key check charged two times, and a bank that honours keys charged one time.",
              "mark": ["bank"], "set": {"book": {"rows": 3}}, "line": [3, 4]},
             {"say": "So exactly once in an engine means that the progress is written once. The outside call can still run two times.",
              "mark": ["book"], "set": {"book": {"rows": 3}}, "notes": [["top", "exactly once: written once", "sand"]]},
             {"say": "Never build the key with `UUID.randomUUID()` in workflow code. On replay it gives a new value, and the key changes.",
              "voice": "Never build the key with a random U U I D in workflow code. On replay it gives a new value, and the key changes.",
              "mark": ["sheet"], "set": {"book": {"rows": 3}}, "notes": [["top", "no random key", "danger"]]},
         ]},
        # ================= part 5: changing the code while orders still run
        {"part": 4, "title": "Workflow code must make the same choices on replay",
         "chips": ["Same history, same commands", "No clock, no `Random`", "A deploy changes the sheet"],
         "show": BEN + ["book", "clock"],
         "code": {"title": "Safe forms of the library", "lines": cut("text wf",
             "Workflow.randomUUID()",
             "Workflow.currentTimeMillis()",
             "Workflow.sleep(PICKUP_WAIT)")},
         "beats": [
             {"say": "Replay works only if the sheet gives the same commands in the same order. Workflow code must be deterministic.",
              "mark": ["sheet"], "set": {"book": {"rows": 5}}},
             {"say": "So workflow code uses no random values and no system clock. It has no threads, no files and no network calls.",
              "mark": ["sheet"], "set": {"book": {"rows": 5}}, "notes": [["top", "no clock, no random", "danger"]]},
             {"say": "The library has safe forms, which take their values from the history. Each other effect goes into an activity.",
              "mark": ["book"], "set": {"book": {"rows": 5}}, "line": [0, 1, 2]},
             {"say": "Your own deploy is the hard case. It changes the sheet while orders still sleep.",
              "mark": ["clock"], "set": {"book": {"rows": 5}}},
         ]},
        {"part": 4, "title": "A new first step breaks each sleeping order",
         "chips": ["Version 2 adds a fraud check", "`ReplayDemo`, 28 events", "Fails at event 5"],
         "show": BEN + ["book", "clock"], "set": {"sheet": V2, "book": {"rows": 5}},
         "code": {"title": "Output of ReplayDemo", "lines": cut("box4",
             "a version-1 history with 28 events",
             "OrderV2Naive: ...NonDeterministicException",
             "...Failure handling event 5 of type",
             "...expected value 'name: \"CheckFraud\"'",
             "...actual value 'name: \"Charge\"'",
             "OrderV2: replays cleanly")},
         "beats": [
             {"say": "Order 42 still sleeps. Meanwhile, version 2 of the sheet adds a fraud check before the charge.",
              "voice": "Order forty-two still sleeps. Meanwhile, version two of the sheet adds a fraud check before the charge.",
              "mark": ["sheet"], "notes": [["top", "sheet v2: fraud check first", "plain"]]},
             {"say": "The order wakes, and Ben replays it on the new sheet. Make a guess: what does the notebook say at the first step?",
              "mark": ["book"], "set": {"clock": {"ringing": True}}, "move": [[B_L, "write", 0, "back"]]},
             {"say": "The new sheet asks for a fraud check, and the notebook says charge.",
              "mark": ["book"], "line": [3, 4], "set": {"sheet": V2}},
             {"say": "A demo replayed a history of 28 events. The naive version failed at event 5 with a non-determinism error.",
              "voice": "A demo replayed a history of twenty-eight events. The naive version failed at event five with a non-determinism error.",
              "mark": ["ben"], "line": [0, 1, 2], "set": {"sheet": V2},
              "notes": [["top", "event 5: CheckFraud, not Charge", "danger"]]},
         ]},
        {"part": 4, "title": "getVersion keeps the old path for an old notebook",
         "chips": ["`Workflow.getVersion`", "A marker in the history", "The history database must survive"],
         "show": BEN + ["book", "clock"], "set": {"sheet": V2, "book": {"rows": 5}},
         "code": {"title": "OrderWorkflowImpl.kt", "lines": cut("wf",
             "val version = Workflow.getVersion(",
             "  FRAUD_CHECK_CHANGE,",
             "  Workflow.DEFAULT_VERSION, 1)",
             "if (version >= 1 &&",
             "  !activities.checkFraud(orderId, ...",
             "  return \"REJECTED\"")},
         "beats": [
             {"say": "The fix puts the change behind a version check, `Workflow.getVersion`.",
              "voice": "The fix puts the change behind a version check: workflow dot get version.",
              "mark": ["sheet"], "line": [0, 1, 2]},
             {"say": "On a new run, it writes a marker in the history. An old notebook has no marker, so it takes the old path.",
              "mark": ["book"], "line": [3, 4, 5], "set": {"sheet": V2}, "notes": [["top", "no marker: the old path", "mint"]]},
             {"say": "The version behind the check replayed cleanly. Temporal also has worker versions, which pin each run to the code that it started on.",
              "mark": ["sheet"], "set": {"sheet": V2}},
             {"say": "Even the compiler can break replay. Kotlin 2.4 compiles some method references in a new form, so the labs call activities directly.",
              "voice": "Even the compiler can break replay. Kotlin two point four compiles some method references in a new form, so the labs call activities directly.",
              "mark": ["sheet"], "set": {"sheet": V2}},
             {"say": "And the engine trusts the database of its histories. If that machine dies with no copies, the notebooks die too.",
              "mark": ["book"], "set": {"sheet": V2}, "notes": [["top", "keep copies of the history", "danger"]]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Gradle and the JDK", "10 tests fail, then pass", "Old histories need the old path"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box0 box2 box3 box4 note",
             "cd labs",
             "./gradlew :flow:test --tests 'sfz.enc.l05.*'",
             "10 completed, 10 failed",
             "labs/flow/src/main/kotlin/sfz/enc/l05/OrderWorkflowImpl.kt",
             "Workflow.getVersion(FRAUD_CHECK_CHANGE, ...)",
             "./gradlew :flow:test --tests 'sfz.enc.l05.*'",
             "./gradlew -q :flow:demo -Pmain=...KillWorkerDemoKt",
             "worker-2 ran charge=0 reserve=0 ship=1",
             "./gradlew -q :flow:demo -Pmain=...ReplayDemoKt",
             "OrderV2: replays cleanly")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the tests of the lab with Gradle.",
              "voice": "Now do it on your own computer. From the labs folder, run the tests of the lab with Gradle.",
              "line": [0, 1]},
             {"say": "They use the Temporal test server inside the Java process, with no Docker. On the test Mac, all 10 failed at first.",
              "voice": "They use the Temporal test server inside the Java process, with no Docker. On the test Mac, all ten failed at first.",
              "line": [2]},
             {"say": "In `OrderWorkflowImpl.kt`, write the steps with keys and the compensations. Then add the fraud check behind `getVersion`.",
              "voice": "In order workflow impl dot K T, write the steps with keys and the compensations. Then add the fraud check behind get version.",
              "line": [3, 4]},
             {"say": "Run the tests again. With the reference answer, all 10 tests passed.",
              "voice": "Run the tests again. With the reference answer, all ten tests passed.",
              "line": [5]},
             {"say": "Then run the demos. Kill a worker, and replay an old history against the new code.",
              "line": [6, 7, 8, 9]},
         ]},
        {"part": 4, "title": "Back at the shop, order 42 ships",
         "chips": ["Notebook, keys, version checks", "Look for status columns", "A change with no version check"],
         "show": BEN + ["book", "clock"], "set": {"sheet": V2, "book": {"rows": 5}},
         "beats": [
             {"say": "Back at the shop, Ben replays order 42 on the old path of the new sheet. He ships it, and the parcel leaves.",
              "voice": "Back at the shop, Ben replays order forty-two on the old path of the new sheet. He ships it, and the parcel leaves.",
              "mark": ["truck"], "set": {"book": {"rows": 6}, "truck": {"fill": 1}}, "move": [[B_T, "req", 0], [B_L, "write", 900]],
              "notes": [["top", "order 42 shipped, 1 charge", "mint"]]},
             {"say": "The shift changed, the code changed, and the card was charged one time.",
              "mark": ["bank"], "set": {"book": {"rows": 6}, "truck": {"fill": 1}}},
             {"say": "In your code, look for status columns and their sweeper jobs. Count the gaps between an outside call and its status update.",
              "mark": ["sheet"], "set": {"book": {"rows": 6}, "truck": {"fill": 1}}, "notes": [["top", "find the gaps", "sand"]]},
             {"say": "Look for each outside call with no stable key. Then look for each change of workflow code with no version check.",
              "mark": ["bank"], "set": {"book": {"rows": 6}, "truck": {"fill": 1}}, "notes": [["top", "a stable key per call", "mint"]]},
             {"say": "Before each deploy of workflow code, replay saved histories in C I. Which change in your workflows has no version check?",
              "mark": ["book"], "set": {"book": {"rows": 6}, "truck": {"fill": 1}}, "notes": [["top", "which change has no check?", "sand"]]},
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
                if w.lower() not in {"morning", "nothing", "thing", "string", "pending", "setting", "blocking"}:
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
    out = ROOT / "content/story/enc-05.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
