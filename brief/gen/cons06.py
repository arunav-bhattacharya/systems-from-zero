"""Lesson cons-06, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/cons06.py

The running example: a transfer of 100 from `A-1001` to `M-2001`, and the nightly payout job `settle` with an audit
`audit-0` on a server whose clock disagrees. CockroachDB 26.3.5 ran in Docker (the image that the old lesson pinned),
PostgreSQL 18.7 ran from labs/env/postgres.yml, and the lab is labs/sim/src/*/sfz/cons/l06/. Each number and each output
in the text comes from a run on the test Mac (Apple M2 Max) or from a source that the text names; see
brief/retrofit/cons-06.md. No stage: another agent adds it later.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, bars, figure

lab = "labs/sim/src"
read = lambda p: (ROOT / p).read_text()
MVCC_SOL = f"{lab}/solution/kotlin/sfz/cons/l06/Mvcc.kt"
DEMO = f"{lab}/demo/kotlin/sfz/cons/l06/demo/UncertaintyDemo.kt"
SPANNER = "https://www.usenix.org/conference/osdi12/technical-sessions/presentation/corbett"
CRDB_TXN = "https://docs.cockroachlabs.com/docs/stable/architecture/transaction-layer"
DSQL_CC = "https://docs.aws.amazon.com/aurora-dsql/latest/userguide/working-with-concurrency-control.html"
DSQL_LIM = "https://docs.aws.amazon.com/aurora-dsql/latest/userguide/CHAP_quotas.html"
TIDB_TSO = "https://docs.pingcap.com/tidb/stable/tso"
TIDB_OPT = "https://docs.pingcap.com/tidb/stable/optimistic-transaction"


def kfun(path, name):
    """One Kotlin function of a lab file, read from disk (from `fun name(` to its closing brace)."""
    src = read(path)
    start = src.rfind("\n", 0, src.index(f"fun {name}(")) + 1
    depth, i = 0, src.index("{", start)
    while True:
        depth += {"{": 1, "}": -1}.get(src[i], 0)
        if depth == 0:
            break
        i += 1
    lines = src[start:i + 1].splitlines()
    pad = min(len(l) - len(l.lstrip()) for l in lines if l.strip())
    return "\n".join(l[pad:] for l in lines) + "\n"


def sh(title, src):
    return {"lang": "bash", "title": title, "src": src.strip() + "\n"}


def demo(arg):
    return f"./gradlew :sim:demo -Pmain=sfz.cons.l06.demo.UncertaintyDemoKt -Pargs='{arg}' --console=plain -q"


def demo_code(*args):
    return {"lang": "bash", "title": "in labs/", "src": "\n".join(demo(a) for a in args) + "\n", "run": demo(args[0]), "file": DEMO}


# ------------------------------------------------------------------ part 1
S0 = """A distributed SQL database splits a table into key ranges and copies each range with Raft. Two-phase commit joins the ranges, and one timestamp stamps each commit.

The example is a transfer of 100 from the account `A-1001` to the shop account `M-2001`. In a big payments app, the two rows are on different machines. The app still sends one `BEGIN ... COMMIT`, and it sees all of the transfer or none of it. Spanner, CockroachDB, TiDB and Aurora DSQL work like this.

Four ideas of earlier lessons make the stack:

1. Key ranges. The keys of a table are cut into ranges, and each range lives on a few servers. In the box, a split at `'M'` puts the two accounts in ranges 87 and 88.
2. One Raft group for each range. Each range has its own leader, and the lesson "Consensus with Raft" gives its rules. CockroachDB calls the serving copy the leaseholder.
3. Two-phase commit across ranges. The transfer writes provisional values, called intents, in both ranges. Then one transaction record says commit or abort. The record and the intents are Raft writes, so the coordinator that dies in the lesson "Atomic commit across machines" leaves no lost decision.
4. Versions with a timestamp. Each range keeps old versions of its rows. A reader takes a snapshot at a timestamp T and sees each commit at or below T.

In the box, both rows of the transfer carry the same commit timestamp, although they are in two ranges. On one machine, a counter gives that number. On many machines, two questions stay. Which server gives out the timestamps? Does a higher timestamp mean later in real time? The next parts give three answers.

Next action: run the box, and compare the two values of `crdb_internal_mvcc_timestamp`."""

TRY0 = sh("in any terminal", """
docker run -d --name cons06-crdb -m 1g cockroachdb/cockroach:v26.3.5 start-single-node --insecure --cache=128MiB --max-sql-memory=128MiB
sql() { docker exec -i cons06-crdb ./cockroach sql --insecure -e "$1"; }
sql "CREATE TABLE accounts (id STRING PRIMARY KEY, balance INT NOT NULL);"
sql "INSERT INTO accounts VALUES ('A-1001', 500), ('M-2001', 0);"
sql "ALTER TABLE accounts SPLIT AT VALUES ('M');"
sql "SELECT start_key, end_key, range_id, lease_holder, replicas FROM [SHOW RANGES FROM TABLE accounts WITH DETAILS];"
sleep 10
sql "BEGIN; UPDATE accounts SET balance = balance - 100 WHERE id = 'A-1001'; UPDATE accounts SET balance = balance + 100 WHERE id = 'M-2001'; COMMIT;"
sql "SELECT id, balance, crdb_internal_mvcc_timestamp FROM accounts;"
sql "SELECT id, balance FROM accounts AS OF SYSTEM TIME '-10s';"
sql "SHOW TRANSACTION ISOLATION LEVEL;"
""")


def fig0(wide):
    W = 700 if wide else 340
    s = Svg(W, 262 if wide else 278, "Two ranges side by side. Range 87 holds A-1001 with balance 400, range 88 holds M-2001 "
            "with balance 100. Each new version points to one commit timestamp, 1797788376256694125.0, the accent. Below "
            "it, the transaction record says COMMITTED.")
    cw = 300 if wide else 152
    xs = [W / 2 - cw - 20, W / 2 + 20] if wide else [W / 2 - cw - 8, W / 2 + 8]
    for k, (rid, key, bal) in enumerate([("range 87", "A-1001", "400"), ("range 88", "M-2001", "100")]):
        x = xs[k]
        s.rect(x, 8, cw, 96, "card ghost")
        s.text(x + cw / 2, 30, rid + ((", keys < 'M'" if k == 0 else ", keys ≥ 'M'") if wide else ""), "cap mute")
        s.card(x + 12, 42, cw - 24, 46, key, "lilac", sub=f"balance {bal}")
        s.line(x + cw / 2, 104, W / 2 + (-40 if k == 0 else 40), 124, "ln-r")
    tw_ = 300 if wide else 240
    s.card(W / 2 - tw_ / 2, 126, tw_, 46, "one commit timestamp", "acc",
           sub="1797788376256694125.0" if wide else "…376256694125.0")
    s.line(W / 2, 172, W / 2, 192, "ln", True)
    s.card(W / 2 - tw_ / 2, 196, tw_, 46 if wide else 62, "transaction record", "stone",
           sub="COMMITTED, one Raft write" if wide else "COMMITTED")
    return s.svg()


FIG0 = figure(
    "Two rows in two ranges commit at one timestamp",
    "The transfer of the box after its commit: two ranges, one version in each, and the record that decided them.",
    fig0(True), fig0(False),
    "Run on the test Mac with CockroachDB 26.3.5 in Docker. The timestamp is nanoseconds of wall time, then a counter after the dot.")

# ------------------------------------------------------------------ part 2
S1 = """Let one server give out every timestamp. Then the numbers follow real time, and a read that starts after a commit sees it.

