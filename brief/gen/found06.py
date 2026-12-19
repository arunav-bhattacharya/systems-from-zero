"""Lesson found-06, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/found06.py

Not a concept lesson (content/concept.json "other"): the same format 2 text, and no story video. The running example:
the payments app with an SLO of 99.9% of payment requests over 30 days, and its nightly payout job. Each number comes
from a run on the test Mac (Apple M2 Max: BurnRateDemo and the lab tests, in virtual time) or from a source that the
text names. The runs and the sources are listed in brief/retrofit/found-06.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, flow, compare, figure

lab = "labs/sim/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :sim:demo -Pmain={main} --console=plain -q"


def kt(path, main=None):
    """A Kotlin file of the lab, read from disk. main: the class to run with the demo task."""
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


BURN_DEMO = f"{lab}/demo/kotlin/sfz/found/l06/demo/BurnRateDemo.kt"
WORKBOOK = "https://sre.google/workbook/alerting-on-slos/"
S3_2017 = "https://aws.amazon.com/message/41926/"
GCP_2025 = "https://status.cloud.google.com/incidents/ow5i3PPK96RduMcb1SsW"
DHH = "https://world.hey.com/dhh/it-s-five-grand-a-day-to-miss-our-s3-exit-b8293563"
MOVE = "https://dev.37signals.com/moving-mountains-of-data-off-s3/"
LUU = "https://danluu.com/essential-complexity/"

# ------------------------------------------------------------------ part 1
S0 = """Build each guardrail into the tool, because a warning in a document does not stop a typo. Most of the cost of a system comes after its launch, when people run it.

The nightly payout job can take three months to write and then run each night for years. In those years, people fix its bugs, find out why it was slow, move it to new machines and add new ways to pay. A system that is easy to run keeps that cost low. Such a system has operability.

A system helps the person on call when it:

1. Reports metrics, logs and traces, so the person can see what it does.
2. Depends on no single machine, so one machine can go down for repair.
3. Has safe default settings. A program that waits forever for a database connection is a problem at night.
4. Fixes common problems alone, and lets a person take control.

The tools of the operators count too. On 28 February 2017, an engineer of the AWS S3 team ran a command to remove a small number of servers. One input was wrong, and the command removed many more servers. The index and placement subsystems of S3 in US-EAST-1 had to restart. AWS reports that the command ran at 9:37 AM PST, and S3 was back to normal at 1:54 PM.

AWS changed the tool, not the procedure. The tool now removes capacity more slowly. It also refuses to take a subsystem below its minimum required capacity.

The procedure for one alarm is a runbook. A good runbook has five lines. They say what the alarm means, how to confirm it, the safe first action, its undo, and when to call for help. A runbook is only as good as the alarm that sends you to it.

Next action: write the five lines of a runbook for the alarm of the box."""


def tool(fixed):
    def draw(s, x, y):
        s.card(x + 90, y + 8, 140, 46, "remove command", "sky", sub="one wrong input")
        if fixed:
            s.line(x + 160, y + 58, x + 160, y + 77, "ln", True)
            s.card(x + 40, y + 82, 240, 46, "minimum capacity check", "acc", sub="removes slowly, refuses below")
            s.line(x + 160, y + 132, x + 160, y + 151, "ln", True)
            s.card(x + 60, y + 156, 200, 46, "S3 subsystem", "mint", sub="keeps its minimum")
        else:
            s.line(x + 160, y + 58, x + 160, y + 90, "ln")
            s.text(x + 160, y + 109, "many servers removed", "cap")
            s.line(x + 160, y + 117, x + 160, y + 151, "ln", True)
            s.card(x + 60, y + 156, 200, 46, "S3 subsystem", "stone", sub="must restart")
    return draw


L0 = ("Two versions of one tool. Before the fix, a remove command with one wrong input removes many servers, and the S3 "
      "subsystem must restart. After the fix, the command goes through a minimum capacity check that removes slowly and "
      "refuses to go below the minimum, so the subsystem keeps its minimum.")
V0 = [("Before the fix", tool(False)), ("After the fix", tool(True))]
FIG0 = figure(
    "After the fix, the tool itself refuses to go below the minimum capacity",
    "The path of one wrong command in the S3 tool, before and after the AWS change.",
    compare(L0, 205, *V0), compare(L0, 205, *V0, wide=False),
    "From the AWS summary of the S3 disruption of February 2017.")

# ------------------------------------------------------------------ part 2
S1 = """Page a person when the error budget burns fast, not each time the error rate goes above the target.

