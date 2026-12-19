#!/usr/bin/env python3
"""The story video of txn-02, "Lost updates: row locks, SKIP LOCKED and job queues": writes content/story/txn-02.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/txn02_stage.py): the same bank floor, the same
cashiers Anna and Ben, the same paper tally of account 109 and the same pen, and it plays alone.

The plan:
- The place: your bank on the first of the month. Ivy's account 109 is one paper tally, and it shows 5000 cents.
- The people: Anna brings a card payment of 1000 and Ben brings a monthly fee of 1000, two cashiers (two transactions) with one pen (the row lock) for the tally. A third cashier helps with the jobs.
- The stake: two charges, and the tally ends at 4000, not 3000. Nobody sees an error, and the bank loses 1000.
- Steps 1 to 3 (part 1): both read 5000 and compute 4000 in their heads; Anna writes with the pen, Ben waits and writes his 4000; a sequence diagram of the order; the name: lost update, the read-modify-write cycle; the pen puts the writes in order and computes nothing again.
- Steps 4 to 6 (part 2): three fixes: write "minus 1000" with the pen in hand (SET balance_minor = balance_minor - 1000, 3000); take the pen before the read (FOR UPDATE, Ben reads 4000; FOR NO KEY UPDATE lets an INSERT for card 5 through); compare and set (UPDATE 0, then 3700).
- Steps 7 and 8 (part 3): the old code at Repeatable Read: PostgreSQL refuses Ben with 40001 (first-updater-wins); MySQL 8.4.13 at its REPEATABLE READ lets it through, and 109 reads 4700.
- Steps 9 to 11 (part 4): the rail of jobs: the claim is a read-modify-write too; no lock: job 2 runs three times; FOR UPDATE: one job at a time, 5.04 s; SKIP LOCKED: jobs 2, 3 and 5 at once, 2.01 s; NOWAIT gives 55P03; a lease for free.
- Steps 12 to 14 (part 5): two transfers take the pens of 109 and 209 in opposite orders; a sequence diagram of the ring; deadlock_timeout of 1 s and 40P01; the fix: lock both rows in account id order (7000 and 3000); lock_timeout and advisory locks.
- Step 15: how to do it on your computer (Docker, psql, the lab tests: 6 of 10 fail, then all 10 pass).
- Step 16: the return.
- The first fix that fails: the pen itself (the row lock). It puts the two writes in order, and Ben still writes the 4000 that he computed before the wait. The level name "repeatable read" fails the same way in MySQL.
- The turn: write "minus 1000" with the pen in hand, or take the pen to read, or compare and set. Then the same idea on the rail of jobs (skip a ticket that another cashier holds) and on two tallies (take the pens in one order).
- The real thing: the psql boxes of the lesson (the lost update, compare-and-set, lock on read, 40001 at Repeatable Read, the MySQL output, the three workers, the deadlock), claim_job.sql and transfer.sql of the lab, in code panels.
- The cost or the limit: a lock makes others wait, so lock no more than you need; compare-and-set needs a retry; SKIP LOCKED gives an inconsistent view, so use it only for a queue; first-updater-wins needs one copy of the row; PostgreSQL picks the victim of a deadlock.
- The return: the next first of the month, the two charges leave 3000. In your code, look for a SELECT of a number followed by an UPDATE that writes a computed value, and for a job claim with no SKIP LOCKED.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from txn02_stage import STAGE, A1, B1, PA, PB, AR, BR, A2, B2   # noqa: E402
from flat import seq                                            # noqa: E402

LAB = ROOT / "labs/sql/src"
RUN = Path("/private/tmp/claude-501/s/683815132202/scratchpad/w-txn-01/run")
LESSON = json.loads((ROOT / "content/lessons/txn-02.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "cstub": (LAB / "main/resources/sfz/txn/l02/claim_job.sql").read_text(),
    "csol": (LAB / "solution/resources/sfz/txn/l02/claim_job.sql").read_text(),
    "tsol": (LAB / "solution/resources/sfz/txn/l02/transfer.sql").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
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


ONE = ["t109", "anna", "ben"]
ALL = ["t109", "anna", "ben", "pen"]
JOBS = ["rail", "anna", "ben", "third"]
TWO = ["t109", "t209", "anna", "ben"]
FIVE = {"t109": {"total": "5000"}, "pen": {"state": "in"}}
OFF2 = {A2: "hide", B2: "hide", AR: "hide", BR: "hide"}
QUEUE = {"orders": ["2", "3", {"n": ""}, "5", {"n": ""}], "slots": 5}

things = json.loads(json.dumps(STAGE["things"]))

SEQ_LOST = seq(["Anna", "Account 109", "Ben"], [
    {"from": "Anna", "to": "Account 109", "label": "SELECT"},
    {"from": "Account 109", "to": "Anna", "label": "5000", "kind": "reply"},
    {"from": "Ben", "to": "Account 109", "label": "SELECT"},
    {"from": "Account 109", "to": "Ben", "label": "5000", "kind": "reply"},
    {"from": "Anna", "to": "Account 109", "label": "SET 4000 (lock)"},
    {"from": "Ben", "to": "Account 109", "label": "SET 4000 (waits)"},
    {"from": "Anna", "to": "Account 109", "label": "COMMIT"},
    {"from": "Ben", "to": "Account 109", "label": "UPDATE 1, COMMIT"},
], label="A lost update: both read 5000, the second write waits for the lock, then writes 4000 over 4000")

SEQ_DEAD = seq(["Anna", "Account 109", "Account 209", "Ben"], [
    {"from": "Anna", "to": "Account 109", "label": "lock 109"},
    {"from": "Ben", "to": "Account 209", "label": "lock 209"},
    {"from": "Anna", "to": "Account 209", "label": "wants 209: waits"},
    {"from": "Ben", "to": "Account 109", "label": "wants 109: waits"},
    {"from": "Anna", "to": "Anna", "label": "after 1 s: 40P01"},
    {"from": "Ben", "to": "Account 109", "label": "UPDATE 1"},
    {"from": "Ben", "to": "Account 209", "label": "COMMIT"},
], label="A deadlock: each transfer holds one row lock and waits for the other; PostgreSQL aborts one after 1 second")

STORY = {
    "slug": "txn-02", "lesson": "txn-02", "section": 0,
    "title": "Two cashiers, one tally, one pen: lost updates and row locks",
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
        # ================= part 1: read, compute, write
        {"part": 0, "title": "Two charges of 1000 arrive at the same moment",
         "chips": ["Read in SQL, subtract in Kotlin", "A payment and a fee of 1000", "You expect 3000"],
         "show": ONE, "set": FIVE, "links": OFF2,
         "code": {"title": "the charge, in Kotlin", "lines": cut("text",
             "val balance = selectBalance(109)",
             "updateBalance(109, balance - 1000)")},
         "beats": [
             {"say": "It is the first of the month at your bank. Ivy's account 109 is one paper tally, and it shows 5000 cents.",
              "voice": "It is the first of the month at your bank. Ivy's account one oh nine is one paper tally, and it shows five thousand cents.",
              "mark": ["t109"], "notes": [["top", "the tally: row 109", "sand"]]},
             {"say": "Anna brings a card payment of 1000. Ben brings a monthly fee of 1000.",
              "voice": "Anna brings a card payment of one thousand. Ben brings a monthly fee of one thousand.",
              "mark": ["anna", "ben"], "notes": [["left", "Anna: payment of 1000", "plain"], ["right", "Ben: fee of 1000", "plain"]]},
             {"say": "In the code, each cashier is one transaction. Each one reads the balance, subtracts in Kotlin, and writes the result.",
              "mark": ["anna"], "line": [0, 1]},
             {"say": "One after the other, the tally ends at 3000. Make a guess: what happens when the two overlap?",
              "voice": "One after the other, the tally ends at three thousand. Make a guess: what happens when the two overlap?",
              "mark": ["t109"], "notes": [["top", "you expect 3000", "plain"]]},
         ]},
        {"part": 0, "title": "Ben waits for the pen, then writes 4000",
         "chips": ["`SET balance_minor = 4000` two times", "Ben's UPDATE waits for Anna", "The tally ends at 4000"],
         "show": ALL, "set": FIVE, "links": OFF2,
         "code": {"title": "psql, two sessions", "lines": cut("box1 run_q0",
             "SELECT balance_minor FROM accounts ...",
             "          5000",
             "-- A: the payment writes 5000 - 1000",
             "UPDATE accounts SET balance_minor = 4000 ...",
             "-- B: the fee writes 5000 - 1000 too ...",
             "COMMIT;",
             "B: UPDATE 1",
             "          4000")},
         "beats": [
             {"say": "Both cashiers read 5000, and both compute 4000 in their heads.",
              "voice": "Both cashiers read five thousand, and both compute four thousand in their heads.",
              "mark": ["anna", "ben"], "line": [0, 1], "move": [[A1, "back", 0, "back"], [B1, "back", 300, "back"]],
              "notes": [["left", "Anna: 5000 - 1000", "plain"], ["right", "Ben: 5000 - 1000", "plain"]]},
             {"say": "There is one pen for the tally. Anna takes the pen and writes 4000.",
              "voice": "There is one pen for the tally. Anna takes the pen and writes four thousand.",
              "mark": ["pen"], "line": [2, 3], "set": {"pen": {"state": "out"}, "t109": {"total": "4000"}},
              "move": [[PA, "mine", 0], [A1, "req", 1000]]},
             {"say": "Ben also wants to write, so he waits for the pen. Anna commits and puts the pen back.",
              "mark": ["ben"], "line": [4, 5], "set": {"pen": {"state": "out"}, "t109": {"total": "4000"}},
              "notes": [["right", "Ben waits for the pen", "plain"]]},
             {"say": "Now Ben takes the pen and writes the number in his head: 4000.",
              "voice": "Now Ben takes the pen and writes the number in his head: four thousand.",
              "mark": ["ben"], "line": [6], "set": {"pen": {"state": "out"}, "t109": {"total": "4000"}},
              "move": [[PB, "mine", 0], [B1, "req", 1000]]},
             {"say": "The tally shows 4000: two charges, and the balance fell by only 1000. No statement reported an error.",
              "voice": "The tally shows four thousand: two charges, and the balance fell by only one thousand. No statement reported an error.",
              "mark": ["t109"], "line": [7], "set": {"pen": {"state": "in"}, "t109": {"total": "4000"}},
              "notes": [["top", "1000 lost, no error", "danger"]]},
         ]},
        {"part": 0, "title": "The lock orders the writes and computes nothing",
         "chips": ["Read, compute in code, write", "The second write erases the first", "A like counter, an order, a job"],
         "flat": {"svg": SEQ_LOST},
         "beats": [
             {"say": "Here is the order, from top to bottom. Anna reads 5000, and Ben reads 5000.",
              "voice": "Here is the order, from top to bottom. Anna reads five thousand, and Ben reads five thousand.",
              "n": 4, "hi": ["m1", "m3"]},
             {"say": "Anna's UPDATE puts a row lock on 109. Ben's UPDATE waits until Anna commits.",
              "voice": "Anna's update puts a row lock on one oh nine. Ben's update waits until Anna commits.",
              "n": 7, "hi": ["m4", "m5", "m6"]},
             {"say": "In the code, the pen is the row lock. It puts the two writes in order, and it does not compute the number again.",
              "n": 8, "hi": ["m5", "m7"]},
             {"say": "Ben's 4000 comes from a read that is no longer true. This is a lost update: the second write erases the first.",
              "voice": "Ben's four thousand comes from a read that is no longer true. This is a lost update: the second write erases the first.",
              "n": 8, "hi": ["m3", "m7"]},
             {"say": "The pattern is the read-modify-write cycle: read a value, compute a new one in the program, write it back.",
              "n": 8},
             {"say": "It hides in a like counter that writes 42 after 41, and in a service that saves a full order. So who must subtract?",
              "voice": "It hides in a like counter that writes forty-two after forty-one, and in a service that saves a full order. So who must subtract?",
              "n": 8},
         ]},
        # ================= part 2: three fixes
        {"part": 1, "title": "Ben writes minus 1000 with the pen in hand",
         "chips": ["`SET balance_minor = balance_minor - 1000`", "Ben waits, then subtracts from 4000", "Only when SQL can compute it"],
         "callout": ["insight", "Rule", "Let the database compute the new value, or lock the row when you read it."],
         "show": ALL, "set": FIVE, "links": OFF2,
         "code": {"title": "psql, two sessions", "lines": cut("run_q0",
             "BEGIN",
             "UPDATE accounts SET balance_minor =",
             "  balance_minor - 1000 ...",
             "--- B: UPDATE accounts SET balance_minor =",
             "  balance_minor - 1000 ...",
             "<<TIMEOUT: still waiting>>",
             "--- A: COMMIT;",
             "B: UPDATE 1")},
         "beats": [
             {"say": "So you change the rule. A cashier writes minus 1000 with the pen in hand, not a number from the head.",
              "voice": "So you change the rule. A cashier writes minus one thousand with the pen in hand, not a number from the head.",
              "mark": ["pen"], "notes": [["top", "write minus 1000", "mint"]]},
             {"say": "In the code, the UPDATE subtracts: `SET balance_minor = balance_minor - 1000`.",
              "voice": "In the code, the update subtracts: set balance minor equal to balance minor minus one thousand.",
              "mark": ["anna"], "line": [1, 2], "set": {"pen": {"state": "out"}, "t109": {"total": "4000"}},
              "move": [[PA, "mine", 0], [A1, "req", 1000]]},
             {"say": "Ben's UPDATE still waits for the pen. When Anna commits, PostgreSQL reads row 109 again and checks the WHERE again.",
              "voice": "Ben's update still waits for the pen. When Anna commits, Postgres reads row one oh nine again and checks the where clause again.",
              "mark": ["ben"], "line": [3, 4, 5, 6], "set": {"pen": {"state": "out"}, "t109": {"total": "4000"}}},
             {"say": "Ben subtracts from 4000, and the tally ends at 3000 on the test Mac.",
              "voice": "Ben subtracts from four thousand, and the tally ends at three thousand on the test Mac.",
              "mark": ["t109"], "line": [7], "set": {"pen": {"state": "in"}, "t109": {"total": "3000"}},
              "move": [[PB, "mine", 0], [B1, "req", 1000]], "notes": [["top", "3000: both charges", "mint"]]},
             {"say": "This fix needs no extra lock and no retry. Use it each time that SQL can compute the new value.",
              "voice": "This fix needs no extra lock and no retry. Use it each time that S Q L can compute the new value.",
              "mark": ["t109"], "set": {"t109": {"total": "3000"}}},
         ]},
        {"part": 1, "title": "Ben takes the pen before he reads",
         "chips": ["`SELECT ... FOR UPDATE`", "Ben's read waits, then shows 4000", "Lock no more than you need"],
         "show": ALL, "set": FIVE, "links": OFF2,
         "code": {"title": "psql, two sessions", "lines": cut("box2",
             "-- lock on read: the same two charges...",
             "SELECT balance_minor FROM accounts",
             "  WHERE account_id = 109 FOR UPDATE;",
             "-- B (waits)",
             "-- B: it read 4000, so it writes 3000",
             "UPDATE accounts SET balance_minor = 3000 ...")},
         "beats": [
             {"say": "Some values need logic that SQL cannot do, such as a fraud score from another service.",
              "voice": "Some values need logic that S Q L cannot do, such as a fraud score from another service.",
              "mark": ["ben"]},
             {"say": "Then the cashier takes the pen before the read. In the code, that is `SELECT ... FOR UPDATE`.",
              "voice": "Then the cashier takes the pen before the read. In the code, that is select for update.",
              "mark": ["pen"], "line": [0, 1, 2], "set": {"pen": {"state": "out"}}, "move": [[PA, "mine", 0], [A1, "back", 1000, "back"]]},
             {"say": "Ben's read waits for Anna's commit. Then it returns 4000, and Ben writes 3000.",
              "voice": "Ben's read waits for Anna's commit. Then it returns four thousand, and Ben writes three thousand.",
              "mark": ["ben"], "line": [3, 4, 5], "set": {"pen": {"state": "out"}, "t109": {"total": "3000"}},
              "move": [[PB, "mine", 0], [B1, "back", 800, "back"], [B1, "req", 2200]], "notes": [["right", "Ben reads 4000", "mint"]]},
             {"say": "PostgreSQL keeps no list of locked rows in memory. It marks the row itself, so a lock is a write to the page.",
              "voice": "Postgres keeps no list of locked rows in memory. It marks the row itself, so a lock is a write to the page.",
              "mark": ["t109"], "set": {"t109": {"total": "3000"}}, "notes": [["top", "the lock marks the row", "plain"]]},
             {"say": "Lock no more than you need. On the test Mac, `FOR UPDATE` on card 5 made an insert wait, and `FOR NO KEY UPDATE` did not.",
              "voice": "Lock no more than you need. On the test Mac, for update on card five made an insert wait, and for no key update did not.",
              "mark": ["pen"], "set": {"t109": {"total": "3000"}}, "notes": [["top", "FOR NO KEY UPDATE: weaker", "plain"]]},
         ]},
        {"part": 1, "title": "Ben writes only if the tally did not change",
         "chips": ["`... AND balance_minor = 5000`", "`UPDATE 0`, then 3700", "Read again and try again"],
         "show": ALL, "set": FIVE, "links": OFF2,
         "code": {"title": "psql, compare-and-set", "lines": cut("box2",
             "-- B: the fee of 300, if the balance ...",
             "UPDATE accounts SET balance_minor = 4700",
             "  WHERE account_id = 109",
             "  AND balance_minor = 5000;",
             "-- B: read again, and try again",
             "UPDATE accounts SET balance_minor = 3700",
             "  AND balance_minor = 4000;")},
         "beats": [
             {"say": "The third fix takes no pen at the read. Ben writes only if the tally still shows the number that he read.",
              "mark": ["ben"], "notes": [["top", "compare-and-set", "sand"]]},
             {"say": "Anna pays 1000 again, and Ben brings a fee of 300. Ben writes 4700, but only where the balance is still 5000.",
              "voice": "Anna pays one thousand again, and Ben brings a fee of three hundred. Ben writes forty-seven hundred, but only where the balance is still five thousand.",
              "mark": ["ben"], "line": [0, 1, 2, 3], "set": {"t109": {"total": "4000"}}},
             {"say": "His UPDATE waits for Anna's commit. Then it prints `UPDATE 0`, because the tally now shows 4000.",
              "voice": "His update waits for Anna's commit. Then it prints update zero, because the tally now shows four thousand.",
              "mark": ["t109"], "line": [1, 2, 3], "set": {"t109": {"total": "4000"}}, "move": [[B1, "req", 0]],
              "notes": [["right", "UPDATE 0: no row", "danger"]]},
             {"say": "Ben reads 4000 again and writes 3700. Both charges count.",
              "voice": "Ben reads four thousand again and writes thirty-seven hundred. Both charges count.",
              "mark": ["t109"], "line": [4, 5, 6], "set": {"t109": {"total": "3700"}},
              "move": [[B1, "back", 0, "back"], [B1, "req", 1400]], "notes": [["right", "4000 - 300 = 3700", "mint"]]},
             {"say": "A version column does the same job for a row with many fields. Use the lock for a busy row, and compare-and-set for a quiet row.",
              "mark": ["pen"], "set": {"t109": {"total": "3700"}}},
         ]},
        # ================= part 3: Repeatable Read in PostgreSQL and MySQL
        {"part": 2, "title": "At Repeatable Read, PostgreSQL refuses Ben's write",
         "chips": ["`BEGIN ISOLATION LEVEL REPEATABLE READ`", "Ben's UPDATE fails: 40001", "The program must retry"],
         "show": ALL, "set": FIVE, "links": OFF2,
         "code": {"title": "psql, two sessions", "lines": cut("box3",
             "BEGIN ISOLATION LEVEL REPEATABLE READ;",
             "-- A: the payment of 1000",
             "UPDATE accounts SET balance_minor = 4000 ...",
             "-- B: the fee of 300 (waits)",
             "UPDATE accounts SET balance_minor = 4700 ...",
             "ERROR:  could not serialize access due",
             "40001")},
         "beats": [
             {"say": "Can a stricter level save the old code? Ben goes back to a number from his head, at the level Repeatable Read.",
              "mark": ["ben"], "line": [0]},
             {"say": "Anna writes 4000 with the pen. Ben wants to write 4700, so he waits.",
              "voice": "Anna writes four thousand with the pen. Ben wants to write forty-seven hundred, so he waits.",
              "mark": ["pen"], "line": [1, 2, 3, 4], "set": {"pen": {"state": "out"}, "t109": {"total": "4000"}},
              "move": [[PA, "mine", 0], [A1, "req", 1000]]},
             {"say": "Ben finds a version of 109 that committed after his snapshot. PostgreSQL refuses his write with 40001.",
              "voice": "Ben finds a version of one oh nine that committed after his snapshot. Postgres refuses his write with four zero zero zero one.",
              "mark": ["ben"], "line": [5, 6], "set": {"t109": {"total": "4000"}}, "notes": [["right", "Ben's write: 40001", "danger"]]},
             {"say": "This rule is first-updater-wins. Of two transactions that change one row at the same time, the second fails.",
              "mark": ["t109"], "set": {"t109": {"total": "4000"}}, "notes": [["top", "first-updater-wins", "sand"]]},
             {"say": "The check is on the row, so it catches a plain number too. Ben runs the full transaction again and reads 4000.",
              "voice": "The check is on the row, so it catches a plain number too. Ben runs the full transaction again and reads four thousand.",
              "mark": ["ben"], "set": {"t109": {"total": "4000"}}, "move": [[B1, "back", 0, "back"]],
              "notes": [["right", "the retry reads 4000", "mint"]]},
         ]},
        {"part": 2, "title": "MySQL uses the same name and loses the payment",
         "chips": ["MySQL 8.4.13 at `REPEATABLE READ`", "Both COMMITs work", "109 reads 4700"],
         "show": ALL, "set": FIVE, "links": OFF2,
         "code": {"title": "Output of MySQL on the test Mac", "lines": cut("box3 run_mysql",
             "| 8.4.13    |",
             "--- B: UPDATE accounts SET balance_minor ...",
             "Query OK, 1 row affected",
             "Rows matched: 1  Changed: 1  Warnings: 0",
             "--- B: COMMIT;",
             "|          4700 |")},
         "beats": [
             {"say": "MySQL with InnoDB uses the same level name as its default. On the test Mac, MySQL 8.4.13 ran the same script.",
              "voice": "My S Q L with Inno D B uses the same level name as its default. On the test Mac, My S Q L eight point four point thirteen ran the same script.",
              "mark": ["anna", "ben"], "line": [0]},
             {"say": "Ben's UPDATE waited for Anna's lock, and then it worked. Both commits worked.",
              "voice": "Ben's update waited for Anna's lock, and then it worked. Both commits worked.",
              "mark": ["ben"], "line": [1, 2, 3, 4], "set": {"t109": {"total": "4700"}}, "move": [[PB, "mine", 0], [B1, "req", 1000]]},
             {"say": "The tally shows 4700. Two charges of 1300 in all, and the balance fell by only 300.",
              "voice": "The tally shows forty-seven hundred. Two charges of thirteen hundred in all, and the balance fell by only three hundred.",
              "mark": ["t109"], "line": [5], "set": {"t109": {"total": "4700"}}, "notes": [["top", "MySQL: 4700, no error", "danger"]]},
             {"say": "Hermitage, the race tests of Martin Kleppmann, gives the same result. On MySQL, use one of the three fixes, or SERIALIZABLE.",
              "voice": "Hermitage, the race tests of Martin Kleppmann, gives the same result. On My S Q L, use one of the three fixes, or serializable.",
              "mark": ["pen"], "set": {"t109": {"total": "4700"}}},
             {"say": "First-updater-wins needs one copy of the row that each writer touches. A store with writes on several copies needs other tools.",
              "mark": ["t109"], "set": {"t109": {"total": "4700"}}, "notes": [["top", "limit: one copy", "plain"]]},
         ]},
        # ================= part 4: the rail of jobs
        {"part": 3, "title": "Two cashiers take the same job ticket",
         "chips": ["Read the next job, then mark it", "No lock in the claim", "Job 2 ran three times"],
         "show": JOBS, "set": {"rail": QUEUE}, "links": {A1: "hide", B1: "hide", PA: "hide", PB: "hide", A2: "hide", B2: "hide"},
         "code": {"title": "claim_job.sql, the trap", "lines": cut("cstub",
             "UPDATE jobs",
             "SET status    = 'running',",
             "WHERE job_id = (",
             "    SELECT job_id",
             "    FROM jobs",
             "    WHERE status = 'queued'",
             "    ORDER BY run_after, job_id",
             "    LIMIT 1")},
         "beats": [
             {"say": "The bank writes slow work as rows of the table `jobs`: receipts to send, shops to pay. Here, the jobs are tickets on a rail.",
              "voice": "The bank writes slow work as rows of the table jobs: receipts to send, shops to pay. Here, the jobs are tickets on a rail.",
              "mark": ["rail"], "notes": [["top", "a ticket: one job row", "sand"]]},
             {"say": "Five jobs wait, and job 2 is the oldest. Anna, Ben and a third cashier work through them.",
              "voice": "Five jobs wait, and job two is the oldest. Anna, Ben and a third cashier work through them.",
              "mark": ["rail"]},
             {"say": "A cashier reads which job is next, then marks it as taken. That is a read-modify-write too.",
              "mark": ["anna"], "line": [0, 1, 2, 3, 4, 5, 6, 7], "move": [[AR, "back", 0, "back"]]},
             {"say": "Two cashiers that read the same job both take it. On the test Mac, three workers ran five jobs of one second each.",
              "mark": ["anna", "ben"], "move": [[AR, "back", 0, "back"], [BR, "back", 200, "back"]]},
             {"say": "Job 2 ran three times, and the five jobs took 10 claims.",
              "voice": "Job two ran three times, and the five jobs took ten claims.",
              "mark": ["rail"], "notes": [["top", "job 2 ran three times", "danger"]]},
         ]},
        {"part": 3, "title": "With FOR UPDATE, the cashiers queue on one ticket",
         "chips": ["`FOR UPDATE` in the inner SELECT", "One job at a time: 5.04 s", "Sometimes a worker gets no row"],
         "show": JOBS, "set": {"rail": QUEUE}, "links": {A1: "hide", B1: "hide", PA: "hide", PB: "hide", A2: "hide", B2: "hide"},
         "code": {"title": "Three workers on the test Mac", "lines": cut("run_qtime",
             "no lock: 6.06 s",
             "FOR UPDATE: 5.04 s",
             "FOR UPDATE: 5.05 s")},
         "beats": [
             {"say": "So each cashier takes the pen of the ticket with `FOR UPDATE`. A second cashier waits for the lock on job 2.",
              "voice": "So each cashier takes the pen of the ticket with for update. A second cashier waits for the lock on job two.",
              "mark": ["ben"], "move": [[AR, "back", 0, "back"]], "notes": [["right", "Ben waits for job 2", "plain"]]},
             {"say": "When the first cashier commits, PostgreSQL checks job 2 again, sees running, and gives job 3. No job runs two times.",
              "voice": "When the first cashier commits, Postgres checks job two again, sees running, and gives job three. No job runs two times.",
              "mark": ["rail"], "move": [[BR, "back", 0, "back"]]},
             {"say": "But each cashier keeps the transaction open during the work, so all of them queue on one ticket.",
              "mark": ["anna", "ben"]},
             {"say": "Make a guess: how long do five jobs of one second take? On the test Mac, 5.04 to 5.05 seconds: one job at a time.",
              "voice": "Make a guess: how long do five jobs of one second take? On the test Mac, five point zero four to five point zero five seconds: one job at a time.",
              "mark": ["rail"], "line": [1, 2], "notes": [["top", "5.04 s: one by one", "danger"]]},
             {"say": "In 4 of 6 runs, one worker also got no row while jobs still waited.",
              "voice": "In four of six runs, one worker also got no row while jobs still waited.",
              "mark": ["third"]},
         ]},
        {"part": 3, "title": "SKIP LOCKED: each cashier takes a free ticket",
         "chips": ["`FOR UPDATE SKIP LOCKED`", "Jobs 2, 3 and 5 at once: 2.01 s", "Never for a report"],
         "show": JOBS, "set": {"rail": QUEUE}, "links": {A1: "hide", B1: "hide", PA: "hide", PB: "hide", A2: "hide", B2: "hide"},
         "code": {"title": "claim_job.sql, the fix", "lines": cut("csol",
             "WHERE job_id = (",
             "    SELECT job_id",
             "    FROM jobs",
             "    WHERE status = 'queued'",
             "    ORDER BY run_after, job_id",
             "    LIMIT 1",
             "    FOR UPDATE SKIP LOCKED",
             "RETURNING job_id, kind, payload;")},
         "beats": [
             {"say": "Any due job is good, so each cashier skips a ticket that another cashier holds. In the code, that is `SKIP LOCKED`.",
              "voice": "Any due job is good, so each cashier skips a ticket that another cashier holds. In the code, that is skip locked.",
              "mark": ["rail"], "line": [6], "notes": [["top", "skip a held ticket", "mint"]]},
             {"say": "The claim is one statement. It picks, locks, marks and returns a job.",
              "mark": ["rail"], "line": [0, 1, 2, 3, 4, 5, 6, 7]},
             {"say": "The cashiers got jobs 2, 3 and 5 at once. The five jobs took 2.01 to 2.02 seconds.",
              "voice": "The cashiers got jobs two, three and five at once. The five jobs took two point zero one to two point zero two seconds.",
              "mark": ["third"], "move": [[AR, "back", 0, "back"], [BR, "back", 0, "back"]],
              "notes": [["left", "Anna: job 2", "plain"], ["right", "Ben: job 3", "plain"], ["top", "third cashier: job 5", "mint"]]},
             {"say": "`NOWAIT` is the third choice: it fails at once with 55P03. SKIP LOCKED gives an inconsistent view, so use it for a queue, never for a report.",
              "voice": "No wait is the third choice: it fails at once with five five P zero three. Skip locked gives an inconsistent view, so use it for a queue, never for a report.",
              "mark": ["rail"], "notes": [["top", "only for a queue", "danger"]]},
             {"say": "If a cashier dies during the work, PostgreSQL rolls back, and the ticket goes back on the rail.",
              "voice": "If a cashier dies during the work, Postgres rolls back, and the ticket goes back on the rail.",
              "mark": ["rail"], "notes": [["top", "a lease for free", "mint"]]},
         ]},
        # ================= part 5: deadlock
        {"part": 4, "title": "Two transfers take the pens in opposite orders",
         "chips": ["109 to 209, and 209 to 109", "Each UPDATE locks its row", "Each waits for the other"],
         "show": TWO, "set": {"t109": {"total": "5000"}, "t209": {"total": "5000"}}, "links": {AR: "hide", BR: "hide", PA: "hide", PB: "hide"},
         "code": {"title": "psql, two sessions", "lines": cut("box5",
             "-- A",
             "UPDATE accounts SET balance_minor =",
             "  balance_minor - 1000 ...",
             "-- B",
             "UPDATE accounts SET balance_minor =",
             "  balance_minor - 3000 ...",
             "-- A (waits for B)",
             "-- B (waits for A: a ring)")},
         "beats": [
             {"say": "Ivy has a second tally, account 209, and each tally has its own pen.",
              "voice": "Ivy has a second tally, account two oh nine, and each tally has its own pen.",
              "mark": ["t209"]},
             {"say": "Anna moves 1000 from 109 to 209. At the same moment, Ben moves 3000 from 209 to 109.",
              "voice": "Anna moves one thousand from one oh nine to two oh nine. At the same moment, Ben moves three thousand from two oh nine to one oh nine.",
              "mark": ["anna", "ben"], "notes": [["left", "Anna: 109 to 209", "plain"], ["right", "Ben: 209 to 109", "plain"]]},
             {"say": "Anna takes the pen of 109, and Ben takes the pen of 209.",
              "voice": "Anna takes the pen of one oh nine, and Ben takes the pen of two oh nine.",
              "mark": ["anna", "ben"], "line": [0, 1, 2, 3, 4, 5], "set": {"t109": {"total": "4000"}, "t209": {"total": "2000"}},
              "move": [[A1, "mine", 0, "back"], [B2, "mine", 600, "back"]]},
             {"say": "Now Anna wants the pen of 209, and Ben wants the pen of 109. Each waits for the other.",
              "voice": "Now Anna wants the pen of two oh nine, and Ben wants the pen of one oh nine. Each waits for the other.",
              "mark": ["anna", "ben"], "line": [6, 7], "set": {"t109": {"total": "4000"}, "t209": {"total": "2000"}},
              "links": {A2: "dashed", B1: "dashed"}, "notes": [["top", "each waits for the other", "danger"]]},
             {"say": "Neither can finish. Make a guess: how long do they wait?",
              "mark": ["anna", "ben"], "set": {"t109": {"total": "4000"}, "t209": {"total": "2000"}}, "links": {A2: "dashed", B1: "dashed"}},
         ]},
        {"part": 4, "title": "After one second, PostgreSQL breaks the ring",
         "chips": ["`deadlock_timeout` is 1 s", "Anna gets 40P01", "You cannot pick the victim"],
         "flat": {"svg": SEQ_DEAD},
         "beats": [
             {"say": "Here is the order. Anna locks 109, and Ben locks 209.",
              "voice": "Here is the order. Anna locks one oh nine, and Ben locks two oh nine.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Anna waits for 209, and Ben waits for 109. This ring is a deadlock: each one waits for a lock that the other holds.",
              "voice": "Anna waits for two oh nine, and Ben waits for one oh nine. This ring is a deadlock: each one waits for a lock that the other holds.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "PostgreSQL does not wait forever. After `deadlock_timeout`, one second by default, it checks who waits for whom.",
              "voice": "Postgres does not wait forever. After the deadlock timeout, one second by default, it checks who waits for whom.",
              "n": 4},
             {"say": "On the test Mac, Anna got deadlock detected, SQLSTATE 40P01. That took 1.001 to 1.006 seconds in three runs.",
              "voice": "On the test Mac, Anna got deadlock detected, error four zero P zero one. That took about one second in three runs.",
              "n": 5, "hi": ["m4"]},
             {"say": "Ben's UPDATE then went through, and Ben committed. The retry loop treats 40P01 as it treats 40001.",
              "voice": "Ben's update then went through, and Ben committed. The retry loop treats four zero P zero one as it treats four zero zero zero one.",
              "n": 7, "hi": ["m5", "m6"]},
             {"say": "The docs say that you cannot predict which transaction PostgreSQL aborts.",
              "voice": "The docs say that you cannot predict which transaction Postgres aborts.",
              "n": 7, "hi": ["m4"]},
         ]},
        {"part": 4, "title": "Both cashiers take the pen of 109 first",
         "chips": ["Lock both rows in id order", "Ben waits and holds nothing", "109 at 7000, 209 at 3000"],
         "callout": ["warn", "Rule", "Lock the rows of a transaction in one order: sort the ids first."],
         "show": TWO, "set": {"t109": {"total": "5000"}, "t209": {"total": "5000"}}, "links": {AR: "hide", BR: "hide", PA: "hide", PB: "hide"},
         "code": {"title": "transfer.sql, the fix", "lines": cut("tsol",
             "BEGIN;",
             "SELECT a.account_id",
             "FROM accounts a, transfer t",
             "WHERE a.account_id IN (t.from_account,",
             "  t.to_account)",
             "ORDER BY a.account_id",
             "FOR UPDATE OF a;")},
         "beats": [
             {"say": "Better: make the ring impossible. Each transfer takes both pens first, and always in the same order.",
              "mark": ["t109"], "notes": [["top", "one order for the pens", "mint"]]},
             {"say": "In the code, sort the account ids, and lock both rows before the first change.",
              "mark": ["anna"], "line": [0, 1, 2, 3, 4, 5, 6]},
             {"say": "Ben's first request is for the pen of 109, which Anna holds. Ben waits, and he holds nothing, so no ring can form.",
              "voice": "Ben's first request is for the pen of one oh nine, which Anna holds. Ben waits, and he holds nothing, so no ring can form.",
              "mark": ["ben"], "move": [[A1, "mine", 0, "back"], [A2, "mine", 300, "back"], [B1, "mine", 1800, "back"]],
              "notes": [["right", "Ben waits, holds nothing", "plain"]]},
             {"say": "Both transfers went through: 109 ended at 7000 and 209 at 3000.",
              "voice": "Both transfers went through: one oh nine ended at seven thousand and two oh nine at three thousand.",
              "mark": ["t109", "t209"], "set": {"t109": {"total": "7000"}, "t209": {"total": "3000"}}, "notes": [["top", "both transfers apply", "mint"]]},
             {"say": "Two more tools: `lock_timeout` ends a wait with 55P03. An advisory lock locks a number that your program chooses.",
              "voice": "Two more tools: the lock timeout ends a wait with five five P zero three. An advisory lock locks a number that your program chooses.",
              "mark": ["t109", "t209"], "set": {"t109": {"total": "7000"}, "t209": {"total": "3000"}}},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker, psql and Gradle", "6 of 10 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box1 run_l02-stub run_l02-solution",
             "cd labs",
             "docker compose -f env/postgres.yml exec db psql ...",
             "./gradlew :sql:test --tests 'sfz.txn.l02.*'",
             "...three workers claim three different jobs...",
             "...opposite directions both apply, without a...",
             "10 tests completed, 6 failed",
             "labs/sql/src/main/resources/sfz/txn/l02/claim_job.sql",
             "labs/sql/src/main/resources/sfz/txn/l02/transfer.sql",
             "./gradlew :sql:test --tests 'sfz.txn.l02.*'",
             "BUILD SUCCESSFUL in 5s")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, open psql in PostgreSQL in Docker, in two terminals, for the boxes.",
              "voice": "Now do it on your own computer. From the labs folder, open P S Q L in Postgres in Docker, in two terminals, for the boxes.",
              "line": [0, 1]},
             {"say": "Run the lab tests with Gradle. On the test Mac, 6 of the 10 tests failed: 4 claim tests and 2 transfer tests.",
              "voice": "Run the lab tests with Gradle. On the test Mac, six of the ten tests failed: four claim tests and two transfer tests.",
              "line": [2, 3, 4, 5]},
             {"say": "Fix `claim_job.sql` with `SKIP LOCKED`. Fix `transfer.sql`: lock the two accounts in id order before the first UPDATE.",
              "voice": "Fix claim job dot S Q L with skip locked. Fix transfer dot S Q L: lock the two accounts in id order before the first update.",
              "line": [6, 7]},
             {"say": "Run the tests again. With the reference answer, all 10 tests passed in 5 seconds.",
              "voice": "Run the tests again. With the reference answer, all ten tests passed in five seconds.",
              "line": [8, 9]},
         ]},
        {"part": 4, "title": "Next month, the two charges leave 3000",
         "chips": ["Subtract in SQL, lock, or compare", "SKIP LOCKED for a queue", "One order for the locks"],
         "show": ALL, "set": FIVE, "links": OFF2,
         "code": {"title": "the fix of the first charge", "lines": cut("text",
             "SET balance_minor = balance_minor - 1000")},
         "beats": [
             {"say": "The next first of the month, Anna and Ben bring the payment and the fee again.",
              "mark": ["anna", "ben"], "notes": [["left", "Anna: payment of 1000", "plain"], ["right", "Ben: fee of 1000", "plain"]]},
             {"say": "Each writes minus 1000 with the pen in hand. The tally ends at 3000.",
              "voice": "Each writes minus one thousand with the pen in hand. The tally ends at three thousand.",
              "mark": ["t109"], "line": [0], "set": {"t109": {"total": "3000"}},
              "move": [[PA, "mine", 0], [A1, "req", 900], [PB, "mine", 1800], [B1, "req", 2700]], "notes": [["top", "3000: both charges", "mint"]]},
             {"say": "In your code, look for a SELECT of a number, then an UPDATE that writes a value from the program.",
              "voice": "In your code, look for a select of a number, then an update that writes a value from the program.",
              "mark": ["t109"], "set": {"t109": {"total": "3000"}}, "notes": [["top", "SELECT, compute, UPDATE?", "sand"]]},
             {"say": "Move the computation into the UPDATE, lock the row on read, or compare and set. Then test it with two sessions.",
              "voice": "Move the computation into the update, lock the row on read, or compare and set. Then test it with two sessions.",
              "mark": ["pen"], "set": {"t109": {"total": "3000"}}},
             {"say": "A job table with ten workers needs `SKIP LOCKED` in its claim. And each transaction takes its locks in one order.",
              "voice": "A job table with ten workers needs skip locked in its claim. And each transaction takes its locks in one order.",
              "mark": ["anna", "ben"], "set": {"t109": {"total": "3000"}}, "notes": [["top", "which claim skips nothing?", "sand"]]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    ok_ing = {"morning", "nothing", "thing", "string", "pending", "setting", "blocking", "something", "ring", "bring", "during", "running"}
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
    out = ROOT / "content/story/txn-02.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    coded = sum(1 for st in STORY["steps"] if st.get("code") or (st.get("flat") or {}).get("code"))
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {coded} with code, {words} spoken words, about {words / 150:.1f} min")
