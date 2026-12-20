"""Lesson enc-05, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/enc05.py

The running example: one order of the bookshop, `order-42`: charge the card, reserve the book, wait 24 hours for the
courier, ship. Each number and each output in the text comes from a run on the test Mac (Apple M2 Max, JDK 25.0.5,
Temporal Java SDK 1.40.0 with its in-JVM test server, Kotlin 2.4.21) or from a source that the text names. See
brief/retrofit/enc-05.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, flow, compare, figure

lab = "labs/flow/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew -q :flow:demo -Pmain={main}"


def kt(path, main=None):
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


D = f"{lab}/demo/kotlin/sfz/enc/l05/demo"
CRASH, KILL, ATLEAST, REPLAY = (f"{D}/{n}.kt" for n in ("CrashBetweenStepsDemo", "KillWorkerDemo", "AtLeastOnceDemo", "ReplayDemo"))
WF_SOLUTION = f"{lab}/solution/kotlin/sfz/enc/l05/OrderWorkflowImpl.kt"
SAGAS = "https://www.cs.cornell.edu/andru/cs711/2002fa/reading/sagas.pdf"
T_RETRY = "https://docs.temporal.io/encyclopedia/retry-policies"
T_VERSION = "https://docs.temporal.io/develop/java/workflows/versioning"
T_KOTLIN = "https://github.com/temporalio/sdk-java/blob/master/temporal-kotlin/README.md"

OUT = {
 "crash": "10000 orders; at each of 6 points the process dies with probability 0.005\nrecovery                    charges charged, unshipped double charges\nnone                           9959                247              0\nrestart from top              10255                  0            247\nstatus column                 10051                  0             50\nstatus column and keys        10000                  0              0",
 "kill": "worker-1 killed while order-42 sleeps; it ran charge=1 reserve=1\nresult: SHIPPED\nworker-2 ran charge=0 reserve=0 ship=1\ncards charged: 1\n\nthe event history of order-42:\n  1  WORKFLOW_EXECUTION_STARTED\n  2  WORKFLOW_TASK_SCHEDULED\n  3  WORKFLOW_TASK_STARTED        on worker-1\n  4  WORKFLOW_TASK_COMPLETED\n  5  ACTIVITY_TASK_SCHEDULED      Charge\n  6  ACTIVITY_TASK_STARTED        attempt 1 on worker-1\n  7  ACTIVITY_TASK_COMPLETED\n  ...\n 17  TIMER_STARTED                fires in 24 h\n 18  TIMER_FIRED\n 19  WORKFLOW_TASK_SCHEDULED\n 20  WORKFLOW_TASK_STARTED        on worker-2\n 21  WORKFLOW_TASK_COMPLETED\n 22  ACTIVITY_TASK_SCHEDULED      Ship\n 23  ACTIVITY_TASK_STARTED        attempt 1 on worker-2\n 24  ACTIVITY_TASK_COMPLETED\n  ...\n 28  WORKFLOW_EXECUTION_COMPLETED",
 "atleast": "bank honours keys=false: SHIPPED, charge activity ran 2x, card charged 2x\n      5  ACTIVITY_TASK_SCHEDULED      Charge\n      6  ACTIVITY_TASK_STARTED        attempt 2 on worker-1\n      7  ACTIVITY_TASK_COMPLETED\nbank honours keys=true: SHIPPED, charge activity ran 2x, card charged 1x",
 "replay": "a version-1 history with 28 events\nOrderV2Naive: io.temporal.worker.NonDeterministicException: [TMPRL1100] Failure handling event 5 of type 'EVENT_TYPE_ACTIVITY_TASK_SCHEDULED' during replay. [TMPRL1100] Command COMMAND_TYPE_SCHEDULE_ACTIVITY_TASK doesn't match event EVENT_TYPE_ACTIVITY_TASK_SCHEDULED with EventId=5 on check activityType with an expected value 'name: \"CheckFraud\"' and an actual value 'name: \"Charge\"'.\nOrderV2: replays cleanly",
 "start": "first delivery started a run:  true\nsecond delivery started a run: false\nafter the run closed, a third:  false\ncards charged: 1",
}

# ------------------------------------------------------------------ part 1
S0 = """Write the progress of a multi-step job outside the process, and give each outside call a key. A process that dies between two calls forgets how far it got.