The payments app promises that 99.9% of payment requests succeed over 30 days. That promise is an SLO. The 0.1% that it allows to fail is the error budget. Over 30 days, that is 43.2 minutes of full outage, or 0.1% of requests that fail all month.

The burn rate says how fast the budget goes. At a burn rate of 1, the budget lasts 30 days. If 2% of requests fail, that is 20 times the 0.1%, a burn rate of 20.

Most teams start with the smoke alarm: page if the last 10 minutes miss 99.9%. On the test Mac, the lab replayed four incidents through that rule and the burn-rate rules:

- A blip, 0.6% for 10 minutes: the naive alarm paged, and the blip spent 0.14% of the budget.
- 2% for 100 minutes: the naive alarm paged at minute 0. The fast-burn page fired at minute 43, with 2.04% spent.
- A full outage for 10 minutes: the fast-burn page fired in minute 0. The outage spent 23.15%.
- A leak, 0.35% for three days: no page. A ticket opened at minute 1234, with 10.01% spent.

The Google SRE Workbook gives three rules for a 30-day 99.9% SLO:

| Action | Long window | Short window | Burn rate | Budget spent when it fires |
|---|---|---|---|---|
| page | 1 hour | 5 minutes | 14.4 | 2% |
| page | 6 hours | 30 minutes | 6 | 5% |
| ticket | 3 days | 6 hours | 1 | 10% |

A rule fires when the two windows are both over the line. The long window decides if enough budget is gone to wake a person. The short window says that the problem continues. In the 2% incident, the short window cleared the page at minute 101. The 1-hour window alone stays over the line until minute 116.

Agree on an error budget policy before an incident. An example: when the budget is gone, release only fixes that make the system more reliable.

Next action: run the demo of the box, and write the minute of the fast-burn page."""

SPENT = [("blip, 0.6% for 10 min", 0.14, "0.14%", "stone"), ("2% for 100 min", 4.63, "4.63%", "stone"),
         ("outage, 10 min", 23.15, "23.15%", "stone"), ("leak, 0.35% for 3 days", 35.0, "35.00%", "lilac")]
L1 = ("Bar chart of the share of the 30-day error budget that four incidents spend: the blip 0.14%, 2% for 100 minutes 4.63%, a 10-minute outage 23.15%, a 3-day leak of 0.35% 35.00%.")
FIG1 = figure(
    "A 10-minute blip spends 0.14% of the budget, and a 3-day leak spends 35%",
    "The share of the 30-day error budget that each incident spends, for a 99.9% SLO.",
    bars(SPENT, 36, L1, 3), bars(SPENT, 36, L1, 3, wide=False),
    "`BurnRateDemo` on the test Mac, in virtual time. The naive alarm pages for the blip and the leak; the burn-rate rules ignore the blip and open a ticket for the leak.")

EXPECT1 = """The default run, the same output in three runs:

```text
incident: 2.00% of requests fail for 100 minutes, a burn rate of 20.0
the incident uses 4.63% of the month's budget

minutes after the start of the incident:
      0  PAGE   naive 10 min fires   (budget spent so far 0.05%)
     43  PAGE   fast burn    fires   (budget spent so far 2.04%)
    100         (errors stop at the start of this minute)
    101         fast burn    clears
    109         naive 10 min clears
```

With `100 10`, the fast-burn page and the naive alarm fire in minute 0. The 6-hour page fires in minute 2, and the 3-day ticket in minute 4. The outage spends 23.15%. With `0.6 10`, only the naive alarm fires, from minute 1 to minute 18, for 0.14% of the budget. The clock is virtual, so your output is the same."""

# ------------------------------------------------------------------ part 3
S2 = """Keep the complexity that the problem needs, and remove the complexity that the build added. Each change of a complex system has effects that nobody sees before the change.

Fred Brooks split complexity in two in his essay "No Silver Bullet" (1986). Essential complexity comes from the problem. Accidental complexity comes from the way that you built the solution.

