"""Lesson derive-04, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/derive04.py

The running example: the wallet app of the payments company. Users claim a handle such as `@ana`, and they move money
between wallets such as `w-03` and `w-12`. The lab is a plain-Kotlin simulation (labs/sim, package sfz.derive.l04):
the claims demo, the transfers demo and 19 tests. The psql box of part 1 ran on PostgreSQL 18.7 (env/postgres.yml).
Each number and each output in the text comes from a run on the test Mac or from a source that the text names. The
runs are listed in brief/retrofit/derive-04.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, compare, figure

lab = "labs/sim/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :sim:demo -Pmain={main} --console=plain -q"


def kt(path, main=None):
    """A Kotlin file of the lab, read from disk. main: the class to run with the demo task."""
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


def psql(title, src):
    """The psql commands of a try box: the learner types them, so they live here and not in the lab."""
    return {"lang": "postgresql", "title": title, "src": src.strip() + "\n"}


CLAIMS_DEMO = f"{lab}/demo/kotlin/sfz/derive/l04/demo/ClaimsDemo.kt"
TRANSFERS_DEMO = f"{lab}/demo/kotlin/sfz/derive/l04/demo/TransfersDemo.kt"
CLAIMS_SOLUTION = f"{lab}/solution/kotlin/sfz/derive/l04/Claims.kt"
BAILIS = "https://arxiv.org/abs/1402.2237"
FERAL = "https://www.bailis.org/papers/feral-sigmod2015.pdf"
QUICKSAND = "https://www.cidrdb.org/cidr2009/Paper_133.pdf"
OLEP = "https://doi.org/10.1145/3312527"

# ------------------------------------------------------------------ part 1 (the video "unique-log" sits here)
S0 = """Send each claim for one handle to one decider, and let it answer the claims one at a time. Two deciders that do not talk to each other can both say yes.

The example of this lesson is the wallet app of the payments company. A user picks a handle, such as `@ana`, and friends send money to the handle. Users `u-17` and `u-43` ask for `@ana` at the same moment.

The sign-up code reads like the rule. It runs `SELECT` for the handle, and if no row comes back, it runs `INSERT`. Each test that sends one sign-up at a time passes.

The box runs the two sign-ups in two psql sessions on PostgreSQL 18.7, at the default level read committed. On the test Mac, each `SELECT` returned 0 rows, each `INSERT` worked, and the table then held two rows for `ana`. No session reported an error.

Why did the database not stop it? A writer waits for a lock on a row that exists. Here no row existed yet, so there was nothing to lock. The lesson "Write skew and phantoms: when there is no row to lock" showed the same shape. Inside one database, the fix is a unique index. In the box, the second `INSERT` waited for the first session, and then it failed with `duplicate key value violates unique constraint`.

This track builds systems from logs and copies on many machines, with no single database in the middle. The lab gives the same race to 64 app servers: 2,000 claims for 200 handles. Check-then-insert granted 231 handles, so 31 handles got a second owner.

So the rule needs two things:

1. One decider for each handle.
2. The decider answers one claim, then the next.

A setup with many leaders, where each region accepts writes alone, cannot keep handles unique. Each region says yes to its own `@ana`. One order of claims for all machines is consensus, the subject of the track "Consistency and consensus".

Next action: run the box, and write how many rows you expect before the last `SELECT`."""

FIG0 = figure(
    "Two servers each find no @ana row and insert",
    "The statements of the two sign-ups, from the top to the bottom.",
    sequence("Sequence: server A selects ana and gets 0 rows. Server B selects ana and gets 0 rows. Server A inserts u-17 "
             "and server B inserts u-43, so the handles table holds two rows for ana.",
             [(("Server A", "Server A"), "sky"), (("handles table", "handles"), "lilac"), (("Server B", "Server B"), "sky")],
             [("call", 0, 1, "SELECT ana"), ("reply", 1, 0, "0 rows"),
              ("call", 2, 1, "SELECT ana"), ("reply", 1, 2, "0 rows"),
              ("call", 0, 1, "INSERT u-17"), ("call", 2, 1, "INSERT u-43"),
              ("note", 1, "two rows for ana", "acc", "no error")]),
    sequence("Sequence: A and B each select ana and get 0 rows, then each inserts, so the table holds two rows for ana.",
             [(("Server A", "A"), "sky"), (("handles table", "handles"), "lilac"), (("Server B", "B"), "sky")],
             [("call", 0, 1, "SELECT ana"), ("reply", 1, 0, "0 rows"),
              ("call", 2, 1, "SELECT ana"), ("reply", 1, 2, "0 rows"),
              ("call", 0, 1, "INSERT u-17"), ("call", 2, 1, "INSERT u-43"),
              ("note", 1, "two rows for ana", "acc", "no error")], wide=False),
    "Run of the box on PostgreSQL 18.7 on the test Mac, at read committed with no unique index.")

TRY0 = psql("two psql sessions", r"""
-- terminal 1: the table, with no unique index
CREATE TABLE handles (name text NOT NULL, user_id text NOT NULL);

