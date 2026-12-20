#!/usr/bin/env python3
"""The story video of cons-06, "Distributed SQL: Spanner, CockroachDB and Aurora DSQL": writes content/story/cons-06.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/cons06_stage.py): the same shop with two tills,
the same Nina and Omar, the same books, head office, hourglass and commit check, and it plays alone.

The plan:
- The place: your payments app, now spread over many machines, as a shop with two tills that print the time on each receipt. A transfer of 100 from A-1001 to M-2001 touches two rows in two ranges, and the nightly payout pays batch 1.
- The people: Nina at till A (the server settle, its clock 10 ms fast) and Omar, the auditor at till B (audit-0, 10 ms slow). The head office is the timestamp oracle.
- The stake: Omar's audit starts after batch 1 is paid, and it reads payouts = 0, with no error: a stale read. The books look wrong, and nobody knows.
- Steps 1 to 3 (part 1): one transfer, two ranges (87 and 88 after a split at 'M'); one Raft group for each range, intents and one transaction record; both rows carry one commit timestamp; AS OF SYSTEM TIME reads the snapshot before; two questions stay.
- Steps 4 to 6 (part 2): settle stamps 10, the client hears paid at 8 ms, the audit reads at -1 and misses the batch (the trust run in a large code step); a head office prints every time: TiDB's PD, 46 bits of ms and an 18-bit counter, start_ts and commit_ts; the cost is one or two trips to one leader.
- Steps 7 to 9 (part 3): TrueTime gives an interval, epsilon from about 1 to 7 ms; the coordinator stamps at latest, 20, the commit is decided at 8 ms and the client told at 20 ms, the audit at 21 sees it (a sequence diagram); commit wait is about 2 epsilon and hides behind the copy (commitwait 3: told at 8 ms); external consistency.
- Steps 10 to 12 (part 4): CockroachDB on ordinary clocks: an HLC and a max offset of 500 ms that crashes a node at 80%; the audit reads at -1 with a window up to 19, finds 10, restarts at 10, and takes 4 ms, not 2 (a sequence diagram and audit()); the top of the window stays, restart 1 needs no restart; skew past the bound breaks one key.
- Steps 13 to 15 (part 5): Aurora DSQL takes no locks and checks once at commit (40001, OC000); in PostgreSQL REPEATABLE READ the second writer of m-cafe gets 40001; two fee limits of 300 fall from 600 to 100: write skew; the limits of a DSQL transaction.
- Steps 16 and 17 (part 6): the sweep: 283.8 stale audits of 1,000 when trusting the clocks, writes of 20 ms and 500 ms under commit wait, 565.4 restarts of 1,000; the table of who pays; one consensus round for each write.
- Step 18: how to do it on your computer: the 14 tests fail, Range.read, commitTimestamp, commitWait and audit, the 14 tests pass, the sweep.
- The first fix that fails: trust the clock of each till. The tills disagree, so the audit misses the batch.
- The turn: three shop rules. A head office prints every time (the oracle); till A holds the receipt until its time is surely past (commit wait); Omar counts again for a receipt inside his window (the restart). A fourth design checks once at commit.
- The real thing: the CockroachDB box (SPLIT, SHOW RANGES, crdb_internal_mvcc_timestamp), Clocks.kt, Transactions.kt and Mvcc.kt of the lab, the output of UncertaintyDemo (trust, commitwait, restart, sweep), the PostgreSQL box (40001, the sum 100), in code panels, two large code steps and two sequence diagrams.
- The cost or the limit: the oracle is one busy server; commit wait slows each write by about 2 epsilon (500 ms at a 250 ms bound); restarts slow the reads; snapshot isolation allows write skew; each design pays one consensus round for each write.
- The return: tonight Omar's audit sees batch 1. In your code, look for the retry loop around each transaction, and read the isolation level of your database.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from cons06_stage import STAGE, tills, NINA, OMAR, HEAD, SHOP, AB, BB, OA, OB   # noqa: E402
from flat import seq                                                            # noqa: E402

LAB = ROOT / "labs/sim/src"
RUN = ROOT / "brief/gen/runs/cons-06"
LESSON = json.loads((ROOT / "content/lessons/cons-06.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    c = t.get("code", {}) or {}
    s = c.get("src", "") + "\n" + c.get("run", "") + "\n" + t.get("expect", "") + "\n" + "\n".join(t.get("steps", []))
    # the same text with no backticks, and with each tab of a psql or cockroach table as two spaces
    return s + "\n" + s.replace("`", "") + "\n" + s.replace("\t", "  ")


SRC = {
    "mvcc": (LAB / "solution/kotlin/sfz/cons/l06/Mvcc.kt").read_text(),
    "txn": (LAB / "solution/kotlin/sfz/cons/l06/Transactions.kt").read_text(),
    "stub": (LAB / "main/kotlin/sfz/cons/l06/Transactions.kt").read_text(),
    "clocks": (LAB / "solution/kotlin/sfz/cons/l06/Clocks.kt").read_text(),
    "text": ("\n".join(s["body"] for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    "note": (ROOT / "brief/retrofit/cons-06.md").read_text(),
    # the command of the lab, as the lesson gives it ("Run the tests from the labs folder")
    "task": "cd labs && " + LESSON["lab"]["run"],
}
for i in range(6):
    SRC[f"box{i + 1}"] = _try_text(i)
for f in RUN.glob("*.txt"):   # the measured output of this lesson (UncertaintyDemo, the lab tests)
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


def office(sign="PD"):
    return {"office": dict(HEAD, sign=sign)}


def skew(a="+10 ms", b="-10 ms", bad_b=False):
    return tills(a, b, bad_b)


NO_OFFICE = {OA: "hide", OB: "hide"}

SEQ_WAIT = seq(["client", "settle", "ranges", "audit-0"], [
    {"from": "client", "to": "settle", "label": "pay batch 1"},
    {"from": "settle", "to": "settle", "label": "stamp 20"},
    {"from": "settle", "to": "ranges", "label": "intents at 20"},
    {"from": "settle", "to": "ranges", "label": "commit record, 8 ms"},
    {"from": "settle", "to": "settle", "label": "wait to 20 ms"},
    {"from": "settle", "to": "client", "label": "paid, 20 ms", "kind": "reply"},
    {"from": "audit-0", "to": "ranges", "label": "read at 21"},
    {"from": "ranges", "to": "audit-0", "label": "payouts = 1", "kind": "reply"},
], label="Commit wait: settle stamps 20, the commit is decided at 8 ms, the client hears at 20 ms, the audit at 21 sees it")

SEQ_RESTART = seq(["client", "settle", "ranges", "audit-0"], [
    {"from": "client", "to": "settle", "label": "pay batch 1"},
    {"from": "settle", "to": "ranges", "label": "commit at 10"},
    {"from": "settle", "to": "client", "label": "paid, 8 ms", "kind": "reply"},
    {"from": "audit-0", "to": "ranges", "label": "read at -1, up to 19"},
    {"from": "ranges", "to": "audit-0", "label": "uncertain: 10", "kind": "reply"},
    {"from": "audit-0", "to": "ranges", "label": "read again at 10"},
    {"from": "ranges", "to": "audit-0", "label": "payouts = 1", "kind": "reply"},
], label="A restart: the audit reads at -1, finds batch 1 at 10 inside its window, and reads again at 10")

STORY = {
    "slug": "cons-06", "lesson": "cons-06", "section": 0,
    "title": "Two tills, one clock problem: distributed SQL",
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
        # ================= part 1: four layers under one transfer
        {"part": 0, "title": "One transfer touches two machines",
         "chips": ["`A-1001` and `M-2001`", "Two rows on two machines", "A missed payment shows no error"],
         "show": SHOP, "set": tills("settle", "audit-0"), "links": NO_OFFICE,
         "beats": [
             {"say": "Your payments app is now too big for one machine. Think of it as a shop with two tills, and each till prints the time on its receipts.",
              "mark": ["tilla", "tillb"], "notes": [["top", "a shop with two tills", "sand"]]},
             {"say": "Nina at till A moves 100 from account `A-1001` to the account of the shop, `M-2001`.",
              "voice": "Nina at till A moves one hundred from account A one zero zero one. It goes to the account of the shop, M two zero zero one.",
              "mark": ["tilla"], "move": [[AB, "write", 0]]},
             {"say": "The two rows live on different machines. Still, the app sends one transaction, and it sees all of the transfer or none of it.",
              "mark": ["books"], "notes": [["top", "all of it, or none", "plain"]]},
             {"say": "Omar at till B is the auditor. Each night, he checks that the books show every paid batch.",
              "mark": ["tillb"], "move": [[BB, "back", 0, "back"]]},
             {"say": "In the code, each till is a server, and the books are the stored rows. The time on a receipt is a timestamp.",
              "mark": ["books"], "notes": [["top", "receipt time: a timestamp", "sand"]]},
         ]},
        {"part": 0, "title": "Ranges, Raft and two-phase commit join the rows",
         "chips": ["`SPLIT AT VALUES ('M')`", "Ranges 87 and 88", "A coordinator can die midway"],
         "show": SHOP, "set": tills("settle", "audit-0"), "links": NO_OFFICE,
         "code": {"title": "CockroachDB box", "lines": cut("box1",
             "ALTER TABLE accounts SPLIT AT VALUES ('M');",
             "SELECT start_key, end_key, range_id, ...",
             "range_id  lease_holder  replicas",
             "87  1  {1}",
             "88  1  {1}",
             "The split made ranges 87 and 88,",
             "each with node 1 as leaseholder",
             "and only replica.")},
         "beats": [
             {"say": "First, the keys of a table are cut into ranges. In the lab box, a split at `'M'` puts the two accounts in ranges 87 and 88.",
              "voice": "First, the keys of a table are cut into ranges. In the lab box, a split at the letter M puts the two accounts in ranges eighty-seven and eighty-eight.",
              "mark": ["books"], "line": [0, 1, 2, 3, 4, 5]},
             {"say": "Each range has its own Raft group, with its own leader. CockroachDB calls the copy that answers the leaseholder.",
              "voice": "Each range has its own Raft group, with its own leader. Cockroach D B calls the copy that answers the leaseholder.",
              "mark": ["books"], "line": [6, 7], "notes": [["top", "one Raft group a range", "plain"]]},
             {"say": "Then two-phase commit joins the ranges. The transfer writes provisional values, called intents, in both ranges.",
              "mark": ["tilla"], "move": [[AB, "write", 0], [AB, "write", 700]]},
             {"say": "Last, one transaction record says commit or abort. The record and the intents are Raft writes, so a dead coordinator loses no decision.",
              "mark": ["books"], "notes": [["top", "one record decides", "mint"]]},
         ]},
        {"part": 0, "title": "Both rows carry one commit timestamp",
         "chips": ["`crdb_internal_mvcc_timestamp`", "One number on two ranges", "Who gives the time?"],
         "show": SHOP, "set": tills("settle", "audit-0"), "links": NO_OFFICE,
         "code": {"title": "CockroachDB box", "lines": cut("box1",
             "UPDATE accounts SET balance = balance - 100",
             "UPDATE accounts SET balance = balance + 100",
             "id  balance  crdb_internal_mvcc_timestamp",
             "A-1001  400  1797788376256694125.0000000000",
             "M-2001  100  1797788376256694125.0000000000",
             "...AS OF SYSTEM TIME '-10s';",
             "A-1001  500",
             "serializable")},
         "beats": [
             {"say": "Each range keeps old versions of its rows. Each version carries a timestamp.",
              "mark": ["books"], "notes": [["top", "versions with a timestamp", "plain"]]},
             {"say": "Make a guess: do the two rows, in two ranges, get the same timestamp?",
              "mark": ["books"], "line": [0, 1]},
             {"say": "Yes. Both rows carry the same long number, the commit timestamp of the transfer.",
              "mark": ["books"], "line": [2, 3, 4], "notes": [["top", "one commit timestamp", "mint"]]},
             {"say": "A reader takes a snapshot at a timestamp, and sees each commit at or below it. A read as of ten seconds ago shows 500, from before the transfer.",
              "voice": "A reader takes a snapshot at a timestamp, and sees each commit at or below it. A read as of ten seconds ago shows five hundred, from before the transfer.",
              "mark": ["tillb"], "line": [5, 6], "move": [[BB, "back", 0, "back"]]},
             {"say": "On one machine, a counter gives that number. On many machines, which till gives the time, and is a higher time always later?",
              "mark": ["tilla", "tillb"]},
         ]},
        # ================= part 2: one server hands out each timestamp
        {"part": 1, "title": "A fast till hides a paid batch",
         "chips": ["`settle` 10 ms fast, `audit-0` 10 ms slow", "Batch 1 stamped 10, audit reads at -1",
                   "The audit reads `payouts = 0`"],
         "show": SHOP, "set": skew(), "links": NO_OFFICE,
         "beats": [
             {"say": "Tonight, Nina pays batch 1 of the nightly payout. Her till runs 10 milliseconds fast.",
              "voice": "Tonight, Nina pays batch one of the nightly payout. Her till runs ten milliseconds fast.",
              "mark": ["tilla"], "notes": [["top", "till A: 10 ms fast", "plain"]]},
             {"say": "Omar runs an audit, a report that checks the books. His till runs 10 milliseconds slow.",
              "voice": "Omar runs an audit, a report that checks the books. His till runs ten milliseconds slow.",
              "mark": ["tillb"], "notes": [["top", "till B: 10 ms slow", "plain"]]},
             {"say": "Till A stamps batch 1 with its clock: 10. At 8 milliseconds of true time, Nina hears paid.",
              "voice": "Till A stamps batch one with its clock: ten. At eight milliseconds of true time, Nina hears paid.",
              "mark": ["tilla"], "set": skew("at 10"), "move": [[AB, "write", 0]]},
             {"say": "One millisecond later, Omar starts, with his clock at -1. Make a guess: what does he read?",
              "voice": "One millisecond later, Omar starts, with his clock at minus one. Make a guess: what does he read?",
              "mark": ["tillb"], "set": skew("at 10", "read -1")},
             {"say": "He reads each version at or below -1, so batch 1 looks like the future. He reads zero payouts, with no error.",
              "voice": "He reads each version at or below minus one, so batch one looks like the future. He reads zero payouts, with no error.",
              "mark": ["tillb"], "set": skew("at 10", "read -1", bad_b=True), "move": [[BB, "back", 0, "back"]],
              "notes": [["top", "payouts = 0: stale", "danger"]]},
         ]},
        {"part": 1, "title": "The lab shows the stale audit",
         "chips": ["`UncertaintyDemo trust`", "Told at 8 ms, audit at 9 ms", "STALE, with no error"],
         "flat": {"code": {"title": "Output of UncertaintyDemo trust", "lines": cut("run_trust box2",
             "./gradlew :sim:demo ...",
             "  -Pmain=sfz.cons.l06.demo.UncertaintyDemoKt",
             "  -Pargs='trust' --console=plain -q",
             "t=    0  settle   batch 1: commit timestamp 10 ...",
             "t=    4  settle   intents for batch 1 written ...",
             "t=    8  settle   commit record replicated ...",
             "t=    8  settle   client told: batch 1 is paid (8 ms)",
             "t=    9  audit-0  audit starts: read timestamp -1 (clock -1)",
             "t=   11  audit-0  reads payouts = 0, ledger = 0",
             "STALE: batch 1 was acknowledged before this audit began,",
             "  and the audit missed it")}},
         "beats": [
             {"say": "Here is the same night in the lab. The demo runs on simulated time, so your computer prints the same lines.",
              "line": [0, 1, 2]},
             {"say": "The server `settle` stamps 10, writes the intents at 4 milliseconds, and the commit is decided at 8.",
              "voice": "The server settle stamps ten, writes the intents at four milliseconds, and the commit is decided at eight.",
              "line": [3, 4, 5]},
             {"say": "The client hears paid at 8 milliseconds. The audit starts at 9, with a read timestamp of -1.",
              "voice": "The client hears paid at eight milliseconds. The audit starts at nine, with a read timestamp of minus one.",
              "line": [6, 7]},
             {"say": "It reads zero in both ranges. The two ranges agree, but the audit missed a batch that was paid before it began.",
              "line": [8, 9, 10]},
         ]},
        {"part": 1, "title": "A head office prints every time",
         "chips": ["TiDB: PD gives `start_ts` and `commit_ts`", "Each time higher than the last",
                   "Each transaction calls one server"],
         "show": SHOP + ["office"], "set": dict(skew("ask PD", "ask PD"), **office()),
         "code": {"title": "TiDB, in the lesson", "lines": cut("text",
             "46 bits of Unix milliseconds,",
             "then an 18-bit counter.",
             "A TiDB transaction gets start_ts from PD,",
             "it gets commit_ts from PD.",
             "An audit that starts after the commit",
             "asks PD after it,",
             "so its start_ts is higher",
             "than the commit_ts.")},
         "beats": [
             {"say": "The simplest fix: a head office prints every time, and each time is higher than the last. In the code, that is a timestamp oracle.",
              "mark": ["office"], "notes": [["top", "head office: the oracle", "sand"]]},
             {"say": "TiDB works this way. Its Placement Driver, P D, gives out each timestamp: 46 bits of milliseconds, then an 18-bit counter.",
              "voice": "Ti D B works this way. Its Placement Driver, P D, gives out each timestamp: forty-six bits of milliseconds, then an eighteen-bit counter.",
              "mark": ["office"], "line": [0, 1]},
             {"say": "Nina gets a start time from the head office. In the commit, she gets a commit time from it too.",
              "mark": ["tilla"], "line": [2, 3], "move": [[OA, "msg", 0, "back"], [OA, "back", 800]]},
             {"say": "Omar starts after the commit, so he asks after it. His start time is higher, and he sees batch 1.",
              "voice": "Omar starts after the commit, so he asks after it. His start time is higher, and he sees batch one.",
              "mark": ["tillb"], "line": [4, 5, 6, 7], "move": [[OB, "msg", 0, "back"], [OB, "back", 800], [BB, "back", 1600, "back"]],
              "notes": [["top", "fresh: Omar sees batch 1", "mint"]]},
             {"say": "The price is the head office. Each transaction makes one or two trips to one leader, and the work does not spread.",
              "mark": ["office"], "notes": [["top", "one busy desk", "danger"]]},
         ]},
        # ================= part 3: Spanner, wait out the clock error
        {"part": 2, "title": "Each Spanner clock reports its own error",
         "chips": ["TrueTime: `TT.now()`", "An interval: earliest to latest", "Error about 1 to 7 ms"],
         "show": SHOP + ["glass"], "set": skew(), "links": NO_OFFICE,
         "code": {"title": "Clocks.kt", "lines": cut("clocks",
             "class TrueTime(private val clock: NodeClock,",
             "  val epsilonMs: Long) {",
             "  fun earliest(): Long =",
             "    clock.now() - epsilonMs",
             "  fun latest(): Long =",
             "    clock.now() + epsilonMs")},
         "beats": [
             {"say": "Spanner, from Google, has no head office. Each server stamps commits from its own clock, called TrueTime.",
              "voice": "Spanner, from Google, has no head office. Each server stamps commits from its own clock, called true time.",
              "mark": ["tilla"], "line": [0]},
             {"say": "Its clock gives no single time. `TT.now()` gives an interval, from earliest to latest, and the true time is inside it.",
              "voice": "Its clock gives no single time. T T now gives an interval, from earliest to latest, and the true time is inside it.",
              "mark": ["tilla"], "line": [2, 3, 4, 5], "notes": [["top", "earliest to latest", "plain"]]},
             {"say": "Half the width is epsilon, the bound on the error. GPS receivers and atomic clocks keep it small.",
              "mark": ["tillb"], "line": [1]},
             {"say": "The paper of 2012 gives epsilon from about 1 to 7 milliseconds. So how does a writer use the interval?",
              "voice": "The paper of twenty twelve gives epsilon from about one to seven milliseconds. So how does a writer use the interval?",
              "mark": ["glass"], "notes": [["top", "epsilon: 1 to 7 ms", "plain"]]},
         ]},
        {"part": 2, "title": "Till A holds the receipt until 20 ms",
         "chips": ["`commitTimestamp` and `commitWait`", "Decided at 8 ms, told at 20 ms", "Each write waits 12 ms more"],
         "flat": {"svg": SEQ_WAIT},
         "code": {"title": "Transactions.kt", "lines": cut("txn",
             "fun commitTimestamp(server: Server): Long",
             "  Policy.COMMIT_WAIT -> server.tt.latest()",
             "suspend fun commitWait(server: Server, ...",
             "  while (server.tt.earliest() < ts)",
             "    sim.sleep(1)")},
         "beats": [
             {"say": "Here is the same night with an error bound of 10. Nina asks till A to pay batch 1.",
              "voice": "Here is the same night with an error bound of ten. Nina asks till A to pay batch one.",
              "n": 1, "hi": ["m0"]},
             {"say": "Till A stamps at the top of its interval: its clock, 10, plus the error, 10. That gives 20.",
              "voice": "Till A stamps at the top of its interval: its clock, ten, plus the error, ten. That gives twenty.",
              "n": 2, "hi": ["m1"], "line": [0, 1]},
             {"say": "It writes the intents and the commit record. At 8 milliseconds, the commit is decided.",
              "voice": "It writes the intents and the commit record. At eight milliseconds, the commit is decided.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "But till A tells no one until the earliest time passes 20. In the code, that hold is commit wait.",
              "voice": "But till A tells no one until the earliest time passes twenty. In the code, that hold is commit wait.",
              "n": 6, "hi": ["m4", "m5"], "line": [2, 3, 4]},
             {"say": "Nina hears paid at 20 milliseconds. Omar starts at 21, reads at 21, and sees batch 1.",
              "voice": "Nina hears paid at twenty milliseconds. Omar starts at twenty-one, reads at twenty-one, and sees batch one.",
              "n": 8, "hi": ["m6", "m7"]},
         ]},
        {"part": 2, "title": "Commit wait hides behind the copy",
         "chips": ["A wait of about 2 epsilon", "`commitwait 3`: told at 8 ms", "The wait grows with epsilon"],
         "callout": ["insight", "Rule", "Tell no one about a commit until its time has surely passed on each clock."],
         "show": SHOP + ["glass"], "set": skew("at 20", "read 21"), "links": NO_OFFICE,
         "code": {"title": "Output of UncertaintyDemo", "lines": cut("run_commitwait run_commitwait_3 box3",
             "-Pargs='commitwait'",
             "...commit timestamp 20 (its clock reads 10)",
             "t=   20  settle   commit wait over ...",
             "...client told: batch 1 is paid (20 ms)",
             "-Pargs='commitwait 3'",
             "...commit timestamp 6 (its clock reads 3)",
             "...client told: batch 1 is paid (8 ms)")},
         "beats": [
             {"say": "When the client hears committed, the timestamp is in the past on each clock. So a later read always sees the commit.",
              "mark": ["glass"], "line": [0, 1, 2, 3], "notes": [["top", "the hourglass: commit wait", "sand"]]},
             {"say": "Spanner calls this external consistency. Its other name is strict serializability.",
              "mark": ["tillb"], "move": [[BB, "back", 0, "back"]]},
             {"say": "The wait is about twice the error. But it runs while the commit record is copied, so only the extra part shows.",
              "mark": ["glass"]},
             {"say": "With a bound of 3, the timestamp is 6, and the client hears paid at 8 milliseconds. The copy hides the full wait.",
              "voice": "With a bound of three, the timestamp is six, and the client hears paid at eight milliseconds. The copy hides the full wait.",
              "mark": ["tilla"], "line": [4, 5, 6], "set": skew("at 6", "read 21"), "notes": [["top", "bound 3: 8 ms", "mint"]]},
             {"say": "The paper measured commit wait at about 5 milliseconds, and the copy at about 9. What can a shop with ordinary clocks do?",
              "voice": "The paper measured commit wait at about five milliseconds, and the copy at about nine. What can a shop with ordinary clocks do?",
              "mark": ["glass"]},
         ]},
        # ================= part 4: CockroachDB, the reader restarts
        {"part": 3, "title": "Ordinary clocks get a counter and a bound",
         "chips": ["A hybrid logical clock", "Max offset: 500 ms", "A node past 80% crashes"],
         "show": SHOP, "set": skew(), "links": NO_OFFICE,
         "code": {"title": "CockroachDB, in the lesson", "lines": cut("text",
             "A timestamp is wall time plus a counter.",
             "A node that gets a higher timestamp",
             "in a message moves its clock up to it.",
             "max offset 500000000",
             "nanoseconds: 500 ms.",
             "a node off from at least half",
             "of the other nodes by 80% of the max offset",
             "crashes at once.")},
         "beats": [
             {"say": "CockroachDB runs on ordinary servers, with clocks set by N T P. That error is too large for a wait on each write.",
              "voice": "Cockroach D B runs on ordinary servers, with clocks set by N T P. That error is too large for a wait on each write.",
              "mark": ["tilla"]},
             {"say": "So each till uses a hybrid logical clock: wall time plus a counter. A till that sees a higher time in a message moves its clock up.",
              "mark": ["tilla"], "line": [0, 1, 2], "move": [[AB, "write", 0]], "notes": [["top", "wall time plus a counter", "plain"]]},
             {"say": "The second idea is a bound on how far two clocks disagree, the max offset. By default, it is 500 milliseconds.",
              "voice": "The second idea is a bound on how far two clocks disagree, the max offset. By default, it is five hundred milliseconds.",
              "mark": ["tillb"], "line": [3, 4], "notes": [["top", "max offset: 500 ms", "plain"]]},
             {"say": "The bound is enforced. A node that is off from half the others by 80% of the bound crashes at once.",
              "voice": "The bound is enforced. A node that is off from half the others by eighty percent of the bound crashes at once.",
              "mark": ["tillb"], "line": [5, 6, 7], "notes": [["top", "past 80%: it crashes", "danger"]]},
         ]},
        {"part": 3, "title": "Omar counts again inside his window",
         "chips": ["`audit` with a window", "Uncertain up to 19, restart at 10", "4 ms, not 2"],
         "flat": {"svg": SEQ_RESTART},
         "code": {"title": "Transactions.kt", "lines": cut("txn",
             "val limit = if (policy == Policy.RESTART)",
             "  readTs + 2 * epsilonMs else readTs",
             "if (p is Uncertain || l is Uncertain) {",
             "  restarts++",
             "  readTs = maxOf((p as? Uncertain)?.ts",
             "    ?: readTs, (l as? Uncertain)?.ts ...",
             "  sim.sleep(rttMs)",
             "  continue")},
         "beats": [
             {"say": "Now the night runs under these rules. Till A stamps batch 1 at 10, and Nina hears paid at 8 milliseconds, with no wait.",
              "voice": "Now the night runs under these rules. Till A stamps batch one at ten, and Nina hears paid at eight milliseconds, with no wait.",
              "n": 3, "hi": ["m1", "m2"]},
             {"say": "Omar reads at -1. The writer can be 10 ahead and he 10 behind, so his window goes up to 19.",
              "voice": "Omar reads at minus one. The writer can be ten ahead and he ten behind, so his window goes up to nineteen.",
              "n": 4, "hi": ["m3"], "line": [0, 1]},
             {"say": "Batch 1, at 10, is inside the window. It can be a commit from before his read, so Omar cannot place it.",
              "voice": "Batch one, at ten, is inside the window. It can be a commit from before his read, so Omar cannot place it.",
              "n": 5, "hi": ["m4"], "line": [2]},
             {"say": "So he moves his read timestamp up to 10 and reads again. In the code, that is a restart.",
              "voice": "So he moves his read timestamp up to ten and reads again. In the code, that is a restart.",
              "n": 6, "hi": ["m5"], "line": [3, 4, 5, 6, 7]},
             {"say": "Now he sees batch 1. The audit took 4 milliseconds, not 2: the reader pays for the order of time.",
              "voice": "Now he sees batch one. The audit took four milliseconds, not two: the reader pays for the order of time.",
              "n": 7, "hi": ["m6"]},
         ]},
        {"part": 3, "title": "The window stays, so restarts end",
         "chips": ["`restart` and `restart 1`", "A small bound: no restart", "Skew past the bound breaks one key"],
         "show": SHOP, "set": skew("at 10", "read 10"), "links": NO_OFFICE,
         "code": {"title": "Output of UncertaintyDemo", "lines": cut("run_restart run_restart_1 box4",
             "-Pargs='restart'",
             "...read timestamp -1 (clock -1),",
             "  uncertain up to 19",
             "...can't place: restarts at 10",
             "...reads payouts = 1, ledger = 1",
             "-Pargs='restart 1'",
             "...read timestamp 8 (clock 8),",
             "  uncertain up to 10")},
         "beats": [
             {"say": "The top of the window stays at 19 after a restart. So the restarts must end.",
              "voice": "The top of the window stays at nineteen after a restart. So the restarts must end.",
              "mark": ["tillb"], "line": [1, 2, 3, 4]},
             {"say": "After a restart, the transaction checks its earlier reads at the new time. If they changed, the whole transaction retries.",
              "mark": ["tillb"], "move": [[BB, "back", 0, "back"]], "notes": [["top", "else: retry", "plain"]]},
             {"say": "Make a guess: with clocks within 1 millisecond, does Omar restart?",
              "voice": "Make a guess: with clocks within one millisecond, does Omar restart?",
              "mark": ["tillb"], "set": skew("+1 ms", "-1 ms")},
             {"say": "No. Batch 1 is at 1, below his read timestamp of 8, so he reads it at once.",
              "voice": "No. Batch one is at one, below his read timestamp of eight, so he reads it at once.",
              "mark": ["tillb"], "line": [5, 6, 7], "set": skew("at 1", "read 8"), "move": [[BB, "back", 0, "back"]],
              "notes": [["top", "small bound: no restart", "mint"]]},
             {"say": "The default level stays serializable, also with skew. But skew past the bound can break linearizability on one key.",
              "mark": ["tilla"], "notes": [["top", "skew past the bound", "danger"]]},
         ]},
        # ================= part 5: Aurora DSQL, one check at commit
        {"part": 4, "title": "Aurora DSQL checks once, at commit",
         "chips": ["No locks", "One check at `COMMIT`", "`40001` with `OC000`: retry"],
         "show": SHOP + ["gate"], "set": dict(tills("m-cafe", "m-cafe"), gate={"state": "open"}), "links": NO_OFFICE,
         "code": {"title": "Aurora DSQL, in the lesson", "lines": cut("text",
             "reads a snapshot taken at BEGIN,",
             "and its writes wait until COMMIT.",
             "At commit, a step called adjudication checks",
             "if another transaction wrote",
             "the same rows first.",
             "SQLSTATE 40001, with the code OC000.",
             "The app retries it.")},
         "beats": [
             {"say": "Aurora DSQL is a distributed SQL service of Amazon that speaks PostgreSQL. It takes no locks in a transaction.",
              "voice": "Aurora D S Q L is a distributed S Q L service of Amazon that speaks Postgres. It takes no locks in a transaction.",
              "mark": ["gate"]},
             {"say": "A transaction reads a snapshot taken at `BEGIN`, and its writes wait until `COMMIT`.",
              "voice": "A transaction reads a snapshot taken at begin, and its writes wait until commit.",
              "mark": ["tilla"], "line": [0, 1], "move": [[AB, "back", 0, "back"]]},
             {"say": "At commit, one check asks if another transaction wrote the same rows first. In the shop, that check is a gate.",
              "mark": ["gate"], "line": [2, 3, 4], "notes": [["top", "the gate: one check", "sand"]]},
             {"say": "If one did, the later transaction gets a serialization error, `40001`, and the app retries it.",
              "voice": "If one did, the later transaction gets a serialization error, and the app retries it.",
              "mark": ["gate"], "line": [5, 6], "set": {"gate": {"state": "closed"}}, "notes": [["top", "40001: retry", "danger"]]},
             {"say": "Nothing waits on a lock, so no deadlocks occur. But a busy row, such as a busy shop balance, becomes a retry loop.",
              "mark": ["books"], "set": {"gate": {"state": "open"}}},
         ]},
        {"part": 4, "title": "The second writer of a row gets 40001",
         "chips": ["PostgreSQL `REPEATABLE READ`", "Two adds to `m-cafe`", "Nina's update gets `40001`"],
         "show": SHOP + ["gate"], "set": dict(tills("+300", "+450"), gate={"state": "open"}), "links": NO_OFFICE,
         "code": {"title": "PostgreSQL box", "lines": cut("box5",
             "BEGIN ISOLATION LEVEL REPEATABLE READ;",
             "SELECT pg_sleep(3);",
             "UPDATE balances SET balance_minor =",
             "  balance_minor + 300 WHERE id = 'm-cafe';",
             "  balance_minor + 450 WHERE id = 'm-cafe';",
             "UPDATE 1",
             "ERROR:  40001: could not serialize access",
             "  due to concurrent update")},
         "beats": [
             {"say": "The level of DSQL is snapshot isolation, its only level. It is the repeatable read of PostgreSQL, so the lab PostgreSQL can show its rules.",
              "voice": "The level of D S Q L is snapshot isolation, its only level. It is the repeatable read of Postgres, so the lab Postgres can show its rules.",
              "mark": ["books"], "line": [0]},
             {"say": "Nina adds 300 to the balance of `m-cafe`, and she waits three seconds. Omar adds 450 and commits first.",
              "voice": "Nina adds three hundred to the balance of M cafe, and she waits three seconds. Omar adds four hundred fifty and commits first.",
              "mark": ["tillb"], "line": [1, 2, 3, 4, 5], "move": [[BB, "write", 0, "back"]]},
             {"say": "Make a guess: what does Nina get?",
              "mark": ["tilla"]},
             {"say": "Her update fails with a serialization error, `40001`. PostgreSQL finds the clash at the write, and DSQL finds it at commit.",
              "voice": "Her update fails with a serialization error. Postgres finds the clash at the write, and D S Q L finds it at commit.",
              "mark": ["tilla"], "line": [6, 7], "set": {"tilla": dict(NINA, sign="40001", bad=True), "gate": {"state": "closed"}},
              "move": [[AB, "write", 0]], "notes": [["top", "40001 for Nina", "danger"]]},
         ]},
        {"part": 4, "title": "Two fee limits fall to 100: write skew",
         "chips": ["Each reads 600", "Each lowers its own limit", "The sum falls to 100"],
         "show": SHOP + ["gate"], "set": dict(tills("card", "wallet"), gate={"state": "open"}), "links": NO_OFFICE,
         "code": {"title": "PostgreSQL box", "lines": cut("box5",
             "SELECT sum(max_minor) FROM fee_limits;",
             "UPDATE fee_limits SET max_minor =",
             "  max_minor - 250 WHERE id = 'card';",
             "  max_minor - 250 WHERE id = 'wallet';",
             " 600",
             " 600",
             " sum",
             " 100")},
         "beats": [
             {"say": "Now the hole. Two fee limits of 300 each have a rule: their sum stays at 300 or more.",
              "voice": "Now the hole. Two fee limits of three hundred each have a rule: their sum stays at three hundred or more.",
              "mark": ["books"], "notes": [["top", "rule: sum at least 300", "plain"]]},
             {"say": "Nina and Omar each read the sum, 600. Each lowers a different limit by 250.",
              "voice": "Nina and Omar each read the sum, six hundred. Each lowers a different limit by two hundred fifty.",
              "mark": ["tilla", "tillb"], "line": [0, 1, 2, 3, 4, 5], "set": tills("-250", "-250"),
              "move": [[AB, "back", 0, "back"], [BB, "back", 0, "back"]]},
             {"say": "They wrote different rows, so the check finds no clash. Both commit, and the sum is 100.",
              "voice": "They wrote different rows, so the check finds no clash. Both commit, and the sum is one hundred.",
              "mark": ["books"], "line": [6, 7], "move": [[AB, "write", 0], [BB, "write", 0]],
              "notes": [["top", "600 to 100: write skew", "danger"]]},
             {"say": "That is write skew. Snapshot isolation checks only the rows that both transactions wrote.",
              "mark": ["gate"]},
             {"say": "A DSQL transaction also has limits: 3,000 changed rows, 10 mebibytes, and 5 minutes. Distributed SQL does not mean serializable.",
              "voice": "A D S Q L transaction also has limits: three thousand changed rows, ten mebibytes, and five minutes. Distributed S Q L does not mean serializable.",
              "mark": ["books"], "notes": [["top", "read the level", "mint"]]},
         ]},
        # ================= part 6: what each design costs
        {"part": 5, "title": "The clock bound sets the price",
         "chips": ["`UncertaintyDemo sweep`", "10 s, one job, 4 auditors", "283.8 stale of 1,000"],
         "flat": {"code": {"title": "Output of UncertaintyDemo sweep", "lines": cut("run_sweep box6",
             "10 s of traffic: one settlement job, 4 auditors.",
             "policy        eps   stale/1000   restarts/1000   write ms",
             "TRUST_CLOCK     5         16.6             0.0        8.0",
             "TRUST_CLOCK    10        283.8             0.0        8.0",
             "COMMIT_WAIT     5          0.0             0.0       10.0",
             "COMMIT_WAIT    10          0.0             0.0       20.0",
             "COMMIT_WAIT   250          0.0             0.0      500.0",
             "RESTART        10          0.0           565.4        8.0",
             "RESTART       250          0.0           821.7        8.0")}},
         "beats": [
             {"say": "The lab runs 10 seconds of traffic: one payout job and 4 auditors, for each rule and each error bound.",
              "voice": "The lab runs ten seconds of traffic: one payout job and four auditors, for each rule and each error bound.",
              "line": [0, 1]},
             {"say": "Trust the clocks, and writes take 8 milliseconds. But at a bound of 10, about 284 audits of 1,000 are stale.",
              "voice": "Trust the clocks, and writes take eight milliseconds. But at a bound of ten, about two hundred eighty-four audits of one thousand are stale.",
              "line": [2, 3]},
             {"say": "Commit wait has no stale audit, but each write takes 20 milliseconds at a bound of 10. At 250, it takes 500.",
              "voice": "Commit wait has no stale audit, but each write takes twenty milliseconds at a bound of ten. At two hundred fifty, it takes five hundred.",
              "line": [4, 5, 6]},
             {"say": "Restarts cost the writer nothing. At 10, about 565 audits of 1,000 restart, and an audit takes 4.6 milliseconds.",
              "voice": "Restarts cost the writer nothing. At ten, about five hundred sixty-five audits of one thousand restart, and an audit takes four point six milliseconds.",
              "line": [7, 8]},
             {"say": "So the bound on the clock error sets the price. Spanner, with a small bound, can wait, but CockroachDB, with 500 milliseconds, lets the reader pay.",
              "voice": "So the bound on the clock error sets the price. Spanner, with a small bound, can wait, but Cockroach D B, with five hundred milliseconds, lets the reader pay."},
         ]},
        {"part": 5, "title": "The writer, the reader, or one server pays",
         "chips": ["Four designs, four prices", "The writer, the reader, or one server", "One consensus round for each write"],
         "show": SHOP + ["office"], "set": dict(skew(), **office()),
         "code": {"title": "Who pays, in the lesson", "lines": cut("text",
             "TiDB | one oracle (PD)",
             "Spanner | TrueTime | commit wait, about 2ε",
             "CockroachDB | HLC, max offset | no wait",
             "Aurora DSQL | check at commit | one check")},
         "beats": [
             {"say": "With TiDB, each transaction pays trips to the head office.",
              "voice": "With Ti D B, each transaction pays trips to the head office.",
              "mark": ["office"], "line": [0], "move": [[OA, "msg", 0], [OB, "msg", 300]]},
             {"say": "With Spanner, the writer pays: the hourglass of commit wait, about twice the error.",
              "mark": ["tilla"], "line": [1]},
             {"say": "With CockroachDB, the reader pays, and only for rows written inside its window. With DSQL, each commit pays one check.",
              "voice": "With Cockroach D B, the reader pays, and only for rows written inside its window. With D S Q L, each commit pays one check.",
              "mark": ["tillb"], "line": [2, 3]},
             {"say": "Each design also pays one consensus round for each write. One PostgreSQL server pays one flush to disk.",
              "voice": "Each design also pays one consensus round for each write. One Postgres server pays one flush to disk.",
              "mark": ["books"], "notes": [["top", "one consensus round a write", "plain"]]},
             {"say": "So buy distributed SQL for data that does not fit on one machine. Or buy it to stay up when a region is lost.",
              "mark": ["books"], "notes": [["top", "for size or a region", "mint"]]},
         ]},
        {"part": 5, "title": "How to do it on your own computer",
         "chips": ["JDK 21 and Gradle", "14 tests fail, then pass", "No Docker for the lab"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box6 note run_stubTest run_solutionTest run_sweep",
             "cd labs",
             "./gradlew :sim:test --tests 'sfz.cons.l06.*'",
             "14 tests completed, 14 failed",
             "labs/sim/src/main/kotlin/sfz/cons/l06/Mvcc.kt",
             "labs/sim/src/main/kotlin/sfz/cons/l06/Transactions.kt",
             "./gradlew -q :sim:solutionTest ...",
             "tests=\"3\" skipped=\"0\" failures=\"0\" errors=\"0\"",
             "tests=\"9\" skipped=\"0\" failures=\"0\" errors=\"0\"",
             "tests=\"2\" skipped=\"0\" failures=\"0\" errors=\"0\"",
             "./gradlew :sim:demo ...",
             "  -Pmain=sfz.cons.l06.demo.UncertaintyDemoKt",
             "  -Pargs='sweep' --console=plain -q")}},
         "beats": [
             {"say": "Now do it on your own computer. The lab needs only JDK 21.",
              "voice": "Now do it on your own computer. The lab needs only J D K twenty-one.",
              "line": [0]},
             {"say": "From the `labs` folder, run the tests with Gradle. On the test Mac, all 14 tests failed at first.",
              "voice": "From the labs folder, run the tests with Gradle. On the test Mac, all fourteen tests failed at first.",
              "line": [1, 2]},
             {"say": "Write `Range.read` in `Mvcc.kt`. Then write the commit timestamp, the commit wait and the audit in `Transactions.kt`.",
              "voice": "Write range dot read in M V C C dot K T. Then write the commit timestamp, the commit wait and the audit in transactions dot K T.",
              "line": [3, 4]},
             {"say": "Run the tests again. With the reference answer, all 14 passed: 3, then 9, then the 2 property tests.",
              "voice": "Run the tests again. With the reference answer, all fourteen passed: three, then nine, then the two property tests.",
              "line": [5, 6, 7, 8]},
             {"say": "Last, run the sweep. Find the first bound where a trust in the clocks gives stale audits.",
              "line": [9, 10, 11]},
         ]},
        {"part": 5, "title": "Tonight, Omar's audit sees batch 1",
         "chips": ["`40001` more often than on one server", "A retry loop, idempotent", "Write skew goes unseen"],
         "show": SHOP + ["glass"], "set": skew("at 20", "read 21"), "links": NO_OFFICE,
         "beats": [
             {"say": "Back at the shop, tonight. Till A holds the receipt of batch 1 until its time is surely past.",
              "voice": "Back at the shop, tonight. Till A holds the receipt of batch one until its time is surely past.",
              "mark": ["glass"], "move": [[AB, "write", 0]]},
             {"say": "Omar's audit starts after Nina hears paid, and it sees batch 1. The books are right.",
              "voice": "Omar's audit starts after Nina hears paid, and it sees batch one. The books are right.",
              "mark": ["tillb"], "move": [[BB, "back", 0, "back"]], "notes": [["top", "fresh: batch 1 is there", "mint"]]},
             {"say": "You meet these designs when a team moves off one PostgreSQL server for scale or for a region.",
              "voice": "You meet these designs when a team moves off one Postgres server for scale or for a region.",
              "mark": ["books"]},
             {"say": "A client of CockroachDB or DSQL gets a serialization error more often. So wrap each transaction in a retry loop, and make it idempotent.",
              "voice": "A client of Cockroach D B or D S Q L gets a serialization error more often. So wrap each transaction in a retry loop, and make it idempotent.",
              "mark": ["tilla"], "notes": [["top", "retry each transaction", "plain"]]},
             {"say": "In your code, look for that retry loop. Then read the isolation level of your database, and test write skew in your own rules.",
              "mark": ["tillb"], "notes": [["top", "which level do you get?", "sand"]]},
         ]},
    ],
}


ING_OK = {"morning", "nothing", "thing", "string", "pending", "setting", "blocking"}


def checks(story=STORY):
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad, words = [], 0
    for s, st in enumerate(story["steps"]):
        if len(st["title"].split()) > 9:
            bad.append(f"step {s + 1}: title of {len(st['title'].split())} words")
        code = st.get("code") or (st.get("flat") or {}).get("code")
        if code:
            big = "code" in (st.get("flat") or {})
            w, n = (60, 14) if big else (44, 8)
            if len(code["lines"]) > n:
                bad.append(f"step {s + 1}: {len(code['lines'])} code lines")
            for l in code["lines"]:
                if len(l) > w:
                    bad.append(f"step {s + 1}: code line of {len(l)} characters: {l}")
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\d", t):
                bad.append(f"step {s + 1} beat {b + 1}: a digit in the voice")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            for w_ in re.findall(r"\b\w+ing\b", t):
                if w_.lower() not in ING_OK:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w_!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words: {sent[:40]}")
            for n_ in bt.get("notes", []):
                if len(n_[1].split()) > 5:
                    bad.append(f"step {s + 1} beat {b + 1}: a note of {len(n_[1].split())} words: {n_[1]}")
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in story["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/cons-06.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