Essential complexity in a card payment:

- A payment first holds the money, then moves it, and later can be refunded.
- Currencies have different numbers of decimal places.
- A network can deliver one request two times. So a repeat must not charge the card two times. That property is idempotency.

Accidental complexity in the same app:

- Three services each guard against repeats in their own way.
- Each caller has its own loop for retries.
- A cache sits in front of a database that has spare capacity.

Dan Luu argues that the line between the two moves. Better tools removed much of what looked essential in 1986. He writes that accidental complexity dominates each problem that he worked on. So "it is essential" is no reason to stop.

The best tool against complexity is a good abstraction: an interface that hides much machinery and that many programs share. Fix it one time, and each program gets the fix. SQL is one. A transaction is another: a change to five rows occurs completely or not at all, and nobody writes code for a crash after row three.

Abstractions leak. A query is fast until the database changes its plan. A call to another machine looks like a function call until it times out, and you cannot tell if the payment went through. To understand those moments, you need the layer under the abstraction: the network and the operating system.

Next action: list the places in one of your services that guard against a repeated request."""


def guards(shared):
    def draw(s, x, y):
        for i, (cx, name) in enumerate(((x + 56, "checkout"), (x + 160, "payouts"), (x + 264, "refunds"))):
            s.card(cx - 46, y + 8, 92, 46, name, "sky", sub="service")
        if shared:
            s.card(x + 60, y + 100, 200, 46, "one idempotency key", "acc", sub="shared table")
            for a, b in ((x + 56, x + 110), (x + 160, x + 160), (x + 264, x + 210)):
                s.line(a, y + 58, b, y + 95, "ln", True)
        else:
            for i, cx in enumerate((x + 56, x + 160, x + 264)):
                s.card(cx - 46, y + 100, 92, 46, f"check {i + 1}", "stone", sub="own rule")
                s.line(cx, y + 58, cx, y + 95, "ln", True)
    return draw


L2 = ("Two versions of three services, checkout, payouts and refunds. In the first, each service has its own check "
      "against repeated requests, with its own rule. In the second, the three services use one idempotency key in one "
      "shared table.")
V2 = [("Three own checks", guards(False)), ("One shared check", guards(True))]
FIG2 = figure(
    "Three own checks against repeats are accidental; one shared check keeps only the essential part",
    "Three services of the payments app and the code that stops a repeated request.",
    compare(L2, 150, *V2), compare(L2, 150, *V2, wide=False),
    "An example of the text. The need to stop a repeat is essential; three ways to do it are accidental.")

# ------------------------------------------------------------------ part 4
S3 = """Make each change easy to undo. A change that you can undo in one minute is cheap to try.

Evolvability is how easily a system adapts: a new way to pay, a new law, ten times the shops. Its worst enemy is a change that you cannot undo.

Data makes changes hard to undo. A program rolls back with a deploy of its old version. A migration that drops a column or rewrites each row cannot roll back like that. The old data is gone, and the old program cannot read the new data.

So change data in steps that each keep both directions open. This method is expand and contract:

1. Add the new column.
2. Write to the old column and the new column.
3. Fill the new column for the old rows. That step is a backfill.
4. Switch the reads to the new column.
5. Drop the old column when nothing reads it.

Steps 1 to 4 each have an undo. Step 5 has none, so check it before you run it.

Code changes need the same care. On 12 June 2025, a policy change with blank fields reached Google Cloud's Service Control. The Google report says that the metadata replicated globally within seconds. New code met the blank fields and went into a crash loop in each region. The report names the cause: the code had no error handling, and no feature flag protected it.

A feature flag turns a piece of code on or off while the program runs, so an undo takes seconds. Google wrote two fixes. Changes to critical binaries get a feature flag, off by default. Replicated data goes out step by step, with time to check each step.

A staged rollout sends a change of code or data to a few machines first. One bad change then breaks only a part before somebody sees it.