-- terminal 1
BEGIN;
SELECT user_id FROM handles WHERE name = 'ana';
-- terminal 2
BEGIN;
SELECT user_id FROM handles WHERE name = 'ana';
-- terminal 1
INSERT INTO handles VALUES ('ana', 'u-17');
COMMIT;
-- terminal 2
INSERT INTO handles VALUES ('ana', 'u-43');
COMMIT;
-- terminal 1
SELECT * FROM handles WHERE name = 'ana';

-- the fix: one decider inside the database
-- terminal 1
TRUNCATE handles;
CREATE UNIQUE INDEX handles_name ON handles (name);
BEGIN;
INSERT INTO handles VALUES ('ana', 'u-17');
-- terminal 2: this INSERT waits
BEGIN;
INSERT INTO handles VALUES ('ana', 'u-43');
-- terminal 1
COMMIT;
""")

# ------------------------------------------------------------------ part 2
S1 = """Split the log of claims into partitions, and pick the partition with a hash of the handle. Then each claim for `@ana` meets one processor, and claims for other handles do not wait for it.

A processor is a program that reads one partition in order, one claim at a time. Its table of taken handles comes only from the claims that it read. The first claim for `@ana` gets the handle, and each later claim gets `Rejected`, with the name of the holder.

One log with one processor is correct, and slow: each claim of the app waits in one queue. In the lab, 64 clients sent the 2,000 claims through one partition, and the p99 wait was 5,785 scheduler steps. A step is one turn of the simulated scheduler, so the numbers compare designs and are not milliseconds.

The lab picks the partition with `Math.floorMod(key.hashCode(), partitions)`. The hash of `ana` is 96,724, so with 4 partitions `ana` goes to partition 0. Each run of the demo gave these p99 waits:

- 1 partition: 5,785 steps.
- 8 partitions: 2,274 steps.
- 16 partitions: 1,955 steps.

Each design granted exactly 200 handles for 200 names, so no handle got two owners.

The partition key is the value that picks the partition, and here the key is the rule. The demo also sent the claims by user ID. The claims of `u-17` and `u-43` then went to two partitions, with two processors and two tables, and each processor said yes. That design granted 1,137 handles: 937 extra owners, against 31 for check-then-insert. No component reported an error.

Each claim carries a request ID, one for each tap, as in the lesson "The end-to-end argument: idempotence from client to storage". The phone waits for the answer with its own ID. A claim that arrives two times gets the same answer two times. After a crash, a new processor reads its partition from offset 0 and makes the same decisions. The lab tests check each of these facts.

Next action: run the claims demo, and predict which design gives handles out two times."""

def fig1(wide):
    rows = [("1 partition", 5785, "5,785", "stone"), ("2 partitions", 4417, "4,417", "stone"),
            ("4 partitions", 3475, "3,475", "stone"), ("8 partitions", 2274, "2,274", "mint"),
            ("16 partitions", 1955, "1,955", "stone")]
    return bars(rows, 6000, "Bars: the p99 wait of a claim in scheduler steps. 1 partition 5,785, 2 partitions 4,417, "
                "4 partitions 3,475, 8 partitions 2,274, 16 partitions 1,955. Each design granted 200 handles with no duplicate.",
                3, wide=wide)

FIG1 = figure(
    "More partitions cut the p99 wait of a claim",
    "The p99 wait of a claim, in scheduler steps, for 2,000 claims keyed by the handle.",
    fig1(True), fig1(False),
    "`ClaimsDemo` on the test Mac, three runs with the same output (fixed seed). Each design gave 0 duplicates.")

# ------------------------------------------------------------------ part 3
S2 = """Write one request to the log of the wallet that pays, and let processors derive the debit and the credit from it. That one append is the step that happens fully or not at all.

A user moves 8.00 from wallet `w-03` to wallet `w-12`. Amounts are in cents, so the request is 800. The lab splits 40 wallets over 4 partitions by their IDs: `w-03` is on partition 1, and `w-12` is on partition 3. Only the processor of a partition changes the balances of its wallets.

The lesson "Atomic commit across machines: two-phase commit and XA" moved money between two databases with a coordinator. A dead coordinator leaves both sides locked. Kleppmann, Beresford and Svingen describe a design with no coordinator in "Online Event Processing" (CACM, May 2019). The lab builds it:

1. The client makes the request ID `t-9` and appends `Requested(t-9, w-03, w-12, 800)` to partition 1.
2. Processor 1 reads it. If `w-03` holds 800 or more, it takes 800 out, appends `Credit(t-9, w-12, 800)` to partition 3, and answers `Accepted`. If not, it answers `Declined`.
3. Processor 3 reads the credit and adds 800 to `w-12`, unless it already applied a credit for `t-9`.