An order of the bookshop is three calls to three systems:

```kotlin
val chargeId = bank.charge(order)
val reservation = warehouse.reserve(order)
courier.ship(order, reservation)
```

A deploy restarts the program after the first line. The card is charged, and the book is not reserved. The only record of the progress was in memory, and memory is gone. One database transaction cannot hold the three calls, because they go to three systems, and the bank takes no part in your transactions.

To run the full order again from the top turns each crash after the charge into a second charge. The usual fix is a `status` column in `orders`: `NEW`, `CHARGED`, `RESERVED`, `SHIPPED`, each update in its own small transaction. A sweeper job finds orders that stopped halfway and continues each one from its status.

`CrashBetweenStepsDemo` runs 10,000 orders. At each of six points, before and after each effect, the process dies with probability 0.005. A fixed seed gives the same numbers in each run. On the test Mac:

1. No recovery: 247 orders charged and never shipped.
2. Restart from the top: each order shipped, and 247 cards charged two times.
3. Status column: 50 cards charged two times.
4. Status column and keys: 0 problems.

The 50 are the crashes after the bank charged and before the `UPDATE` of the status was saved. That gap stays open, because no transaction of your database can include the bank. Only an idempotency key on the charge, such as `order-42/charge`, closes it: the bank finds the repeat, as in the lesson on calling other services.

A status column with keys works, and many payment systems run that way. Each process then builds the same machinery again: a lock for the sweepers, retries with backoff, a time limit for each step, the keys. A rule such as "refund if the courier does not collect in three days" becomes one more status and one more query.

Next action: run the box, then set `CRASH_CHANCE` to `0.02` and see which numbers grow."""

HURT = [("No recovery", 247, "247", "stone"), ("Restart from top", 247, "247", "stone"),
        ("Status column", 50, "50", "stone"), ("Status column and keys", 0, "0", "mint")]
L0 = ("Bar chart of orders that went wrong in 10,000, by recovery: no recovery 247 charged and never shipped; restart "
      "from the top 247 charged two times; status column 50 charged two times; status column and keys 0.")
FIG0 = figure(
    "A status column still charges 50 cards two times, and a key on the charge makes it 0",
    "Orders of 10,000 that went wrong, by the way of recovery. The first bar is unshipped orders; the others are double charges.",
    bars(HURT, 260, L0, 2), bars(HURT, 260, L0, 2, wide=False),
    "`CrashBetweenStepsDemo` on the test Mac, seeded, the same in each run. Plain Kotlin, no workflow engine.")

# ------------------------------------------------------------------ part 2
S1 = """When a step fails for good, run a new step that cancels the steps before it. That is a saga: steps with compensating steps.

A crash is a step that did not finish. A refusal is different. The warehouse answers that the book is out of stock, and a retry does not change that. The card is already charged.

The money moved, and the customer can see it in a banking app. You cannot roll it back as a database rolls back a transaction. You can run a new action that cancels its effect: a refund.

Hector Garcia-Molina and Kenneth Salem described sagas in a paper of 1987. A saga is a long transaction written as a sequence of transactions. Each transaction has a compensating transaction. It undoes the actions in meaning, but it does not return the database to the old state. The system guarantees that the full saga completes, or that compensating transactions amend the part that ran.

For the order, a refund compensates the charge, and a release compensates the reservation:

1. If `reserve` fails, refund.
2. If `ship` fails, release the book, then refund.

Three points catch people out:

1. A compensation is a second action. The first one stays on the record: the statement shows a charge and a refund, and a sent email stays sent.
2. A saga has no isolation. Between the charge and the refund, the customer, the fraud check and the nightly report can see an order that is charged and not reserved.
3. A compensation must not fail for good. A refund that cannot go through becomes work for the support team. So retry compensations until they succeed, and give them keys too.

So put the step that is hardest to undo last. A release of a reservation is cheap, and nobody outside sees it. A refund is visible. A parcel in the van of a courier cannot be undone by a program, so `ship` goes last.

The hand-built version keeps the progress of a saga in the status column, with more statuses for each compensation. The next part moves that work into an engine.