First, the problem. Each server has its own clock, and the lesson on wall clocks and NTP showed that two clocks disagree. In the lab, the server `settle` pays batch 1 of the nightly payout, and its clock runs 10 ms fast. The server `audit-0` runs an audit, a report that checks the books, and its clock runs 10 ms slow.

`settle` stamps batch 1 with its clock, 10. The client hears "paid" at 8 ms of true time. One millisecond later, the audit starts with its clock at -1. It reads each version at or below -1, so batch 1 looks like the future. The audit reads `payouts = 0`, for a batch that was paid before it began. That is a stale read.

The simplest fix is a timestamp oracle: one server that gives out each timestamp, and the number grows each time. TiDB works this way. Its Placement Driver, PD, gives out each timestamp. The TiDB docs give the format: 46 bits of Unix milliseconds, then an 18-bit counter. The counter separates timestamps of one millisecond, and it also covers a clock that steps back.

A TiDB transaction gets `start_ts` from PD, and reads the snapshot at it. It writes its rows across ranges with two-phase commit. During the commit, it gets `commit_ts` from PD. An audit that starts after the commit asks PD after it, so its `start_ts` is higher than the `commit_ts`. The audit sees the batch.

The price is the oracle. Each transaction makes one or two round trips to one leader. A standby can take over, but the work does not spread. When the app runs far from PD, each round trip adds the network delay between them.

Next action: run the box, and find the line where the audit misses batch 1."""

TRY1 = demo_code("trust")


def fig1(wide):
    return sequence(
        "Sequence with three parties: the transfer, the PD oracle and the audit. The transfer asks PD for a start "
        "timestamp s, writes intents with two-phase commit, and asks PD for a commit timestamp c. The client is told. "
        "Then the audit asks PD and gets r, which is higher than c, so its snapshot holds the transfer.",
        [(("transfer", "transfer"), "sky"), (("PD (oracle)", "PD"), "lilac"), (("audit", "audit"), "sky")],
        [("call", 0, 1, ("start_ts?", "start_ts?")),
         ("reply", 1, 0, "s"),
         ("note", 0, ("two-phase commit", "2PC"), "stone", ("intents in both ranges", "intents")),
         ("call", 0, 1, ("commit_ts?", "commit_ts?")),
         ("reply", 1, 0, "c"),
         ("note", 0, ("client told: paid", "told: paid"), "stone"),
         ("call", 2, 1, ("start_ts?", "start_ts?")),
         ("reply*", 1, 2, ("r, and r > c", "r > c")),
         ("note", 2, ("snapshot at r", "snapshot at r"), "mint", ("sees the transfer", "sees it"))], wide=wide)


FIG1 = figure(
    "The oracle gives the later audit a higher number",
    "The calls of one transfer and one audit to PD, the oracle of TiDB, from the top to the bottom.",
    fig1(True), fig1(False),
    "From the TiDB docs on TSO and on the steps of a transaction. Not measured: no TiDB ran on the test Mac.")

# ------------------------------------------------------------------ part 3
S2 = """Spanner gives each server a clock that reports its own error, and each writer waits until its commit timestamp is surely past.

Spanner (Google, 2012) has no oracle. Each server stamps commits from its own clock, with TrueTime. `TT.now()` returns an interval, `[earliest, latest]`, and the true time is inside it. Half its width is ε, the bound on the error. GPS receivers and atomic clocks in each data centre keep ε small. The 2012 paper gives ε as a sawtooth from about 1 to 7 ms, so about 4 ms most of the time.

A write transaction takes locks and runs two-phase commit across the Paxos groups of its ranges. Its coordinator picks a timestamp at `TT.now().latest`, the top of the interval. Then comes the rule called **commit wait**. The coordinator tells no one about the commit until `TT.now().earliest` passes the timestamp. The wait is about 2ε.

When the client hears "committed", the timestamp is in the past on each clock. An audit that starts later reads at `TT.now().latest` of its own server. That is at or above the true time, so it is above the commit. Spanner calls this external consistency. The lesson "Consistency models" calls it strict serializability.

The box runs the same two servers as part 2 with ε = 10 ms. `settle` picks 20, its clock plus ε. The commit record is copied at 8 ms. The client is told at 20 ms, when the earliest time reaches 20. The audit starts at 21 ms, reads at 21 and sees batch 1.

