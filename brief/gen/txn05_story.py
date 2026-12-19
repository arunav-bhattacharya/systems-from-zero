#!/usr/bin/env python3
"""The story video of txn-05, "Concurrency control: locks, deadlocks and SSI": writes content/story/txn-05.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/txn05_stage.py): the same coffee shop, the
same cashiers, the same tallies and pens, and it plays alone.

The plan:
- The place: your coffee shop at the morning rush. The payments app keeps two paper tallies: tally 1 for the cafe (account 1, 1,000.00) and tally 2 for Ivy (account 2, 200.00), with one pen on each tally.
- The people: Anna and Ben, two cashiers (two transactions), and Max, who runs a migration. A manager (PostgreSQL, the lock manager) watches; he has no name.
- The stake: a refund and a payment change one tally at the same moment, and no change may get lost, also when the database must send one cashier back.
- Steps 1 to 4 (part 1): one pen for each tally; Ben waits in line; shared and exclusive locks; the queue of the lock manager; the row names its locker (xmax 884, pg_locks granted f, pg_blocking_pids 450); the fair queue of LockManager.acquire.
- Steps 5 to 7 (part 2): an early pen lets an undo erase Ben's work; strict two-phase locking; the table lock queue of a migration (513, 520, 535); lock_timeout 2s ends the wait after 2.00 seconds.
- Steps 8 to 10 (part 3): two transfers take the pens in opposite orders, a cycle; a sequence diagram with deadlock_timeout 1s and 40P01, 98800 and 21200; the waits-for graph, findCycle and the youngest victim in the lab.
- Steps 11 to 13 (part 4): two cards of acct-17 and write skew (-2500 each under REPEATABLE READ); SSI: initials on a slip (SIReadLock) that block nobody; a pivot, and the commit of Ben fails with 40001.
- Steps 14 and 15 (part 5): SSI kept 97% of the speed, strict 2PL 48%; pgbench on the test Mac, spread and hot load (31% to 36% failed); Jepsen and PostgreSQL 12.3.
- Steps 16 and 17: how to do it on your computer; the return.
- The first fix that fails: give each pen back as soon as the work on its tally is done. The undo of a failed refund then removes a value that Ben used.
- The turn: keep each pen to the end (strict 2PL), take the pens in one order, and let the manager break each cycle. For a rule across two rows, readers write initials on a slip, and the manager stops the pivot at its commit.
- The real thing: the psql boxes (xmax, pg_locks, the ALTER queue, lock_timeout, deadlock detected, SIReadLock, 40001), LockManager.acquire, release and findCycle of the lab, and the pgbench output, in code panels.
- The cost or the limit: each held pen is a wait for somebody else; one open transaction and one migration stop each reader; a deadlock costs one second and one lost transaction; SSI needs a retry loop, and hot rows still fail after 10 tries; the database has bugs too.
- The return: the next morning rush, no change is lost. In your code, look for the order in which you take locks, and for a retry loop on 40001 and 40P01.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from txn05_stage import STAGE          # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/internals/src"
RUN = Path("/private/tmp/claude-501/s/683815132202/scratchpad/w-txn-05/run")
LESSON = json.loads((ROOT / "content/lessons/txn-05.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "lm": (LAB / "solution/kotlin/sfz/txn/l05/LockManager.kt").read_text(),
    "test": (LAB / "test/kotlin/sfz/txn/l05/LockManagerTest.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))
             + "\n" + "\n".join(LESSON["lab"]["steps"]) + "\n" + "\n".join(LESSON["lab"]["files"])).replace("`", ""),
    "task": "cd labs && ./gradlew :internals:test --tests 'sfz.txn.l05.*'",
}
if RUN.exists():   # the raw measured output, when this computer still has it
    for f in list(RUN.glob("*.txt")) + list(RUN.glob("*.out")):
        SRC["run_" + f.stem.replace(".", "_")] = f.read_text()
RUNS = " ".join(k for k in SRC if k.startswith("run_"))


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


A1, A2, B1, B2, M1 = "a1", "a2", "b1", "b2", "m1"
BASE = ["t1", "t2", "pen1", "pen2", "anna", "ben", "mgr"]
HIDE2 = {A2: "hide", B2: "hide", M1: "hide"}
OUT1 = {"pen1": {"state": "out"}}

things = json.loads(json.dumps(STAGE["things"]))

SEQ_DEAD = seq(["Anna", "Tally 1", "Tally 2", "Ben"], [
    {"from": "Anna", "to": "Tally 1", "label": "debit: lock"},
    {"from": "Ben", "to": "Tally 2", "label": "debit: lock"},
    {"from": "Anna", "to": "Tally 2", "label": "credit: waits"},
    {"from": "Ben", "to": "Tally 1", "label": "credit: waits"},
    {"from": "Ben", "to": "Ben", "label": "1 s"},
    {"from": "Tally 1", "to": "Ben", "label": "40P01", "kind": "reply"},
    {"from": "Tally 2", "to": "Anna", "label": "UPDATE 1", "kind": "reply"},
], label="A deadlock: each transfer locks one row, waits for the other, and after one second one transfer gets 40P01")

STORY = {
    "slug": "txn-05", "lesson": "txn-05", "section": 0,
    "title": "Two cashiers, two tallies, one pen each: locks, deadlocks and SSI",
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
        # ================= part 1: locks, and the row lock in the row
        {"part": 0, "title": "Two cashiers share two tallies, one pen each",
         "chips": ["Table `accounts`: cafe 1, Ivy 2", "Amounts in cents", "Two writers on one row"],
         "show": ["t1", "t2", "pen1", "pen2", "anna", "ben"], "links": HIDE2,
         "beats": [
             {"say": "It is the morning rush at your coffee shop. Anna and Ben, two cashiers, share two paper tallies.",
              "mark": ["t1", "t2"], "notes": [["top", "two cashiers, two tallies", "sand"]]},
             {"say": "Tally 1 is the cafe account, with 1,000.00. Tally 2 is the account of Ivy, with 200.00.",
              "voice": "Tally one is the cafe account, with one thousand. Tally two is the account of Ivy, with two hundred.",
              "mark": ["t1"], "notes": [["top", "cafe 1,000.00, Ivy 200.00", "sand"]]},
             {"say": "Each tally has one pen. Only the cashier with the pen can write on that tally.",
              "mark": ["pen1", "pen2"]},
             {"say": "In the code, each cashier is a transaction, each tally is a row, and each pen is a lock.",
              "mark": ["anna", "ben"], "notes": [["left", "a cashier: a transaction", "sand"], ["right", "a pen: a lock", "sand"]]},
             {"say": "Now a refund and a payment change tally 1 at the same moment. One change must not get lost.",
              "voice": "Now a refund and a payment change tally one at the same moment. One change must not get lost.",
              "mark": ["t1"], "move": [[A1, "req", 0], [B1, "req", 300]],
              "notes": [["top", "no change may get lost", "danger"]]},
         ]},
        {"part": 0, "title": "Ben waits in line for the pen of Anna",
         "chips": ["`UPDATE` takes an X lock on row 1", "The second writer waits", "One queue for each row"],
         "show": ["t1", "t2", "pen1", "pen2", "anna", "ben"], "links": HIDE2,
         "code": {"title": "two psql sessions", "lines": cut("box1",
             "-- terminal 1",
             "BEGIN;",
             "UPDATE accounts SET balance_cents =",
             "  balance_cents - 5000 WHERE id = 1;",
             "-- terminal 2",
             "UPDATE accounts SET balance_cents =",
             "  balance_cents + 5000 WHERE id = 1;",
             "...-- waits")},
         "beats": [
             {"say": "Anna takes pen 1 and starts a refund. Her `UPDATE` takes 50.00 off the cafe tally.",
              "voice": "Anna takes pen one and starts a refund. Her update takes fifty off the cafe tally.",
              "mark": ["pen1"], "line": [1, 2, 3], "set": OUT1, "move": [[A1, "req", 0]],
              "notes": [["left", "Anna holds pen 1", "plain"]]},
             {"say": "Ben wants to add 50.00 to the same tally. The pen is out, so Ben waits.",
              "voice": "Ben wants to add fifty to the same tally. The pen is out, so Ben waits.",
              "mark": ["ben"], "line": [5, 6, 7], "move": [[B1, "req", 0]],
              "notes": [["right", "Ben waits", "danger"]]},
             {"say": "A lock has a mode. A shared lock lets other shared locks in, and an exclusive lock lets no lock in.",
              "mark": ["pen1"], "notes": [["top", "S: shared, X: alone", "plain"]]},
             {"say": "An `UPDATE` takes an exclusive lock on its row. `SELECT ... FOR SHARE` takes a shared lock.",
              "voice": "An update takes an exclusive lock on its row. Select for share takes a shared lock.",
              "mark": ["t1"], "line": [2, 3]},
             {"say": "The manager keeps one queue for each row: the holders first, then the waiters in the order of arrival.",
              "mark": ["mgr"], "add": ["mgr"], "notes": [["top", "the manager: the lock manager", "sand"]]},
         ]},
        {"part": 0, "title": "The row itself names the cashier who holds it",
         "chips": ["`xmax` 884 in row 1", "`ShareLock` on 884: `granted` f", "No list of locked rows"],
         "show": BASE, "set": OUT1, "links": HIDE2,
         "code": {"title": "Output on the test Mac", "lines": cut("box1",
             " id | xmax | balance_cents",
             "  1 |  884 |        100000",
             "... xid |       mode       | granted",
             "... 884 | ShareLock        | f",
             " pid | blocked_by | wait_event_type",
             " 466 | {450}      | Lock",
             "UPDATE 1")},
         "beats": [
             {"say": "Where does PostgreSQL keep the pen? It writes the transaction id of Anna, 884, into the row, as `xmax`.",
              "voice": "Where does Postgres keep the pen? It writes the transaction id of Anna, eight hundred eighty-four, into the row, as X max.",
              "mark": ["t1"], "line": [0, 1], "notes": [["top", "xmax 884 names the locker", "plain"]]},
             {"say": "So PostgreSQL keeps no list of locked rows, and the number of locked rows has no limit.",
              "voice": "So Postgres keeps no list of locked rows, and the number of locked rows has no limit.",
              "mark": ["mgr"]},
             {"say": "Ben reads 884 and asks for a lock on that id. The view `pg_locks` shows `granted` false.",
              "voice": "Ben reads eight hundred eighty-four and asks for a lock on that id. The view P G locks shows granted false.",
              "mark": ["ben"], "line": [2, 3], "notes": [["right", "ShareLock on 884: f", "danger"]]},
             {"say": "The function `pg_blocking_pids` names the blocker: process 450, the session of Anna.",
              "voice": "The function P G blocking P I Ds names the blocker: process four hundred fifty, the session of Anna.",
              "mark": ["anna"], "line": [4, 5]},
             {"say": "Anna commits, and Ben gets `UPDATE 1` at once.",
              "voice": "Anna commits, and Ben gets update one at once.",
              "mark": ["ben"], "line": [6], "set": {"pen1": {"state": "in"}}, "move": [[B1, "req", 0]],
              "notes": [["right", "UPDATE 1 after the commit", "mint"]]},
         ]},
        {"part": 0, "title": "The lab's lock manager keeps the queue fair",
         "chips": ["`LockManager.acquire`", "Granted, or a place in the queue", "A stream of readers can block a writer"],
         "show": BASE, "links": HIDE2,
         "code": {"title": "LockManager.kt", "lines": cut("lm",
             "fun compatible(held: LockMode,...",
             "  held == LockMode.SHARED &&",
             "  wanted == LockMode.SHARED",
             "val grant = q.all {",
             "  it.granted && compatible(it.mode, mode)",
             "}",
             "q += Request(tx, mode, granted = grant)",
             "return grant")},
         "beats": [
             {"say": "In the lab, you build this manager in Kotlin. The function `compatible` lets only two shared locks fit together.",
              "voice": "In the lab, you build this manager in Kotlin. The function compatible lets only two shared locks fit together.",
              "mark": ["mgr"], "line": [0, 1, 2]},
             {"say": "A new request gets the lock only if it fits each holder, and nobody waits ahead of it.",
              "mark": ["mgr"], "line": [3, 4, 5]},
             {"say": "One test covers both rules: each request in the queue is granted, and its mode fits.",
              "mark": ["mgr"], "line": [4]},
             {"say": "Why the second rule? Without it, a stream of readers keeps a writer out with no end.",
              "mark": ["ben"], "notes": [["top", "fair: nobody jumps the line", "mint"]]},
             {"say": "If the answer is false, Ben waits in the queue until Anna gives the pen back.",
              "mark": ["ben"], "line": [6, 7], "set": OUT1, "move": [[B1, "req", 0]]},
         ]},
        # ================= part 2: strict 2PL and the migration queue
        {"part": 1, "title": "An early pen lets one undo erase Ben's work",
         "chips": ["Free a lock early", "Ben writes on top of the refund", "The undo removes his value"],
         "show": BASE, "links": dict(HIDE2, **{A2: "hide"}),
         "beats": [
             {"say": "Anna tries a first fix: free each pen early. Her refund takes 12.00 from tally 1, and she gives pen 1 back.",
              "voice": "Anna tries a first fix: free each pen early. Her refund takes twelve from tally one, and she gives pen one back.",
              "mark": ["pen1"], "move": [[A1, "req", 0]]},
             {"say": "Ben takes the pen, writes his payment on top of her debit, and commits.",
              "mark": ["ben"], "move": [[B1, "req", 0]]},
             {"say": "Then the refund fails on tally 2, and Anna rolls back. The undo of her debit also removes a value that Ben used.",
              "voice": "Then the refund fails on tally two, and Anna rolls back. The undo of her debit also removes a value that Ben used.",
              "mark": ["t1"], "links": {A2: "solid"}, "move": [[A2, "req", 0]],
              "notes": [["top", "the undo hits Ben", "danger"]]},
             {"say": "So the rule is two-phase locking: a transaction takes no new lock after it frees one.",
              "mark": ["anna"], "set": OUT1, "notes": [["top", "2PL: no lock after release", "mint"]]},
             {"say": "The strict form holds each lock until `COMMIT` or `ROLLBACK`, and PostgreSQL holds row locks this way.",
              "voice": "The strict form holds each lock until commit or rollback, and Postgres holds row locks this way.",
              "mark": ["pen1"], "set": OUT1, "notes": [["top", "strict 2PL: locks until COMMIT", "mint"]]},
         ]},
        {"part": 1, "title": "One open read and one migration stop each reader",
         "chips": ["`ALTER TABLE` takes ACCESS EXCLUSIVE", "A plain SELECT waits behind the ALTER",
                   "One open transaction stops each read"],
         "show": BASE, "links": {A2: "hide", M1: "hide", B1: "hide", B2: "hide"},
         "code": {"title": "three psql sessions", "lines": cut("box2",
             "BEGIN;",
             "SELECT count(*) FROM accounts;",
             "ALTER TABLE accounts ADD COLUMN note text;",
             "SELECT holder FROM accounts WHERE id = 2;",
             " pid |        mode         | granted |...",
             " 513 | AccessShareLock     | t       | {}",
             " 520 | AccessExclusiveLock | f       | {513}",
             " 535 | AccessShareLock     | f       | {520}")},
         "beats": [
             {"say": "Tables have locks too. Each `SELECT` takes a light table lock, and it clashes only with the heaviest one.",
              "voice": "Tables have locks too. Each select takes a light table lock, and it clashes only with the heaviest one.",
              "mark": ["mgr"]},
             {"say": "Anna reads the tallies and leaves her sale open. Then Max, the migration, wants to add a column.",
              "mark": ["max"], "add": ["max"], "line": [0, 1, 2], "links": {M1: "solid"}, "move": [[M1, "req", 0]]},
             {"say": "`ALTER TABLE` needs the heaviest lock, so Max waits for the open read of Anna.",
              "voice": "Alter table needs the heaviest lock, so Max waits for the open read of Anna.",
              "mark": ["max"], "line": [2], "notes": [["left", "ALTER waits for Anna", "danger"]]},
             {"say": "Now Ben only wants to read the name on tally 2. His plain read waits behind Max.",
              "voice": "Now Ben only wants to read the name on tally two. His plain read waits behind Max.",
              "mark": ["ben"], "line": [3], "links": {B2: "solid"}, "move": [[B2, "back", 0]],
              "notes": [["right", "SELECT waits behind ALTER", "danger"]]},
             {"say": "`pg_locks` shows the queue: 535 waits for 520, and 520 waits for 513. One forgotten sale stops each read.",
              "voice": "P G locks shows the queue: five thirty-five waits for five twenty, and five twenty waits for five thirteen. One forgotten sale stops each read.",
              "mark": ["max"], "line": [4, 5, 6, 7]},
         ]},
        {"part": 1, "title": "A lock timeout lets the migration give up",
         "chips": ["`SET lock_timeout = '2s'`", "The ALTER fails after 2.00 s", "Try the migration again later"],
         "callout": ["insight", "Rule", "Keep each lock until the transaction ends, and keep transactions short."],
         "show": BASE + ["max"], "links": {A2: "hide", B1: "hide"},
         "code": {"title": "terminal 2, with a timeout", "lines": cut("box2 " + RUNS,
             "\\timing on",
             "SET lock_timeout = '2s';",
             "ALTER TABLE accounts ADD COLUMN memo text;",
             "ERROR:  canceling statement due to",
             "  lock timeout",
             "Time: 2002.247 ms (00:02.002)")},
         "beats": [
             {"say": "When Anna commits, Max runs, and Ben gets the name `ivy`. But the real fix is a migration that gives up.",
              "voice": "When Anna commits, Max runs, and Ben gets the name Ivy. But the real fix is a migration that gives up.",
              "mark": ["ben"], "move": [[B2, "back", 0, "back"]]},
             {"say": "So Max sets a lock timeout of 2 seconds before the `ALTER`.",
              "voice": "So Max sets a lock timeout of two seconds before the alter.",
              "mark": ["watch"], "add": ["watch"], "line": [1, 2], "set": {"watch": {"value": 0.4}}, "move": [[M1, "req", 0]]},
             {"say": "In three runs, the `ALTER` failed after 2.00 seconds, and the queue behind it moved again.",
              "voice": "In three runs, the alter failed after two seconds, and the queue behind it moved again.",
              "mark": ["max"], "line": [3, 4, 5], "links": {M1: "dashed"}, "move": [[B2, "back", 600, "back"]],
              "notes": [["top", "ALTER fails after 2.00 s", "mint"]]},
             {"say": "Max tries the migration again later. Keep each lock to the end, and keep each transaction short.",
              "mark": ["max"], "links": {M1: "dashed"}},
             {"say": "But what if each cashier holds one pen and wants the other?",
              "mark": ["pen1", "pen2"], "remove": ["max", "watch"]},
         ]},
        # ================= part 3: deadlocks
        {"part": 2, "title": "Each cashier holds one pen, waits for the other",
         "chips": ["Two transfers, opposite orders", "A cycle of waits", "Neither can move"],
         "show": BASE, "links": {M1: "hide"},
         "beats": [
             {"say": "Anna moves 12.00 from tally 1 to tally 2. At the same moment, Ben moves 8.00 from tally 2 to tally 1.",
              "voice": "Anna moves twelve from tally one to tally two. At the same moment, Ben moves eight from tally two to tally one.",
              "mark": ["anna", "ben"]},
             {"say": "Anna takes pen 1, and Ben takes pen 2.",
              "voice": "Anna takes pen one, and Ben takes pen two.",
              "mark": ["pen1", "pen2"], "set": {"pen1": {"state": "out"}, "pen2": {"state": "out"}},
              "move": [[A1, "req", 0], [B2, "req", 300]]},
             {"say": "Now Anna asks for pen 2 and waits for Ben. Ben asks for pen 1 and waits for Anna.",
              "voice": "Now Anna asks for pen two and waits for Ben. Ben asks for pen one and waits for Anna.",
              "mark": ["anna", "ben"], "move": [[A2, "req", 0], [B1, "req", 300]],
              "notes": [["left", "Anna waits for pen 2", "danger"], ["right", "Ben waits for pen 1", "danger"]]},
             {"say": "Strict two-phase locking lets neither cashier give a pen back early. That cycle of waits is a deadlock.",
              "mark": ["pen1", "pen2"], "notes": [["top", "a cycle of waits: deadlock", "danger"]]},
             {"say": "You can prevent it in your own code: take the pens in one order, the lowest account first.",
              "mark": ["t1"], "notes": [["top", "one order: lowest id first", "mint"]]},
         ]},
        {"part": 2, "title": "After one second, the manager sends Ben back",
         "chips": ["`deadlock_timeout` is `1s`", "SQLSTATE 40P01", "The loser must run again"],
         "flat": {"svg": SEQ_DEAD},
         "code": {"title": "Output of terminal 2", "lines": cut("box3 " + RUNS,
             "ERROR:  deadlock detected",
             "DETAIL:  Process 943 waits for ShareLock...",
             "on transaction 902; blocked by process 928.",
             "Process 928 waits for ShareLock...",
             "on transaction 903; blocked by process 943.",
             "  1 |         98800",
             "  2 |         21200")},
         "beats": [
             {"say": "A database cannot know which row your next statement changes. So it finds each deadlock that you did not prevent.",
              "n": 0},
             {"say": "Here is the order. Anna locks tally 1, Ben locks tally 2, and each credit waits for the other.",
              "voice": "Here is the order. Anna locks tally one, Ben locks tally two, and each credit waits for the other.",
              "n": 4, "hi": ["m0", "m1", "m2", "m3"]},
             {"say": "The docs call the search expensive, so a waiter first waits for `deadlock_timeout`, 1 second. Then it searches.",
              "voice": "The docs call the search expensive, so a waiter first waits for the deadlock timeout, one second. Then it searches.",
              "n": 5, "hi": ["m4"]},
             {"say": "Ben finds the cycle and gets `deadlock detected`, SQLSTATE 40P01. The two DETAIL lines are the cycle.",
              "voice": "Ben finds the cycle and gets deadlock detected, error four zero P zero one. The two detail lines are the cycle.",
              "n": 6, "hi": ["m5"], "line": [0, 1, 2, 3, 4]},
             {"say": "At that moment, the credit of Anna goes on. The tallies show only her transfer: 98800 and 21200.",
              "voice": "At that moment, the credit of Anna goes on. The tallies show only her transfer: ninety-eight thousand eight hundred, and twenty-one thousand two hundred.",
              "n": 7, "hi": ["m6"], "line": [5, 6]},
         ]},
        {"part": 2, "title": "A waits-for graph turns the waits into arrows",
         "chips": ["`waitsFor` and `findCycle`", "Depth-first search for a cycle", "The youngest is the victim"],
         "show": BASE, "set": {"pen1": {"state": "out"}, "pen2": {"state": "out"}}, "links": {M1: "hide"},
         "code": {"title": "LockManager.kt", "lines": cut("lm",
             "fun findCycle(): List<Long>? {",
             "  path += t",
             "  for (next in g[t].orEmpty().sorted()) {",
             "    val at = path.indexOf(next)",
             "    if (at >= 0) return path.subList(...",
             "val cycle = findCycle() ?: return victims",
             "val victim = cycle.max()",
             "abort(victim)")},
         "beats": [
             {"say": "How does the manager see a cycle? He draws an arrow from each waiter to each transaction that blocks it.",
              "mark": ["mgr"], "move": [[A2, "req", 0], [B1, "req", 300]], "notes": [["top", "the waits-for graph", "sand"]]},
             {"say": "A chain ends by itself, because the last transaction finishes. A cycle never ends.",
              "mark": ["anna", "ben"]},
             {"say": "In the lab, `waitsFor` builds the graph. Then `findCycle` follows the arrows depth first and keeps its path.",
              "voice": "In the lab, waits for builds the graph. Then find cycle follows the arrows depth first and keeps its path.",
              "mark": ["mgr"], "line": [0, 1, 2]},
             {"say": "An arrow back to a transaction on the path closes a cycle.",
              "mark": ["mgr"], "line": [3, 4]},
             {"say": "Then `detectDeadlocks` aborts the youngest, the highest id, and frees its locks. In the test, transaction 2 loses.",
              "voice": "Then detect deadlocks aborts the youngest, the highest id, and frees its locks. In the test, transaction two loses.",
              "mark": ["ben"], "line": [5, 6, 7], "set": {"pen2": {"state": "in"}}, "move": [[A2, "req", 0]],
              "notes": [["right", "transaction 2 is aborted", "danger"]]},
         ]},
        # ================= part 4: write skew and SSI
        {"part": 3, "title": "Two cards, two withdrawals, and no pen clashes",
         "chips": ["Two cards of `acct-17`, 75.00 each", "Each writer changes a different row",
                   "Both commit: -2500 and -2500"],
         "show": BASE, "set": {"t1": {"total": "7500"}, "t2": {"total": "7500"}}, "links": {M1: "hide", A2: "hide", B1: "hide"},
         "code": {"title": "two psql sessions", "lines": cut("box4",
             "BEGIN ISOLATION LEVEL SERIALIZABLE;",
             "SELECT sum(balance_cents) FROM cards",
             "  WHERE account = 'acct-17';",
             "UPDATE cards SET balance_cents =",
             "  balance_cents - 10000 WHERE id = 1;",
             "UPDATE cards SET balance_cents =",
             "  balance_cents - 10000 WHERE id = 2;",
             "COMMIT;")},
         "beats": [
             {"say": "Now the two tallies are the two cards of account `acct-17`, with 75.00 each. Their total must not go below zero.",
              "voice": "Now the two tallies are the two cards of one account, with seventy-five each. Their total must not go below zero.",
              "mark": ["t1", "t2"], "notes": [["top", "acct-17: two cards, 75.00 each", "sand"]]},
             {"say": "Anna and Ben each read the total, 150.00. Then each takes 100.00 from a different card.",
              "voice": "Anna and Ben each read the total, one hundred fifty. Then each takes one hundred from a different card.",
              "mark": ["anna", "ben"], "line": [1, 2, 3, 4, 5, 6],
              "move": [[A1, "back", 0, "back"], [B2, "back", 0, "back"], [A1, "req", 1500], [B2, "req", 1500]]},
             {"say": "They write different rows, so no pen clashes. The box runs it first under `REPEATABLE READ`, and both commit.",
              "voice": "They write different rows, so no pen clashes. The box runs it first under repeatable read, and both commit.",
              "mark": ["pen1", "pen2"], "line": [0, 7]},
             {"say": "Each card ends at -2500 cents, so the total is below zero. That bug is write skew.",
              "voice": "Each card ends at minus twenty-five hundred cents, so the total is below zero. That bug is write skew.",
              "mark": ["t1", "t2"], "set": {"t1": {"total": "-2500"}, "t2": {"total": "-2500"}},
              "notes": [["top", "write skew: -2500 each", "danger"]]},
             {"say": "Row locks order the writers of one row. They cannot see a rule over two rows.",
              "mark": ["pen1", "pen2"]},
         ]},
        {"part": 3, "title": "Under SERIALIZABLE, readers write initials on a slip",
         "chips": ["SSI and its SIREAD locks", "A reader never waits", "A table scan marks the full table"],
         "show": BASE + ["slip"], "set": {"t1": {"total": "7500"}, "t2": {"total": "7500"}},
         "links": {M1: "hide", A2: "hide", B1: "hide"},
         "code": {"title": "pg_locks in terminal 2", "lines": cut("box4",
             " locktype |    rel     | page |    mode...",
             " page     | cards_pkey |    1 | SIReadLock",
             " relation | cards      |      | SIReadLock",
             " page     | cards_pkey |    1 | SIReadLock",
             " relation | cards      |      | SIReadLock")},
         "beats": [
             {"say": "Serializable means that the result equals a run of the transactions one at a time, in some order.",
              "mark": ["mgr"]},
             {"say": "One way makes each read take a pen too. MySQL InnoDB does that, and then readers block writers again.",
              "voice": "One way makes each read take a pen too. My S Q L does that, and then readers block writers again.",
              "mark": ["pen1", "pen2"]},
             {"say": "PostgreSQL uses serializable snapshot isolation, or SSI. A reader takes no pen, and it never waits to read.",
              "voice": "Postgres uses serializable snapshot isolation, or S S I. A reader takes no pen, and it never waits to read.",
              "mark": ["anna", "ben"], "move": [[A1, "back", 0, "back"], [B2, "back", 0, "back"]]},
             {"say": "Each read leaves initials on a slip: an `SIReadLock`. The docs say that these locks block nobody.",
              "voice": "Each read leaves initials on a slip: an S I read lock. The docs say that these locks block nobody.",
              "mark": ["slip"], "line": [0, 1, 3], "set": {"slip": {"rows": [{"mark": "ok"}, {"mark": "ok"}, {}]}},
              "notes": [["top", "SIREAD lock: blocks nobody", "plain"]]},
             {"say": "The sum read the full table, so each transaction also holds a slip on the table `cards`.",
              "voice": "The sum read the full table, so each transaction also holds a slip on the table cards.",
              "mark": ["slip"], "line": [2, 4]},
         ]},
        {"part": 3, "title": "The manager finds a pivot and stops Ben's commit",
         "chips": ["Read-write dependencies", "A pivot fails with 40001", "Each transaction needs a retry loop"],
         "show": BASE + ["slip"],
         "set": {"t1": {"total": "7500"}, "t2": {"total": "7500"}, "slip": {"rows": [{"mark": "ok"}, {"mark": "ok"}, {}]}},
         "links": {M1: "hide", A2: "hide", B1: "hide"},
         "code": {"title": "COMMIT of terminal 2", "lines": cut("box4 " + RUNS,
             "ERROR:  40001: could not serialize access",
             "  due to read/write dependencies...",
             "DETAIL:  Reason code: Canceled on...",
             "  identification as a pivot, during...",
             "HINT:  The transaction might succeed...",
             "  1 |         -2500",
             "  2 |          7500")},
         "beats": [
             {"say": "Ben read card 1 before Anna changed it, so Ben comes first. Anna read card 2 before Ben changed it, so Anna comes first.",
              "voice": "Ben read card one before Anna changed it, so Ben comes first. Anna read card two before Ben changed it, so Anna comes first.",
              "mark": ["anna", "ben"], "notes": [["top", "both cannot come first", "danger"]]},
             {"say": "Both cannot be true. PostgreSQL records each such read-write dependency as an arrow between two transactions.",
              "voice": "Both cannot be true. Postgres records each such read-write dependency as an arrow between two transactions.",
              "mark": ["slip"]},
             {"say": "A paper by Ports and Grittner gives a shortcut. Watch for a pivot: one transaction with an arrow in and an arrow out.",
              "mark": ["mgr"], "notes": [["top", "pivot: one in, one out", "sand"]]},
             {"say": "Anna commits. The commit of Ben fails with 40001, as a pivot, and card 2 keeps 7500.",
              "voice": "Anna commits. The commit of Ben fails with four zero zero zero one, as a pivot, and card two keeps seventy-five hundred.",
              "mark": ["mgr"], "line": [0, 1, 2, 3, 5, 6], "set": {"t1": {"total": "-2500"}},
              "notes": [["right", "Ben: 40001, a pivot", "danger"]]},
             {"say": "The pattern can also occur with no real cycle. So under serializable, each transaction needs a retry loop.",
              "mark": ["ben"], "line": [4], "notes": [["top", "retry the full transaction", "mint"]]},
         ]},
        # ================= part 5: the cost, and why you still test it
        {"part": 4, "title": "Slips kept 97% of the speed, read pens 48%",
         "chips": ["RUBiS in the paper, pgbench here", "Spread load: no real difference", "Numbers from 2012 hardware"],
         "show": BASE + ["slip"], "set": {"slip": {"rows": [{"mark": "ok"}, {"mark": "ok"}, {}]}},
         "links": {M1: "hide"},
         "code": {"title": "pgbench on the test Mac", "lines": cut("box5",
             "pgbench -U sfz -c 8 -j 4 -T 10",
             "  --max-tries=10 -N sfz",
             "-N, repeatable read:  tps = 12865.9",
             "-N, serializable:     tps = 13064.5")},
         "beats": [
             {"say": "What do the slips cost? Ports and Grittner measured it on RUBiS, a copy of an auction site.",
              "voice": "What do the slips cost? Ports and Grittner measured it on Rubis, a copy of an auction site.",
              "mark": ["slip"]},
             {"say": "SSI kept 97% of the speed of snapshot isolation. Strict two-phase locking kept 48%.",
              "voice": "S S I kept ninety-seven percent of the speed of snapshot isolation. Strict two-phase locking kept forty-eight percent.",
              "mark": ["slip"], "notes": [["left", "SSI: 97%", "mint"], ["right", "strict 2PL: 48%", "danger"]]},
             {"say": "Those numbers come from 2012 hardware. On the test Mac, pgbench ran 8 clients for 10 seconds, with up to 10 tries.",
              "voice": "Those numbers come from twenty twelve hardware. On the test Mac, P G bench ran eight clients for ten seconds, with up to ten tries.",
              "mark": ["mgr"], "line": [0, 1]},
             {"say": "With updates spread over 1,000,000 accounts, `REPEATABLE READ` gave 11,260 to 12,866 a second. `SERIALIZABLE` gave 12,587 to 13,064.",
              "voice": "With updates spread over one million accounts, repeatable read gave about eleven to thirteen thousand a second. Serializable gave the same.",
              "mark": ["anna", "ben"], "line": [2, 3]},
             {"say": "Then each transaction also updates one of 10 branch rows. Make a guess: what happens to serializable?",
              "voice": "Then each transaction also updates one of ten branch rows. Make a guess: what happens to serializable?",
              "mark": ["t1"]},
         ]},
        {"part": 4, "title": "Hot rows still fail, and databases have bugs",
         "chips": ["Hot load: 10 branch rows", "31% to 36% failed after 10 tries", "Jepsen: PostgreSQL 12.3"],
         "callout": ["warn", "Rule", "Measure SERIALIZABLE with your own transactions, and test your rule."],
         "show": BASE + ["slip"], "set": {"slip": {"rows": [{"mark": "ok"}, {"mark": "ok"}, {}]}},
         "links": {M1: "hide"},
         "code": {"title": "pgbench, hot load", "lines": cut("box5",
             "hot, serializable:    tps = 1407.9",
             "  retried 18774 (85.220%)",
             "  failed 7952 (36.096%)")},
         "beats": [
             {"say": "Under `SERIALIZABLE`, ten runs gave 1,278 to 5,553 transactions a second. The plan of the branch table changed between runs.",
              "voice": "Under serializable, ten runs gave about one thousand three hundred to five thousand five hundred a second. The plan of the branch table changed between runs.",
              "mark": ["mgr"], "line": [0], "notes": [["top", "hot rows: 1,278 to 5,553", "plain"]]},
             {"say": "In the three slowest runs, 31% to 36% of the transactions still failed after 10 tries.",
              "voice": "In the three slowest runs, thirty-one to thirty-six percent of the transactions still failed after ten tries.",
              "mark": ["mgr"], "line": [1, 2], "notes": [["top", "31% to 36% still failed", "danger"]]},
             {"say": "The times change with the load of the computer. So measure serializable with your own transactions before you choose it.",
              "mark": ["slip"]},
             {"say": "A guarantee is also code. Jepsen tested PostgreSQL 12.3 on one node, and found six cases of write skew.",
              "voice": "A guarantee is also code. Jepsen tested Postgres twelve point three on one node, and found six cases of write skew.",
              "mark": ["slip"], "notes": [["top", "six cases of write skew", "danger"]]},
             {"say": "The fix came in the minor release of August 2020. So install each minor release, and test your rule under real load.",
              "voice": "The fix came in the minor release of August twenty twenty. So install each minor release, and test your rule under real load.",
              "mark": ["mgr"], "notes": [["top", "install each minor release", "mint"]]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker, Gradle and psql", "14 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box1 " + RUNS,
             "cd labs",
             "docker compose -f env/postgres.yml up -d --wait",
             "docker compose -f env/postgres.yml exec db psql -U sfz",
             "./gradlew :internals:test --tests 'sfz.txn.l05.*'",
             "14 tests completed, 14 failed",
             "internals/src/main/kotlin/sfz/txn/l05/LockManager.kt",
             "Write acquire and release.",
             "Write waitsFor and findCycle.",
             "Write detectDeadlocks, and run the tests until all 14 pass.",
             "./gradlew :internals:test --tests 'sfz.txn.l05.*'",
             "... two readers that both upgrade to write deadlock() PASSED",
             "BUILD SUCCESSFUL in 37s")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start PostgreSQL with Docker, and open psql for the boxes.",
              "voice": "Now do it on your own computer. From the labs folder, start Postgres with Docker, and open P S Q L for the boxes.",
              "line": [0, 1, 2]},
             {"say": "Then run the lab tests with Gradle. On the test Mac, all 14 tests failed at first.",
              "voice": "Then run the lab tests with Gradle. On the test Mac, all fourteen tests failed at first.",
              "line": [3, 4]},
             {"say": "Open `LockManager.kt`. Write `acquire` and `release` first, then `waitsFor` and `findCycle`.",
              "voice": "Open lock manager dot K T. Write acquire and release first, then waits for and find cycle.",
              "line": [5, 6, 7]},
             {"say": "Last, write `detectDeadlocks`, and run the tests again.",
              "voice": "Last, write detect deadlocks, and run the tests again.",
              "line": [8, 9]},
             {"say": "With the reference answer, all 14 tests passed in 37 seconds, the deadlock tests too.",
              "voice": "With the reference answer, all fourteen tests passed in thirty-seven seconds, the deadlock tests too.",
              "line": [10, 11]},
         ]},
        {"part": 4, "title": "Back at the morning rush, no change is lost",
         "chips": ["One lock order, one retry loop", "40001 and 40P01 are normal", "A payment paid twice"],
         "show": BASE, "links": {M1: "hide", A2: "hide", B1: "hide"},
         "code": {"title": "psql, when requests hang", "lines": cut("text box2",
             "SELECT pid, pg_blocking_pids(pid),",
             "  wait_event_type, state",
             "FROM pg_stat_activity",
             "WHERE wait_event_type = 'Lock';",
             "SET lock_timeout = '2s';")},
         "beats": [
             {"say": "The next morning rush comes. Anna and Ben take the pens in one order, tally 1 first, and no change gets lost.",
              "voice": "The next morning rush comes. Anna and Ben take the pens in one order, tally one first, and no change gets lost.",
              "mark": ["anna", "ben"], "move": [[A1, "req", 0], [B1, "req", 1200]],
              "notes": [["top", "no change is lost", "mint"]]},
             {"say": "Sometimes the manager still sends a cashier back. 40P01 is a deadlock, and 40001 is a serialization failure.",
              "voice": "Sometimes the manager still sends a cashier back. Four zero P zero one is a deadlock, and four zero zero zero one is a serialization failure.",
              "mark": ["mgr"]},
             {"say": "Neither is a bug of the database. It stopped one transaction to keep a serial order.",
              "mark": ["mgr"]},
             {"say": "In your code, look for the order of your locks, and for a retry loop on both errors. Give each payment a unique key, so a second run cannot pay twice.",
              "mark": ["anna", "ben"], "notes": [["top", "one lock order, one retry", "mint"]]},
             {"say": "When requests hang, ask `pg_stat_activity` who waits. And put a lock timeout in front of each migration.",
              "voice": "When requests hang, ask P G stat activity who waits. And put a lock timeout in front of each migration.",
              "mark": ["mgr"], "line": [0, 1, 2, 3, 4]},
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
                if w.lower() not in {"morning", "nothing", "thing", "string", "pending", "setting", "blocking", "locking"}:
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
    out = ROOT / "content/story/txn-05.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