Next action: list the steps of one process in your own system, and write the compensation of each step next to it."""

STEPS1 = [(("T1 Charge", "T1 Charge"), ("card charged", "the card is charged"), "mint"),
          (("T2 Reserve", "T2 Reserve"), ("out of stock", "fails for good: out of stock"), "acc"),
          (("C1 Refund", "C1 Refund"), ("a new action", "a new action, with a key"), "peach"),
          (("Order closed", "Order closed"), ("charge and refund", "the statement shows both"), "stone")]
L1 = ("Flow of a saga that fails: T1 charges the card, T2 reserve fails for good because the book is out of stock, "
      "C1 refunds the charge as a new action, and the order closes with a charge and a refund on the statement.")
FIG1 = figure(
    "A failed reserve does not undo the charge: a refund cancels its effect",
    "One order through a saga, from left to right, when the second step fails for good.",
    flow(L1, STEPS1), flow(L1, STEPS1, wide=False),
    "The pattern of Garcia-Molina and Salem (1987). The lab writes it with `ActivityFailure` around `reserve` and `ship`.")

# ------------------------------------------------------------------ part 3 (the video "durable-replay" sits here)
S2 = """Let an engine write each step of the workflow down, and replay the code against those notes after a crash. That is durable execution, and Temporal is one engine that does it.

Durable execution splits the program in two:

1. Activities do the work that touches the outside world: `charge`, `reserve`, `ship`. They are plain code, and they can fail and be retried.
2. The workflow is the code that decides what comes next: the `if`s, the loops, the waits and the compensations. It never touches the outside world.

A Temporal server keeps an event history for each run of a workflow. Entries are only added at the end. Workers are your programs: they run the workflow and activity code, and they ask the server for tasks.

When the workflow code reaches `charge`, the Temporal library does not call the bank. It sends the server a command, and the server adds `ACTIVITY_TASK_SCHEDULED` to the history. An activity worker calls the bank, and the server adds `ACTIVITY_TASK_COMPLETED` with the result. `Workflow.sleep(Duration.ofHours(24))` becomes `TIMER_STARTED`, and no thread waits for a day.

`KillWorkerDemo` runs this on the test server of the Temporal Java SDK 1.40.0, inside the JVM. It kills worker-1 while `order-42` sleeps.

On the test Mac, worker-1 ran `charge` one time and `reserve` one time. After the timer fired, worker-2 got the order. It had never seen it, so it replayed the workflow from the first line. At `charge`, the library found the completed event and returned the recorded result, with no call to the bank. The same occurred for `reserve` and the timer. At `ship`, there was no event, so the library scheduled it.

Worker-2 ran `charge` 0 times, `reserve` 0 times and `ship` 1 time, and 1 card was charged. The history had 28 events.

It is the notebook of the write-ahead log again. A database writes each change to its log and reads the log after a crash. Here the log holds the steps of a program.

A healthy worker rarely replays. It keeps recent workflows in memory, and the server sends the next task back to the same worker. The demo turns that sticky execution off, because the test server does not take a task back from a dead worker.

Next action: run the box, and find the event where worker-2 starts."""

SEQ2 = lambda wide: sequence(
    "Sequence of a replay after a crash: worker-1 runs charge and reserve, and the server records them. Worker-1 dies "
    "during the 24 hour timer. The timer fires, and the server gives the task with the history to worker-2. Worker-2 "
    "replays charge and reserve from the history with no call, and schedules ship.",
    [("Worker-1", "mint"), (("Temporal server", "Server"), "lilac"), ("Worker-2", "mint")],
    [("call", 0, 1, ("Charge, Reserve done", "Charge, Reserve")),
     ("note", 0, ("killed", "killed"), "stone"),
     ("note", 1, ("timer fires after 24 h", "timer fires"), "stone"),
     ("call", 1, 2, ("task and the 28-event history", "task, history")),
     ("note", 2, ("replay: no bank call", "replay"), "stone", ("charge and reserve from history", "from history")),
     ("call*", 2, 1, ("schedule Ship", "schedule Ship"))], wide=wide)
FIG2 = figure(
    "Worker-2 replays the finished steps from the history and does real work only at ship",
    "One order across a crash, from the top to the bottom.",
    SEQ2(True), SEQ2(False),
    "`KillWorkerDemo` on the test Mac (Temporal Java SDK 1.40.0, in-JVM test server). Worker-2 ran charge=0 reserve=0 ship=1.")

# ------------------------------------------------------------------ part 4
S3 = """Make each activity idempotent with a key from the workflow id. Activities run at least once, so a worker that charges and dies before it reports back gets a second attempt.