Next action: write the steps of the migration in the box, with the undo of each step."""


def fig3(wide):
    return flow("Flow in five stages of one column change: add the new column, write both columns, backfill the old rows, "
                "switch the reads, and drop the old column, the only step with no undo.",
                [("add new", "drop it", "lilac"), ("write both", "old deploy", "sky"),
                 ("backfill", "set null", "lilac"), ("read new", "flag off", "sky"),
                 ("drop old", "no undo", "acc")], wide=wide)


FIG3 = figure(
    "Only the last step of expand and contract has no undo",
    "The five steps of one column change. The second line of each step is its undo.",
    fig3(True), fig3(False),
    "The steps of the box: from `fee_rate` to `fee_bp` in the table `merchants`.")

# ------------------------------------------------------------------ part 5
S4 = """Rent when the load changes a lot or when you lack the skills to run it. Own when the load is steady and you have the people.

The choices form a range. At one end, your code runs on your own machines. In the middle, you run software that others wrote, on your own or on rented machines. At the other end is a managed service: you use its API, and the provider runs it.

The cloud wins when the load varies. A question that needs a hundred machines for two minutes, and then none for an hour, is cheap to rent. The price leaves out what you give up. You cannot add a feature that the provider lacks. In an outage, you wait. The provider can raise prices or end a product.

37signals, a maker of web apps for teams, left S3. These are its own numbers, from posts of its founder David Heinemeier Hansson and its engineering blog, not measured on the test Mac:

- The S3 bill was just under $1.5 million a year.
- The Pure Storage hardware cost about $1.5 million, for 18 PB in two data centres.
- Warranty and support cost a bit less than $1 million over five years.
- The company expected to save almost $5 million over five years.
- The move took less than 10 days, for about 5 PB of unique objects.

Over five years, S3 costs about $7.5 million, and owning about $2.5 million. Add one more engineer at $200,000 a year, a guess for this example, and owning costs $3.5 million. That is still less, for a steady storage load and a team that already runs its own hardware.

A company with a spiky load and no such team gets another answer from the same arithmetic. If the storage doubles in year 3, an owner buys more hardware and waits for it. The S3 bill grows, and nobody waits.

