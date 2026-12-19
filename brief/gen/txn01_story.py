#!/usr/bin/env python3
"""The story video of txn-01, "What a transaction promises: ACID and isolation levels": writes content/story/txn-01.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/txn01_stage.py): the same bank floor, the same
cashiers, tallies, notebook, pen, manager and key, and it plays alone.

The plan:
- The place: your bank on a quiet morning. Ivy, customer 9, has two accounts, 109 and 209, with 5000 cents each. Each account is one paper tally.
- The people: Anna and Ben, two cashiers (two database sessions), and Ivy, the customer. The notebook of the bank is the write-ahead log.
- The stake: money goes missing with no error: a crash after the debit loses 20.00, and two withdrawals at once take Ivy to minus 60.00.
- Steps 1 to 5 (part 1): the transfer is two changes; autocommit and a crash lose 20.00; BEGIN is a draft in pencil, COMMIT is one line in the notebook; one error spoils the full draft; JDBC autoCommit false, commit and rollback.
- Steps 6 and 7 (part 2): ACID as four promises; a CHECK rule refuses a refund of 0, but refunds of 58000 pass on a payment of 48000; synchronous_commit and the window of three times wal_writer_delay; the default level is Read Committed.
- Steps 8 to 10 (part 3): Read Committed takes a new photo (snapshot) for each statement, 5000 then 4000; Repeatable Read keeps one photo, 4000 two times, and refuses the write with 40001; no dirty read in PostgreSQL; level names mislead (Hermitage).
- Steps 11 to 13 (part 4): write skew: both cashiers see 10000, each takes 8000 from a different tally, minus 3000 each; a sequence diagram of the order; one pen for both tallies (FOR UPDATE).
- Steps 14 and 15 (part 5): the manager (Serializable, SSI) notes each read and stops Ben at COMMIT with 40001; the retry runs again from BEGIN and reads 2000; Retry.kt retries only 40001 and 40P01; side effects after the commit.
- Steps 16 and 17 (part 6): a lost answer to COMMIT (08006); a new uid on each try gives rows 38 and 39; one key and ON CONFLICT DO NOTHING give row 40 and INSERT 0 0; three groups of failures.
- Step 18: how to do it on your computer (Docker, psql, the lab tests: 7 of 10 fail, then all 10 pass).
- Step 19: the return.
- The first fix that fails: a transaction at the default level, also at Repeatable Read. It stops the crash, but each cashier still sees 10000, and Ivy ends at minus 6000.
- The turn: one pen for both tallies (FOR UPDATE), or a manager who notes each read and stops one cashier at COMMIT (Serializable). Then the cashier starts again from BEGIN, and for a lost answer, one key for each charge.
- The real thing: the psql boxes of the lesson (autocommit, the aborted transaction, the CHECK error, the two levels, write skew, 40001 at COMMIT, ON CONFLICT), withdraw.sql and Retry.kt of the lab, in code panels.
- The cost or the limit: the database keeps only the rules that you write down; asynchronous commit loses the newest commits; Serializable aborts work that you must run again; a retry with no key can charge two times.
- The return: the next quiet morning the tallies are correct and Ivy pays one time. In your code, look for a SELECT that checks a total and then an UPDATE of one row, and for each retry with no key.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from txn01_stage import STAGE, A1, A2, B1, B2   # noqa: E402
from flat import seq                            # noqa: E402

LAB = ROOT / "labs/sql/src"
RUN = Path("/private/tmp/claude-501/s/683815132202/scratchpad/w-txn-01/run")
LESSON = json.loads((ROOT / "content/lessons/txn-01.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "retry": (LAB / "solution/kotlin/sfz/txn/l01/Retry.kt").read_text(),
    "wsol": (LAB / "solution/resources/sfz/txn/l01/withdraw.sql").read_text(),
    "wstub": (LAB / "main/resources/sfz/txn/l01/withdraw.sql").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "box6": _try_text(5),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    "task": "cd labs && " + LESSON["lab"]["run"],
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


FLOOR = ["t109", "t209", "anna", "ben"]
FIVE = {"t109": {"total": "5000"}, "t209": {"total": "5000"}}

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: the photo of Anna (a snapshot) and the slip of payments (the table payments with its refunds)
things["photo"] = {"kind": "Photo", "at": [-6, -10], "phone": None, "name": "Anna's photo", "tag": "over"}
things["slip"] = {"kind": "Receipt", "at": [9, 9], "phone": None, "name": "Payments",
                  "opts": {"lines": 3, "total": "48000"}}

SEQ_SKEW = seq(["Anna", "Ivy's accounts", "Ben"], [
    {"from": "Anna", "to": "Ivy's accounts", "label": "SELECT sum"},
    {"from": "Ivy's accounts", "to": "Anna", "label": "10000", "kind": "reply"},
    {"from": "Ben", "to": "Ivy's accounts", "label": "SELECT sum"},
    {"from": "Ivy's accounts", "to": "Ben", "label": "10000", "kind": "reply"},
    {"from": "Anna", "to": "Ivy's accounts", "label": "109 - 8000"},
    {"from": "Ben", "to": "Ivy's accounts", "label": "209 - 8000"},
    {"from": "Anna", "to": "Ivy's accounts", "label": "COMMIT"},
    {"from": "Ben", "to": "Ivy's accounts", "label": "COMMIT"},
], label="Write skew: both withdrawals read the total of 10000, then each one changes a different account")

STORY = {
    "slug": "txn-01", "lesson": "txn-01", "section": 0,
    "title": "Two cashiers, two tallies, one notebook: what a transaction promises",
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
        # ================= part 1: a transfer is two changes
        {"part": 0, "title": "Ivy moves 20.00, and that takes two changes",
         "chips": ["Two `UPDATE`s on `accounts`", "Debit 109, credit 209", "A crash can come between them"],
         "show": FLOOR, "set": FIVE,
         "code": {"title": "Ivy's transfer", "lines": cut("text",
             "UPDATE accounts SET balance_minor =",
             "  balance_minor - 2000",
             "  WHERE account_id = 109;",
             "UPDATE accounts SET balance_minor =",
             "  balance_minor + 2000",
             "  WHERE account_id = 209;")},
         "beats": [
             {"say": "It is a quiet morning at your bank. Ivy has two accounts, 109 and 209, with 5000 cents each.",
              "voice": "It is a quiet morning at your bank. Ivy has two accounts, one oh nine and two oh nine, with five thousand cents each.",
              "mark": ["t109", "t209"], "notes": [["top", "Ivy: 109 and 209", "sand"]]},
             {"say": "Each account is one paper tally. Anna and Ben, two cashiers, write on both tallies.",
              "mark": ["anna", "ben"], "notes": [["left", "Anna: a cashier", "sand"], ["right", "Ben: a cashier", "sand"]]},
             {"say": "In the code, each tally is one row of the table `accounts`, and each cashier is one database session.",
              "voice": "In the code, each tally is one row of the table accounts, and each cashier is one database session.",
              "mark": ["t109"], "notes": [["top", "a tally: one row", "sand"]]},
             {"say": "Ivy moves 20.00 from 109 to 209. That is two statements: a debit, then a credit.",
              "voice": "Ivy moves twenty dollars from one oh nine to two oh nine. That is two statements: a debit, then a credit.",
              "mark": ["t109", "t209"], "line": [0, 1, 2, 3, 4, 5]},
             {"say": "Make a guess: what happens if the lights go out between the two?",
              "mark": ["anna"]},
         ]},
        {"part": 0, "title": "The lights go out, and 20.00 is gone",
         "chips": ["Autocommit: each statement alone", "109 reads 3000, 209 reads 5000", "No error, money lost"],
         "show": FLOOR, "set": FIVE,
         "code": {"title": "psql, database course", "lines": cut("box1 run_p0",
             "UPDATE accounts SET balance_minor =",
             "  balance_minor - 2000 ...",
             "\\q",
             "-- open psql again",
             " account_id | balance_minor",
             "        109 |          3000",
             "        209 |          5000")},
         "beats": [
             {"say": "Anna takes 2000 from 109, and then the lights go out.",
              "voice": "Anna takes two thousand from one oh nine, and then the lights go out.",
              "mark": ["t109"], "line": [0, 1], "set": {"t109": {"total": "3000"}}, "move": [[A1, "req", 0]],
              "notes": [["left", "debit 109: kept", "plain"]]},
             {"say": "In the lab, `\\q` closes psql in the middle, as a crash does.",
              "voice": "In the lab, backslash Q closes P S Q L in the middle, as a crash does.",
              "mark": ["anna"], "line": [2], "set": {"t109": {"total": "3000"}}},
             {"say": "The light comes back. The tally of 109 shows 3000, and 209 still shows 5000.",
              "voice": "The light comes back. The tally of one oh nine shows three thousand, and two oh nine still shows five thousand.",
              "mark": ["t209"], "line": [4, 5, 6], "set": {"t109": {"total": "3000"}},
              "notes": [["top", "20.00 is gone", "danger"]]},
             {"say": "Each statement committed alone. This is autocommit, the default of psql and of a new JDBC connection.",
              "voice": "Each statement committed alone. This is autocommit, the default of P S Q L and of a new J D B C connection.",
              "mark": ["anna"], "set": {"t109": {"total": "3000"}}, "notes": [["top", "autocommit: the default", "plain"]]},
         ]},
        {"part": 0, "title": "A crash throws the pencil draft away",
         "chips": ["`BEGIN`, then the debit", "The crash throws the draft away", "109 and 209 read 5000"],
         "show": FLOOR, "set": FIVE,
         "code": {"title": "psql, database course", "lines": cut("box1 run_p0",
             "BEGIN;",
             "UPDATE accounts SET balance_minor =",
             "  balance_minor - 2000 ...",
             "\\q",
             "-- open psql again",
             " account_id | balance_minor",
             "        109 |          5000",
             "        209 |          5000")},
         "beats": [
             {"say": "So Anna changes her method. She writes both changes in pencil first.",
              "mark": ["anna"], "notes": [["left", "a draft in pencil", "sand"]]},
             {"say": "In the code, the pencil is `BEGIN`. A transaction is a group of statements that the database applies together, or not at all.",
              "voice": "In the code, the pencil is begin. A transaction is a group of statements that the database applies together, or not at all.",
              "mark": ["anna"], "line": [0], "notes": [["top", "BEGIN: a transaction", "plain"]]},
             {"say": "Anna takes 2000 from 109 in pencil. No other cashier sees the draft.",
              "voice": "Anna takes two thousand from one oh nine in pencil. No other cashier sees the draft.",
              "mark": ["t109"], "line": [1, 2], "move": [[A1, "req", 0]]},
             {"say": "The lights go out again. What does the tally of 109 show now?",
              "voice": "The lights go out again. What does the tally of one oh nine show now?",
              "mark": ["t109"], "line": [3]},
             {"say": "It shows 5000. PostgreSQL threw the open draft away, and no money is lost.",
              "voice": "It shows five thousand. Postgres threw the open draft away, and no money is lost.",
              "mark": ["t109", "t209"], "line": [5, 6, 7], "notes": [["top", "the draft is gone: 5000", "mint"]]},
         ]},
        {"part": 0, "title": "One line in the notebook makes the commit",
         "chips": ["`COMMIT` writes one commit record", "On disk before the answer", "Before the record, nothing occurred"],
         "show": FLOOR + ["book"], "set": FIVE,
         "code": {"title": "Retry.kt", "lines": cut("retry",
             "conn.autoCommit = false",
             "val result = work(attempt)",
             "conn.commit()",
             "} catch (e: SQLException) {",
             "conn.rollback()")},
         "beats": [
             {"say": "When the draft is complete, Anna writes one line in the notebook of the bank. That line makes the full draft permanent.",
              "mark": ["book"], "set": {"book": {"rows": 4, "fresh": True}}, "notes": [["top", "one line: COMMIT", "mint"]]},
             {"say": "In the code, the line is `COMMIT`, and the notebook is the write-ahead log of PostgreSQL on disk.",
              "voice": "In the code, the line is commit, and the notebook is the write-ahead log of Postgres on disk.",
              "mark": ["book"], "set": {"book": {"rows": 4, "fresh": True}}, "notes": [["top", "the notebook: the write-ahead log", "sand"]]},
             {"say": "With `synchronous_commit` on, the default, `COMMIT` answers only after the record is on disk.",
              "voice": "With synchronous commit on, the default, commit answers only after the record is on disk.",
              "mark": ["book"], "set": {"book": {"rows": 4, "fresh": True}}},
             {"say": "Before the record, the transaction did not occur. After it, all of it did.",
              "mark": ["book"], "set": {"book": {"rows": 4, "fresh": True}}},
             {"say": "In Kotlin, set `autoCommit` to false, run the work, and call `commit`. On an exception, call `rollback`.",
              "voice": "In Kotlin, set auto commit to false, run the work, and call commit. On an exception, call rollback.",
              "mark": ["anna"], "line": [0, 1, 2, 3, 4], "set": {"book": {"rows": 4, "fresh": True}}},
         ]},
        {"part": 0, "title": "One error spoils the full draft",
         "chips": ["A CHECK rule breaks in the credit", "`current transaction is aborted`", "`COMMIT` prints `ROLLBACK`"],
         "show": FLOOR + ["book"], "set": FIVE,
         "code": {"title": "Output on the test Mac", "lines": cut("box1 run_p0",
             "BEGIN;",
             "UPDATE 1",
             "ERROR:  new row for relation \"accounts\"",
             "...violates check constraint",
             "ERROR:  current transaction is aborted...",
             "--- A: COMMIT;",
             "ROLLBACK")},
         "beats": [
             {"say": "Now Anna writes the debit in pencil again. Then the credit breaks a CHECK rule of the table.",
              "voice": "Now Anna writes the debit in pencil again. Then the credit breaks a check rule of the table.",
              "mark": ["t209"], "line": [0, 1, 2, 3], "move": [[A1, "req", 0], [A2, "req", 1400]],
              "notes": [["right", "CHECK rule: broken", "danger"]]},
             {"say": "After that error, PostgreSQL refuses each statement: current transaction is aborted.",
              "voice": "After that error, Postgres refuses each statement: current transaction is aborted.",
              "mark": ["anna"], "line": [4], "notes": [["left", "each statement refused", "danger"]]},
             {"say": "Anna sends `COMMIT`, and PostgreSQL prints `ROLLBACK`. The tally of 109 is at 5000 again.",
              "voice": "Anna sends commit, and Postgres prints rollback. The tally of one oh nine is at five thousand again.",
              "mark": ["t109"], "line": [5, 6], "notes": [["top", "COMMIT prints ROLLBACK", "plain"]]},
             {"say": "So the notebook gives all or nothing. What else does a transaction promise?",
              "mark": ["book"]},
         ]},
        # ================= part 2: ACID
        {"part": 1, "title": "The bank keeps only the rules that you wrote",
         "chips": ["`CHECK (amount_minor > 0)`", "A refund of 0 fails", "58000 of refunds on 48000"],
         "show": FLOOR + ["slip"], "set": FIVE,
         "code": {"title": "Output on the test Mac", "lines": cut("box2 run_p1",
             " amount_minor | refunded",
             "        48000 |    18000",
             "INSERT 0 1",
             " refunded",
             "    58000",
             "ERROR:  new row for relation \"refunds\"",
             "...violates check constraint")},
         "beats": [
             {"say": "The promises of a transaction have a name: ACID. A is atomicity, all or nothing, and you just saw it.",
              "voice": "The promises of a transaction have a name: acid. A is atomicity, all or nothing, and you just saw it.",
              "mark": ["anna", "ben"], "notes": [["top", "A: atomicity", "mint"]]},
             {"say": "C is consistency: the data stays valid. Here is payment 5, a payment of 48000, with 18000 refunded.",
              "voice": "C is consistency: the data stays valid. Here is payment five, a payment of forty-eight thousand, with eighteen thousand refunded.",
              "mark": ["slip"], "line": [0, 1], "notes": [["top", "C: consistency", "plain"]]},
             {"say": "Ben refunds 40000 more. The database accepts it, and the refunds come to 58000.",
              "voice": "Ben refunds forty thousand more. The database accepts it, and the refunds come to fifty-eight thousand.",
              "mark": ["slip"], "line": [2, 3, 4], "set": {"slip": {"lines": 4, "total": "58000"}}, "move": [[B1, "req", 0]],
              "notes": [["right", "58000 on 48000: accepted", "danger"]]},
             {"say": "Then Ben tries a refund of 0, and the rule `CHECK (amount_minor > 0)` refuses it.",
              "voice": "Then Ben tries a refund of zero, and the check rule on the amount refuses it.",
              "mark": ["ben"], "line": [5, 6], "set": {"slip": {"lines": 4, "total": "58000"}},
              "notes": [["right", "a refund of 0: refused", "mint"]]},
             {"say": "Nobody wrote the rule that refunds stay at or below the payment. So consistency is your job.",
              "mark": ["slip"], "set": {"slip": {"lines": 4, "total": "58000"}}, "notes": [["top", "only written rules", "plain"]]},
         ]},
        {"part": 1, "title": "Durability has a setting, and isolation has levels",
         "chips": ["`SHOW synchronous_commit`", "Off: the newest commits can go", "\"ACID\" says little about isolation"],
         "show": FLOOR + ["book"], "set": FIVE,
         "code": {"title": "psql, database course", "lines": cut("box2 run_p0 run_misc",
             "SHOW transaction_isolation;",
             " read committed",
             "SHOW synchronous_commit;",
             " on",
             "SHOW wal_writer_delay;",
             " 200ms")},
         "beats": [
             {"say": "D is durability: committed data survives. The notebook line is on disk before `COMMIT` answers.",
              "voice": "D is durability: committed data survives. The notebook line is on disk before commit answers.",
              "mark": ["book"], "line": [2, 3], "notes": [["top", "D: durability", "mint"]]},
             {"say": "With `synchronous_commit` off, `COMMIT` answers first. A crash then loses the last few commits.",
              "voice": "With synchronous commit off, commit answers first. A crash then loses the last few commits.",
              "mark": ["book"], "line": [2], "notes": [["top", "off: the newest commits go", "danger"]]},
             {"say": "The window is at most three times `wal_writer_delay`, 200 milliseconds on the test Mac. The data stays consistent.",
              "voice": "The window is at most three times the wal writer delay, two hundred milliseconds on the test Mac. The data stays consistent.",
              "mark": ["book"], "line": [4, 5]},
             {"say": "I is isolation: what other sessions see at the same time. You get only what your level allows.",
              "mark": ["anna", "ben"], "notes": [["top", "I: isolation", "plain"]]},
             {"say": "The default level of PostgreSQL is Read Committed. So what does Anna see while Ben works?",
              "voice": "The default level of Postgres is Read Committed. So what does Anna see while Ben works?",
              "mark": ["anna", "ben"], "line": [0, 1]},
         ]},
        # ================= part 3: isolation levels
        {"part": 2, "title": "At Read Committed, each look takes a new photo",
         "chips": ["Two reads in one transaction", "5000, then 4000", "A non-repeatable read"],
         "show": FLOOR + ["photo"], "set": FIVE,
         "code": {"title": "psql, two sessions", "lines": cut("box3",
             "-- A, at Read Committed (the default)",
             "BEGIN;",
             "SELECT balance_minor FROM accounts ...",
             "-- B",
             "UPDATE accounts SET balance_minor =",
             "  balance_minor - 1000 ...",
             "-- A",
             "SELECT balance_minor FROM accounts ...")},
         "beats": [
             {"say": "Anna opens a transaction and reads 109. She sees 5000.",
              "voice": "Anna opens a transaction and reads one oh nine. She sees five thousand.",
              "mark": ["anna"], "line": [0, 1, 2], "move": [[A1, "back", 0, "back"]], "notes": [["left", "Anna reads 5000", "plain"]]},
             {"say": "Then Ben takes 1000 from 109 and commits.",
              "voice": "Then Ben takes one thousand from one oh nine and commits.",
              "mark": ["ben"], "line": [3, 4, 5], "set": {"t109": {"total": "4000"}}, "move": [[B1, "req", 0]],
              "notes": [["right", "Ben commits 4000", "plain"]]},
             {"say": "Anna reads 109 again, in the same transaction. Make a guess: what does she see?",
              "voice": "Anna reads one oh nine again, in the same transaction. Make a guess: what does she see?",
              "mark": ["anna"], "line": [6, 7], "set": {"t109": {"total": "4000"}}},
             {"say": "She sees 4000, because each statement takes a new photo of the tallies. This is a non-repeatable read.",
              "voice": "She sees four thousand, because each statement takes a new photo of the tallies. This is a non-repeatable read.",
              "mark": ["photo"], "line": [7], "set": {"t109": {"total": "4000"}}, "move": [[A1, "back", 0, "back"]],
              "notes": [["left", "Anna reads 4000", "danger"]]},
             {"say": "In the code, the photo is a snapshot. A statement sees each change that committed before its snapshot, and nothing else.",
              "mark": ["photo"], "set": {"t109": {"total": "4000"}}, "notes": [["top", "the photo: a snapshot", "sand"]]},
         ]},
        {"part": 2, "title": "At Repeatable Read, Anna keeps one photo",
         "chips": ["`BEGIN ISOLATION LEVEL REPEATABLE READ`", "4000 two times", "Her write fails: 40001"],
         "show": FLOOR + ["photo"], "set": {"t109": {"total": "4000"}, "t209": {"total": "5000"}},
         "code": {"title": "psql, two sessions", "lines": cut("box3",
             "BEGIN ISOLATION LEVEL REPEATABLE READ;",
             "SELECT balance_minor FROM accounts ...",
             "-- B",
             "UPDATE accounts SET balance_minor =",
             "-- A",
             "SELECT balance_minor FROM accounts ...",
             "ERROR:  could not serialize access due",
             "40001")},
         "beats": [
             {"say": "Now Anna starts at Repeatable Read. She takes one photo at her first statement and keeps it to the end.",
              "mark": ["photo"], "line": [0, 1], "move": [[A1, "back", 0, "back"]], "notes": [["left", "her photo: 4000", "plain"]]},
             {"say": "Ben takes 1000 again and commits, so the tally of 109 shows 3000.",
              "voice": "Ben takes one thousand again and commits, so the tally of one oh nine shows three thousand.",
              "mark": ["t109"], "line": [2, 3], "set": {"t109": {"total": "3000"}}, "move": [[B1, "req", 0]]},
             {"say": "Anna reads again from her photo, and she sees 4000 two times. This is snapshot isolation.",
              "voice": "Anna reads again from her photo, and she sees four thousand two times. This is snapshot isolation.",
              "mark": ["anna"], "line": [4, 5], "set": {"t109": {"total": "3000"}}, "notes": [["left", "4000, and 4000 again", "mint"]]},
             {"say": "Then Anna tries to change 109. PostgreSQL refuses with SQLSTATE 40001, a serialization failure.",
              "voice": "Then Anna tries to change one oh nine. Postgres refuses with the error code four zero zero zero one, a serialization failure.",
              "mark": ["anna"], "line": [6, 7], "set": {"t109": {"total": "3000"}}, "move": [[A1, "req", 0]],
              "notes": [["left", "40001: refused", "danger"]]},
             {"say": "At this level, a transaction writes over no version that it did not see. Its program must be ready to retry.",
              "mark": ["t109"], "set": {"t109": {"total": "3000"}}},
         ]},
        {"part": 2, "title": "Old versions stay, and level names mislead",
         "chips": ["Readers never wait for writers", "No dirty read in PostgreSQL", "Oracle \"serializable\" is snapshot isolation"],
         "show": FLOOR + ["photo"], "set": {"t109": {"total": "3000"}, "t209": {"total": "5000"}},
         "beats": [
             {"say": "How can Anna read 4000 when the tally shows 3000? PostgreSQL keeps old versions of a row.",
              "voice": "How can Anna read four thousand when the tally shows three thousand? Postgres keeps old versions of a row.",
              "mark": ["photo"], "notes": [["top", "old versions stay", "plain"]]},
             {"say": "So a reader never waits for a writer. Also, PostgreSQL never shows a change that is not committed.",
              "voice": "So a reader never waits for a writer. Also, Postgres never shows a change that is not committed.",
              "mark": ["anna"]},
             {"say": "That error, a dirty read, does not occur at any level in PostgreSQL.",
              "voice": "That error, a dirty read, does not occur at any level in Postgres.",
              "mark": ["t109"], "notes": [["top", "no dirty read", "mint"]]},
             {"say": "Do not trust the name of a level. Hermitage, a set of tests by Martin Kleppmann, runs the same races on many databases.",
              "mark": ["anna", "ben"]},
             {"say": "In its table, Oracle serializable is snapshot isolation. MySQL repeatable read stops neither the lost update nor write skew.",
              "voice": "In its table, Oracle serializable is snapshot isolation. My S Q L repeatable read stops neither the lost update nor write skew.",
              "mark": ["anna", "ben"], "notes": [["top", "names mislead", "danger"]]},
         ]},
        # ================= part 4: write skew
        {"part": 3, "title": "Both cashiers see 10000, and Ivy goes below zero",
         "chips": ["Check a total, then update one row", "109 and 209 at minus 3000", "No row has two writers"],
         "show": FLOOR, "set": FIVE,
         "code": {"title": "psql, two sessions", "lines": cut("box4",
             "-- A",
             "BEGIN ISOLATION LEVEL REPEATABLE READ;",
             "SELECT sum(balance_minor) FROM accounts ...",
             "-- A: 10000 >= 8000, so withdraw from 109",
             "-- B: 10000 >= 8000, so withdraw from 209",
             "COMMIT;",
             "        109 |         -3000",
             "        209 |         -3000")},
         "beats": [
             {"say": "The bank has one rule. One account can go below zero, if Ivy's total stays at zero or above.",
              "mark": ["t109", "t209"], "notes": [["top", "Ivy's total: 0 or above", "sand"]]},
             {"say": "Two withdrawals of 8000 come at the same moment. Anna serves 109, and Ben serves 209.",
              "voice": "Two withdrawals of eight thousand come at the same moment. Anna serves one oh nine, and Ben serves two oh nine.",
              "mark": ["anna", "ben"], "notes": [["left", "Anna: 8000 from 109", "plain"], ["right", "Ben: 8000 from 209", "plain"]]},
             {"say": "Each cashier opens a transaction at Repeatable Read, looks at both tallies, and sees a total of 10000.",
              "voice": "Each cashier opens a transaction at Repeatable Read, looks at both tallies, and sees a total of ten thousand.",
              "mark": ["anna", "ben"], "line": [0, 1, 2],
              "move": [[A1, "back", 0, "back"], [A2, "back", 0, "back"], [B1, "back", 400, "back"], [B2, "back", 400, "back"]],
              "notes": [["top", "each sees 10000", "plain"]]},
             {"say": "10000 covers 8000. So Anna takes 8000 from 109, and Ben takes 8000 from 209.",
              "voice": "Ten thousand covers eight thousand. So Anna takes eight thousand from one oh nine, and Ben takes eight thousand from two oh nine.",
              "mark": ["anna", "ben"], "line": [3, 4], "move": [[A1, "req", 0], [B2, "req", 0]]},
             {"say": "Both commit, and each tally shows minus 3000. Ivy's total is minus 6000, and nothing reports an error.",
              "voice": "Both commit, and each tally shows minus three thousand. Ivy's total is minus six thousand, and nothing reports an error.",
              "mark": ["t109", "t209"], "line": [5, 6, 7], "set": {"t109": {"total": "-3000"}, "t209": {"total": "-3000"}},
              "notes": [["top", "Ivy: minus 6000", "danger"]]},
         ]},
        {"part": 3, "title": "Both read first, then both write: write skew",
         "chips": ["Two snapshots taken before any write", "Different rows, different locks", "No order of the two gives this"],
         "flat": {"svg": SEQ_SKEW},
         "beats": [
             {"say": "Here is the order, from top to bottom. Anna reads the total of Ivy and gets 10000.",
              "voice": "Here is the order, from top to bottom. Anna reads the total of Ivy and gets ten thousand.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Ben reads the same total before Anna writes, and he also gets 10000.",
              "voice": "Ben reads the same total before Anna writes, and he also gets ten thousand.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "Anna changes 109, and Ben changes 209. Different rows have different row locks, so neither waits.",
              "voice": "Anna changes one oh nine, and Ben changes two oh nine. Different rows have different row locks, so neither waits.",
              "n": 6, "hi": ["m4", "m5"]},
             {"say": "No row has two writers, so Repeatable Read finds nothing to refuse, and both commits pass. Read Committed gave the same result.",
              "n": 8, "hi": ["m6", "m7"]},
             {"say": "This is write skew. Each transaction read rows that the other one then changed.",
              "n": 8, "hi": ["m1", "m3", "m4", "m5"]},
             {"say": "One after the other, the second withdrawal sees 2000 and refuses. Together, they make a state that no order can make.",
              "voice": "One after the other, the second withdrawal sees two thousand and refuses. Together, they make a state that no order can make.",
              "n": 8},
         ]},
        {"part": 3, "title": "One pen for both tallies makes Ben wait",
         "chips": ["`SELECT ... FOR UPDATE` on customer 9", "Ben waits, then reads 2000", "Each script must take the pen"],
         "show": FLOOR + ["pen"], "set": dict(FIVE, pen={"state": "in"}),
         "code": {"title": "withdraw.sql, the lock fix", "lines": cut("wsol",
             "BEGIN;",
             "SELECT 1 FROM accounts",
             "WHERE customer_id = (SELECT customer_id",
             "FOR UPDATE;",
             "UPDATE accounts a ... (the same UPDATE) ;",
             "COMMIT;")},
         "beats": [
             {"say": "The first fix was a transaction, and even Repeatable Read failed. A rule that reads rows that it does not write has this gap.",
              "mark": ["t109", "t209"], "notes": [["top", "first fix fails: a transaction", "danger"]]},
             {"say": "So the bank puts one pen on the counter for both of Ivy's tallies. A cashier takes the pen before the check.",
              "mark": ["pen"], "notes": [["top", "one pen for both tallies", "sand"]]},
             {"say": "In the code, the pen is a lock on all rows of the rule: `SELECT ... FOR UPDATE` on customer 9.",
              "voice": "In the code, the pen is a lock on all rows of the rule: select for update, on customer nine.",
              "mark": ["pen"], "line": [1, 2, 3], "set": {"pen": {"state": "out"}}, "move": [[A1, "req", 0]]},
             {"say": "Anna holds the pen and commits. Ben waits for the pen, then reads a total of 2000, and refuses.",
              "voice": "Anna holds the pen and commits. Ben waits for the pen, then reads a total of two thousand, and refuses.",
              "mark": ["ben"], "line": [4, 5], "set": {"t109": {"total": "-3000"}, "pen": {"state": "out"}},
              "move": [[B1, "back", 0, "back"], [B2, "back", 0, "back"]], "notes": [["right", "Ben waits, then 2000", "mint"]]},
             {"say": "This fix stays at Read Committed, and each script must remember the pen. At Repeatable Read, the same lock gave 40001 on the test Mac.",
              "voice": "This fix stays at Read Committed, and each script must remember the pen. At Repeatable Read, the same lock gave four zero zero zero one on the test Mac.",
              "mark": ["pen"], "set": {"t109": {"total": "-3000"}, "pen": {"state": "out"}}},
         ]},
        # ================= part 5: Serializable and the retry
        {"part": 4, "title": "The manager stops Ben at COMMIT",
         "chips": ["`ISOLATION LEVEL SERIALIZABLE`", "Ben's COMMIT: 40001", "Work that you run again"],
         "show": FLOOR + ["boss"], "set": FIVE,
         "code": {"title": "Output on the test Mac", "lines": cut("box5",
             "BEGIN ISOLATION LEVEL SERIALIZABLE;",
             "ERROR:  could not serialize access due",
             "to read/write dependencies...",
             "...Canceled on identification as a pivot...",
             "HINT:  The transaction might succeed...",
             "40001")},
         "beats": [
             {"say": "Is there a way with no pen to remember? The bank hires a manager, who notes each read of each cashier.",
              "mark": ["boss"], "notes": [["top", "the manager notes reads", "sand"]]},
             {"say": "In the code, the manager is the level Serializable. It promises a result that some order of the transactions, one after the other, can also give.",
              "mark": ["boss"], "line": [0]},
             {"say": "PostgreSQL does this with Serializable Snapshot Isolation, S S I. It reads from snapshots, notes each read, and checks each write against the notes.",
              "voice": "Postgres does this with Serializable Snapshot Isolation, S S I. It reads from snapshots, notes each read, and checks each write against the notes.",
              "mark": ["boss"], "notes": [["top", "SSI: snapshots and notes", "plain"]]},
             {"say": "Anna read 209, and Ben wrote it. Ben read 109, and Anna wrote it, so no order explains both.",
              "voice": "Anna read two oh nine, and Ben wrote it. Ben read one oh nine, and Anna wrote it, so no order explains both.",
              "mark": ["anna", "ben"], "move": [[A2, "back", 0, "back"], [B1, "back", 0, "back"], [A1, "req", 1800], [B2, "req", 1800]]},
             {"say": "Anna commits. The manager stops Ben at `COMMIT` with 40001, and Ben's draft goes away.",
              "voice": "Anna commits. The manager stops Ben at commit with four zero zero zero one, and Ben's draft goes away.",
              "mark": ["ben"], "line": [1, 2, 3, 5], "set": {"t109": {"total": "-3000"}},
              "notes": [["right", "COMMIT fails: 40001", "danger"]]},
         ]},
        {"part": 4, "title": "Ben runs again from BEGIN and refuses",
         "chips": ["`serializable` in `Retry.kt`", "The retry reads 2000", "Retry only 40001 and 40P01"],
         "callout": ["insight", "Rule", "Run the full transaction again from BEGIN, and send emails after the commit."],
         "show": FLOOR + ["boss"], "set": {"t109": {"total": "-3000"}, "t209": {"total": "5000"}},
         "code": {"title": "Retry.kt", "lines": cut("retry",
             "try {",
             "  val result = work(attempt)",
             "  conn.commit()",
             "} catch (e: SQLException) {",
             "  conn.rollback()",
             "  val retryable = e.sqlState == \"40001\" ||",
             "    e.sqlState == \"40P01\"",
             "  if (!retryable || attempt >= maxAttempts)")},
         "beats": [
             {"say": "The abort is half of the fix. Ben runs the full transaction again from `BEGIN`, reads included.",
              "voice": "The abort is half of the fix. Ben runs the full transaction again from begin, reads included.",
              "mark": ["ben"], "line": [0, 1]},
             {"say": "His new snapshot shows a total of 2000, so Ben refuses the withdrawal.",
              "voice": "His new snapshot shows a total of two thousand, so Ben refuses the withdrawal.",
              "mark": ["ben"], "move": [[B1, "back", 0, "back"], [B2, "back", 0, "back"]], "notes": [["right", "the retry reads 2000", "mint"]]},
             {"say": "A retry of only the failed statement keeps the old read, and the old read is the bug.",
              "mark": ["ben"], "notes": [["top", "never retry one statement", "danger"]]},
             {"say": "The lab function `serializable` puts `commit` inside the try, because the conflict came at `COMMIT`.",
              "voice": "The lab function serializable puts commit inside the try, because the conflict came at commit.",
              "mark": ["boss"], "line": [1, 2]},
             {"say": "It retries only 40001 and 40P01, a deadlock, up to a limit. A CHECK error, 23514, fails each time, so it throws.",
              "voice": "It retries only four zero zero zero one and four zero P zero one, a deadlock, up to a limit. A check error, two three five one four, fails each time, so it throws.",
              "mark": ["boss"], "line": [3, 4, 5, 6, 7], "notes": [["top", "retry 40001 and 40P01", "plain"]]},
             {"say": "Keep side effects out of the loop. An email runs again on each attempt, and an abort does not undo it, so send it after the commit.",
              "mark": ["ben"], "notes": [["top", "emails after the commit", "plain"]]},
         ]},
        # ================= part 6: the idempotency key
        {"part": 5, "title": "A lost answer, and Ivy pays two times",
         "chips": ["The answer to `COMMIT` is lost: 08006", "The result is unknown", "No key: rows 38 and 39"],
         "show": FLOOR + ["slip"], "set": dict(FIVE, slip={"lines": 2, "total": "42.00"}),
         "code": {"title": "psql, database course", "lines": cut("box6 run_p5",
             "INSERT INTO payments (card_id, ...",
             "VALUES (5, 2, 4200, 'succeeded', now())",
             " payment_id",
             "         38",
             "INSERT INTO payments (card_id, ...",
             " payment_id",
             "         39")},
         "beats": [
             {"say": "Now Ben charges Ivy 42.00 and sends `COMMIT`. The network goes away before the answer comes.",
              "voice": "Now Ben charges Ivy forty-two dollars and sends commit. The network goes away before the answer comes.",
              "mark": ["ben"], "move": [[B1, "req", 0]], "links": {B1: "dashed"}},
             {"say": "On the test Mac, pgJDBC threw 08006, an I/O error. The commit record can be on disk, or not.",
              "voice": "On the test Mac, the J D B C driver threw zero eight zero zero six, an I O error. The commit record can be on disk, or not.",
              "mark": ["ben"], "links": {B1: "dashed"}, "notes": [["right", "08006: result unknown", "danger"]]},
             {"say": "Ben tries again, and the table gives each try a new `payment_uid`. Make a guess: how many charges?",
              "voice": "Ben tries again, and the table gives each try a new payment U I D. Make a guess: how many charges?",
              "mark": ["slip"], "line": [0, 1]},
             {"say": "Two charges, rows 38 and 39. The default of the column, a new uid for each insert, is the trap.",
              "voice": "Two charges, rows thirty-eight and thirty-nine. The default of the column, a new U I D for each insert, is the trap.",
              "mark": ["slip"], "line": [3, 6], "set": {"slip": {"lines": 3, "total": "2 rows"}}, "move": [[B1, "req", 0], [B1, "req", 1200]],
              "notes": [["right", "no key: rows 38, 39", "danger"]]},
         ]},
        {"part": 5, "title": "One key for each charge, so Ivy pays once",
         "chips": ["`ON CONFLICT (payment_uid) DO NOTHING`", "Row 40, then `INSERT 0 0`", "A new key on each try"],
         "show": FLOOR + ["key"], "set": FIVE,
         "code": {"title": "psql, database course", "lines": cut("box6 run_p5",
             "INSERT INTO payments (payment_uid, ...",
             "VALUES ('019a6f00-0000-7000-8000-...",
             "ON CONFLICT (payment_uid) DO NOTHING",
             "  RETURNING payment_id;",
             "         40",
             "(0 rows)",
             "INSERT 0 0")},
         "beats": [
             {"say": "So Ben picks one key for the charge, before the first try. Each try sends the same key.",
              "mark": ["key"], "notes": [["right", "one key for each charge", "sand"]]},
             {"say": "In the code, the key is an idempotency key: the column `payment_uid`, with a UNIQUE constraint. Idempotent means that two runs have the effect of one.",
              "voice": "In the code, the key is an idempotency key: the column payment U I D, with a unique constraint. Idempotent means that two runs have the effect of one.",
              "mark": ["key"], "line": [0, 1], "notes": [["top", "the key: payment_uid", "sand"]]},
             {"say": "Ben inserts with `ON CONFLICT DO NOTHING`. The first try inserted row 40.",
              "voice": "Ben inserts with on conflict do nothing. The first try inserted row forty.",
              "mark": ["ben"], "line": [2, 3, 4], "move": [[B1, "req", 0]]},
             {"say": "The second try printed `INSERT 0 0` and no row. Ben reads the row of the key and returns the same answer.",
              "voice": "The second try printed insert zero zero, and no row. Ben reads the row of the key and returns the same answer.",
              "mark": ["key"], "line": [5, 6], "move": [[B1, "req", 0]], "notes": [["right", "row 40, then none", "mint"]]},
             {"say": "For 40001 and 40P01, nothing occurred, so run it all again. For 08006, the result is unknown, so retry only with the same key.",
              "voice": "For four zero zero zero one and four zero P zero one, nothing occurred, so run it all again. For zero eight zero zero six, the result is unknown, so retry only with the same key.",
              "mark": ["ben"], "notes": [["top", "40001: again; 08006: same key", "plain"]]},
             {"say": "A rule error, such as 23514, gives the same result each time. Do not retry it.",
              "voice": "A rule error, such as two three five one four, gives the same result each time. Do not retry it.",
              "mark": ["ben"], "notes": [["top", "23514: no retry", "danger"]]},
         ]},
        {"part": 5, "title": "How to do it on your own computer",
         "chips": ["Docker, psql and Gradle", "7 of 10 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box1 run_l01-stub run_l01-solution",
             "cd labs",
             "docker compose -f env/postgres.yml up -d --wait",
             "docker compose -f env/postgres.yml exec db psql ...",
             "./gradlew :sql:test --tests 'sfz.txn.l01.*'",
             "    expected: 2000L",
             "     but was: -6000L",
             "10 tests completed, 7 failed",
             "labs/sql/src/main/resources/sfz/txn/l01/withdraw.sql",
             "labs/sql/src/main/kotlin/sfz/txn/l01/Retry.kt",
             "./gradlew :sql:test --tests 'sfz.txn.l01.*'",
             "...two withdrawals through serializable leave...",
             "BUILD SUCCESSFUL in 14s")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start PostgreSQL with Docker, and open psql for the boxes.",
              "voice": "Now do it on your own computer. From the labs folder, start Postgres with Docker, and open P S Q L for the boxes.",
              "line": [0, 1, 2]},
             {"say": "Run the lab tests with Gradle. On the test Mac, 7 of the 10 tests failed at first.",
              "voice": "Run the lab tests with Gradle. On the test Mac, seven of the ten tests failed at first.",
              "line": [3, 6]},
             {"say": "One failure shows write skew: the test expected a total of 2000, and it got minus 6000.",
              "voice": "One failure shows write skew: the test expected a total of two thousand, and it got minus six thousand.",
              "line": [4, 5]},
             {"say": "Fix `withdraw.sql` with Serializable or with the lock. Then write the retry loop in `Retry.kt`.",
              "voice": "Fix withdraw dot S Q L with Serializable or with the lock. Then write the retry loop in retry dot K T.",
              "line": [7, 8]},
             {"say": "Run the tests again. With the reference answer, all 10 tests passed in 14 seconds.",
              "voice": "Run the tests again. With the reference answer, all ten tests passed in fourteen seconds.",
              "line": [9, 10, 11]},
         ]},
        {"part": 5, "title": "Back at the bank, the tallies are correct",
         "chips": ["A crash, a race, a lost answer", "Lock, Serializable or a key", "A retry with no key"],
         "show": FLOOR + ["book"], "set": FIVE,
         "code": {"title": "psql, on your database", "lines": cut("text",
             "SHOW default_transaction_isolation;")},
         "beats": [
             {"say": "The next quiet morning, a crash throws a draft away, and the notebook keeps each commit.",
              "mark": ["book"], "set": {"book": {"rows": 4, "fresh": True}}, "notes": [["top", "no money lost", "mint"]]},
             {"say": "Two withdrawals come at once, and the manager stops one. Its retry refuses, and Ivy's total stays at 2000.",
              "voice": "Two withdrawals come at once, and the manager stops one. Its retry refuses, and Ivy's total stays at two thousand.",
              "mark": ["t109", "t209"], "set": {"t109": {"total": "-3000"}, "t209": {"total": "5000"}, "book": {"rows": 4, "fresh": True}},
              "notes": [["top", "Ivy: total 2000", "mint"]]},
             {"say": "A charge loses its answer, and Ben tries again with the same key. Ivy pays one time.",
              "mark": ["ben"], "set": {"t109": {"total": "-3000"}, "t209": {"total": "5000"}, "book": {"rows": 4, "fresh": True}}},
             {"say": "On your database, run `SHOW default_transaction_isolation`. On PostgreSQL, it says read committed.",
              "voice": "On your database, run show default transaction isolation. On Postgres, it says read committed.",
              "mark": ["anna", "ben"], "line": [0], "set": {"t109": {"total": "-3000"}, "t209": {"total": "5000"}, "book": {"rows": 4, "fresh": True}}},
             {"say": "In your code, look for a SELECT that checks a total, and then an UPDATE of one row. That pair needs a lock, a constraint or Serializable.",
              "voice": "In your code, look for a select that checks a total, and then an update of one row. That pair needs a lock, a constraint or Serializable.",
              "mark": ["t109", "t209"], "set": {"t109": {"total": "-3000"}, "t209": {"total": "5000"}, "book": {"rows": 4, "fresh": True}},
              "notes": [["top", "a check, then one UPDATE?", "sand"]]},
             {"say": "Then look at each retry. If it can repeat a charge, it needs a key.",
              "mark": ["ben"], "set": {"t109": {"total": "-3000"}, "t209": {"total": "5000"}, "book": {"rows": 4, "fresh": True}},
              "notes": [["top", "which retry has no key?", "sand"]]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    ok_ing = {"morning", "nothing", "thing", "string", "pending", "setting", "blocking", "something"}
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
                if w.lower() not in ok_ing:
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
                elif "show" in st and k not in st["show"] + bt.get("add", []):
                    bad.append(f"step {s + 1} beat {b + 1}: {k} is marked and not shown")
            for l in bt.get("line", []):
                lines = (st.get("code") or (st.get("flat") or {}).get("code") or {}).get("lines", [])
                if l >= len(lines):
                    bad.append(f"step {s + 1} beat {b + 1}: line {l} is out of the panel")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/txn-01.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    coded = sum(1 for st in STORY["steps"] if st.get("code") or (st.get("flat") or {}).get("code"))
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {coded} with code, {words} spoken words, about {words / 150:.1f} min")