Spanner runs the wait while Paxos copies the commit record, so only the extra part shows. In the box, `commitwait 3` gives a wait of 6 ms, and the 8 ms commit hides all of it. The paper measured commit wait at about 5 ms and Paxos at about 9 ms.

Next action: run the box, and find the two times of `settle`: decided and told."""

TRY2 = demo_code("commitwait", "commitwait 3")


def fig2(wide):
    return sequence(
        "Sequence with settle, the two ranges and audit-0. settle picks timestamp 20 from TrueTime latest, writes intents "
        "at 20 at 4 ms, and the commit is decided at 8 ms. Then settle waits, the accent, until TrueTime earliest reaches "
        "20, and tells the client at 20 ms. The audit reads at 21 and sees payouts 1 and ledger 1.",
        [(("settle (+10 ms)", "settle"), "sky"), (("payouts, ledger", "ranges"), "lilac"), (("audit-0 (−10 ms)", "audit-0"), "sky")],
        [("note", 0, ("ts 20 = TT latest", "ts 20"), "stone", ("t = 0 ms", "t = 0")),
         ("call", 0, 1, ("intents at 20", "intents at 20")),
         ("note", 0, ("decided", "decided"), "stone", ("t = 8 ms", "t = 8")),
         ("note", 0, ("commit wait", "wait"), "acc", ("until earliest ≥ 20", "to 20 ms")),
         ("note", 0, ("client told", "told"), "stone", ("t = 20 ms", "t = 20")),
         ("call", 2, 1, ("read at 21", "read at 21")),
         ("reply", 1, 2, ("payouts 1, ledger 1", "1, 1"))], wide=wide)


FIG2 = figure(
    "Commit wait holds the answer until 20 ms",
    "One payout and one audit under commit wait, with ε = 10 ms, from the top to the bottom. Times are true time.",
    fig2(True), fig2(False),
    "Run on the test Mac: `UncertaintyDemo commitwait`, simulated time, Kotlin on JDK 21. The clock offsets are fixed in the demo.")

# ------------------------------------------------------------------ part 4 (video)
S3 = """CockroachDB lets writers stamp from their own clocks with no wait. A reader that finds a value it cannot place moves its own timestamp up past it.

CockroachDB runs on ordinary servers, which it calls nodes, with clocks set by NTP. That error is too large for a commit wait on each write. So it uses two ideas.

The first is a hybrid logical clock (HLC), from the lesson "Ordering without a shared clock". A timestamp is wall time plus a counter. A node that gets a higher timestamp in a message moves its clock up to it. The box of part 1 showed one: nanoseconds, a dot, then the counter.

The second is a bound on how far two clocks disagree, the max offset. The log of the box gives `max offset 500000000` nanoseconds: 500 ms. The bound is enforced. The CockroachDB docs say that a node off from at least half of the other nodes by 80% of the max offset crashes at once.

A read at T knows that a value above T plus the bound came after it began. A value between T and that top is in the read's uncertainty interval. It can be a commit from before the read, on a node with a fast clock. So the read moves its timestamp above the value. It checks its earlier reads at the new timestamp, and goes on if they still hold. If not, the transaction retries.

The box runs part 2 again under these rules.

`settle` stamps 10 and tells the client at 8 ms, with no wait. The audit reads at -1, and its window goes to 19. Batch 1, at 10, is inside it. The audit restarts at 10 and reads `payouts = 1`. It took 4 ms, not 2. The top of the window stays at 19, so the restarts end.

The docs give the limit. The default level is serializable, also with skew. Skew past the bound can break linearizability on one key between dependent transactions.

Next action: run the box, and find the read timestamp, the top of the window and the restart."""

TRY3 = demo_code("restart", "restart 1")


def fig3(wide):
    return sequence(
        "Sequence with settle, the two ranges and audit-0. settle stamps batch 1 at 10 and tells the client at 8 ms. The "
        "audit reads at -1 with a window up to 19. The ranges answer that version 10 is uncertain. The audit restarts at "
        "10, the accent, reads again and gets payouts 1 and ledger 1.",
        [(("settle (+10 ms)", "settle"), "sky"), (("payouts, ledger", "ranges"), "lilac"), (("audit-0 (−10 ms)", "audit-0"), "sky")],
        [("call", 0, 1, ("intents at 10", "intents at 10")),
         ("note", 0, ("client told", "told"), "stone", ("t = 8 ms, no wait", "t = 8")),
         ("note", 2, ("read at −1", "read at −1"), "stone", ("window up to 19", "up to 19")),
         ("call", 2, 1, ("read at −1", "read")),
         ("reply", 1, 2, ("10 is in the window", "10: uncertain")),
         ("note", 2, ("restart at 10", "restart at 10"), "acc", ("top stays 19", "top 19")),
         ("call", 2, 1, ("read at 10", "read at 10")),
         ("reply", 1, 2, ("payouts 1, ledger 1", "1, 1"))], wide=wide)


FIG3 = figure(
    "The audit restarts at 10, inside its window",
    "One payout and one audit under the CockroachDB rule, with clocks within 10 ms, from the top to the bottom.",
    fig3(True), fig3(False),
    "Run on the test Mac: `UncertaintyDemo restart`, simulated time. The 500 ms max offset is from the log of CockroachDB 26.3.5.")

# ------------------------------------------------------------------ part 5
S4 = """Aurora DSQL takes no locks during a transaction. It checks for clashes once, at commit, and the second writer of a row gets error 40001.

Aurora DSQL is a distributed SQL service of Amazon Web Services that speaks PostgreSQL. Its docs say that a transaction reads a snapshot taken at `BEGIN`, and its writes wait until `COMMIT`. At commit, a step called adjudication checks if another transaction wrote the same rows first. If one did, the later transaction gets SQLSTATE `40001`, with the code `OC000`. The app retries it.