Now processor 1 crashes after step 2. It restarts from its last checkpoint: a saved copy of its balances and of its place in the log. It reads the same request with the same balances, so it makes the same decision and sends the same credit again. Processor 3 knows `t-9`, and it drops the copy. A client that sends `Requested(t-9)` again gets the first answer, and pays one time.

Four things make the design safe:

1. Each partition keeps its messages in order.
2. Each message arrives at least one time.
3. A processor decides only from what it read, never from a clock or a random number.
4. One request ID goes from the client to the last write.

The lab sends 1,000 transfers through this design with crashes and client retries. On the test Mac, the processors crashed 22 times and sent 854 credits for 764 accepted transfers. The money at the end was 400,000 cents, the same as at the start.

Next action: run the transfers demo, and predict which designs end with more money than they started with."""

def fig2(wide):
    return sequence(
        "Sequence: the client appends Requested t-9 for 800 to partition 1. Processor 1 debits w-03, sends Credit t-9 to "
        "processor 3 and answers Accepted. Processor 1 crashes and replays from its checkpoint, so it sends Credit t-9 again. "
        "Processor 3 already applied t-9 and drops the copy.",
        [("Client", "sky"), (("Processor 1", "Proc. 1"), "mint"), (("Processor 3", "Proc. 3"), "mint")],
        [("call", 0, 1, ("Requested t-9, 800", "Requested t-9")), ("note", 1, "debit w-03", "lilac"),
         ("call", 1, 2, ("Credit t-9, w-12", "Credit t-9")), ("reply", 1, 0, "Accepted"),
         ("note", 1, ("crash, replay", "crash, replay"), "stone"),
         ("call", 1, 2, ("Credit t-9 again", "Credit t-9")),
         ("note", 2, ("t-9 seen: drop", "t-9 seen: drop"), "acc", ("w-12 gets 800 once", "800 once"))], wide=wide)

FIG2 = figure(
    "Processor 3 drops the replayed credit by its ID",
    "The messages of one transfer from `w-03` to `w-12`, with a crash of processor 1, from the top to the bottom.",
    fig2(True), fig2(False),
    "The order of `runTransfers` in the lab. Without the check of `t-9`, processor 3 adds the 800 two times.")

# ------------------------------------------------------------------ part 4
S3 = """Make integrity sure everywhere, and pay for timeliness only where a person waits. A late answer heals when you wait. A wrong answer stays wrong.

The word "consistency" often joins two different promises:

- Timeliness: a reader sees data that is up to date. A break is a stale read. In the transfer design, the credit reaches `w-12` some steps after the debit, and a reader of `w-12` sees the old balance in between. Wait, and the stale read goes away.
- Integrity: nothing is lost, nothing is made up, and each view agrees with the log. A break stays. A credit that a processor applied two times stays applied two times, until somebody finds it and writes a correction.

The transfers demo shows the difference. It starts with 40 wallets of 10,000 cents, so 400,000 cents in all, and it runs the same 1,000 transfers through each design. The first design writes a debit and a credit as two separate writes, and each processor runs `balance += delta`. On the test Mac:

- With crashes and retries, it ended with 1,045,600 cents. It left 29 debits with no credit, applied 279 changes two times, and refused 183 debits whose credits still went in.
- With no fault at all, it ended with 905,600 cents. The credit of a refused debit does not hear about the refusal.
- The logged request with no check of request IDs ended with 847,400 cents.
- The logged request with the checks ended with 400,000 cents.

In each design of the demo, the 8.00 was in neither wallet for some steps. That moment is a timeliness cost, and it heals. The extra 645,600 cents of the first design never heal.

"Eventually consistent" is a promise about timeliness: the copies agree when the writes stop. It is never a reason to accept an integrity bug. A database transaction gives the two promises together, so few teams separate them. The log design separates them, and it gets integrity from the single append, the request ID and decisions that come only from the log. A log that never changes also lets you rebuild a view and compare it. The lesson "Trust, but verify: audits, checksums and silent corruption" builds that check.

Next action: do the box below, and sort each incident before you read the answer."""

def fig3(wide):
    rows = [(("two writes, faults", "2 writes, faults"), 1045600, "10,456.00", "stone"),
            (("two writes, no faults", "2 writes, no faults"), 905600, "9,056.00", "stone"),
            (("request, IDs not checked", "request, no ID check"), 847400, "8,474.00", "stone"),
            (("request, IDs checked", "request, ID check"), 400000, "4,000.00", "mint")]
    rows = [(n[0] if wide else n[1], v, t, h) for n, v, t, h in rows]
    return bars(rows, 1100000, "Bars: the money at the end of 1,000 transfers that start with 4,000.00. Two separate "
                "writes with faults end with 10,456.00, with no faults 9,056.00. One logged request with no check of request "
                "IDs ends with 8,474.00, and with the check exactly 4,000.00.", 3, wide=wide, ref=(400000, "start: 4,000.00") if wide else None)

FIG3 = figure(
    "Only the logged request with IDs keeps 4,000.00",
    "The money in the system after the same 1,000 transfers, in each design. Each run starts with 4,000.00.",
    fig3(True), fig3(False),
    "`TransfersDemo` on the test Mac, fixed seed 7: crashes about once in 100 messages and 5% of clients that send two times.")

# ------------------------------------------------------------------ part 5
S4 = """Check a rule late, and repair a break later, when two copies that each keep the rule still keep it after a merge. Use one decider only for the rules that fail that test.