Go back to the moment between the answer of the bank and the event that records it. The activity worker charged the card and died before it reported. The server knows only that an attempt started and did not finish. After the timeout of the attempt, it schedules one more, and the card is charged again. No engine closes this gap. The change at the bank and the record of the engine are two writes in two systems.

The notebook picture breaks here. A worker who charged the card and wrote nothing leaves no trace, so the next worker charges again.

The Temporal documentation gives the default retry policy of an activity. It waits 1 second first, with a backoff coefficient of 2.0, at most 100 seconds, and no limit on attempts. Workflows do not retry by default. The documentation expects activities to run again after a failure.

The engine makes a stable key easy. The workflow id stays the same for the full run, so a key such as `"$workflowId/charge"` is the same on each retry and each replay. Pass it to the bank, and the bank turns the second attempt into a replay of the first.

`AtLeastOnceDemo` charges the bank and then throws on the first attempt, as if the worker died before it reported. On the test Mac, the charge activity ran 2 times in each case:

1. A bank that ignores keys charged the card 2 times.
2. A bank that honours keys charged it 1 time.

So "exactly once" in a workflow engine means that the progress of the workflow, its decisions and recorded results, is applied once. The outside call can still run two times. Read each exactly-once claim as at-least-once execution with duplicates removed by a key.

Never use `UUID.randomUUID()` for the key in workflow code. On replay it gives a different value, so the key changes. `Workflow.randomUUID()` takes its value from the history.

Next action: run the box, and compare the two lines of the charge count."""


def bank(keys):
    def draw(s, x, y):
        s.card(x + 40, y + 4, 240, 46, "attempt 1 charges, dies", "peach", sub="no report to the server")
        s.line(x + 160, y + 54, x + 160, y + 78, "ln", True)
        s.card(x + 40, y + 84, 240, 46, "attempt 2, same key", "sky",
               sub="the bank honours keys" if keys else "the bank ignores keys")
        s.line(x + 160, y + 134, x + 160, y + 158, "ln", True)
        if keys:
            s.card(x + 20, y + 164, 280, 46, "card charged 1 time", "mint", sub="the bank replays charge 1")
        else:
            s.card(x + 20, y + 164, 280, 46, "card charged 2 times", "acc", sub="the activity ran 2 times")
    return draw


L3 = ("Two versions of one charge that is retried. Attempt 1 charges and dies before it reports. Attempt 2 sends the "
      "same key. A bank that ignores keys charges the card a second time. A bank that honours keys replays the first "
      "charge, so the card is charged one time.")
V3 = [("A bank that ignores keys", bank(False)), ("A bank that honours keys", bank(True))]
FIG3 = figure(
    "The charge activity runs two times either way, and only the key keeps it to one charge",
    "The same retry, sent to two banks. A card is an attempt or a result.",
    compare(L3, 214, *V3), compare(L3, 214, *V3, wide=False),
    "`AtLeastOnceDemo` on the test Mac: \"charge activity ran 2x\" in both runs, \"card charged 2x\" and \"1x\".")

# ------------------------------------------------------------------ part 5
S4 = """Put each change of workflow code behind a version check, and replay saved histories against the new code before you deploy. Replay needs the same decisions in the same order, and a deploy changes the code under running orders.

Given the same history, the workflow code must send the same commands in the same order: it must be deterministic. So workflow code uses no `Random`, no `UUID.randomUUID()`, no system clock, no `Thread.sleep`, no threads of its own, no files and no network calls. The library has safe forms, such as `Workflow.randomUUID()`, `Workflow.currentTimeMillis()` and `Workflow.sleep(...)`. Each other effect goes into an activity.

The hard case is your own deploy. Version 1 of the order is charge, reserve, sleep, ship, and orders sleep in their 24-hour wait. Version 2 adds a fraud check before the charge. A version 1 order that wakes on a version 2 worker replays, and the first command of the new code is `CheckFraud`. The history says `Charge`.

`ReplayDemo` records a version 1 history of 28 events and replays it against two versions of the new code. On the test Mac, `OrderV2Naive` failed with `NonDeterministicException` at event 5: the expected value was `CheckFraud`, and the actual value was `Charge`. `OrderV2` replayed cleanly.