Nothing waits on a lock, so there are no deadlocks. `SELECT ... FOR UPDATE` counts as a write of the row when the check runs. A hot row, such as the balance of a busy shop, turns into a retry loop: one writer wins at a time.

The level is snapshot isolation, the only level of DSQL. It is the `REPEATABLE READ` of PostgreSQL, so you can try its rules in the lab PostgreSQL. In the box, two transactions add to the balance of `m-cafe`. The second commits first, and the first gets `40001` at its `UPDATE`. PostgreSQL finds the clash at the write; DSQL finds it at commit.

The second half of the box is the hole. Two fee limits of 300 each have a rule: the sum stays at 300 or more. Each transaction reads the sum, 600, and lowers a different limit by 250. Both commit, and the sum is 100. That is write skew, from the lesson "Write skew and phantoms". Snapshot isolation checks only rows that both wrote.

The DSQL docs also give limits: 3,000 changed rows, 10 MiB of changes and 5 minutes for one transaction. So distributed SQL does not mean serializable. Read the isolation level in the docs of each product.

Next action: run the box, and find the error code and the final sum of the limits."""

TRY4 = sh("in labs/", """
docker compose -f env/postgres.yml up -d --wait
psql() { docker compose -f env/postgres.yml exec -T db psql -U sfz "$@"; }
psql -c "CREATE TABLE balances (id text PRIMARY KEY, balance_minor int NOT NULL); INSERT INTO balances VALUES ('m-cafe', 0);"
psql -c "CREATE TABLE fee_limits (id text PRIMARY KEY, max_minor int NOT NULL); INSERT INTO fee_limits VALUES ('card', 300), ('wallet', 300);"
printf '%s\\n' '\\set VERBOSITY verbose' 'BEGIN ISOLATION LEVEL REPEATABLE READ;' "SELECT balance_minor FROM balances WHERE id = 'm-cafe';" 'SELECT pg_sleep(3);' "UPDATE balances SET balance_minor = balance_minor + 300 WHERE id = 'm-cafe';" 'COMMIT;' | psql 2>&1 | grep ERROR &
sleep 1; psql -c "UPDATE balances SET balance_minor = balance_minor + 450 WHERE id = 'm-cafe';"; wait
printf '%s\\n' 'BEGIN ISOLATION LEVEL REPEATABLE READ;' 'SELECT sum(max_minor) FROM fee_limits;' 'SELECT pg_sleep(3);' "UPDATE fee_limits SET max_minor = max_minor - 250 WHERE id = 'card';" 'COMMIT;' | psql -q -t &
sleep 1; printf '%s\\n' 'BEGIN ISOLATION LEVEL REPEATABLE READ;' 'SELECT sum(max_minor) FROM fee_limits;' "UPDATE fee_limits SET max_minor = max_minor - 250 WHERE id = 'wallet';" 'COMMIT;' | psql -q -t; wait
psql -c "SELECT sum(max_minor) FROM fee_limits;"
docker compose -f env/postgres.yml down -v
""")


def fig4(wide):
    return sequence(
        "Sequence with transaction T1, the adjudicator and transaction T2. Both take a snapshot at BEGIN and write the "
        "row m-cafe with no lock. T1 sends COMMIT first and is committed. T2 sends COMMIT and gets SQLSTATE 40001 with "
        "OC000, the accent, and the app retries it.",
        [(("T1", "T1"), "sky"), (("adjudicator", "adjudicator"), "lilac"), (("T2", "T2"), "sky")],
        [("note", 0, ("snapshot at BEGIN", "snapshot"), "stone", ("writes m-cafe", "m-cafe")),
         ("note", 2, ("snapshot at BEGIN", "snapshot"), "stone", ("writes m-cafe", "m-cafe")),
         ("call", 0, 1, ("COMMIT", "COMMIT")),
         ("reply", 1, 0, ("committed", "ok")),
         ("call", 2, 1, ("COMMIT", "COMMIT")),
         ("reply*", 1, 2, ("40001, OC000", "40001")),
         ("note", 2, ("app retries", "retry"), "stone")], wide=wide)


FIG4 = figure(
    "The second writer of a row gets 40001 at commit",
    "Two DSQL transactions that write the same row, from the top to the bottom.",
    fig4(True), fig4(False),
    "From the Aurora DSQL docs on concurrency control. Not measured: DSQL is a cloud service. The box runs the same level in PostgreSQL 18.7.")

# ------------------------------------------------------------------ part 6
S5 = """Each design pays for the order of time in a different place: the writer waits, the reader restarts, or each transaction calls one server.

The box runs 10 simulated seconds of traffic: one payout job and 4 auditors on servers with clocks spread across the bound. It does this for each policy and for each bound ε. The figure shows ε = 10 ms.

Read the table of the box by its columns:

1. Trusting the clocks keeps writes at 8 ms. At ε = 10, 283.8 audits of 1,000 are stale.
2. Commit wait has no stale audit. Each write takes the larger of 8 ms and 2ε: 20 ms at ε = 10, and 500 ms at ε = 250. Audits slow down too, because they wait on intents that the wait holds back.
3. Restarts have no stale audit and no write wait. At ε = 10, 565.4 audits of 1,000 restart, and an audit takes 4.6 ms, not 2.3.

The bound on the clock error sets the price, and not the reading of the clock. So Spanner, with a small ε from special clocks, can wait. CockroachDB, with a bound of 500 ms, cannot. It lets the reader pay, and only for reads of rows written inside the window.

Here is where each design of this lesson charges for the transfer:

| System | Timestamp from | A write pays | A read pays | Default level |
|---|---|---|---|---|
| TiDB | one oracle (PD) | two trips to PD, 2PC | one trip to PD | snapshot |
| Spanner | TrueTime | commit wait, about 2ε | a wait on recent writes | serializable |
| CockroachDB | HLC, max offset | no wait | a restart in the window | serializable |
| Aurora DSQL | check at commit | one check | nothing more | snapshot only |