Next action: do the arithmetic of the box for five years."""

COSTS = [("S3, 5 years", 7.5, "$7.5M", "stone"), ("own, with one engineer", 3.5, "$3.5M", "stone"),
         ("own, 5 years", 2.5, "$2.5M", "mint")]
L4 = ("Bar chart of the five-year cost of storage for 37signals: S3 $7.5 million, owning with one more engineer $3.5 "
      "million, owning $2.5 million.")
FIG4 = figure(
    "For a steady load, owning the storage costs a third of five years of S3",
    "The five-year cost of the storage of 37signals, in millions of dollars.",
    bars(COSTS, 8, L4, 2), bars(COSTS, 8, L4, 2, wide=False),
    "From the figures that 37signals published: about $1.5M a year of S3, about $1.5M of hardware, under $1M of support. The engineer is a guess.")

L = {
 "id": "found-06",
 "format": 2,
 "title": "Systems people can live with: operability, simplicity and change",
 "minutes": 55,
 "goal": "By the end, you can turn an SLO into burn-rate alarms that page only when the budget is in danger, and write a runbook entry. You can also plan a data change where each step has an undo, and compare renting with owning.",
 "before": [
  {"id": "found-02", "idea": "An SLO is a target for a measurement over a window, and the share that it allows to fail is the error budget."},
  {"id": "found-03", "idea": "Changes made by people cause most outages, so roll changes out in stages and fix the system that let a mistake through."}
 ],
 "warmup": {
  "q": "The payments app promises that 99.9% of payment requests succeed over 30 days. Which incident must wake a person at night?",
  "options": ["3% of requests fail for 4 minutes, and then stop",
              "0.35% of requests fail for three days",
              "2% of requests fail for an hour, and continue",
              "A full outage that lasts 10 seconds"],
  "answer": 2,
  "why": "Measure each one against the budget of 0.1%. An hour of 2% failures burns the budget 20 times too fast, and it continues: the fast-burn rule fires. The three-day leak spends 35% of the month, but at 3.5 times the steady pace, so a ticket for working hours is enough. The 4-minute blip and the 10-second outage are over before a person can log in."
 },
 "sections": [
  {"h": "After launch: what makes a system easy to run", "body": S0, "figure": FIG0,
   "refs": [{"title": "AWS: Summary of the Amazon S3 service disruption in US-EAST-1 (February 2017)", "url": S3_2017, "kind": "read"}],
   "try": {"title": "Write a runbook entry", "minutes": 4,
    "steps": ["Take this alarm: the nightly payout job for yesterday is not done at 03:00. The bank file is due at 04:00.",
              "Write five lines: what it means, how to confirm, the safe first action, its undo, when to call for help.",
              "Check the first action: can it make things worse if your guess of the cause is wrong?"],
    "expect": "One possible entry:\n\n```text\nmeans      the payout file can miss the 04:00 deadline of the bank; shops get paid a day late\nconfirm    the status of the job and the last progress line of its log: running, stuck or failed?\nfirst      if failed: run it again for yesterday only (a second run of one date gives the same totals)\n           if running but slow: leave it; check the database CPU and locks, and estimate the end\nundo       a second run replaces yesterday's totals; the old file stays as payout-<date>.prev\nhelp       at 03:30, if it cannot end by 04:00: call the payments lead, who can ask the bank for time\n```\n\nThe important line is \"leave it\" for a slow job that still runs. A kill and a restart throw away the work that the job already did."}},
  {"h": "Alarms that ring only when it matters: error budgets and burn rates", "body": S1, "figure": FIG1,
   "refs": [{"title": "Google SRE Workbook: Alerting on SLOs", "url": WORKBOOK, "kind": "read"}],
   "try": {"title": "Replay three incidents", "minutes": 4,
    "steps": ["From the `labs` folder, run the demo with the command of the box: 2% failures for 100 minutes.",
              "Guess which rules fire for a 10-minute full outage, and in which order.",
              "Run it with `-Pargs='100 10'` at the end, and compare with your guess.",
              "Run it with `-Pargs='0.6 10'`, a blip, and read which alarm fires."],
    "code": kt(BURN_DEMO, "sfz.found.l06.demo.BurnRateDemoKt"),
    "expect": EXPECT1}},
  {"h": "Simplicity: keep the complexity the problem needs, and no more", "body": S2, "figure": FIG2,
   "refs": [{"title": "Dan Luu: Against essential and accidental complexity", "url": LUU, "kind": "read"}],
   "try": {"title": "Sort five things into essential and accidental", "minutes": 3,
    "steps": ["Read the five items: a refund after a payment; two retry loops in two callers; yen with no decimals.",
              "Then: a cache in front of an idle database; a repeat request from the network.",
              "Mark each item essential or accidental, and write the reason."],
    "expect": "Essential: the refund, the yen with no decimals, and the repeat request from the network. Each comes from the problem of payments, and each app must handle it. Accidental: the two retry loops, which one shared client can replace. Also accidental: the cache in front of an idle database, which adds work and gives nothing back."}},
  {"h": "Evolvability: make every change easy to undo", "body": S3, "figure": FIG3,
   "refs": [{"title": "Google Cloud incident report: Service Control, June 2025", "url": GCP_2025, "kind": "read"}],
   "try": {"title": "Make a migration reversible", "minutes": 4,
    "steps": ["The table `merchants` has `fee_rate`, a decimal such as 0.029. You want `fee_bp`, a whole number such as 290.",
              "Two programs read the fee: the payment service and the nightly payout job.",
              "Write the change as a list of deploys and migrations, with the undo of each step.",
              "Mark the step with no undo, and write what you check before it."],
    "expect": "One sequence:\n\n```text\n1. add column fee_bp (nullable)                     undo: drop fee_bp\n2. deploy: writers set fee_rate and fee_bp          undo: deploy the old version\n3. backfill fee_bp = round(fee_rate * 10000)        undo: set fee_bp = null\n4. deploy: readers use fee_bp (behind a flag)       undo: switch the flag off\n5. deploy: writers stop setting fee_rate            undo: deploy the version of step 2, backfill fee_rate\n6. drop column fee_rate                             no undo\n```\n\nBefore step 6, check that nothing reads `fee_rate` for a full month of payouts, the end of the month included. Keep an archive copy of the column."}},
  {"h": "Renting or owning: what the cloud's price leaves out", "body": S4, "figure": FIG4,
   "refs": [{"title": "David Heinemeier Hansson: It's five grand a day to miss our S3 exit", "url": DHH, "kind": "read"},
            {"title": "37signals: Moving mountains of data off S3", "url": MOVE, "kind": "read"}],
   "try": {"title": "Run the numbers of 37signals for five years", "minutes": 4,
    "steps": ["Add five years of S3 at $1.5 million a year.",
              "Add five years of owning: $1.5 million of hardware and $1 million of support, the upper bound.",
              "Add one engineer at $200,000 a year, a guess for this example. Then compare the three totals."],
    "expect": "```text\nS3, 5 years                 5 x $1.5M              = $7.5M\nown, 5 years                $1.5M + $1.0M          = $2.5M\nown + one engineer          $2.5M + 5 x $0.2M      = $3.5M\n```\n\nOwning costs $4 million less over five years, for this steady load. The company's own estimate was almost $5 million saved. If the storage doubles in year 3, the owner buys a second set of hardware and waits for it. With S3, the bill grows, and nobody waits."}}
 ],
 "analogy": "A smoke alarm in a small flat rings each time somebody makes toast. After the fifth false alarm, somebody takes the battery out, and later a pan catches fire with no alarm. An alarm on the error rate of 10 minutes is that smoke alarm: it rings for each blip until a person silences it. A burn-rate alarm rings for smoke that spends the budget fast, and a ticket handles the slow smell. The picture breaks at the budget: a flat has no allowance of fires, and a service has an allowance of failed requests.",
 "in_your_world": "You meet this in each on-call rotation. Count the pages of the last month, and mark each one that needed a person at that hour. An alert of the form \"error rate above 1% for 5 minutes\" is the smoke alarm: replace it with the three rules of the Workbook. Before a migration that drops a column, write the undo of each step in the pull request.",
 "mistake": "The usual mistake is an alert on the error rate of a short window. It pages for blips that spend almost no budget, and a slow leak keeps it on for days, until somebody silences it. After that, it catches nothing. Alert on the burn rate over a long window and a short window, and send the slow burn to a ticket.",
 "compare": {
  "title": "The same four incidents, through the naive alarm and through the burn-rate rules",
  "head": ["Incident", "Budget spent", "Naive 10-minute alarm", "Burn-rate rules"],
  "rows": [
   ["blip, 0.6% for 10 min", "0.14%", "pages, minute 1 to 18", "nothing"],
   ["2% for 100 min", "4.63%", "pages, minute 0 to 109", "fast page, minute 43 to 101"],
   ["outage, 10 min", "23.15%", "pages, minute 0 to 19", "fast page in minute 0, 6-hour page in minute 2, ticket in minute 4"],
   ["leak, 0.35% for 3 days", "35.00%", "pages from minute 2 for 3 days", "ticket at minute 1234"]
  ],
  "note": "Each cell is a run of `BurnRateDemo` on the test Mac, in virtual time. The naive alarm pages for the blip and stays on for three days of the leak. The burn-rate rules ignore the blip and page for the two fast incidents. They send the leak to a ticket when 10.01% of the budget is gone."
 },
 "worked": {
  "title": "From an SLO to the minute each alarm fires",
  "steps": [
   {"say": "Start from the SLO. Write the budget two times: as a share of requests, and as minutes of full outage.", "lang": "text",
    "code": "SLO          99.9% of requests over 30 days\nbudget       1 - 0.999 = 0.001 of requests\nas minutes   0.001 x 30 x 1,440 = 43.2 minutes of full outage"},
   {"say": "Turn the burn rate of each rule into a line on the error ratio.", "lang": "text",
    "code": "fast burn    14.4 x 0.001 = 1.44% over 1 h and over 5 min\nmedium burn   6.0 x 0.001 = 0.60% over 6 h and over 30 min\nslow burn     1.0 x 0.001 = 0.10% over 3 days and over 6 h"},
   {"say": "When does a 2% incident trip the fast rule? The 1-hour window must reach 1.44%, so 1.44 / 2 of the hour must be bad. The lab counts whole minutes, so 44 minutes: minute 43 when the first minute is 0.", "lang": "text",
    "code": "burn rate      2% / 0.1% = 20\nfires after    ceil(0.72 x 60) = 44 minutes\nbudget spent   20 x 44 / 43,200 = 2.04%"},
   {"say": "A full outage burns at 1,000, so the hour reaches 1.44% in its first minute. A 0.35% leak never reaches 0.60%, so it never pages. The 3-day window reaches 0.1% after 0.1 / 0.35 of its 4,320 minutes.", "lang": "text",
    "code": "full outage    1.44% of 60 min = 0.864 min         -> page in minute 0\n0.35% leak     (0.1 / 0.35) x 4,320 = 1,234.3 min  -> ticket at minute 1234,\n               10.01% of the budget spent"}
  ]
 },
 "lab": {
  "title": "Error budgets and burn-rate alerts, replayed over outages",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/found/l06/ErrorBudget.kt", f"{lab}/main/kotlin/sfz/found/l06/Traffic.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.found.l06.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 8 tests failed with `NotImplementedError`.",
   "Read `Traffic.kt`. It is finished: a history is a list of `Minute`s, and `WORKBOOK_RULES` holds the three rules.",
   "In `ErrorBudget.kt`, write `budgetMinutes`, `burnRate` and `budgetSpent`. Each is one line.",
   "Write `errorRatio` for the window that ends at minute `end`, that minute included.",
   "Write `replay` from its KDoc, and run the tests until all 8 pass."
  ],
  "hints": [
   "A window over the minutes `end - n + 1 .. end` starts at `maxOf(0, end - n + 1)`. One minute off moves each detection time.",
   "A running total is faster than a sum of 4,320 minutes in each step: keep the bad and total counts before each minute.",
   "Keep one `firedAt: Int?` for each rule. If the history ends while a rule fires, add its alert with `resolvedAt = null`."
  ],
  "done_when": "All 8 tests in `ErrorBudgetTest` pass."
 },
 "drill": {
  "title": "Error-budget arithmetic from memory",
  "minutes": 4,
  "prompt": "Close the lab. Write three formulas. The first gives the error budget in minutes, the second the burn rate, and the third the share of the budget spent. Then use them for a 99.95% SLO over 30 days, with 1% of requests that fail for 30 minutes.",
  "answer": {"lang": "text", "src": "budget minutes  = (1 - slo) x days x 1,440\nburn rate       = errorRatio / (1 - slo)\nbudget spent    = burnRate x minutes / (days x 1,440)\n\n99.95% over 30 days:  0.0005 x 30 x 1,440 = 21.6 minutes\n1% failing:           burn rate = 0.01 / 0.0005 = 20\n30 minutes of it:     20 x 30 / 43,200 = 1.39% of the month's budget\n"}
 },
 "recap": [
  "A system is easy to run when it shows what it does, has guardrails in its tools, and has a runbook for each alarm.",
  "Page on the burn rate of the error budget over a long and a short window, and send a slow burn to a ticket.",
  "Essential complexity comes from the problem, accidental complexity from the build, and a good abstraction hides machinery until it leaks.",
  "Expand and contract keeps an undo for each step of a data change, and feature flags and staged rollouts do the same for code.",
  "Renting wins for a load that changes and owning for a steady load with a team, and a headline saving leaves out staff and flexibility."
 ],
 "quiz": [
  {"q": "Each card payment calls three services one after another: a fraud check, the card network and the ledger. Each service meets an SLO of 99.9%. What is the highest success rate that you can promise for payments?",
   "options": ["99.9%", "About 99.7%", "99.97%", "About 99.0%"],
   "answer": 1,
   "why": "A payment succeeds only if the three calls succeed. The product is 0.999 × 0.999 × 0.999 ≈ 0.997. 99.9% is correct only if the three services always fail at the same moments. To promise more, take one service off the path of the payment, or get a tighter SLO from it."},
  {"q": "0.5% of requests start to fail, against an SLO of 99.9%. What is the burn rate, and how long does the 30-day budget last at that rate?",
   "options": ["Burn rate 0.5; 60 days", "Burn rate 50; 14 hours", "Burn rate 5; 6 hours", "Burn rate 5; 6 days"],
   "answer": 3,
   "why": "The burn rate is 0.5% / 0.1% = 5, so the budget lasts 30 / 5 = 6 days. A burn rate of 0.5 divides the wrong way. The rate is below 6 and 14.4, so no page fires, and the slow-burn ticket catches it."},
  {"q": "Why does each burn-rate rule also need a short window, such as 5 minutes next to 1 hour?",
   "options": ["So that the page stops soon after the fix, not when the long window forgets the failures",
               "So that it pages faster when an incident starts",
               "So that short blips also page a person",
               "Because Prometheus cannot compute rates over long windows"],
   "answer": 0,
   "why": "The long window remembers an incident for up to an hour after it ends. In the lab's 2% incident, the short window cleared the page at minute 101. The 1-hour window alone stays over the line until minute 116. The short window does not make the page fire sooner: both windows must agree."},
  {"q": "Which of these is essential complexity in a card-payment app?",
   "options": ["Three services that each guard against repeated requests in their own way",
               "A request that the network delivered two times, so the card must not be charged two times",
               "A Redis cache in front of a database with much spare capacity",
               "A separate small service, with its own database, for each table"],
   "answer": 1,
   "why": "Networks deliver some requests two times, so each payment app must make a repeat harmless: that comes from the problem. Three ways to guard against repeats are two too many. The cache adds the work of keeping it correct with no load to need it. A service for each table splits facts that belong together."},
  {"q": "A team wants to move the nightly payout job from one large server to a cluster service \"so that it scales\". What do you measure first?",
   "options": ["How much faster the cluster gets from 8 to 64 workers",
               "The time of one good thread on the same data, which the cluster must beat",
               "The price of the provider for one worker for one hour",
               "The slowest 1 in 100 runs of the job"],
   "answer": 1,
   "why": "A speed-up curve compares the cluster with itself, and it can look good while each size is slower than one thread. COST compares it with one good program. In the lab of that lesson, the simulated cluster needed 16 workers to beat one plain loop.",
   "from": "found-05"}
 ],
 "terms": [
  {"term": "Operability", "plain": "How easily the people who look after a system keep it running."},
  {"term": "Runbook", "plain": "The written procedure for one alarm: what it means, how to confirm, what to do, how to undo it."},
  {"term": "Error budget", "plain": "The share of requests that an SLO allows to fail, such as 0.1% over 30 days."},
  {"term": "Burn rate", "plain": "How fast an error ratio spends the budget: the error ratio divided by the budget."},
  {"term": "Essential and accidental complexity", "plain": "Complexity that comes from the problem, and complexity that comes from the way you built the solution."},
  {"term": "Expand and contract", "plain": "A data change in steps that each have an undo: add the new, use both, switch, and remove the old last."},
  {"term": "Feature flag", "plain": "A switch that turns a piece of code on or off while the program runs, with no new release."},
  {"term": "Staged rollout", "plain": "A change that goes to a few machines first, and then to more."}
 ],
 "explain_back": {
  "prompt": "Your manager asks why you want to delete the alert \"failures above 1% for 5 minutes\" and add burn-rate alerts. Explain it with numbers.",
  "answer": "Our SLO is 99.9% over 30 days, so the budget is 0.1% of requests, about 43 minutes of full outage. The old alert pages for a blip that spends almost nothing, and it does not see a 0.5% leak that empties the budget in six days. A burn-rate page fires when the last hour burned 14.4 times too fast, which is 2% of the month, and its 5-minute window stops it soon after the fix. A slow burn opens a ticket and wakes nobody."
 },
 "deeper": {
  "minutes": 5,
  "body": "The Workbook gives a rule for the short window: make it 1/12 of the long window. That is why 1 hour goes with 5 minutes and 6 hours with 30 minutes.\n\nAfter the outage of June 2025, Google also wrote that replicated data must go out step by step, with time to validate each step. The report also says that the new code shipped on 29 May 2025, and the staged rollout did not run the path that failed."
 },
 "sources": [
  {"title": "Google SRE Workbook, chapter 5: Alerting on SLOs", "url": WORKBOOK},
  {"title": "AWS: Summary of the Amazon S3 service disruption (February 2017)", "url": S3_2017},
  {"title": "Google Cloud incident report: Service Control, June 2025", "url": GCP_2025},
  {"title": "David Heinemeier Hansson: It's five grand a day to miss our S3 exit", "url": DHH},
  {"title": "Dan Luu: Against essential and accidental complexity", "url": LUU}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/found06_stage.py)
from found06_stage import STAGE
L["stage"] = STAGE

out = ROOT / "content/lessons/found-06.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