Businesses broke rules long before computers. An airline sells more seats than the plane has, and when each passenger comes, it pays some passengers to take a later flight. The repair is a compensating action: a later step, such as a refund or a new booking. The lesson on two-phase commit met these as the steps of a saga.

Helland and Campbell wrote this in "Building on Quicksand" (CIDR 2009): computing is memories, guesses and apologies. A machine acts on what it knows locally, so each action is a guess. One of their business rules is to overbook the airplane by no more than 15%. Integrity still holds: an overbooked seat is a known state with a process, and a lost booking is not.

Bailis and colleagues made the test exact in "Coordination Avoidance in Database Systems" (VLDB 2014). Two copies start in one valid state and change alone, and then their changes merge. A rule is invariant confluent if each such merge still keeps it. Such a rule needs no coordination. Their Table 2 gives these cases:

| Rule and change | One decider? |
|---|---|
| a check on one row, on any write | no |
| a payment points to a shop that exists, on insert | no |
| the same rule, on delete of a shop | yes |
| a value that the user picks is unique | yes |
| a counter with a floor, on decrement | yes |

Their prototype coordinated only where the analysis said that it must. It ran over 12.7 million TPC-C New-Order transactions a second on 200 servers, a 25-fold gain over earlier results. Not measured; source: the paper.

Uniqueness checked in app code stays a race. In "Feral Concurrency Control" (SIGMOD 2015), Bailis and colleagues sent 64 requests with one key at the same time, 100 times, to a Rails app. With no validation, 6,300 duplicates went in. With the uniqueness validation and two app processes, 70 went in. With a unique index, none did. Not measured; source: the paper.