Each design also pays one consensus round for each write. One PostgreSQL server pays one flush to disk. Buy the distributed one for data that does not fit on one machine, or to keep working when a region is lost.

Next action: run the box, and find the first ε where trusting the clocks gives stale audits."""

TRY5 = demo_code("sweep")

SW = [("trust: write", 8.0, "8.0 ms", "stone"), ("restart: write", 8.0, "8.0 ms", "stone"),
      ("commit wait: write", 20.0, "20.0 ms", "stone"), ("trust: audit", 2.3, "2.3 ms", "lilac"),
      ("restart: audit", 4.6, "4.6 ms", "lilac"), ("commit wait: audit", 4.5, "4.5 ms", "lilac")]
SWLBL = ("Bars at a clock bound of 10 ms. Write time: trust 8.0 ms, restart 8.0 ms, commit wait 20.0 ms, the accent. "
         "Audit time: trust 2.3 ms, restart 4.6 ms, commit wait 4.5 ms.")
FIG5 = figure(
    "At a 10 ms bound, commit wait makes writes 20 ms",
    "Mean write and audit time for each policy, in ms, over 10 simulated seconds with ε = 10 ms.",
    bars(SW, 20, SWLBL, 2), bars(SW, 20, SWLBL, 2, wide=False),
    "Run on the test Mac: `UncertaintyDemo sweep`, simulated time. Trusting the clocks gave 283.8 stale audits of 1,000 at this bound.")

# ------------------------------------------------------------------ the record
SWEEP_OUT = """10 s of traffic: one settlement job, 4 auditors. Per policy and clock bound (epsilon, ms):
policy        eps   stale/1000   restarts/1000   write ms   audit ms
TRUST_CLOCK     0          0.0             0.0        8.0        3.2
TRUST_CLOCK     1          0.0             0.0        8.0        3.2
TRUST_CLOCK     5         16.6             0.0        8.0        2.4
TRUST_CLOCK    10        283.8             0.0        8.0        2.3
TRUST_CLOCK   250        767.7             0.0        8.0        2.2
COMMIT_WAIT     5          0.0             0.0       10.0        2.8
COMMIT_WAIT    10          0.0             0.0       20.0        4.5
COMMIT_WAIT   250          0.0             0.0      500.0       12.7
RESTART         5          0.0           270.2        8.0        3.8
RESTART        10          0.0           565.4        8.0        4.6
RESTART       250          0.0           821.7        8.0        5.3"""

L = {
 "id": "cons-06",
 "format": 2,
 "title": "Distributed SQL: Spanner, CockroachDB and Aurora DSQL",
 "minutes": 75,
 "goal": "By the end, you can name the four parts of a distributed SQL database. You can also say how TiDB, Spanner, CockroachDB and Aurora DSQL order transactions in time, and what each one costs.",
 "before": [
  {"id": "txn-07", "idea": "Two-phase commit writes a decision once all participants voted yes, and a lost coordinator leaves them waiting with locks."},
  {"id": "dist-03", "idea": "Two clocks disagree, and a reading says nothing about its own error."},
  {"id": "cons-04", "idea": "A Raft group gives one order to the writes of its data, and it survives the loss of a minority."}
 ],
 "warmup": {
  "q": "Two servers' clocks differ by up to 20 ms. A payment commits on server W, stamped with W's clock, and the client hears \"paid\". One millisecond later, a report on server R reads each version at or below R's clock. What can the report see?",
  "options": ["Always the payment, because it committed before the report started",
              "The old balance, if R's clock is behind W's: the report's time can be below the payment's stamp",
              "Half of the payment, because the two servers disagree",
              "An error, because the clocks disagree"],
  "answer": 1,
  "why": "In the lab, the payment got the stamp 10 from a fast clock, and the report read at -1 from a slow clock. It read `payouts = 0` for a batch that was paid. One timestamp for both rows keeps the report from seeing half of it. It does not make the stamp agree with real time."
 },
 "sections": [
  {"h": "Four layers under one transfer", "body": S0, "figure": FIG0,
   "refs": [{"title": "CockroachDB: Transaction layer", "url": CRDB_TXN, "kind": "docs"}],
   "try": {"title": "Two ranges, one commit timestamp", "minutes": 6,
    "steps": ["Start CockroachDB 26.3.5 with the first line, and define `sql` with the second. Wait 8 seconds.",
              "Create the accounts, split the table at 'M', and list the ranges.",
              "Predict: do the two rows, in two ranges, get the same timestamp? Run the transfer and read them.",
              "Read the table as of 10 seconds ago and the level. Then run `docker rm -f cons06-crdb`."],
    "code": TRY0,
    "expect": "```text\nstart_key\tend_key\trange_id\tlease_holder\treplicas\n<before:/Table/84>\t\"…/1/\"\"M\"\"\"\t87\t1\t{1}\n\"…/1/\"\"M\"\"\"\t<after:/Max>\t88\t1\t{1}\nid\tbalance\tcrdb_internal_mvcc_timestamp\nA-1001\t400\t1797788376256694125.0000000000\nM-2001\t100\t1797788376256694125.0000000000\nid\tbalance\nA-1001\t500\nM-2001\t0\ntransaction_isolation\nserializable\n```\n\nThe split made ranges 87 and 88, each with node 1 as leaseholder and only replica. Both rows carry the same commit timestamp. The read `AS OF SYSTEM TIME '-10s'` is a snapshot from before the transfer. The box leaves out the `CREATE TABLE`, `INSERT` and `COMMIT` lines. Range ids and timestamps are different on your computer."}},
  {"h": "One server hands out each timestamp", "body": S1, "figure": FIG1,
   "refs": [{"title": "TiDB: Timestamp Oracle (TSO)", "url": TIDB_TSO, "kind": "docs"},
            {"title": "TiDB: Optimistic transactions (start_ts, commit_ts)", "url": TIDB_OPT, "kind": "docs"}],
   "try": {"title": "Watch a fast clock hide a payment", "minutes": 3,
    "steps": ["Open `UncertaintyDemo.kt`: one payout across two ranges, and one audit 1 ms after the client hears \"paid\".",
              "Predict what the audit reads, then run the box from the `labs` folder."],
    "code": TRY1,
    "expect": "```text\nTRUST_CLOCK, clocks within 10 ms of true time: settle runs 10 ms ahead, audit-0 10 ms behind\nt=    0  settle   batch 1: commit timestamp 10 (its clock reads 10)\nt=    4  settle   intents for batch 1 written to payouts and ledger at 10\nt=    8  settle   commit record replicated: batch 1 is decided\nt=    8  settle   client told: batch 1 is paid (8 ms)\nt=    9  audit-0  audit starts: read timestamp -1 (clock -1)\nt=   11  audit-0  reads payouts = 0, ledger = 0\nSTALE: batch 1 was acknowledged before this audit began, and the audit missed it\n```\n\nThe audit missed a paid batch, though it saw both ranges agree. The demo runs on simulated time, so the output is the same on your computer."}},
  {"h": "Spanner: wait out the clock error", "body": S2, "figure": FIG2,
   "refs": [{"title": "Corbett et al.: Spanner (OSDI 2012)", "url": SPANNER, "kind": "read"}],
   "try": {"title": "Watch commit wait", "minutes": 4,
    "steps": ["Run `commitwait`. Find when the commit is decided and when the client is told.",
              "Predict: does a 3 ms bound add any wait to an 8 ms commit? Run `commitwait 3`."],
    "code": TRY2,
    "expect": "```text\nCOMMIT_WAIT, clocks within 10 ms of true time: settle runs 10 ms ahead, audit-0 10 ms behind\nt=    0  settle   batch 1: commit timestamp 20 (its clock reads 10)\nt=    4  settle   intents for batch 1 written to payouts and ledger at 20\nt=    8  settle   commit record replicated: batch 1 is decided\nt=   20  settle   commit wait over: TrueTime earliest is now 20, so 20 has surely passed\nt=   20  settle   client told: batch 1 is paid (20 ms)\nt=   21  audit-0  audit starts: read timestamp 21 (clock 11)\nt=   23  audit-0  reads payouts = 1, ledger = 1\nfresh: the audit sees batch 1 (0 restart(s), waited 0 ms)\n```\n\nWith `commitwait 3`, the timestamp is 6 and the client is told at 8 ms: the wait of 6 ms hides behind the copy.\n\n```text\nt=    0  settle   batch 1: commit timestamp 6 (its clock reads 3)\nt=    8  settle   client told: batch 1 is paid (8 ms)\n```"}},
  {"h": "CockroachDB: the reader restarts", "body": S3, "figure": FIG3,
   "refs": [{"title": "CockroachDB: Transaction layer", "url": CRDB_TXN, "kind": "docs"}],
   "try": {"title": "Restart above an uncertain value", "minutes": 4,
    "steps": ["Run `restart`. Find the read timestamp, the top of the window, and the restart.",
              "Predict: with clocks within 1 ms, is batch 1 inside the window? Run `restart 1`."],
    "code": TRY3,
    "expect": "```text\nRESTART, clocks within 10 ms of true time: settle runs 10 ms ahead, audit-0 10 ms behind\nt=    0  settle   batch 1: commit timestamp 10 (its clock reads 10)\nt=    4  settle   intents for batch 1 written to payouts and ledger at 10\nt=    8  settle   commit record replicated: batch 1 is decided\nt=    8  settle   client told: batch 1 is paid (8 ms)\nt=    9  audit-0  audit starts: read timestamp -1 (clock -1), uncertain up to 19\nt=   11  audit-0  finds a version it can't place: restarts at 10\nt=   13  audit-0  reads payouts = 1, ledger = 1\nfresh: the audit sees batch 1 (1 restart(s), waited 0 ms)\n```\n\nWith `restart 1`, the audit reads at 8 with a window up to 10. Batch 1, at 1, is below the read timestamp, so there is no restart:\n\n```text\nt=    9  audit-0  audit starts: read timestamp 8 (clock 8), uncertain up to 10\nfresh: the audit sees batch 1 (0 restart(s), waited 0 ms)\n```"}},
  {"h": "Aurora DSQL: one check at commit", "body": S4, "figure": FIG4,
   "refs": [{"title": "Aurora DSQL: Concurrency control", "url": DSQL_CC, "kind": "docs"},
            {"title": "Aurora DSQL: Quotas and limits", "url": DSQL_LIM, "kind": "docs"}],
   "try": {"title": "Snapshot isolation in PostgreSQL", "minutes": 5,
    "steps": ["From the `labs` folder, start the lab PostgreSQL 18.7, define `psql` and make the two tables.",
              "Run the two balance updates. Predict which one fails, and with which code.",
              "Run the two fee-limit transactions. Predict the final sum, then read it and run `down -v`."],
    "code": TRY4,
    "expect": "```text\nUPDATE 1\nERROR:  40001: could not serialize access due to concurrent update\n 600\n 600\n sum\n-----\n 100\n```\n\nThe box leaves out the `CREATE TABLE`, `INSERT` and blank lines. The second balance update committed first, and the first got `40001`. Both fee-limit transactions read 600, and both committed: the sum is 100, below the rule of 300."}},
  {"h": "What each design costs", "body": S5, "figure": FIG5,
   "refs": [{"title": "Corbett et al.: Spanner (OSDI 2012)", "url": SPANNER, "kind": "read"},
            {"title": "TiDB: Transaction isolation levels", "url": "https://docs.pingcap.com/tidb/stable/transaction-isolation-levels", "kind": "docs"}],
   "try": {"title": "Price the clock bound", "minutes": 4,
    "steps": ["Predict how the write time grows with ε under commit wait, and which column grows under restarts.",
              "Run `sweep` from the `labs` folder.",
              "Find the first ε with stale audits, and the first ε where commit wait shows."],
    "code": TRY5,
    "expect": "```text\n" + SWEEP_OUT + "\n```\n\nThe box shows some of the 24 rows. Trusting the clocks gives stale audits from ε = 5. Commit wait shows from ε = 5, where 2ε passes the 8 ms commit. Restarts cost writes nothing."}}
 ],
 "analogy": "Picture the shop with two tills from the lesson on clocks. Till A prints receipts 10 seconds fast, and till B 10 seconds slow. An auditor at till B counts each receipt with a time before the time on till B. A sale at till A, made before the audit, can carry a later time and be left out.\n\nThe three fixes are three shop rules. A head office prints every time (the oracle). Each till holds each receipt until its time is surely past (commit wait). The auditor counts again when a receipt is within 20 seconds of the audit (the restart).\n\nThe picture breaks on the size: a person notices 10 seconds, and servers do this in milliseconds, thousands of times a second.",
 "in_your_world": "You meet these designs when a team moves off one PostgreSQL server for scale or for a region. In a JVM service, a CockroachDB or DSQL client gets SQLSTATE 40001 more often than on PostgreSQL. So wrap each transaction in a retry loop, and make it idempotent. Read the isolation level of the product, and test write skew in your own rules.",
 "mistake": "The usual mistake is to read \"distributed SQL\" as \"serializable\". TiDB gives snapshot isolation under the name REPEATABLE READ, and Aurora DSQL has no other level. In the box, two transactions at that level each lowered a fee limit, and the sum fell from 600 to 100. Read the level in the docs, and use `SELECT ... FOR UPDATE` on the rows of a rule.",
 "worked": {
  "title": "Work out the clock price from the bound",
  "steps": [
   {"say": "Write the two costs. Two clocks within ε of the true time can differ by 2ε. The copy of the commit hides part of the wait.", "lang": "text",
    "code": "commit wait shown = max(0, 2 * eps - replicationMs)\nuncertainty window = 2 * eps   (the lab; CockroachDB uses its max offset)"},
   {"say": "The lab: replication takes 8 ms. Check the formula against the write times of the sweep.", "lang": "text",
    "code": "eps =  3 ms: max(0,   6 - 8) = 0   -> write 8 ms   (commitwait 3: told at 8)\neps = 10 ms: max(0,  20 - 8) = 12  -> write 20 ms  (sweep: 20.0)\neps = 250 ms: max(0, 500 - 8) = 492 -> write 500 ms (sweep: 500.0)"},
   {"say": "Spanner in 2012: ε about 4 ms, Paxos about 9 ms. The formula gives no wait. The paper measured about 5 ms of commit wait, so treat the formula as a lower bound.", "lang": "text",
    "code": "formula:  max(0, 8 - 9) = 0 ms\nmeasured: about 5 ms of commit wait (one replica, Table 3)"},
   {"say": "CockroachDB's default bound is 500 ms. A commit wait of 2 x 500 ms on each write is too slow, so the reader pays instead, and only in the window.", "lang": "text",
    "code": "max offset 500 ms -> commit wait would add about 1,000 ms to each write\n                 -> no wait; reads of rows written inside the window can restart"}
  ]
 },
 "lab": {
  "title": "Commit timestamps on clocks that disagree",
  "minutes": 20,
  "needs": ["JDK 21"],
  "files": [f"{lab}/main/kotlin/sfz/cons/l06/Mvcc.kt", f"{lab}/main/kotlin/sfz/cons/l06/Transactions.kt",
            f"{lab}/main/kotlin/sfz/cons/l06/Clocks.kt", f"{lab}/main/kotlin/sfz/cons/l06/Sim.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.cons.l06.*'",
  "steps": [
   "Read `Clocks.kt` and the given half of `Transactions.kt`. Run the tests: on the test Mac, all 14 failed.",
   "Write `Range.read` in `Mvcc.kt`. The 3 tests of `RangeTest` pass.",
   "Write `commitTimestamp` and `commitWait`. The commit-wait test passes with exactly 20 ms.",
   "Write `audit`: one round trip, read both ranges, wait on an intent, restart above an uncertain value.",
   "Run all 14. The 2 property tests run 60 random seeds and bounds each."
  ],
  "hints": [
   "In `Range.read`, check intents before uncertainty. An intent can commit below your timestamp later.",
   "For RESTART the window is `readTs + 2 * epsilonMs`: the writer can be ε ahead, and you ε behind.",
   "When you restart, move `readTs` up to the uncertain timestamp, and keep the top of the window.",
   "A wait on an intent sleeps 1 ms with no new round trip; a restart costs `rttMs`. The exact-time tests need that difference."
  ],
  "done_when": "All 14 tests in `sfz.cons.l06` pass."
 },
 "drill": {
  "title": "Write the read rule from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write `read(key, readTs, limit)` for one range that keeps old versions. Block on an intent at or below the limit. Report a committed version in (readTs, limit] as uncertain. Else return the newest committed version at or below readTs.\n\nThen compare with the answer.",
  "answer": {"lang": "kotlin", "title": "Mvcc.kt (reference answer)", "src": kfun(MVCC_SOL, "read"), "file": MVCC_SOL}
 },
 "recap": [
  "A distributed SQL database stacks key ranges, one Raft group for each range, two-phase commit with intents, and versions read at a timestamp.",
  "A timestamp oracle, such as PD of TiDB, follows real time, and each transaction pays a round trip to one leader.",
  "Spanner commits at TrueTime latest and waits about 2ε, during the Paxos copy. That gives strict serializability.",
  "CockroachDB writes with no wait, and a read restarts above a value inside its uncertainty window. The default max offset is 500 ms.",
  "Aurora DSQL checks once at commit, at snapshot isolation only, and a clash gives 40001.",
  "The bound on clock error sets the price. Distributed SQL does not mean serializable."
 ],
 "quiz": [
  {"q": "Why does a TiDB audit that starts after a commit always see it?",
   "options": ["Its server clock is synced by GPS", "It gets its start_ts from PD after the commit got its commit_ts, so the number is higher",
               "It waits 2ε before it reads", "It restarts when it finds an uncertain value"],
   "answer": 1,
   "why": "One server gives out each number, and the number grows. So a later call gets a higher number, whatever the server clocks say. The price is a round trip to PD for each timestamp. The wait is Spanner's rule, and the restart is CockroachDB's."},
  {"q": "A transfer wrote intents on two ranges, and its record says COMMITTED. The intent on the second range is not cleaned up yet. A reader above the commit timestamp finds that intent. What must it do?",
   "options": ["Skip it and read the older committed version", "Look up the record of the transaction, then read the committed value",
               "Abort, because the data is corrupt", "Read the intent with no check"],
   "answer": 1,
   "why": "The record decides. Skip the intent, and the reader sees one half of the transfer. Read it with no check, and a reader can see the intent of a transaction that aborts later. In the lab, a read waits on an intent for the same reason."},
  {"q": "In the sweep, ε is 10 ms and the commit copy takes 8 ms. What is the write time under commit wait?",
   "options": ["8 ms, because the wait hides behind the copy", "28 ms: 8 ms plus 2ε", "20 ms: the larger of 8 ms and 2ε", "10 ms: ε"],
   "answer": 2,
   "why": "The wait runs during the copy, and it ends 2ε after the timestamp. So the write takes the larger of the two: 20.0 ms in the sweep. At ε = 3 ms, the 6 ms wait hides fully, and the write takes 8 ms."},
  {"q": "CockroachDB runs with the default max offset. A dashboard reads a row that another node wrote 200 ms ago by that node's clock. What can occur?",
   "options": ["The value is in the read's uncertainty window, so the read moves above it and can restart", "Nothing: 200 ms is surely in the past",
               "The read waits 500 ms of commit wait", "The node crashes for clock skew"],
   "answer": 0,
   "why": "A value up to 500 ms above the read timestamp can be from before the read, on a node with a fast clock. The read cannot place it, so it moves its timestamp up. Writers never wait in CockroachDB. A node crashes only when its clock is off by 80% of the bound."},
  {"q": "Two Aurora DSQL transactions each read two fee limits, and each lowers a different one. Both commit. Why?",
   "options": ["DSQL lost one of the writes", "Snapshot isolation checks only rows that both wrote, so write skew passes",
               "The adjudicator was down", "DSQL is serializable, so this cannot occur"],
   "answer": 1,
   "why": "The two writes touch different rows, so the check at commit finds no clash. The lab PostgreSQL at REPEATABLE READ did the same: the sum fell from 600 to 100. `SELECT ... FOR UPDATE` on the rows of the rule makes them a clash.",
   "from": "txn-03"}
 ],
 "terms": [
  {"term": "Distributed SQL", "plain": "A SQL database whose tables are split into ranges on many servers, with transactions across them."},
  {"term": "Intent", "plain": "A provisional value that a transaction writes. The transaction record decides if it commits."},
  {"term": "Timestamp oracle", "plain": "One server that gives out each timestamp, in order. In TiDB it is PD."},
  {"term": "TrueTime", "plain": "The clock of Spanner. It returns an interval [earliest, latest] that holds the true time."},
  {"term": "Commit wait", "plain": "Spanner's rule: tell no one about a commit until TrueTime earliest passes its timestamp."},
  {"term": "Uncertainty interval", "plain": "The values above a read's timestamp and below timestamp plus the max offset. The read cannot place them in time."},
  {"term": "Max offset", "plain": "CockroachDB's bound on clock disagreement, 500 ms by default."},
  {"term": "Write skew", "plain": "Two transactions read the same rows, write different ones, and break a rule together. Snapshot isolation allows it."}
 ],
 "explain_back": {
  "prompt": "A teammate asks: \"Spanner waits on each write and CockroachDB does not. Why is CockroachDB not just faster?\" Explain.",
  "answer": "Both need a bound on clock error to put commits in real-time order. Spanner has a small bound from special clocks, so each writer waits about 2ε, mostly during the Paxos copy. CockroachDB has a large bound, 500 ms by default, so it does not wait on writes. A read that finds a value in its uncertainty window moves up past it and can restart. So CockroachDB moves the cost to reads of fresh rows."
 },
 "deeper": {
  "minutes": 10,
  "body": "TrueTime in the 2012 paper. The time daemon polls the time masters each 30 seconds. Between polls, ε grows with an assumed drift, so it follows a sawtooth from about 1 to 7 ms. In Table 3, a write with one replica took 14.4 ms, and 9.4 ms with commit wait off.\n\nParallel commits. The CockroachDB docs say that a commit takes one round of consensus, not two. The record goes to STAGING while the intents are copied. Once each intent reaches consensus, the transaction is implicitly committed, and the intents are cleaned up later.\n\nReads after a restart. The CockroachDB docs say that a retried read meets no uncertainty on a node that it already visited, and never on the gateway node.\n\nPessimistic TiDB. Since TiDB 3.0.8, the default mode is pessimistic: TiDB takes locks as rows are written, and `start_ts` and `commit_ts` still come from PD."
 },
 "sources": [
  {"title": "Corbett et al.: Spanner, Google's globally-distributed database (OSDI 2012)", "url": SPANNER},
  {"title": "CockroachDB: Transaction layer", "url": CRDB_TXN},
  {"title": "Aurora DSQL: Concurrency control", "url": DSQL_CC},
  {"title": "TiDB: Timestamp Oracle (TSO)", "url": TIDB_TSO}
 ]
}
# the stage: the lesson in six steps, at the top of the page (brief/gen/cons06_stage.py), added by another agent
from cons06_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/cons-06.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
