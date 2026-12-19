#!/usr/bin/env python3
"""The story video of txn-07, "Atomic commit across machines: two-phase commit and XA": writes content/story/txn-07.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/txn07_stage.py): the same cafe app, the same
people and the same objects, and it plays alone.

The plan:
- The place: your cafe app at the morning rush. A customer pays 30.00 for a coffee from wallet w-17 to the cafe m-cafe.
- The people: Omar runs the payment (the coordinator) and keeps a notebook (the decision log). Nina keeps the wallets and Ben keeps the cafe balances, at two separate desks (the databases wallets and payouts).
- The stake: Nina commits the debit, the line to Ben drops, and the wallet shows 7000 cents while the cafe shows 0. Nobody gets an error.
- Step 1 (part 1): one payment, two commits, a dropped line; on one machine one log record decides, two machines have two logs.
- Steps 2 (part 2): each desk prepares and votes yes; one forced line in the notebook is the commit point; phase 2 commits; a sequence diagram of the order and the two points of no return; a no vote (txf-dup, 23505) and presumed abort.
- Steps 3 (part 3): PostgreSQL as a desk: PREPARE TRANSACTION, the feature off by default, the invisible prepared debit, pg_prepared_xacts, COMMIT PREPARED after a restart.
- Steps 4 (part 4): Omar faints after the votes: in doubt, a blocking protocol, 55P03 for the next customer, process 0 and 10.13 s in psql, the locks after a restart, recovery from the notebook (a sequence diagram and Coordinator.recover), the rollback by hand that splits a payment.
- Steps 5 (part 5): XA for desks of different products: XAResource, the Xid, the gid of XaDemo in Base64, recover gives only ids, the notebook on the local disk of a container.
- Steps 6 (part 6): Percolator puts the decision in the data; a saga of three local steps with a refund; how to do it on your computer; the return.
- The first fix that fails: a refund after the second commit fails. The refund is a new transaction, and it can fail too.
- The turn: no desk commits until each desk promises, and one line on disk decides before any desk hears it.
- The real thing: the psql boxes (PREPARE TRANSACTION, COMMIT PREPARED, pg_prepared_xacts, 55P03), Coordinator.run and Coordinator.recover of the lab, and the output of XaDemo, in code panels.
- The cost or the limit: two round trips and disk waits with the row locks held; one dead coordinator blocks its participants; a lost notebook needs a person; a saga gives up isolation.
- The return: the next morning the cafe total is correct. In your code, look for the place where the coordinator keeps its notebook, and for old rows in pg_prepared_xacts.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from txn07_stage import STAGE          # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/sql/src"
RUN = Path("/private/tmp/claude-501/s/683815132202/scratchpad/txn07/run")
LESSON = json.loads((ROOT / "content/lessons/txn-07.json").read_text())

# ---- the sources of the code panels: each line of a panel is cut from one of them, never typed again
def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "run": (LAB / "solution/kotlin/sfz/txn/l07/TwoPhaseCommit.kt").read_text(),
    "test": (LAB / "test/kotlin/sfz/txn/l07/TwoPhaseCommitTest.kt").read_text(),
    "xa": (LAB / "demo/kotlin/sfz/txn/l07/demo/XaDemo.kt").read_text(),
    "box1": _try_text(0), "box3": _try_text(2), "box4": _try_text(3), "xaout": _try_text(4),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    # the command of the lab, as the brief of this video gives it (the lesson says "from the labs folder")
    "task": "cd labs && ./gradlew :sql:test --tests 'sfz.txn.l07.*'",
}
if RUN.exists():   # the raw measured output, when this computer still has it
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


O_N, O_B, C_N = "on", "ob", "cn"
BASE = ["book", "omar", "nina", "ben", "tw", "tc"]
START = {"tw": {"total": "10000"}, "tc": {"total": "0"}, "book": {"rows": 3, "fresh": False},
         "nina": {"bad": False, "sleep": False}, "ben": {"bad": False, "sleep": False}}
HIDE_C = {C_N: "hide"}

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: the container in which Omar works (the place of the decision log on a local disk)
things["box"] = {"kind": "Container", "at": [-12, 4], "phone": None, "opts": {"label": "omar"}}

PARTIES = ["Notebook", "Omar", "Nina", "Ben"]
SEQ_2PC = seq(PARTIES, [
    {"from": "Omar", "to": "Nina", "label": "PREPARE txf-1"},
    {"from": "Nina", "to": "Omar", "label": "yes", "kind": "reply"},
    {"from": "Omar", "to": "Ben", "label": "PREPARE txf-1"},
    {"from": "Ben", "to": "Omar", "label": "yes", "kind": "reply"},
    {"from": "Omar", "to": "Notebook", "label": "txf-1 COMMIT"},
    {"from": "Omar", "to": "Nina", "label": "COMMIT PREPARED"},
    {"from": "Omar", "to": "Ben", "label": "COMMIT PREPARED"},
], label="Two-phase commit: prepare, two yes votes, the decision line, then the commits")

SEQ_RECOVER = seq(PARTIES, [
    {"from": "Omar", "to": "Nina", "label": "PREPARE: yes"},
    {"from": "Omar", "to": "Ben", "label": "PREPARE: yes"},
    {"from": "Omar", "to": "Notebook", "label": "txf-1 COMMIT"},
    {"from": "Omar", "to": "Omar", "label": "crash"},
    {"from": "Omar", "to": "Notebook", "label": "committed(txf-1)?"},
    {"from": "Notebook", "to": "Omar", "label": "yes", "kind": "reply"},
    {"from": "Omar", "to": "Nina", "label": "COMMIT PREPARED"},
    {"from": "Omar", "to": "Ben", "label": "COMMIT PREPARED"},
], label="Recovery: the restarted coordinator reads its log, then commits each prepared branch")

STORY = {
    "slug": "txn-07", "lesson": "txn-07", "section": 0,
    "title": "One payment, two desks, one notebook: two-phase commit",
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
        # ================= part 1: two commits on two machines lose 30.00
        {"part": 0, "title": "One coffee payment needs two desks to agree",
         "chips": ["Two databases, one payment", "30.00 from `w-17` to `m-cafe`", "Two commits, no shared record"],
         "show": BASE, "set": START, "links": HIDE_C,
         "beats": [
             {"say": "It is the morning rush at your cafe app. A customer pays 30.00 for a coffee from wallet `w-17`.",
              "voice": "It is the morning rush at your cafe app. A customer pays thirty for a coffee from wallet W seventeen.",
              "mark": ["tw"], "notes": [["top", "one coffee: 30.00", "sand"]]},
             {"say": "Omar runs the payment. Nina keeps the wallets at one desk, and Ben keeps the cafe balances at a second desk.",
              "mark": ["nina", "ben"], "notes": [["left", "Nina: the wallets", "sand"], ["right", "Ben: cafe balances", "sand"]]},
             {"say": "In the code, each desk is one database, and Omar is the payment code. For a transaction, the two databases are as separate as two machines.",
              "mark": ["omar"], "notes": [["top", "each desk: one database", "sand"]]},
             {"say": "The wallet holds 10000 cents, and the cafe holds 0. Omar moves the money with two commits, one at each desk.",
              "voice": "The wallet holds ten thousand cents, and the cafe holds zero. Omar moves the money with two commits, one at each desk.",
              "mark": ["tw", "tc"]},
             {"say": "Make a guess: what can go wrong?",
              "mark": ["omar"]},
         ]},
        {"part": 0, "title": "Nina commits, the line drops, and 30.00 vanishes",
         "chips": ["`COMMIT` on `wallets`, then `payouts`", "The debit commits alone", "The credit rolls back"],
         "show": BASE, "set": START, "links": HIDE_C,
         "code": {"title": "one psql session", "lines": cut("box1",
             "\\c wallets",
             "BEGIN;",
             "UPDATE wallets SET balance_minor =",
             "  balance_minor - 3000 WHERE id = 'w-17';",
             "COMMIT;",
             "\\c payouts",
             "BEGIN;",
             "UPDATE merchant_balances SET ...")},
         "beats": [
             {"say": "Nina takes 30.00 from the wallet and commits: `BEGIN`, an `UPDATE`, and `COMMIT` on `wallets`.",
              "voice": "Nina takes thirty from the wallet and commits: begin, an update, and commit on wallets.",
              "mark": ["nina"], "line": [1, 2, 3, 4], "set": {"tw": {"total": "7000"}},
              "move": [[O_N, "msg", 0], [O_N, "back", 1500, "back"]], "notes": [["left", "debit committed", "plain"]]},
             {"say": "Then Ben opens a transaction on `payouts` and adds 30.00 to the cafe.",
              "voice": "Then Ben opens a transaction on payouts and adds thirty to the cafe.",
              "mark": ["ben"], "line": [5, 6, 7], "move": [[O_B, "msg", 0]]},
             {"say": "Before Ben commits, the line drops. In the lab, `\\c` closes the connection, as a crash does.",
              "voice": "Before Ben commits, the line drops. In the lab, backslash C closes the connection, as a crash does.",
              "mark": ["ben"], "links": {O_B: "dashed"}, "notes": [["right", "the line drops", "danger"]]},
             {"say": "PostgreSQL rolls back the open transaction of Ben. What do the two balances show now?",
              "voice": "Postgres rolls back the open transaction of Ben. What do the two balances show now?",
              "mark": ["tc"], "links": {O_B: "dashed"}},
         ]},
        {"part": 0, "title": "No error comes, and a refund can fail too",
         "chips": ["A refund after the commit", "`w-17` 7000, `m-cafe` 0", "The refund can fail"],
         "show": BASE, "set": dict(START, tw={"total": "7000"}), "links": dict(HIDE_C, **{O_B: "dashed"}),
         "code": {"title": "Output on the test Mac", "lines": cut("box1 run_box1",
             " balance_minor",
             "          7000",
             "(1 row)",
             "You are now connected to database \"payouts\"",
             " balance_minor",
             "             0",
             "(1 row)")},
         "beats": [
             {"say": "The wallet shows 7000, and the cafe shows 0. Neither database reports an error.",
              "voice": "The wallet shows seven thousand, and the cafe shows zero. Neither database reports an error.",
              "mark": ["tc"], "line": [1, 5], "notes": [["top", "the cafe got 0", "danger"]]},
             {"say": "Omar tries a first fix: a refund. But the refund is a new transaction, and it can fail too.",
              "mark": ["omar"], "notes": [["top", "first fix fails: a refund", "danger"]]},
             {"say": "On one machine, one record in the write-ahead log decides a commit. Two machines have two logs, and no record covers both.",
              "mark": ["nina", "ben"], "notes": [["top", "two logs, no shared record", "plain"]]},
             {"say": "So Omar needs two rules. No desk commits until each desk promises, and one record on disk decides.",
              "mark": ["book"], "notes": [["top", "promise first, then decide", "mint"]]},
         ]},
        # ================= part 2: two-phase commit
        {"part": 1, "title": "Each desk promises first, and keeps its row locked",
         "chips": ["Phase 1: `PREPARE TRANSACTION`", "Two yes votes", "Row locks stay on"],
         "show": BASE, "set": START, "links": HIDE_C,
         "code": {"title": "TwoPhaseCommit.kt", "lines": cut("run",
             "for (p in participants) {",
             "  try {",
             "    p.exec(\"BEGIN\")",
             "    work[p.name].orEmpty()",
             "      .forEach { p.exec(it) }",
             "    p.exec(\"PREPARE TRANSACTION",
             "      '${p.gid(txId)}'\")",
             "    prepared += p")},
         "beats": [
             {"say": "So Omar changes the rule. First, he asks each desk to prepare its change.",
              "mark": ["omar"], "move": [[O_N, "msg", 0], [O_B, "msg", 300]], "notes": [["top", "phase 1: prepare", "plain"]]},
             {"say": "Nina and Ben write their changes and a prepare record to disk. Then each desk votes yes.",
              "mark": ["nina", "ben"], "move": [[O_N, "back", 0, "back"], [O_B, "back", 300, "back"]],
              "notes": [["left", "yes, w-17 locked", "plain"], ["right", "yes, m-cafe locked", "plain"]]},
             {"say": "A yes vote is a promise to commit later, also after a crash. The desk keeps its row locks until then.",
              "mark": ["tw"], "notes": [["left", "row locks stay on", "danger"]]},
             {"say": "In the code, Omar is the coordinator, and each database is a participant. Phase one ends with `PREPARE TRANSACTION`.",
              "voice": "In the code, Omar is the coordinator, and each database is a participant. Phase one ends with prepare transaction.",
              "mark": ["omar"], "line": [2, 3, 4, 5, 6]},
         ]},
        {"part": 1, "title": "One line in Omar's notebook is the commit point",
         "chips": ["`log.recordCommit(txId)`", "`txf-1 COMMIT`, forced to disk", "Phase 2 cannot go back"],
         "show": BASE, "set": START, "links": HIDE_C,
         "code": {"title": "TwoPhaseCommit.kt", "lines": cut("run",
             "fun recordCommit(txId: String) {",
             "  ...encode(\"$txId COMMIT\\n\"))",
             "  ch.force(true) // fsync",
             "}",
             "log.recordCommit(txId) // the commit point",
             "participants.forEachIndexed { i, p ->",
             "  p.exec(\"COMMIT PREPARED '${p.gid(txId)}'\")",
             "}")},
         "beats": [
             {"say": "Both votes are yes. Now Omar writes one line in his notebook: `txf-1 COMMIT`.",
              "voice": "Both votes are yes. Now Omar writes one line in his notebook: T X F one, commit.",
              "mark": ["book"], "line": [1], "set": {"book": {"rows": 4, "fresh": True}}, "notes": [["top", "txf-1 COMMIT", "mint"]]},
             {"say": "He forces the line to disk before he tells anyone. That line is the commit point.",
              "mark": ["book"], "line": [4], "notes": [["top", "the commit point", "mint"]]},
             {"say": "In the code, the notebook is the decision log, and `force(true)` makes the disk keep the line.",
              "voice": "In the code, the notebook is the decision log, and force true makes the disk keep the line.",
              "mark": ["book"], "line": [0, 1, 2], "notes": [["top", "notebook: the decision log", "sand"]]},
             {"say": "Then phase two: Omar tells each desk to commit, and the cafe gets its 30.00. This protocol is two-phase commit, or 2PC.",
              "voice": "Then phase two: Omar tells each desk to commit, and the cafe gets its thirty. This protocol is two-phase commit, or two P C.",
              "mark": ["tc"], "line": [5, 6, 7], "set": {"tw": {"total": "7000"}, "tc": {"total": "3000"}},
              "move": [[O_N, "msg", 0], [O_B, "msg", 300]], "notes": [["top", "two-phase commit (2PC)", "sand"]]},
         ]},
        {"part": 1, "title": "Two points of no return, and two round trips",
         "chips": ["Prepare, vote, decide, commit", "No desk commits before the line", "Locks held for two round trips"],
         "flat": {"svg": SEQ_2PC},
         "beats": [
             {"say": "Here is the order, from top to bottom. Omar sends prepare to Nina, and she votes yes.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Ben gets prepare and votes yes too. Now neither desk can abort alone.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "Then the commit line goes into the notebook. From here, the payment is committed, also before any desk hears it.",
              "n": 5, "hi": ["m4"]},
             {"say": "Last, the two commits go out. If a desk does not answer, Omar sends the message again.",
              "n": 7, "hi": ["m5", "m6"]},
             {"say": "The price is time with locks: two round trips in place of one, and each record waits for a disk.",
              "n": 7, "hi": ["m0", "m1", "m5"]},
         ]},
        {"part": 1, "title": "A no vote aborts, and the notebook stays empty",
         "chips": ["`txf-dup` is already in `payouts`", "SQLSTATE 23505: a no vote", "Nothing to undo"],
         "show": BASE, "set": START, "links": HIDE_C,
         "code": {"title": "TwoPhaseCommit.kt", "lines": cut("run",
             "} catch (e: SQLException) {",
             "  p.exec(\"ROLLBACK\")",
             "  prepared.forEach { it.exec(",
             "    \"ROLLBACK PREPARED '${it.gid(txId)}'\") }",
             "  return Outcome.Aborted(p.name, e.sqlState)",
             "}")},
         "beats": [
             {"say": "Now a payment with a no vote. Ben already holds a payout entry for `txf-dup`.",
              "voice": "Now a payment with a no vote. Ben already holds a payout entry for T X F dup.",
              "mark": ["ben"], "notes": [["right", "txf-dup: already there", "plain"]]},
             {"say": "Nina votes yes. The insert of Ben fails with 23505, a unique violation, so Ben votes no.",
              "voice": "Nina votes yes. The insert of Ben fails with two three five zero five, a unique violation, so Ben votes no.",
              "mark": ["ben"], "line": [0], "set": {"ben": {"bad": True}},
              "move": [[O_N, "msg", 0], [O_N, "back", 1200, "back"], [O_B, "msg", 2000]], "notes": [["right", "no: 23505", "danger"]]},
             {"say": "Omar sends `ROLLBACK` to Ben and `ROLLBACK PREPARED` to Nina. The wallet stays at 10000.",
              "voice": "Omar sends rollback to Ben, and rollback prepared to Nina. The wallet stays at ten thousand.",
              "mark": ["omar"], "line": [1, 2, 3], "move": [[O_B, "msg", 0], [O_N, "msg", 300]]},
             {"say": "Omar writes nothing in his notebook. A transaction with no commit line counts as aborted: this rule is presumed abort.",
              "mark": ["book"], "line": [4], "notes": [["top", "no line: presumed abort", "mint"]]},
             {"say": "So how does a real database keep a promise?",
              "mark": ["nina"]},
         ]},
        # ================= part 3: PostgreSQL as a participant
        {"part": 2, "title": "In PostgreSQL, PREPARE TRANSACTION is the yes vote",
         "chips": ["`PREPARE TRANSACTION 'txf-1@wallets'`", "Off by default", "The debit is invisible"],
         "show": BASE, "set": START, "links": HIDE_C,
         "code": {"title": "psql, terminal 1", "lines": cut("box3 run_box3",
             "UPDATE wallets SET balance_minor =",
             "  balance_minor - 3000 WHERE id = 'w-17';",
             "PREPARE TRANSACTION 'txf-1@wallets';",
             "ERROR:  prepared transactions are disabled",
             "ALTER SYSTEM SET",
             "  max_prepared_transactions = 10;",
             "SELECT balance_minor FROM wallets ...",
             "         10000")},
         "beats": [
             {"say": "In PostgreSQL, the yes vote of Nina is `PREPARE TRANSACTION`, with the id `txf-1@wallets`.",
              "voice": "In Postgres, the yes vote of Nina is prepare transaction, with the id T X F one at wallets.",
              "mark": ["nina"], "line": [0, 1, 2], "notes": [["left", "PREPARE TRANSACTION", "plain"]]},
             {"say": "On a new server, it fails: prepared transactions are disabled.",
              "mark": ["nina"], "line": [3], "set": {"nina": {"bad": True}}, "notes": [["left", "disabled by default", "danger"]]},
             {"say": "The setting `max_prepared_transactions` is 0 by default. Set it to 10, and restart the server.",
              "voice": "The setting max prepared transactions is zero by default. Set it to ten, and restart the server.",
              "mark": ["nina"], "line": [4, 5], "set": {"nina": {"bad": False}}, "notes": [["left", "set to 10, then restart", "plain"]]},
             {"say": "The docs say that this command is for transaction managers, the coordinators, and not for applications.",
              "mark": ["omar"]},
             {"say": "After the restart, the prepare works. Then Nina reads `w-17`, and it still shows 10000: the prepared debit is invisible.",
              "voice": "After the restart, the prepare works. Then Nina reads W seventeen, and it still shows ten thousand: the prepared debit is invisible.",
              "mark": ["tw"], "line": [6, 7], "set": {"nina": {"bad": False}}, "notes": [["left", "invisible until the commit", "sand"]]},
         ]},
        {"part": 2, "title": "The promise waits on disk and survives a restart",
         "chips": ["`pg_prepared_xacts`, `COMMIT PREPARED`", "No session owns the change", "Same user or a superuser"],
         "show": BASE, "set": START, "links": HIDE_C,
         "code": {"title": "psql, terminal 2", "lines": cut("box3 run_box3",
             "PREPARE TRANSACTION 'txf-1@payouts';",
             "SELECT gid, database FROM pg_prepared_xacts",
             "      gid      | database",
             " txf-1@payouts | payouts",
             " txf-1@wallets | wallets",
             "COMMIT PREPARED 'txf-1@payouts';",
             "COMMIT PREPARED 'txf-1@wallets';",
             "          7000")},
         "beats": [
             {"say": "Ben prepares `txf-1@payouts`. Each desk has its own id, because an id must be unique on the server.",
              "voice": "Ben prepares T X F one at payouts. Each desk has its own id, because an id must be unique on the server.",
              "mark": ["ben"], "line": [0], "move": [[O_B, "msg", 0], [O_B, "back", 1300, "back"]]},
             {"say": "The change now belongs to no session. The view `pg_prepared_xacts` lists it, with its database.",
              "voice": "The change now belongs to no session. The view P G prepared X acts lists it, with its database.",
              "mark": ["nina", "ben"], "line": [1, 2, 3, 4], "notes": [["top", "no session owns it", "plain"]]},
             {"say": "Later, a session of the same user, or of a superuser, sends `COMMIT PREPARED`. Nina then reads 7000.",
              "voice": "Later, a session of the same user, or of a superuser, sends commit prepared. Nina then reads seven thousand.",
              "mark": ["tw"], "line": [5, 6, 7], "move": [[O_B, "msg", 0], [O_N, "msg", 300]],
              "set": {"tw": {"total": "7000"}, "tc": {"total": "3000"}}},
             {"say": "That session can come after a restart of the server, because the promise is on disk. But what if Omar never comes back?",
              "mark": ["omar"], "notes": [["top", "survives a restart", "mint"]]},
         ]},
        # ================= part 4: the coordinator crash, in doubt, recovery
        {"part": 3, "title": "Omar faints after the votes, and the desks wait",
         "chips": ["A crash after `PREPARE`", "Both desks are in doubt", "The next payment fails: 55P03"],
         "show": BASE, "set": START, "links": HIDE_C,
         "code": {"title": "TwoPhaseCommitTest.kt", "lines": cut("test",
             "assertThat(wallet()).isEqualTo(10000)",
             "assertThat(merchant()).isEqualTo(0)",
             "SET lock_timeout = '300ms'",
             "UPDATE wallets SET balance_minor =",
             "  balance_minor - 100 WHERE id = 'w-17'",
             "assertThat(e.sqlState)",
             "  .isEqualTo(\"55P03\")")},
         "beats": [
             {"say": "Back at the cafe. Both desks vote yes, and then Omar faints.",
              "mark": ["nina", "ben"], "dim": ["omar"], "move": [[O_N, "back", 0, "back"], [O_B, "back", 300, "back"]],
              "notes": [["top", "two yes votes, no Omar", "danger"]]},
             {"say": "Nina is in doubt. She cannot commit, because the vote of Ben can be no.",
              "mark": ["nina"], "dim": ["omar"], "notes": [["left", "in doubt", "danger"]]},
             {"say": "She cannot roll back, because the notebook can say commit. Only the notebook knows.",
              "mark": ["book"], "dim": ["omar"]},
             {"say": "So two-phase commit is a blocking protocol: one dead coordinator stops its participants. Readers still see the old values.",
              "mark": ["nina", "ben"], "dim": ["omar"], "line": [0, 1], "notes": [["top", "a blocking protocol", "danger"]]},
             {"say": "Then the next customer pays from `w-17`. With a lock timeout of 300 milliseconds, the payment fails with 55P03: lock not available.",
              "voice": "Then the next customer pays from W seventeen. With a lock timeout of three hundred milliseconds, the payment fails with five five P zero three: lock not available.",
              "mark": ["cust"], "dim": ["omar"], "add": ["cust", "glass"], "links": {C_N: "solid"},
              "move": [[C_N, "req", 0]], "line": [2, 3, 4, 5, 6], "notes": [["left", "55P03: lock not available", "danger"]]},
         ]},
        {"part": 3, "title": "A server restart does not free the row",
         "chips": ["`pg_blocking_pids` shows process 0", "The lock comes back after a restart", "VACUUM cannot clean up"],
         "show": BASE + ["cust", "glass"], "set": START,
         "code": {"title": "Output of the psql box", "lines": cut("box4 run_box4 run_box4_t3",
             " pid | blocked_by |  wait_event",
             "  84 | {0}        | transactionid",
             "ERROR:  canceling statement due to",
             "  lock timeout",
             "terminal 3 took 10.133085000 s",
             "      gid      | database",
             " txf-2@payouts | payouts",
             " txf-2@wallets | wallets")},
         "beats": [
             {"say": "In psql, the PostgreSQL shell, you can watch the wait. A third session waits on `w-17`, and process 0 blocks it.",
              "voice": "In P S Q L, the Postgres shell, you can watch the wait. A third session waits on W seventeen, and process zero blocks it.",
              "mark": ["cust"], "dim": ["omar"], "line": [0, 1], "move": [[C_N, "req", 0]],
              "notes": [["left", "blocked by process 0", "danger"]]},
             {"say": "No session owns the prepared change, so the blocker has no process. With a timeout of 10 seconds, the wait took 10.13 seconds.",
              "voice": "No session owns the prepared change, so the blocker has no process. With a timeout of ten seconds, the wait took ten point one three seconds.",
              "mark": ["glass"], "dim": ["omar"], "line": [2, 3, 4], "notes": [["left", "10.13 s, then an error", "danger"]]},
             {"say": "Then restart the server. The two prepared changes come back, with their locks.",
              "mark": ["nina", "ben"], "dim": ["omar"], "line": [5, 6, 7], "remove": ["cust", "glass"],
              "notes": [["top", "back after the restart", "danger"]]},
             {"say": "An old prepared change also blocks `VACUUM`, so the database cannot reclaim storage.",
              "voice": "An old prepared change also blocks vacuum, so the database cannot reclaim storage.",
              "mark": ["nina"], "dim": ["omar"]},
         ]},
        {"part": 3, "title": "Recovery reads the notebook before it tells anyone",
         "chips": ["`Coordinator.recover()`", "Commit what the log decided", "Roll back the rest"],
         "flat": {"svg": SEQ_RECOVER},
         "code": {"title": "TwoPhaseCommit.kt", "lines": cut("run",
             "for (gid in p.preparedGids()",
             "    .filter { it.endsWith(suffix) }) {",
             "  val txId = gid.removeSuffix(suffix)",
             "  if (log.committed(txId)) {",
             "    p.exec(\"COMMIT PREPARED '$gid'\")",
             "  } else {",
             "    p.exec(\"ROLLBACK PREPARED '$gid'\")",
             "  }")},
         "beats": [
             {"say": "Here is a crash from the lab test. Both desks prepare, and Omar writes the commit line.",
              "n": 3, "hi": ["m0", "m1", "m2"]},
             {"say": "Then Omar crashes before he tells anyone.",
              "n": 4, "hi": ["m3"]},
             {"say": "When he restarts, his first job is recovery. He reads his notebook before he talks to any desk.",
              "n": 6, "hi": ["m4", "m5"], "line": [3]},
             {"say": "The line `txf-1 COMMIT` is there. So Omar sends `COMMIT PREPARED` to each desk, and the cafe gets its 3000 cents.",
              "voice": "The line T X F one, commit, is there. So Omar sends commit prepared to each desk, and the cafe gets its three thousand cents.",
              "n": 8, "hi": ["m6", "m7"], "line": [3, 4]},
             {"say": "In the code, `recover` takes only the ids that end with `@` and its desk name. Another coordinator owns the rest.",
              "voice": "In the code, recover takes only the ids that end with the at sign and its desk name. Another coordinator owns the rest.",
              "n": 8, "line": [0, 1, 2]},
             {"say": "With no commit line, it sends `ROLLBACK PREPARED`: presumed abort again. So the line must be on disk before the first commit.",
              "voice": "With no commit line, it sends rollback prepared: presumed abort again. So the line must be on disk before the first commit.",
              "n": 8, "hi": ["m2"], "line": [5, 6]},
         ]},
        {"part": 3, "title": "A rollback by hand can split the payment",
         "chips": ["`ROLLBACK PREPARED` by hand", "One desk commits, one rolls back", "No tool reports it"],
         "show": BASE, "set": START, "links": HIDE_C,
         "beats": [
             {"say": "Now the usual mistake. To free the cafe row, an administrator rolls back the old prepared change `txf-5@payouts` by hand.",
              "voice": "Now the usual mistake. To free the cafe row, an administrator rolls back the old prepared change T X F five at payouts by hand.",
              "mark": ["ben"], "dim": ["omar"], "set": {"ben": {"bad": True}}, "notes": [["right", "rolled back by hand", "danger"]]},
             {"say": "But the notebook says `txf-5 COMMIT`, and Nina committed already. The cafe never gets its 30.00.",
              "voice": "But the notebook says T X F five, commit, and Nina committed already. The cafe never gets its thirty.",
              "mark": ["book"], "set": {"tw": {"total": "7000"}, "book": {"rows": 4, "fresh": True}},
              "notes": [["top", "debit kept, credit lost", "danger"]]},
             {"say": "No tool reports it. Read the decision log before you finish an id by hand.",
              "mark": ["book"], "notes": [["top", "read the log first", "mint"]]},
             {"say": "And what if one desk is not PostgreSQL?",
              "voice": "And what if one desk is not Postgres?",
              "mark": ["ben"]},
         ]},
        # ================= part 5: XA and JTA
        {"part": 4, "title": "XA gives desks of different products one script",
         "chips": ["`XAResource` and `Xid`", "The driver sends `PREPARE TRANSACTION`", "Only products with XA"],
         "show": BASE, "set": START, "links": HIDE_C,
         "code": {"title": "XaDemo.kt", "lines": cut("xa",
             "override fun getFormatId(): Int = 1001",
             "val xid = TxXid(\"txf-7\", db)",
             "resource.start(xid, XAResource.TMNOFLAGS)",
             "xa.connection.createStatement()...",
             "resource.end(xid, XAResource.TMSUCCESS)",
             "val vote = resource.prepare(xid)",
             "resource.commit(xid, false)")},
         "beats": [
             {"say": "Often the second desk is a different product, such as a message broker. The desks need one shared script.",
              "mark": ["ben"], "notes": [["right", "a different product", "plain"]]},
             {"say": "That script is XA, a standard interface between a transaction manager and each resource. JTA is its Java form.",
              "voice": "That script is X A, a standard interface between a transaction manager and each resource. J T A is its Java form.",
              "mark": ["nina", "ben"], "notes": [["top", "XA: one shared script", "sand"]]},
             {"say": "Each desk gives Omar an `XAResource`, with start, end, prepare, commit, rollback and recover.",
              "voice": "Each desk gives Omar an X A resource, with start, end, prepare, commit, rollback and recover.",
              "mark": ["omar"], "line": [2, 4, 5, 6], "move": [[O_N, "msg", 0], [O_B, "msg", 300]]},
             {"say": "An `Xid` names the branch of one desk: a format id, a global id and a branch qualifier.",
              "voice": "An X I D names the branch of one desk: a format id, a global id and a branch qualifier.",
              "mark": ["nina"], "line": [0, 1]},
         ]},
        {"part": 4, "title": "The driver packs the Xid into the gid",
         "chips": ["`XaDemo`", "`1001_dHhmLTc=_d2FsbGV0cw==`", "`recover` gives no decision"],
         "show": BASE, "set": START, "links": HIDE_C,
         "code": {"title": "Output of XaDemo", "lines": cut("xaout run_xademo1",
             "wallets  prepare -> XA_OK, a yes vote",
             "payouts  1001_dHhmLTc=_cGF5b3V0cw==",
             "wallets  1001_dHhmLTc=_d2FsbGV0cw==",
             "wallets  in doubt: formatId 1001,",
             "  global id txf-7, branch wallets",
             "wallets  commit -> done",
             "w-17 is now 2500")},
         "beats": [
             {"say": "XaDemo prepares two branches of payment `txf-7`, one on each desk. Then it closes its connections, as a crash does.",
              "voice": "X A demo prepares two branches of payment T X F seven, one on each desk. Then it closes its connections, as a crash does.",
              "mark": ["omar"], "line": [0], "move": [[O_N, "msg", 0], [O_B, "msg", 300]]},
             {"say": "The PostgreSQL driver sends `PREPARE TRANSACTION`. It writes the `Xid` into the gid: 1001, then two parts in Base64.",
              "voice": "The Postgres driver sends prepare transaction. It writes the X I D into the G I D: one thousand one, then two parts in base sixty-four.",
              "mark": ["nina"], "line": [1, 2], "notes": [["left", "1001 _ txf-7 _ wallets", "plain"]]},
             {"say": "The part `dHhmLTc=` decodes to `txf-7`.",
              "voice": "The middle part decodes to T X F seven.",
              "mark": ["nina"], "line": [2, 4]},
             {"say": "Then the demo calls `recover`, and it commits each branch. The wallet shows 2500.",
              "voice": "Then the demo calls recover, and it commits each branch. The wallet shows two thousand five hundred.",
              "mark": ["tw"], "line": [3, 4, 5, 6], "set": {"tw": {"total": "2500"}}},
             {"say": "But `recover` gives only ids. The decision must come from the log of the transaction manager.",
              "voice": "But recover gives only ids. The decision must come from the log of the transaction manager.",
              "mark": ["book"], "notes": [["top", "recover: ids, no decision", "danger"]]},
         ]},
        {"part": 4, "title": "A new container starts with an empty notebook",
         "chips": ["Narayana in Quarkus", "The log on a local disk", "A person decides each branch"],
         "show": BASE + ["box"], "set": START, "links": HIDE_C,
         "beats": [
             {"say": "Where does that log live? Narayana, the transaction manager of Quarkus, keeps it in the folder `ObjectStore` on the local disk.",
              "voice": "Where does that log live? Narayana, the transaction manager of Quarkus, keeps it in the folder object store on the local disk.",
              "mark": ["box"], "notes": [["top", "the log: a local disk", "plain"]]},
             {"say": "Omar works in a container. A new container starts with an empty disk, so the notebook is empty.",
              "mark": ["box"], "set": {"book": {"rows": 0}}, "notes": [["top", "an empty notebook", "danger"], ["left", "Omar's container", "sand"]]},
             {"say": "Then a person must decide each in-doubt branch by hand. The fix: keep the log in a database.",
              "mark": ["book"], "notes": [["top", "keep the log elsewhere", "mint"]]},
             {"say": "XA has two more costs. Only a timeout ends a deadlock across two products, because each database sees only its own locks.",
              "voice": "X A has two more costs. Only a timeout ends a deadlock across two products, because each database sees only its own locks.",
              "mark": ["nina", "ben"]},
             {"say": "And many systems have no XA, such as Redis and the HTTP API of a card company. Can the desks finish with no Omar?",
              "voice": "And many systems have no X A, such as Redis and the H T T P A P I of a card company. Can the desks finish with no Omar?",
              "mark": ["ben"], "notes": [["right", "no XA here", "danger"]]},
         ]},
        # ================= part 6: ways around the coordinator
        {"part": 5, "title": "Percolator keeps the decision in the data",
         "chips": ["A primary lock", "A reader finishes the commit", "Cleanup can take tens of seconds"],
         "show": BASE, "set": START, "links": HIDE_C,
         "beats": [
             {"say": "One way puts the decision in the data. Percolator, a Google system, locks each cell that it writes, and one lock is the primary.",
              "mark": ["tw"], "notes": [["left", "one primary lock", "sand"]]},
             {"say": "The commit point is one row write: the client replaces the primary lock with a write record.",
              "mark": ["tw"], "notes": [["left", "commit: replace the primary", "mint"]]},
             {"say": "If the client dies, the next transaction reads the primary. Then it rolls the lock forward, or it rolls it back.",
              "mark": ["ben"], "dim": ["omar"], "move": [[O_B, "req", 0]], "notes": [["right", "the reader finishes it", "mint"]]},
             {"say": "Nobody waits for a coordinator. But cleanup can delay a commit by tens of seconds, and snapshot isolation allows write skew.",
              "mark": ["tw", "tc"], "dim": ["omar"], "notes": [["top", "delays of tens of seconds", "danger"]]},
         ]},
        {"part": 5, "title": "A saga commits three local steps, with a refund",
         "chips": ["Debit, credit, done", "Each step commits alone", "Readers see half a payment"],
         "show": BASE, "set": START, "links": HIDE_C,
         "code": {"title": "The saga of txf-1", "lines": cut("text",
             "1. On wallets: debit w-17,",
             "   and mark txf-1 pending.",
             "2. On payouts: credit m-cafe,",
             "   and insert the payout entry of txf-1.",
             "3. On wallets: mark txf-1 done.")},
         "beats": [
             {"say": "The other way is a saga: a chain of local transactions, and each step commits alone.",
              "mark": ["nina", "ben"], "notes": [["top", "a saga: local steps", "sand"]]},
             {"say": "Nina debits the wallet and marks the payment pending. Then Ben credits the cafe.",
              "mark": ["ben"], "line": [0, 1, 2, 3], "set": {"tw": {"total": "7000"}, "tc": {"total": "3000"}},
              "move": [[O_N, "msg", 0], [O_B, "msg", 1600]]},
             {"say": "Then Nina marks the payment done.",
              "mark": ["nina"], "line": [4], "set": {"tw": {"total": "7000"}, "tc": {"total": "3000"}}, "move": [[O_N, "msg", 0]]},
             {"say": "If the credit can never succeed, a compensation step refunds the wallet. Each step must be idempotent, so a second run does no harm.",
              "mark": ["tw"], "notes": [["left", "a refund undoes step 1", "plain"]]},
             {"say": "Nothing is in doubt. The price is isolation: between the steps, readers see the debit without the credit.",
              "mark": ["tw", "tc"], "set": {"tw": {"total": "7000"}, "tc": {"total": "0"}},
              "notes": [["top", "debit, and no credit yet", "danger"]]},
         ]},
        {"part": 5, "title": "How to do it on your own computer",
         "chips": ["Docker, Gradle and psql", "10 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box1 run_solutionTest run_stubTest xaout run_xademo1",
             "cd labs",
             "docker compose -f env/postgres.yml up -d --wait",
             "docker compose -f env/postgres.yml exec db psql -U sfz",
             "./gradlew :sql:test --tests 'sfz.txn.l07.*'",
             "10 tests completed, 10 failed",
             "sql/src/main/kotlin/sfz/txn/l07/TwoPhaseCommit.kt",
             "sql/src/main/resources/sfz/txn/l07/in_doubt.sql",
             "./gradlew :sql:test --tests 'sfz.txn.l07.*'",
             "... recovery rolls back what the log never decided() PASSED",
             "BUILD SUCCESSFUL in 23s",
             "./gradlew :sql:demo -Pmain=sfz.txn.l07.demo.XaDemoKt",
             "w-17 is now 2500")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start PostgreSQL with Docker, and open psql for the steps by hand.",
              "voice": "Now do it on your own computer. From the labs folder, start Postgres with Docker, and open P S Q L for the steps by hand.",
              "line": [0, 1, 2]},
             {"say": "Then run the lab tests with Gradle. On the test Mac, all 10 tests failed at first.",
              "voice": "Then run the lab tests with Gradle. On the test Mac, all ten tests failed at first.",
              "line": [3, 4]},
             {"say": "Write `Coordinator.run` and `Coordinator.recover` in `TwoPhaseCommit.kt`. Then fix the query in `in_doubt.sql`.",
              "voice": "Write the run and recover functions of the coordinator, in two phase commit dot K T. Then fix the query in in doubt dot S Q L.",
              "line": [5, 6]},
             {"say": "Run the tests again. With the reference answer, all 10 tests passed in 23 seconds.",
              "voice": "Run the tests again. With the reference answer, all ten tests passed in twenty-three seconds.",
              "line": [7, 8, 9]},
             {"say": "Last, run `XaDemo` with the demo task of Gradle, and read the gids that it prints.",
              "voice": "Last, run X A demo with the demo task of Gradle, and read the G I Ds that it prints.",
              "line": [10, 11]},
         ]},
        {"part": 5, "title": "Back at the cafe, the total is correct",
         "chips": ["2PC, XA or a saga", "Choose by the place of the desks", "An old prepared row"],
         "show": BASE, "set": START, "links": HIDE_C,
         "code": {"title": "psql, on your servers", "lines": cut("text box3",
             "SHOW max_prepared_transactions;",
             "SELECT gid, database FROM pg_prepared_xacts",
             "  ORDER BY gid;")},
         "beats": [
             {"say": "The next morning, both desks prepare, Omar writes his line, and both desks commit. The cafe total is correct.",
              "mark": ["tc"], "add": ["cust"], "set": {"book": {"rows": 4, "fresh": True}, "tw": {"total": "7000"}, "tc": {"total": "3000"}},
              "move": [[O_N, "msg", 0], [O_B, "msg", 300], [O_N, "back", 1400, "back"], [O_B, "back", 1700, "back"]],
              "notes": [["top", "the cafe total is correct", "mint"]]},
             {"say": "Which way fits your job? In one distributed database, use its own commit protocol.",
              "mark": ["book"]},
             {"say": "Across services, use a saga with an idempotency key. Keep XA for desks that all support it, with a durable log.",
              "voice": "Across services, use a saga with an idempotency key. Keep X A for desks that all support it, with a durable log.",
              "mark": ["nina", "ben"], "notes": [["left", "services: a saga", "plain"], ["right", "XA: a durable log", "plain"]]},
             {"say": "In your code, look for the place where the coordinator keeps its notebook. Does it survive a new container?",
              "mark": ["book"], "notes": [["top", "where is your notebook?", "sand"]]},
             {"say": "On your servers, run `SHOW max_prepared_transactions`. A 0 means that nothing there uses two-phase commit.",
              "voice": "On your servers, run show max prepared transactions. A zero means that nothing there uses two-phase commit.",
              "mark": ["nina"], "line": [0]},
             {"say": "If it is not 0, alert on each row of `pg_prepared_xacts` that is older than one minute.",
              "voice": "If it is not zero, alert on each row of P G prepared X acts that is older than one minute.",
              "mark": ["nina", "ben"], "line": [1, 2], "notes": [["top", "alert after one minute", "mint"]]},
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
    out = ROOT / "content/story/txn-07.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