Next action: do the box below, and mark each rule with yes or no."""

def merge_panel(bad):
    def draw(s, x, y):
        if bad:
            s.card(x + 4, y + 4, 150, 46, "region A", "lilac", sub="w-03 pays 50.00")
            s.card(x + 166, y + 4, 150, 46, "region B", "lilac", sub="w-03 pays 50.00")
            s.card(x + 70, y + 96, 180, 46, "merge: -50.00", "acc", sub="balance below zero")
        else:
            s.card(x + 4, y + 4, 150, 46, "region A", "lilac", sub="adds pay-1")
            s.card(x + 166, y + 4, 150, 46, "region B", "lilac", sub="adds pay-2")
            s.card(x + 70, y + 96, 180, 46, "merge: 2 payments", "mint", sub="m-cafe exists")
        s.line(x + 79, y + 54, x + 120, y + 90, "ln", True)
        s.line(x + 241, y + 54, x + 200, y + 90, "ln", True)
    return draw

L4 = ("Two versions of one merge. Left: rule, each payment points to a shop that exists. Region A adds pay-1 for m-cafe, "
      "region B adds pay-2 for m-cafe, and the merge has two valid payments. Right: rule, a balance stays at zero or more. "
      "w-03 holds 50.00, and each region pays 50.00 from it, so the merge shows -50.00.")
V4 = [("Payment needs its shop", merge_panel(False)), ("Balance stays at zero or more", merge_panel(True))]
FIG4 = figure(
    "A merge keeps the shop rule, breaks the balance",
    "Two regions start from one valid state, change alone, and merge. A card is one region or the merged state.",
    compare(L4, 148, *V4), compare(L4, 148, *V4, wide=False),
    "From Bailis et al., VLDB 2014, Table 2: foreign key on insert is invariant confluent; a floor on decrement is not.")

def solution_slice():
    """partitionFor and ClaimProcessor of the reference answer, without their KDoc."""
    src = read(CLAIMS_SOLUTION)
    body = src[src.index("fun partitionFor"):src.index("/**\n * Claims through")]
    keep = [l for l in body.splitlines() if not l.lstrip().startswith(("/**", "*", "*/"))]
    return "\n".join(keep).strip() + "\n"


# ------------------------------------------------------------------ the record
L = {
 "id": "derive-04",
 "format": 2,
 "title": "Constraints without coordination: timeliness and integrity",
 "minutes": 65,
 "goal": "By the end, you can keep handles unique with one decider for each handle, and move money between two partitions with one logged request. You can also tell a late answer from a wrong one, and say which rules can wait for a check.",
 "before": [
  {"id": "derive-03", "idea": "One request ID for each tap goes from the phone to the last write, so a retry does not move money two times."},
  {"id": "txn-03", "idea": "A check for a row that does not exist locks nothing, so two transactions can each insert it."},
  {"id": "msg-05", "idea": "The key of a record picks its partition, and one partition keeps its records in order."}
 ],
 "warmup": {
  "q": "Two psql sessions on PostgreSQL 18 each run `SELECT` for the handle `ana`, find no row, run `INSERT` and commit. The table has no unique index, and the level is the default, read committed. What does the table hold?",
  "options": ["One row: the second session waits, and then its INSERT fails",
              "Two rows for `ana`, and no session reports an error",
              "One row: the second SELECT sees the first INSERT and the code skips it",
              "No row: PostgreSQL finds the conflict and rolls back the two sessions"],
  "answer": 1,
  "why": "On the test Mac, each SELECT returned 0 rows, each INSERT worked, and the table held two rows for `ana`. A writer waits for a lock on a row that exists, and no row existed. The wait and the error come only with a unique index. With the index, the second INSERT waited for the first session and failed with a duplicate key error."
 },
 "sections": [
  {"h": "Two claims for @ana need one decider", "body": S0, "figure": FIG0,
   "refs": [{"title": "PostgreSQL 18: Unique indexes", "url": "https://www.postgresql.org/docs/18/indexes-unique.html", "kind": "docs"}],
   "try": {"title": "Give @ana to two users", "minutes": 4,
    "steps": ["From the `labs` folder, start PostgreSQL: `docker compose -f env/postgres.yml up -d --wait`.",
              "Open two terminals with `docker compose -f env/postgres.yml exec db psql -U sfz`.",
              "Run the race in the order of the comments. Predict the rows of the last SELECT.",
              "Run the fix, and watch terminal 2 wait until terminal 1 commits."],
    "code": TRY0,
    "expect": "Each SELECT prints `(0 rows)`, and the last SELECT of the race prints two owners:\n\n```text\n name | user_id\n------+---------\n ana  | u-17\n ana  | u-43\n(2 rows)\n```\n\nIn the fix, the INSERT of terminal 2 waits. When terminal 1 commits, it fails:\n\n```text\nERROR:  duplicate key value violates unique constraint \"handles_name\"\nDETAIL:  Key (name)=(ana) already exists.\n```"}},
  {"h": "Split the log by the handle", "body": S1, "figure": FIG1,
   "try": {"title": "Count duplicates in three designs", "minutes": 3,
    "steps": ["Read `ClaimsDemo.kt`: the same 2,000 claims go through each design, with one fixed seed.",
              "Predict which designs give a handle out two times, and which design waits longest.",
              "Run the demo from the `labs` folder with the command of the box.",
              "Compare the p99 wait as partitions go from 1 to 16."],
    "code": kt(CLAIMS_DEMO, "sfz.derive.l04.demo.ClaimsDemoKt"),
    "expect": "```text\n2000 claims for 200 different handles\n\ndesign                                  granted  duplicates  p50 wait  p99 wait\ncheck-then-insert, 64 servers               231          31        40       290\nlog keyed by handle, 8 partitions           200           0       434      2274\nlog keyed by userId, 8 partitions          1137         937       492      1974\n\nwaits are in scheduler steps; more partitions, shorter queues:\nlog keyed by handle, 1 partition            200           0      4034      5785\nlog keyed by handle, 2 partitions           200           0      1759      4417\nlog keyed by handle, 4 partitions           200           0       755      3475\nlog keyed by handle, 8 partitions           200           0       434      2274\nlog keyed by handle, 16 partitions          200           0       263      1955\n```\n\nThe seed is fixed, so each run prints the same numbers. Check-then-insert is fast and wrong. The log keyed by user ID is the worst: two processors decide one handle."}},
  {"h": "Move money with one logged request", "body": S2, "figure": FIG2,
   "refs": [{"title": "Kleppmann, Beresford and Svingen: Online Event Processing (CACM, 2019)", "url": OLEP, "kind": "read"}],
   "try": {"title": "Count the money in three designs", "minutes": 4,
    "steps": ["Read `TransfersDemo.kt`. Processors crash about once in 100 messages, and 5% of clients send two times.",
              "Predict which designs end with more than 400,000 cents, and which end with exactly 400,000.",
              "Run the demo from the `labs` folder with the command of the box.",
              "Compare `credits sent` with `accepted transfers` in the last two runs."],
    "code": kt(TRANSFERS_DEMO, "sfz.derive.l04.demo.TransfersDemoKt"),
    "expect": "```text\n-- debit and credit as two separate writes, applied with balance += delta\n   half-written transfers 29, debits refused on their own 183, steps applied twice 279\n   money in the system: 1045600 (should be 400000, off by 645600)\n-- the same two writes with no faults at all\n   debits refused on their own 122\n   money in the system: 905600 (should be 400000, off by 505600)\n-- one logged request, debit and credit derived from it, request ids not checked\n   crashes 25, credits sent 985 for 787 accepted transfers\n   money in the system: 847400 (should be 400000, off by 447400)\n-- one logged request, debit and credit derived from it, request ids checked\n   crashes 22, credits sent 854 for 764 accepted transfers\n   money in the system: 400000 (should be 400000, off by 0)\n```\n\nIn the last run, 854 credits went out for 764 transfers. The extra 90 are copies from replays, and processor 3 dropped each one by its request ID."}},
  {"h": "Timeliness and integrity", "body": S3, "figure": FIG3,
   "try": {"title": "Sort five incidents", "minutes": 3,
    "steps": ["1: a refund shows on the shop screen 40 seconds late. 2: a restarted consumer adds 12 ledger entries again.",
              "3: a search finds a payment link 2 seconds after its cancel. 4: the payout file total differs from its lines.",
              "5: a view builder skips a record that it cannot read, and logs a warning.",
              "Mark each one timeliness or integrity. For each integrity one, write what catches it."],
    "expect": "Timeliness: 1 and 3. Each is a view that did not catch up yet, and each heals when the change arrives. If a person cannot wait, make that read wait for its own write.\n\nIntegrity: 2, 4 and 5. The 12 entries stay doubled, the file stays wrong, and the record stays out of the view. To catch them, rebuild the view from the log and compare it. Check the file total against the ledger before you send it. Stop on a record that you cannot read."}},
  {"h": "Check late, and say sorry", "body": S4, "figure": FIG4,
   "refs": [{"title": "Bailis et al.: Coordination Avoidance in Database Systems (VLDB 2014)", "url": BAILIS, "kind": "read"},
            {"title": "Bailis et al.: Feral Concurrency Control (SIGMOD 2015)", "url": FERAL, "kind": "read"},
            {"title": "Helland and Campbell: Building on Quicksand (CIDR 2009)", "url": QUICKSAND, "kind": "read"}],
   "try": {"title": "Which payment rules need a decider?", "minutes": 4,
    "steps": ["The payments app runs in two regions that accept writes alone and merge later.",
              "Rules: (a) an amount is above zero; (b) a shop is deleted only if no payment points to it.",
              "(c) a request ID from the app is unique per shop; (d) payout IDs come from the server.",
              "(e) a balance stays at zero or more. Mark each rule: can each region check it alone?"],
    "expect": "No decider: (a) is a check on one row. (d) works when each region makes IDs with its own prefix or range.\n\nA decider: (b) is the delete side of the shop rule: one region deletes the shop while the other adds a payment. (c) is a value that the client picks. Send each (shop, request ID) to one partition, or put a unique index on it. (e) is a counter with a floor: two regions each spend the last 50.00. Send each wallet to one partition, or give each region a share of the balance to spend alone."}}
 ],
 "analogy": "Picture the coat rail of the lesson on keys and partitions, with a notebook on each hook and one clerk for each hook. Each claim for a handle goes into the notebook that the handle picks. So the two claims for `@ana` land in one notebook, one line under the other. The clerk reads the lines in order: the first claim gets `@ana`, and the second hears no. That is the fix for the booking sheet of the lesson on phantoms, where two colleagues each saw an empty line and each wrote.\n\nPick the notebook by the name of the guest, and two clerks each give out `@ana`. The picture breaks at a crash. A clerk who faints still has her paper. A processor loses its memory, and it reads its partition again from the start.",
 "in_your_world": "You meet this rule in each sign-up form with a unique name, and in each coupon code that works one time. Look for a SELECT followed by an INSERT, or a uniqueness check in app code (a Rails or Django validation). Put the decision in one place: a unique index, or one partition of a log keyed by the value. A form that shows \"@ana is free\" as the user types reads a view. Treat it as a hint, and take the answer from the decider.",
 "mistake": "The usual mistake is to key the log by the wrong value: the user ID, the payment number, or a random key for even load. Two claims for one value then reach two processors, and both say yes, with no error. Key the partitions by the value that the rule is about. If the rule covers two values, such as shop and request ID, key by the two together.",
 "worked": {
  "title": "Follow one transfer through a crash",
  "steps": [
   {"say": "The start. Partition 1 holds `w-03`, and partition 3 holds `w-12`. Each wallet holds 10,000 cents, as in the lab. Processor 1 saved a checkpoint before the request.", "lang": "text",
    "code": "partition 1: ...                   w-03 = 10000   checkpoint here\npartition 3: ...                   w-12 = 10000\ntotal of the two wallets: 20000"},
   {"say": "The client makes the request ID `t-9` and appends one message. That append is the only write of the client.", "lang": "text",
    "code": "partition 1: Requested(t-9, w-03 -> w-12, 800)"},
   {"say": "Processor 1 reads the request. 10,000 covers 800, so it debits `w-03`, sends the credit and answers. Then it crashes before its next checkpoint.", "lang": "text",
    "code": "w-03 = 9200 (in memory)\npartition 3: Credit(t-9, w-12, 800)\nreply: Accepted(t-9)\n*** crash ***"},
   {"say": "It restarts from the checkpoint, so `w-03` is 10,000 again in memory. It reads the same request with the same balance, and it makes the same decision.", "lang": "text",
    "code": "w-03 = 9200\npartition 3: Credit(t-9, w-12, 800)      <- a second copy\nreply: Accepted(t-9)                     <- the client already has it"},
   {"say": "Processor 3 applies the first credit and drops the second, because `t-9` is in its set of applied credits. The two wallets hold 20,000 before and after.", "lang": "text",
    "code": "first credit:  t-9 not seen -> w-12 = 10800, remember t-9\nsecond credit: t-9 seen     -> drop\ntotal: 9200 + 10800 = 20000"}
  ]
 },
 "lab": {
  "title": "Unique handles and transfers between partitions, with no coordinator",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/derive/l04/Claims.kt", f"{lab}/main/kotlin/sfz/derive/l04/Transfers.kt",
            f"{lab}/main/kotlin/sfz/derive/l04/Scheduler.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.derive.l04.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, 19 tests ran and 18 failed with `NotImplementedError`. The race test passes: `checkThenInsert` is given.",
   "In `Claims.kt`, write `partitionFor`, then `ClaimProcessor.decide`. Run `ClaimsTest`: its 10 tests pass.",
   "Read `throughLog` (given), and find the line that picks the partition. The test `keyed by userId instead...` shows duplicates again.",
   "In `Transfers.kt`, write `WalletProcessor.handle` from its KDoc. Run `TransfersTest`: its 9 tests pass.",
   "Delete the check of applied credits, and run `TransfersTest` again. Read which tests fail, then put the check back."
  ],
  "hints": [
   "`partitionFor`: `Math.floorMod(key.hashCode(), partitions)`. It stays in `0 until partitions` also for a negative hash.",
   "`decide`: return the stored answer for a known request ID. Grant when the holder is null or the same user, else reject. Store the answer before you return it.",
   "`handle`: for a `Requested`, look in `outcomes` first. For a `Credit`, `creditsApplied.add(msg.requestId)` returns false for a repeat: return early."
  ],
  "done_when": "All 19 tests in `ClaimsTest` and `TransfersTest` pass."
 },
 "drill": {
  "title": "Write the decider of one partition",
  "minutes": 5,
  "prompt": "Close the lab. Write `partitionFor` and `ClaimProcessor.decide` from memory. A known request ID gets its first answer. A free handle is granted, and each other claim is rejected with the holder. Then compare your code with the answer.",
  "answer": {"lang": "kotlin", "title": "Claims.kt (the answer)",
             "src": solution_slice(),
             "file": CLAIMS_SOLUTION}
 },
 "recap": [
  "A rule such as one owner for each handle needs one decider that answers the claims for that handle one at a time.",
  "A log split by a hash of the handle gives each handle one processor. The partition key is the rule: keyed by user ID, the log gave 937 extra owners.",
  "A transfer between two partitions needs no coordinator: one appended request, processors that decide from the log, and a request ID.",
  "A late answer heals and a wrong answer stays, so make integrity sure everywhere and pay for timeliness where a person waits.",
  "A rule that survives a merge of two copies needs no coordination. A unique value that the user picks and a balance with a floor need one decider."
 ],
 "quiz": [
  {"q": "A processor enforces \"each request ID is used one time per shop\". The log has 12 partitions, keyed by payment number. A resent request gets a new payment number. Tests find customers charged two times. Why?",
   "options": ["The processors handle more than one message at a time",
               "The two copies can land in two partitions, and each processor decides alone",
               "A partition does not keep its records in order",
               "Twelve partitions are too many for this rule"],
   "answer": 1,
   "why": "The key of the log is not the value of the rule. A resent request with a new payment number goes to another partition, where another processor with another table accepts it. Key the log by shop and request ID together. One partition is also correct, but each request then waits in one queue."},
  {"q": "Which incident is an integrity problem, not a timeliness problem?",
   "options": ["A read replica is 300 ms behind its leader",
               "A view builder skipped a record that it failed to read",
               "The shop screen shows a refund 40 seconds late",
               "A search finds a payment link 2 seconds after its cancel"],
   "answer": 1,
   "why": "The skipped record stays out of the view. Only a rebuild or a repair brings it back. The other three are copies that did not catch up yet, and each heals when the change arrives."},
  {"q": "Processor 1 sends `Credit(t-9, w-12, 800)`, crashes, restarts from its checkpoint and sends the credit again. What stops `w-12` from getting 1,600?",
   "options": ["Processor 3 checks the request ID `t-9` and drops the copy",
               "The idempotent producer of Kafka drops the second send",
               "The checkpoint records that the credit went out",
               "TCP drops the repeated message"],
   "answer": 0,
   "from": "derive-03",
   "why": "This is the end-to-end argument again. After a restart, the send is a new send, so the idempotent producer accepts it, and TCP drops repeats only inside one connection. The checkpoint is older than the credit, which is why the credit goes out again. Only the request ID, checked where the money moves, makes the copy harmless."},
  {"q": "Two regions accept writes alone and merge later. Which rule can each region check alone and still keep after the merge?",
   "options": ["A wallet balance stays at zero or more",
               "Handles that users pick are unique",
               "Each new payment points to a shop that exists",
               "Order numbers come in sequence with no gaps"],
   "answer": 2,
   "why": "Adding payments for existing shops is invariant confluent: a merge of two sets of valid payments cannot remove a shop. The other three fail: two regions each spend the last 50.00, give out one handle, or pick the same next number."},
  {"q": "In the lab, the claims go through a log keyed by user ID, with 8 partitions. What does the demo report?",
   "options": ["No duplicates, and the shortest p99 wait",
               "No duplicates, but a longer p99 wait than keyed by the handle",
               "937 duplicates, and no error from any component",
               "An error each time two processors grant one handle"],
   "answer": 2,
   "why": "On the test Mac, the design granted 1,137 handles for 200 names: 937 extra owners. The claims of two users for `@ana` went to two partitions, and each processor granted the handle from its own table. Nothing in the design can see the conflict, so nothing reports it."}
 ],
 "terms": [
  {"term": "Partition key", "plain": "The value that picks the partition of a record. Records with one key go to one processor, in order."},
  {"term": "Processor", "plain": "A program that reads one partition in order and decides each record from what it read."},
  {"term": "Timeliness", "plain": "A reader sees data that is up to date. A break is a stale read, and it heals."},
  {"term": "Integrity", "plain": "Nothing lost, made up or in conflict: each view agrees with the log. A break stays until a repair."},
  {"term": "Compensating action", "plain": "A later step that repairs a broken rule, such as a refund or a new booking."},
  {"term": "Invariant confluence", "plain": "A rule that two copies keep alone still holds after their changes merge, so it needs no coordination."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"A log cannot keep handles unique. For that you need a lock across all servers, or a database.\" Explain how a log keyed by the handle does it, what it costs, and the one mistake that breaks it.",
  "answer": "The rule needs one decider for each handle, and a log can give that. Each claim goes to the partition that a hash of its handle picks, so each claim for `@ana` lands in one partition. One processor reads that partition in order, grants the first claim and rejects the rest, and stores the answer under the request ID. Its table comes only from the partition, so after a crash it reads the partition again and decides the same way. Claims for other handles go to other partitions at the same time. The cost is timeliness: the phone appends its claim and waits for the answer. The mistake is a key other than the handle, such as the user ID. Then two processors each grant `@ana`, with no error."
 },
 "deeper": {
  "minutes": 10,
  "body": "Split a budget. A daily payout limit of 10,000.00 for each shop is a counter with a ceiling, so two regions cannot check it alone. Give each region a share, such as 5,000.00, and let a region that runs low ask the other for part of its share. \"Building on Quicksand\" calls a related method escrow. The fast path needs no coordination, and the rare path needs a little.\n\nA read is not a decision. A form that shows \"@ana is free\" reads a view, and the view can be stale. Show it as a hint, send the claim through the processor, and tell the user the real answer.\n\nOne partition orders only its own records. Nothing orders a claim on partition 0 against a transfer on partition 3. Take the rule \"a user holds at most three handles\". It needs the records of one user in one partition, or a later check that repairs.\n\nThe lesson \"Data integration: systems of record, lambda and kappa\" shows where one total order for all data stops. After that point, an order for each key is what you get."
 },
 "sources": [
  {"title": "Bailis et al.: Coordination Avoidance in Database Systems (VLDB 2014)", "url": BAILIS},
  {"title": "Bailis et al.: Feral Concurrency Control: An Empirical Investigation of Modern Application Integrity (SIGMOD 2015)", "url": FERAL},
  {"title": "Kleppmann, Beresford and Svingen: Online Event Processing (CACM, May 2019)", "url": OLEP},
  {"title": "Helland and Campbell: Building on Quicksand (CIDR 2009)", "url": QUICKSAND},
  {"title": "PostgreSQL 18: Unique indexes", "url": "https://www.postgresql.org/docs/18/indexes-unique.html"}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/derive04_stage.py)
from derive04_stage import STAGE
L["stage"] = STAGE

out = ROOT / "content/lessons/derive-04.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