`OrderV2` keeps one path for each kind of history:

```kotlin
val version = Workflow.getVersion("fraud-check", Workflow.DEFAULT_VERSION, 1)
if (version >= 1 && !activities.checkFraud(orderId, amountCents)) return "REJECTED"
```

The Temporal documentation says that `getVersion` records a marker in the history on a new run, and each later call returns the same version. An old history has no marker, so it takes the old path. The other way is Worker Versioning: the documentation says that it can pin a workflow to the code that it started on, with no patch.

Even the compiler can break replay. The temporal-kotlin README says that Kotlin 2.4 compiles a method reference passed to `Async.function` or `Async.procedure` differently from Kotlin 2.2. SDK versions through 1.40 do not recognize the new form, and the order of commands can change. The labs build with Kotlin 2.4.21 on SDK 1.40.0, so their workflow code calls activities directly.

Each engine trusts the database that holds its histories. If that machine dies, the histories die with it, unless copies of the data live on other machines.

Next action: run the box, and find the event number in the error."""


def replayer(versioned):
    def draw(s, x, y):
        s.card(x + 40, y + 4, 240, 46, "a version 1 history", "lilac", sub="28 events, event 5 is Charge")
        s.line(x + 160, y + 54, x + 160, y + 78, "ln", True)
        s.card(x + 40, y + 84, 240, 46, "OrderV2" if versioned else "OrderV2Naive", "sky",
               sub="getVersion, then the old path" if versioned else "CheckFraud before Charge")
        s.line(x + 160, y + 134, x + 160, y + 158, "ln", True)
        if versioned:
            s.card(x + 20, y + 164, 280, 46, "replays cleanly", "mint", sub="the commands match the history")
        else:
            s.card(x + 20, y + 164, 280, 46, "NonDeterministicException", "acc", sub="event 5: CheckFraud is not Charge")
    return draw


L4 = ("Two versions of one replay. The same version 1 history of 28 events, with Charge at event 5, replays against "
      "OrderV2Naive, which sends CheckFraud first and fails with NonDeterministicException at event 5, and against "
      "OrderV2, which asks getVersion, takes the old path and replays cleanly.")
V4 = [("Fraud check added in place", replayer(False)), ("Fraud check behind getVersion", replayer(True))]
FIG4 = figure(
    "An old history replays on new code only when the new code takes the old path for it",
    "The same version 1 history, replayed against two versions of the new code.",
    compare(L4, 214, *V4), compare(L4, 214, *V4, wide=False),
    "`ReplayDemo` on the test Mac, with `WorkflowReplayer` of the Temporal Java SDK 1.40.0.")

# ------------------------------------------------------------------ the record
L = {
 "id": "enc-05",
 "format": 2,
 "title": "Durable execution: workflows that survive crashes",
 "minutes": 60,
 "goal": "Run a multi-step order that survives a crash, a refusal and a deploy, with no double charge.",
 "before": [
  {"id": "enc-04", "idea": "A retry is safe only with one idempotency key for each operation, which the server claims before the work."},
  {"id": "store-06", "idea": "A database writes each change to a log before it applies it, and replays the log after a crash."}
 ],
 "warmup": {
  "q": "A worker dies while an order waits 24 hours. Before that, the order charged the card and reserved the book. A second worker gets the order and runs the workflow code from the first line. How many times does it call the bank?",
  "options": ["One time, because it runs the code from the top", "Zero times", "Two times, one for each retry", "It does not run the code, it reads only the history"],
  "answer": 1,
  "why": "The library finds the completed `charge` event in the history and returns its result with no call. On the test Mac, `KillWorkerDemo` printed `worker-2 ran charge=0 reserve=0 ship=1`."
 },
 "sections": [
  {"h": "Three calls, and the program can die between any two", "body": S0, "figure": FIG0,
   "try": {"title": "Crash 10,000 orders four ways", "minutes": 4,
    "steps": ["Read `CrashBetweenStepsDemo.kt`: plain Kotlin, a seeded crash at one of six points.",
              "Write which ways of recovery leave double charges.",
              "Run the demo from the `labs` folder with the command of the box.",
              "Set `CRASH_CHANCE` to `0.02`, run it again, and see which numbers grow."],
    "code": kt(CRASH, "sfz.enc.l05.demo.CrashBetweenStepsDemoKt"),
    "expect": "```text\n" + OUT["crash"] + "\n```\n\nThe status column cut the double charges from 247 to 50. Only the keys made them 0."}},
  {"h": "When a step fails for good: sagas and compensating steps", "body": S1, "figure": FIG1,
   "refs": [{"title": "Garcia-Molina and Salem: Sagas (SIGMOD 1987)", "url": SAGAS, "kind": "read"}]},
  {"h": "Durable execution: write down each step, then replay the code", "body": S2, "figure": FIG2,
   "try": {"title": "Kill a worker in the middle of an order", "minutes": 4,
    "steps": ["Read `KillWorkerDemo.kt` and `DemoOrders.kt`. The Temporal test server runs inside the JVM.",
              "Write which worker charges the card, and which worker runs `ship`.",
              "Run the demo from the `labs` folder with the command of the box."],
    "code": kt(KILL, "sfz.enc.l05.demo.KillWorkerDemoKt"),
    "expect": "```text\n" + OUT["kill"] + "\n```\n\nEvents 8 to 16 and 25 to 27 are left out here. Worker-2 starts at event 20 and runs only `ship`."}},
  {"h": "Exactly once means written down once, so each step still needs a key", "body": S3, "figure": FIG3,
   "refs": [{"title": "Temporal documentation: Retry policies", "url": T_RETRY, "kind": "docs"}],
   "try": {"title": "A charge that runs two times", "minutes": 3,
    "steps": ["Read `AtLeastOnceDemo.kt`. The first charge attempt charges and then throws.",
              "Write how often the activity runs, and how often the card is charged, for the two banks.",
              "Run the demo from the `labs` folder with the command of the box."],
    "code": kt(ATLEAST, "sfz.enc.l05.demo.AtLeastOnceDemoKt"),
    "expect": "```text\n" + OUT["atleast"] + "\n```\n\nThe activity ran 2 times for each bank. The key kept the second bank at 1 charge."}},
  {"h": "Changing the code while orders are still running", "body": S4, "figure": FIG4,
   "refs": [{"title": "Temporal documentation: Versioning in the Java SDK", "url": T_VERSION, "kind": "docs"},
            {"title": "temporal-kotlin README (Kotlin 2.4 method references)", "url": T_KOTLIN, "kind": "docs"}],
   "try": {"title": "Replay a version 1 history against two version 2s", "minutes": 3,
    "steps": ["Read `ReplayDemo.kt` and the classes `OrderV1`, `OrderV2Naive` and `OrderV2` in `DemoOrders.kt`.",
              "Write which replay fails, and at which event.",
              "Run the demo from the `labs` folder with the command of the box."],
    "code": kt(REPLAY, "sfz.enc.l05.demo.ReplayDemoKt"),
    "expect": "```text\n" + OUT["replay"] + "\n```\n\nThe naive version failed at event 5, the first activity. The version behind `getVersion` replayed cleanly."}}
 ],
 "analogy": "Picture the notebook again, now at a shop with shifts. Each order has an instruction sheet and a notebook, and the first worker writes each finished step: \"charged the card, receipt ch_1\". The next worker reads the sheet from the top with the notebook open. It skips each step in the notebook and starts at the first step with no entry.\n\nThe sheet is the workflow code, the notebook is the event history, and each line is an event. The picture breaks between the work and the note. A worker who charged the card and wrote nothing leaves no trace, so the next worker charges again.",
 "in_your_world": "You meet this in each process with more than one outside call: checkout, onboarding, refunds, payouts. Find the `status` columns and their sweeper jobs, and count the gaps between an outside call and its status update. Check that each outside call of a workflow has a stable key. Replay saved histories in CI before each deploy of workflow code.",
 "mistake": "The usual mistake is to change the order of activities in workflow code and deploy it while old runs still wait. Each old run that wakes replays on the new code and fails with `NonDeterministicException`, as `OrderV2Naive` did at event 5. Put the change behind `Workflow.getVersion`, and replay saved histories against the new code before the deploy.",
 "worked": {
  "title": "Start one workflow for each Kafka event, also when the event comes two times",
  "steps": [
   {"say": "A small program reads \"order placed\" events from Kafka and starts an order workflow for each one. Kafka can deliver an event two times. The workflow id is your duplicate check, so build it from the order id, never from a random UUID.", "lang": "kotlin",
    "code": "val options = WorkflowOptions.newBuilder()\n    .setWorkflowId(\"order-$orderId\")   // the business key\n    .setTaskQueue(\"orders\")\n    .setWorkflowIdReusePolicy(WorkflowIdReusePolicy.WORKFLOW_ID_REUSE_POLICY_REJECT_DUPLICATE)\n    .build()"},
   {"say": "Start the run. While a run with that id is open, a second start throws `WorkflowExecutionAlreadyStarted`. That is the duplicate delivery, so mark the event as handled.", "lang": "kotlin",
    "code": "fun startOrderOnce(client: WorkflowClient, orderId: String, amountCents: Long): Boolean = try {\n    client.newUntypedWorkflowStub(\"OrderWorkflow\", options).start(orderId, amountCents)\n    true\n} catch (e: WorkflowExecutionAlreadyStarted) {\n    false   // an earlier delivery started it\n}"},
   {"say": "Run `StartOnceDemo`. With `REJECT_DUPLICATE`, a third delivery after the run closed also starts nothing, and 1 card is charged.", "lang": "text",
    "code": "$ ./gradlew -q :flow:demo -Pmain=sfz.enc.l05.demo.StartOnceDemoKt\n" + OUT["start"]}
  ]
 },
 "lab": {
  "title": "An order workflow that survives a dead worker and a deploy",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/enc/l05/OrderWorkflowImpl.kt", f"{lab}/main/kotlin/sfz/enc/l05/OrderApi.kt",
            f"{lab}/main/kotlin/sfz/enc/l05/OrderActivitiesImpl.kt", f"{lab}/main/kotlin/sfz/enc/l05/World.kt"],
  "run": "./gradlew :flow:test --tests 'sfz.enc.l05.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 10 failed. They use the Temporal test server in the JVM, with no Docker.",
   "Read `OrderApi.kt`, `OrderActivitiesImpl.kt` and `World.kt`. They are complete.",
   "In `OrderWorkflowImpl.kt`, write `process`: charge, reserve, `Workflow.sleep(PICKUP_WAIT)`, ship, each with a key from the workflow id.",
   "Add the compensations: catch `ActivityFailure` around `reserve` (refund) and around `ship` (release, then refund).",
   "Add the fraud check behind `Workflow.getVersion(FRAUD_CHECK_CHANGE, Workflow.DEFAULT_VERSION, 1)`, and run all 10 tests."
  ],
  "hints": [
   "An activity that fails for good reaches workflow code as `io.temporal.failure.ActivityFailure`. Catch that, not `ApplicationFailure`, which is its cause.",
   "Build keys as `\"$id/charge\"` with `val id = Workflow.getInfo().workflowId`. A `UUID.randomUUID()` in workflow code changes on replay.",
   "If the version 1 tests fail with `NonDeterministicException`, your old path does not send the same commands as `OrderWorkflowV1`, in the same order."
  ],
  "done_when": "All 10 tests in `OrderWorkflowTest` and `CrashAndUpgradeTest` pass."
 },
 "drill": {
  "title": "Write the order workflow from memory",
  "minutes": 4,
  "prompt": "Close the lab. Write `process(orderId, amountCents)`: the fraud check behind `getVersion`, charge, reserve, a 24-hour sleep, ship, with keys and compensations. Then check: does any line of your workflow call the outside world or use a random value?",
  "answer": kt(WF_SOLUTION)
 },
 "recap": [
  "A process that dies between outside calls forgets its progress, and a status column still leaves a gap, so each call needs a key.",
  "A saga cancels the effect of finished steps with new compensating steps, so the step that is hardest to undo goes last.",
  "An engine records each step in a history, and a new worker replays the code and works only from the first new step.",
  "Activities run at least once, so a key from the workflow id makes the outside call safe to repeat.",
  "Replay needs deterministic workflow code, so put each change behind `getVersion` and replay saved histories before a deploy."
 ],
 "quiz": [
  {"q": "An order process keeps a `status` column and a sweeper. Why can it still charge a card two times?",
   "options": ["The sweeper runs too often", "A crash can come after the bank charged and before the status update was saved", "The status column has no index", "The database rolls back the charge"],
   "answer": 1,
   "why": "The charge and the status update are two writes in two systems. In `CrashBetweenStepsDemo`, the status column left 50 double charges of 10,000. A key on the charge made it 0."},
  {"q": "The warehouse refuses `reserve` for good after the card was charged. What does a saga do?",
   "options": ["Retry `reserve` without end", "Roll back the charge so that it never occurred", "Run a refund, a new action that cancels the effect of the charge", "Mark the order as shipped"],
   "answer": 2,
   "why": "A finished charge cannot be undone as if it never occurred. A compensating step, the refund, cancels its effect, and the statement shows both."},
  {"q": "An activity charges the bank and the worker dies before it reports back. What does Temporal do?",
   "options": ["Nothing, because the charge is done", "It schedules a new attempt after the timeout", "It fails the workflow at once", "It reads the result from the bank"],
   "answer": 1,
   "why": "The server knows only that an attempt started. The default retry policy retries without a limit. In `AtLeastOnceDemo` the activity ran 2 times, and only the key kept the card at 1 charge."},
  {"q": "Version 2 of a workflow adds a fraud check before the charge, with no `getVersion`. A version 1 order wakes on a version 2 worker. What occurs?",
   "options": ["The order runs the fraud check and goes on", "Replay fails with `NonDeterministicException`", "Temporal skips the fraud check", "The order starts again from the top"],
   "answer": 1,
   "why": "The new code sends `CheckFraud` first, and the history has `Charge`. `ReplayDemo` printed `NonDeterministicException` at event 5 for `OrderV2Naive`."},
  {"q": "The lesson on calling other services sent one idempotency key with each attempt. Which key keeps a Temporal activity safe across retries and replays?",
   "options": ["`UUID.randomUUID()` in the workflow code", "The attempt number", "A key built from the workflow id, such as `order-42/charge`", "The current time in milliseconds"],
   "answer": 2,
   "why": "The workflow id stays the same for the full run, so the key is the same on each retry and each replay. A random UUID or a clock value changes on replay.",
   "from": "enc-04"}
 ],
 "terms": [
  {"term": "Saga", "plain": "A long process written as small transactions, each with a compensating step that cancels its effect."},
  {"term": "Compensating step", "plain": "A new action that cancels the effect of a finished step, such as a refund for a charge."},
  {"term": "Durable execution", "plain": "Running workflow code so that each step is recorded outside the process and the code can continue after a crash."},
  {"term": "Activity", "plain": "A step of a workflow that touches the outside world. It runs at least once."},
  {"term": "Event history", "plain": "The list of events of one workflow run that the server keeps. Entries are only added at the end."},
  {"term": "Replay", "plain": "Running the workflow code again against its history, so finished steps return their recorded results."},
  {"term": "Deterministic", "plain": "Code that sends the same commands in the same order for the same history."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"With Temporal we get exactly once, so the charge activity needs no idempotency key.\" Explain why that is wrong, and what you do.",
  "answer": "Temporal records the progress of the workflow once, but an activity can run two times: a worker can charge the card and die before it reports, and the server retries. In `AtLeastOnceDemo` the activity ran 2 times, and a bank that ignored keys charged 2 times. I pass a key built from the workflow id, such as `order-42/charge`, to the bank, so the second attempt replays the first charge."
 },
 "deeper": {
  "minutes": 10,
  "body": "The paper of Garcia-Molina and Salem also describes how to run sagas on a database with no support for them. It also shows how to split a long transaction.\n\nThe Temporal page on retry policies gives each field of a policy, also the errors that are not retried. The Temporal page on versioning describes Worker Versioning with deployment versions, as the other way to change code under running workflows.\n\nThe temporal-kotlin README gives a system property that keeps the old behaviour for workflows that started with Kotlin 2.4 on SDK 1.40 or earlier."
 },
 "sources": [
  {"title": "Garcia-Molina and Salem: Sagas (SIGMOD 1987)", "url": SAGAS},
  {"title": "Temporal documentation: Retry policies", "url": T_RETRY},
  {"title": "Temporal documentation: Versioning in the Java SDK", "url": T_VERSION},
  {"title": "temporal-kotlin README", "url": T_KOTLIN}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/enc05_stage.py)
from enc05_stage import STAGE
L["stage"] = STAGE
dest = ROOT / "content/lessons/enc-05.json"
dest.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(dest)
