#!/usr/bin/env python3
"""The story video of txn-04, "MVCC: versions, snapshots and VACUUM": writes content/story/txn-04.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/txn04_stage.py): the same shop at closing
time, the same shared tally where nobody rubs out a line, the same cashiers, bin and cabinet, and it plays alone.

The plan:
- The place: your shop at closing time. You add up all the wallets on the shared paper tally, and the shop still sells.
- The people: Anna and Ben, the two cashiers who share the tally (two writers), and you, the auditor (a long report).
- The stake: with one line for each wallet, you stop all sales while you count, or your total is wrong.
- Steps 1 to 3 (part 1): one copy blocks or miscounts; nobody rubs out a line (MVCC); the heap page of the box: four tuples for three rows, t_xmin, t_xmax and t_ctid; an id comes at the first write.
- Steps 4 to 6 (part 2): ids are not the order of the commits; your list of open sales is the snapshot 859:861:859; the rule on wallet 1 and wallet 4; the commit log pg_xact, an abort with no undo; the rule in the lab (sees and isVisible); Read Committed and Repeatable Read.
- Steps 7 to 9 (part 3): Anna's sale number on the old line is the row lock (t_xmax 869); a sequence diagram of the wait; Repeatable Read fails with 40001, Read Committed gives 48700; the lab fails at once with WriteConflict; write skew stays.
- Steps 10 to 13 (part 4): the paper fills up (55 to 163 pages, 20000 dead); VACUUM, the bin, removes nothing while your report is open (cutoff 886), then 20000 (cutoff 890); the lab vacuum and the horizon; the file keeps 163 pages, no HOT updates; freezing and wraparound; autovacuum stays on.
- Steps 14 and 15 (part 5): InnoDB changes the line in place and keeps the old value in the undo log, the cabinet; history list 1001 while your snapshot is open; Oracle and snapshot too old; who pays.
- Step 16: how to do it on your computer (the lab: 13 tests fail, then pass).
- Step 17: the return.
- The first fix that fails: one copy of each line. You lock the tally and each sale waits, or you read as you go and count a moved amount two times.
- The turn: nobody rubs out a line. A change crosses out the old line with its sale number and writes a new line, and your list of open sales says which lines to skip.
- The real thing: the psql boxes of the lesson (ctid, heap_page_items, pg_current_snapshot, the 40001 error, VACUUM VERBOSE, VACUUM FREEZE), the InnoDB history list, and MvccStore.kt of the lab, in code panels.
- The cost or the limit: two writers of one line still take turns; dead lines fill the paper; one open report stops VACUUM in each table; the file never shrinks; InnoDB moves the cost to the old reader.
- The return: the next evening, you count, commit at once, and the tally stays small. In your code, look for the oldest open transaction in pg_stat_activity, and for a pool that leaves sessions idle in a transaction.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from txn04_stage import STAGE, A_T, B_T   # noqa: E402
from flat import seq                      # noqa: E402

LAB = ROOT / "labs/internals/src"
RUN = Path("/private/tmp/claude-501/s/683815132202/scratchpad/sv-1/run04")
LESSON = json.loads((ROOT / "content/lessons/txn-04.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "sol": (LAB / "solution/kotlin/sfz/txn/l04/MvccStore.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    "task": "cd labs && " + LESSON["lab"]["run"],
}
if RUN.exists():   # the raw output of the lab tests on this computer (stub and reference answer)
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


FLOOR = ["tally", "you", "anna", "ben"]
FRESH = ["line", "line", "line", "free", "free", "free"]
UPD2 = ["line", "crossed", "line", "new", "free", "free"]                 # box 1: wallet 2 updated by 858
SNAP = ["crossed", "crossed", "line", "line", "skip", "new"]               # box 2: 859 changed wallet 1, 860 added 4
SET0 = {"tally": {"lines": FRESH, "title": "Tally"}}
SETTLE = {"tally": {"lines": ["crossed", "crossed", "crossed", "crossed", "line", "line"], "pages": 2, "title": "Settle"}}
CLEAN = {"tally": {"lines": ["free", "free", "free", "free", "line", "line"], "pages": 2, "title": "Settle"}}

things = json.loads(json.dumps(STAGE["things"]))

SEQ_WAIT = seq(["Anna (A)", "Wallet 3", "Ben (B)"], [
    {"from": "Anna (A)", "to": "Wallet 3", "label": "UPDATE -700"},
    {"from": "Wallet 3", "to": "Wallet 3", "label": "t_xmax = 869"},
    {"from": "Ben (B)", "to": "Wallet 3", "label": "SELECT"},
    {"from": "Wallet 3", "to": "Ben (B)", "label": "50000", "kind": "reply"},
    {"from": "Ben (B)", "to": "Wallet 3", "label": "UPDATE +100: waits"},
    {"from": "Anna (A)", "to": "Wallet 3", "label": "COMMIT"},
    {"from": "Wallet 3", "to": "Ben (B)", "label": "RR: 40001", "kind": "reply"},
    {"from": "Wallet 3", "to": "Ben (B)", "label": "RC: 48700", "kind": "reply"},
], label="Two writers of wallet 3: A stamps t_xmax, B waits, A commits, then B fails or continues")

STORY = {
    "slug": "txn-04", "lesson": "txn-04", "section": 0,
    "title": "Nobody rubs out a line: versions, snapshots and VACUUM",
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
        # ================= part 1: keep the old row
        {"part": 0, "title": "You count the wallets while the shop sells",
         "chips": ["A report over all balances", "Payments move money meanwhile", "Block the sales, or count wrong"],
         "show": FLOOR, "set": SET0,
         "beats": [
             {"say": "It is the end of the day at your shop. You add up all the wallets on the shared paper tally.",
              "mark": ["you"], "notes": [["top", "three wallets of 50000", "sand"]]},
             {"say": "But the shop still sells. Anna and Ben, the two cashiers, keep changing the same tally.",
              "voice": "But the shop still sells. Anna and Ben, the two cashiers, change the same tally all the time.",
              "mark": ["anna", "ben"], "notes": [["left", "Anna: a cashier", "sand"], ["right", "Ben: a cashier", "sand"]]},
             {"say": "In the code, the tally is a table, each line is one row, and your count is a long report.",
              "mark": ["tally"], "notes": [["top", "the tally: a table", "sand"]]},
             {"say": "With one line for each wallet, you have two bad choices. You stop each sale while you count.",
              "mark": ["you"], "notes": [["top", "choice 1: all sales wait", "danger"]]},
             {"say": "Or you read each line as you get there. Then a sale that moves money to a later line spoils your total.",
              "mark": ["tally"], "notes": [["top", "choice 2: a wrong total", "danger"]]},
         ]},
        {"part": 0, "title": "Nobody rubs out a line, so you never wait",
         "chips": ["`UPDATE` writes a new version", "The old version stays", "Readers never wait for writers"],
         "show": FLOOR, "set": SET0,
         "code": {"title": "psql, output on the test Mac", "lines": cut("box1",
             "UPDATE wallets SET balance_cents = ...",
             "  ... - 2500 WHERE id = 2;",
             "SELECT ctid, xmin, xmax, * FROM wallets;",
             " ctid  | xmin | xmax | id | balance_cents",
             " (0,1) |  857 |    0 |  1 |         50000",
             " (0,3) |  857 |    0 |  3 |         50000",
             " (0,4) |  858 |    0 |  2 |         47500")},
         "beats": [
             {"say": "So the shop makes one rule: nobody rubs out a line.",
              "mark": ["tally"], "notes": [["top", "nobody rubs out a line", "mint"]]},
             {"say": "Anna takes 2500 from wallet 2. She crosses out the old line, writes her sale number 858 on it, and adds a new line.",
              "voice": "Anna takes two thousand five hundred from wallet two. She crosses out the old line, writes her sale number, eight five eight, on it, and adds a new line.",
              "mark": ["anna"], "line": [0, 1], "set": {"tally": {"lines": UPD2}}, "move": [[A_T, "write", 0]],
              "notes": [["left", "Anna: sale 858", "sand"]]},
             {"say": "You read the old line, 50000, and you never wait for Anna.",
              "voice": "You read the old line, fifty thousand, and you never wait for Anna.",
              "mark": ["you"], "set": {"tally": {"lines": UPD2}}, "notes": [["top", "you read 50000, no wait", "mint"]]},
             {"say": "This is multi-version concurrency control, M V C C: keep several versions of each row. PostgreSQL, MySQL and Oracle all do it.",
              "voice": "This is multi-version concurrency control, M V C C: keep several versions of each row. Postgres, My S Q L and Oracle all do it.",
              "mark": ["tally"], "set": {"tally": {"lines": UPD2}}, "notes": [["top", "MVCC: many versions", "plain"]]},
             {"say": "After the update, a plain SELECT shows three rows. Wallet 2 now has the address zero four, page zero and slot four.",
              "voice": "After the update, a plain select shows three rows. Wallet two now has the address zero four, page zero and slot four.",
              "mark": ["tally"], "line": [2, 3, 4, 5, 6], "set": {"tally": {"lines": [["line", False], "crossed", "line", ["new", True], "free", "free"]}}},
         ]},
        {"part": 0, "title": "Page zero holds four tuples for three rows",
         "chips": ["`heap_page_items` of pageinspect", "Slot 2: `t_xmax` 858", "Dead tuples stay on the page"],
         "show": FLOOR, "set": {"tally": {"lines": UPD2}},
         "code": {"title": "psql, output on the test Mac", "lines": cut("box1",
             "SELECT lp, t_xmin, t_xmax, t_ctid FROM ...",
             "  heap_page_items(get_raw_page(...",
             " lp | t_xmin | t_xmax | t_ctid",
             "  1 |    857 |      0 | (0,1)",
             "  2 |    857 |    858 | (0,4)",
             "  3 |    857 |      0 | (0,3)",
             "  4 |    858 |      0 | (0,4)")},
         "beats": [
             {"say": "Now the real page. A table is a heap file of 8 KB pages, and each row version is a tuple in a slot.",
              "voice": "Now the real page. A table is a heap file of eight kilobyte pages, and each row version is a tuple in a slot.",
              "mark": ["tally"], "line": [0, 1]},
             {"say": "Each tuple has two ids. `t_xmin` names the transaction that made it, and `t_xmax` the one that replaced it.",
              "voice": "Each tuple has two ids. T X min names the transaction that made it, and T X max the one that replaced it.",
              "mark": ["tally"], "line": [2], "notes": [["top", "t_xmin made, t_xmax ended", "plain"]]},
             {"say": "Make a guess: how many tuples are on page zero? Four tuples hold three rows.",
              "mark": ["tally"], "line": [3, 4, 5, 6], "notes": [["top", "4 tuples, 3 rows", "plain"]]},
             {"say": "Slot 2 still holds the old 50000, with `t_xmax` 858. Its `t_ctid` points at slot 4, so the versions make a chain.",
              "voice": "Slot two still holds the old fifty thousand, with T X max eight five eight. Its T C T I D points at slot four, so the versions make a chain.",
              "mark": ["tally"], "line": [4, 6], "set": {"tally": {"lines": ["line", ["crossed", True], "line", "new", "free", "free"]}},
              "notes": [["top", "slot 2: t_xmax 858", "sand"]]},
             {"say": "So an update is a delete plus an insert. A transaction gets its id only at its first write: a read-only one got none.",
              "mark": ["anna"], "set": {"tally": {"lines": ["line", ["crossed", True], "line", "new", "free", "free"]}}},
         ]},
        # ================= part 2: the snapshot and its rule
        {"part": 1, "title": "Your list of open sales is the snapshot",
         "chips": ["`pg_current_snapshot()`", "`859:861:859`", "An id is not the order of the commits"],
         "show": FLOOR, "set": {"tally": {"lines": UPD2}},
         "code": {"title": "psql, terminal 2", "lines": cut("box2",
             "INSERT INTO wallets VALUES (4, 50000);",
             "BEGIN ISOLATION LEVEL REPEATABLE READ;",
             "SELECT pg_current_snapshot();",
             " pg_current_snapshot",
             " 859:861:859")},
         "beats": [
             {"say": "Why not use the clock to choose a line? Anna starts a slow sale, 859, on wallet 1, and does not commit yet.",
              "voice": "Why not use the clock to choose a line? Anna starts a slow sale, eight five nine, on wallet one, and does not commit yet.",
              "mark": ["anna"], "set": {"tally": {"lines": ["crossed", "crossed", "line", "line", "skip", "free"]}},
              "move": [[A_T, "write", 0]], "notes": [["left", "Anna: sale 859, open", "sand"]]},
             {"say": "Ben starts later with sale 860, adds wallet 4, and commits first. An id says who started first, not who finished first.",
              "voice": "Ben starts later with sale eight six zero, adds wallet four, and commits first. An id says who started first, not who finished first.",
              "mark": ["ben"], "line": [0], "set": {"tally": {"lines": SNAP}}, "move": [[B_T, "write", 0]],
              "notes": [["right", "Ben: sale 860, done", "sand"]]},
             {"say": "So before you count, you write down the list of open sales. In the code, that list is the snapshot.",
              "mark": ["you"], "line": [1, 2], "set": {"tally": {"lines": SNAP}}, "notes": [["top", "your list: the snapshot", "sand"]]},
             {"say": "Your snapshot prints 859, 861, 859. Each id below 859 is finished, and nothing from 861 up counts.",
              "voice": "Your snapshot prints eight five nine, eight six one, eight five nine. Below eight five nine, each id is finished, and nothing from eight six one up counts.",
              "mark": ["you"], "line": [3, 4], "set": {"tally": {"lines": SNAP}}, "notes": [["top", "859:861:859", "plain"]]},
             {"say": "The list after the second colon holds the open ids between the two: here 859 only.",
              "voice": "The list after the second colon holds the open ids between the two: here eight five nine only.",
              "mark": ["anna"], "line": [4], "set": {"tally": {"lines": SNAP}}},
         ]},
        {"part": 1, "title": "You read a line when its maker is finished",
         "chips": ["Creator seen, deleter not seen", "Wallet 1 reads 50000", "A later id can be visible"],
         "show": FLOOR, "set": {"tally": {"lines": SNAP}},
         "code": {"title": "psql, terminal 2", "lines": cut("box2",
             " id | balance_cents",
             "  1 |         50000",
             "  2 |         47500",
             "  3 |         50000",
             "  4 |         50000")},
         "beats": [
             {"say": "Here is the rule. You read a line if your list sees its maker, and does not see the sale that crossed it out.",
              "mark": ["you"], "notes": [["top", "maker seen, crosser not", "plain"]]},
             {"say": "The old line of wallet 1 has maker 857 and crosser 859. 859 is on your list, so you read 50000.",
              "voice": "The old line of wallet one has maker eight five seven and crosser eight five nine. Eight five nine is on your list, so you read fifty thousand.",
              "mark": ["tally"], "line": [1], "set": {"tally": {"lines": [["crossed", True], "crossed", "line", "line", "skip", "new"]}},
              "notes": [["left", "859 is open: skip it", "plain"]]},
             {"say": "Anna commits. Make a guess: does your report now read her new line?",
              "mark": ["anna"]},
             {"say": "No. Her new line stays hidden from your snapshot, so your report still reads 50000.",
              "voice": "No. Her new line stays hidden from your snapshot, so your report still reads fifty thousand.",
              "mark": ["tally"], "line": [1], "set": {"tally": {"lines": ["crossed", "crossed", "line", "line", ["skip", True], "new"]}}},
             {"say": "Wallet 4 of Ben is visible. 860 started after 859, but it is not on your list.",
              "voice": "Wallet four of Ben is visible. Eight six zero started after eight five nine, but it is not on your list.",
              "mark": ["ben"], "line": [4], "set": {"tally": {"lines": ["crossed", "crossed", "line", "line", "skip", ["new", True]]}},
              "notes": [["right", "860: not on the list", "mint"]]},
         ]},
        {"part": 1, "title": "An abort needs no undo, and the level decides",
         "chips": ["`sees` and `isVisible` in the lab", "The commit log `pg_xact`", "RC: a new list for each statement"],
         "show": FLOOR, "set": {"tally": {"lines": SNAP}},
         "code": {"title": "MvccStore.kt", "lines": cut("sol",
             "fun sees(snapshot: Snapshot, xid: Long)...",
             "  if (xid == snapshot.owner) return true",
             "  if (xid >= snapshot.xmax) return false",
             "  if (xid in snapshot.active) return false",
             "  return status(xid) == TxStatus.COMMITTED",
             "sees(snapshot, v.xmin) &&",
             "  !(v.xmax != 0L && sees(snapshot, v.xmax))")},
         "beats": [
             {"say": "In the lab, `sees` holds the rule. Your own changes count, and an id from `xmax` up or on the list does not.",
              "voice": "In the lab, the function sees holds the rule. Your own changes count, and an id from X max up, or on the list, does not.",
              "mark": ["you"], "line": [0, 1, 2, 3]},
             {"say": "The list cannot say if a finished sale committed or aborted. The commit log, `pg_xact`, keeps that status for each id.",
              "voice": "The list cannot say if a finished sale committed or aborted. The commit log, P G X act, keeps that status for each id.",
              "mark": ["tally"], "line": [4]},
             {"say": "An aborted sale leaves its lines on the page, and they fail the rule for each snapshot. So an abort needs no undo.",
              "mark": ["tally"], "line": [5, 6], "notes": [["top", "abort: no undo", "mint"]]},
             {"say": "When do you take your list? Read Committed takes a new snapshot for each statement.",
              "mark": ["you"], "notes": [["top", "RC: new list each statement", "plain"]]},
             {"say": "Repeatable Read keeps the first snapshot to the end. After its own commit, the report reads wallet 1 as 49000.",
              "voice": "Repeatable Read keeps the first snapshot to the end. After its own commit, the report reads wallet one as forty-nine thousand.",
              "mark": ["you"], "notes": [["top", "RR: one list, kept", "plain"]]},
         ]},
        # ================= part 3: two writers on one row
        {"part": 2, "title": "Anna's sale number on the line makes Ben wait",
         "chips": ["Two `UPDATE`s on wallet 3", "`t_xmax` 869 before the commit", "Ben waits on `transactionid`"],
         "show": FLOOR, "set": SET0,
         "code": {"title": "psql, output on the test Mac", "lines": cut("box3",
             "UPDATE wallets SET balance_cents =",
             "  balance_cents - 700 WHERE id = 3;",
             " lp | t_xmin | t_xmax",
             "  3 |    857 |    869",
             "UPDATE wallets SET balance_cents =",
             "  balance_cents + 100 WHERE id = 3;",
             "  -- waits")},
         "beats": [
             {"say": "Readers can ignore writers, because each reader picks a version. Can two writers ignore each other too?",
              "mark": ["anna", "ben"]},
             {"say": "Anna takes 700 from wallet 3 with sale 869. She writes 869 on the old line, and she does not commit yet.",
              "voice": "Anna takes seven hundred from wallet three with sale eight six nine. She writes eight six nine on the old line, and she does not commit yet.",
              "mark": ["anna"], "line": [0, 1], "set": {"tally": {"lines": ["line", "line", ["crossed", True], "new", "free", "free"]}},
              "move": [[A_T, "write", 0]], "notes": [["left", "Anna: sale 869, open", "sand"]]},
             {"say": "Ben wants to add 100 to wallet 3. If each one writes over the line that it read, one change is lost.",
              "voice": "Ben wants to add one hundred to wallet three. If each one writes over the line that it read, one change is lost.",
              "mark": ["ben"], "line": [4, 5], "set": {"tally": {"lines": ["line", "line", "crossed", "new", "free", "free"]}}},
             {"say": "So Ben checks the line that he replaces. He sees 869 of a sale that is still open, and he waits.",
              "voice": "So Ben checks the line that he replaces. He sees eight six nine, from a sale that is still open, and he waits.",
              "mark": ["ben"], "line": [2, 3, 6], "set": {"tally": {"lines": ["line", "line", ["crossed", True], "new", "free", "free"]}},
              "notes": [["right", "Ben waits for 869", "plain"]]},
             {"say": "In the code, `t_xmax` is the row lock. The wait shows in `pg_stat_activity` as Lock, `transactionid`, and no lock list sits in memory.",
              "voice": "In the code, T X max is the row lock. The wait shows in P G stat activity as lock, transaction I D, and no lock list sits in memory.",
              "mark": ["tally"], "set": {"tally": {"lines": ["line", "line", ["crossed", True], "new", "free", "free"]}},
              "notes": [["top", "t_xmax 869: the row lock", "sand"]]},
         ]},
        {"part": 2, "title": "Anna commits, and Ben fails or goes on",
         "chips": ["Stamp, wait, commit, decide", "Repeatable Read: 40001", "Read Committed: 48700"],
         "flat": {"svg": SEQ_WAIT},
         "beats": [
             {"say": "Here is the order, from top to bottom. Anna updates wallet 3 and stamps 869 on the old version.",
              "voice": "Here is the order, from top to bottom. Anna updates wallet three and stamps eight six nine on the old version.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Ben reads 50000. Then his update finds the stamp of an open sale, and it waits.",
              "voice": "Ben reads fifty thousand. Then his update finds the stamp of an open sale, and it waits.",
              "n": 5, "hi": ["m2", "m3", "m4"]},
             {"say": "Anna commits, and the next move of Ben depends on his level. If Anna aborts, her stamp counts for nothing.",
              "n": 6, "hi": ["m5"]},
             {"say": "At Repeatable Read, his snapshot cannot see Anna's version. So PostgreSQL aborts Ben with 40001.",
              "voice": "At Repeatable Read, his snapshot cannot see Anna's version. So Postgres aborts Ben with four zero zero zero one.",
              "n": 7, "hi": ["m6"]},
             {"say": "At Read Committed, Ben goes to Anna's new version, checks his WHERE again, and adds 100 there.",
              "voice": "At Read Committed, Ben goes to Anna's new version, checks his where again, and adds one hundred there.",
              "n": 8, "hi": ["m7"]},
             {"say": "That round returned 48700: 50000, minus two transfers of 700, plus 100. Nothing is lost.",
              "voice": "That round returned forty-eight thousand seven hundred: fifty thousand, minus two transfers of seven hundred, plus one hundred. Nothing is lost.",
              "n": 8},
         ]},
        {"part": 2, "title": "The lab store refuses the second writer at once",
         "chips": ["`checkWritable` in the lab", "`WriteConflict`, with no wait", "Write skew still passes"],
         "show": FLOOR, "set": {"tally": {"lines": ["line", "line", "crossed", "crossed", "new", "free"]}},
         "code": {"title": "MvccStore.kt", "lines": cut("sol",
             "for (v in chain) for (x in ...",
             "if (status(x) == TxStatus.ABORTED) continue",
             "if (!sees(snapshot, x)) {",
             "  throw WriteConflict(...",
             "chain.lastOrNull { isVisible(it, s) }...",
             "  ?.xmax = tx.id",
             "chain += Version(value, tx.id)")},
         "beats": [
             {"say": "On the real tally, the first sale that stamps the line gets it. The lab store is simpler.",
              "mark": ["tally"]},
             {"say": "Its `checkWritable` looks at each stamp on the chain. An aborted stamp counts for nothing.",
              "voice": "Its check writable function looks at each stamp on the chain. An aborted stamp counts for nothing.",
              "mark": ["tally"], "line": [0, 1]},
             {"say": "A stamp that the writer cannot see throws `WriteConflict` at once, with no wait.",
              "voice": "A stamp that the writer cannot see throws a write conflict at once, with no wait.",
              "mark": ["ben"], "line": [2, 3], "notes": [["right", "WriteConflict: no wait", "danger"]]},
             {"say": "Then `put` stamps the old version and appends the new one.",
              "voice": "Then put stamps the old version and appends the new one.",
              "mark": ["anna"], "line": [4, 5, 6], "move": [[A_T, "write", 0]]},
             {"say": "So versions free the readers, and writers of one line still take turns. Writers of two different lines can still break a rule together: write skew.",
              "mark": ["anna", "ben"], "notes": [["top", "write skew still passes", "danger"]]},
         ]},
        # ================= part 4: VACUUM, the horizon and freezing
        {"part": 3, "title": "Each change leaves a dead line on the paper",
         "chips": ["Two updates of 10,000 rows", "55 pages, then 163", "20000 dead tuples"],
         "show": FLOOR, "set": SETTLE,
         "code": {"title": "psql, output on the test Mac", "lines": cut("box4",
             "INSERT INTO settlements SELECT g, 1000 ...",
             "UPDATE settlements SET amount_cents =",
             "  amount_cents + 1;",
             "UPDATE settlements SET amount_cents =",
             "  amount_cents + 1;",
             " n_live_tup | n_dead_tup",
             "      10000 |      20000")},
         "beats": [
             {"say": "Nobody rubs out a line, so the paper fills up. Take a second sheet, settlements, with 10,000 rows.",
              "voice": "Nobody rubs out a line, so the paper fills up. Take a second sheet, settlements, with ten thousand rows.",
              "mark": ["tally"], "line": [0], "notes": [["top", "settlements: 10,000 rows", "sand"]]},
             {"say": "Anna and Ben change each row two times. Each change crosses out a line and writes a new one.",
              "mark": ["anna", "ben"], "line": [1, 2, 3, 4], "move": [[A_T, "write", 0], [B_T, "write", 300]]},
             {"say": "Make a guess: how much does the file grow? On the test Mac, it grew from 55 pages to 163.",
              "voice": "Make a guess: how much does the file grow? On the test Mac, it grew from fifty-five pages to one hundred sixty-three.",
              "mark": ["tally"], "notes": [["top", "55 pages, then 163", "danger"]]},
             {"say": "The table holds 10000 live rows and 20000 dead versions. Autovacuum, the background cleaner, is off for this table.",
              "voice": "The table holds ten thousand live rows and twenty thousand dead versions. Autovacuum, the background cleaner, is off for this table.",
              "mark": ["tally"], "line": [5, 6]},
         ]},
        {"part": 3, "title": "Your open report stops the cleaner",
         "chips": ["`VACUUM (VERBOSE) settlements`", "Cutoff 886, then 890", "One open transaction holds back all tables"],
         "callout": ["warn", "Rule", "Close each transaction when its work is done."],
         "show": FLOOR + ["bin"], "set": SETTLE,
         "code": {"title": "VACUUM (VERBOSE), on the test Mac", "lines": cut("box4",
             "tuples: 0 removed, 30000 remain,",
             "  20000 are dead but not yet removable",
             "removable cutoff: 886, ...",
             "-- terminal 1",
             "COMMIT;",
             "tuples: 20000 removed, 10000 remain, ...",
             "removable cutoff: 890, ...")},
         "beats": [
             {"say": "The cleaner, VACUUM, bins a dead line only when no open list can need it.",
              "voice": "The cleaner, vacuum, bins a dead line only when no open list can need it.",
              "mark": ["bin"], "notes": [["left", "VACUUM: the cleaner", "sand"]]},
             {"say": "The real rule uses one number, the horizon: the lowest `xmin` of any snapshot in use. VACUUM removes a line that was crossed out below it.",
              "voice": "The real rule uses one number, the horizon: the lowest X min of any snapshot in use. Vacuum removes a line that was crossed out below it.",
              "mark": ["bin"], "notes": [["top", "the horizon: oldest list", "plain"]]},
             {"say": "Your Repeatable Read report of the wallets is still open, and it never read settlements. Make a guess: what does VACUUM remove?",
              "voice": "Your Repeatable Read report of the wallets is still open, and it never read settlements. Make a guess: what does vacuum remove?",
              "mark": ["you"]},
             {"say": "Nothing. 20000 versions are dead but not yet removable, and the removable cutoff is 886.",
              "voice": "Nothing. Twenty thousand versions are dead but not yet removable, and the removable cutoff is eight eight six.",
              "mark": ["bin"], "line": [0, 1, 2], "notes": [["top", "20000 not removable", "danger"]]},
             {"say": "You commit your report. VACUUM runs again and removes all 20000, with a cutoff of 890.",
              "voice": "You commit your report. Vacuum runs again and removes all twenty thousand, with a cutoff of eight nine zero.",
              "mark": ["bin"], "line": [3, 4, 5, 6], "set": CLEAN, "notes": [["top", "20000 removed", "mint"]]},
         ]},
        {"part": 3, "title": "The file keeps its 163 pages after VACUUM",
         "chips": ["`vacuum` and `horizon` in the lab", "163 pages, 55 with rows", "0 of 20,000 updates HOT"],
         "show": FLOOR + ["bin"], "set": CLEAN,
         "code": {"title": "MvccStore.kt", "lines": cut("sol",
             "val h = horizon()",
             "fun dead(v: Version) = ...",
             "  status(v.xmin) == TxStatus.ABORTED ||",
             "  (v.xmax != 0L && v.xmax < h &&",
             "  status(v.xmax) == TxStatus.COMMITTED)",
             "chain.removeAll { dead(it) }",
             "fun horizon(): Long = running.values...")},
         "beats": [
             {"say": "The lab `vacuum` does the same. It removes a version of an aborted sale, or one that a committed sale crossed out below the horizon.",
              "voice": "The lab vacuum function does the same. It removes a version of an aborted sale, or one that a committed sale crossed out below the horizon.",
              "mark": ["bin"], "line": [0, 1, 2, 3, 4, 5]},
             {"say": "The horizon is the oldest `xmin` of any open transaction. So one old report holds back each table.",
              "voice": "The horizon is the oldest X min of any open transaction. So one old report holds back each table.",
              "mark": ["you"], "line": [6]},
             {"say": "But look at the sheets behind the board. VACUUM does not shrink the file: it still had 163 pages, and only 55 held rows.",
              "voice": "But look at the sheets behind the board. Vacuum does not shrink the file: it still had one hundred sixty-three pages, and only fifty-five held rows.",
              "mark": ["tally"], "notes": [["top", "still 163 pages", "danger"]]},
             {"say": "Only `VACUUM FULL` writes a new file, and it locks out each other use of the table while it works.",
              "voice": "Only vacuum full writes a new file, and it locks out each other use of the table while it works.",
              "mark": ["bin"]},
             {"say": "One more cost: 0 of the 20000 updates were HOT, a heap-only update with no new index entry. The full pages had no room.",
              "voice": "One more cost: none of the twenty thousand updates were hot, a heap-only update with no new index entry. The full pages had no room.",
              "mark": ["tally"], "notes": [["top", "0 HOT updates", "plain"]]},
         ]},
        {"part": 3, "title": "VACUUM also freezes old lines before ids wrap around",
         "chips": ["`VACUUM (FREEZE)`", "Age 1, then 0", "Autovacuum off on a busy table"],
         "show": FLOOR + ["bin"], "set": CLEAN,
         "code": {"title": "psql, output on the test Mac", "lines": cut("box4",
             "VACUUM (FREEZE) settlements;",
             "SELECT age(relfrozenxid) FROM pg_class ...",
             " t_xmin |   combined_flags",
             "    889 | {HEAP_XMIN_FROZEN}",
             "SHOW autovacuum_freeze_max_age;")},
         "beats": [
             {"say": "Sale numbers are 32 bits, so they go around in a circle. Each id has 2 billion older ids and 2 billion newer ids.",
              "voice": "Sale numbers are thirty-two bits, so they go around in a circle. Each id has two billion older ids and two billion newer ids.",
              "mark": ["tally"]},
             {"say": "So VACUUM freezes old lines: it marks them as visible to each snapshot. The age of the table went from 1 to 0.",
              "voice": "So vacuum freezes old lines: it marks them as visible to each snapshot. The age of the table went from one to zero.",
              "mark": ["bin"], "line": [0, 1], "notes": [["top", "frozen: seen by all", "mint"]]},
             {"say": "A live tuple got the flag `HEAP_XMIN_FROZEN`. Autovacuum freezes each table older than 200000000 ids.",
              "voice": "A live tuple got the frozen flag. Autovacuum freezes each table older than two hundred million ids.",
              "mark": ["tally"], "line": [2, 3, 4]},
             {"say": "The docs say that PostgreSQL warns 40 million ids before wraparound. It refuses new ids at fewer than 3 million.",
              "voice": "The docs say that Postgres warns forty million ids before wraparound. It refuses new ids at fewer than three million.",
              "mark": ["bin"], "notes": [["top", "warns at 40 million", "danger"]]},
             {"say": "So do not turn autovacuum off on a busy table. Leave it on, and tune it for each table.",
              "voice": "So do not turn autovacuum off on a busy table. Leave it on, and tune it for each table.",
              "mark": ["bin"], "notes": [["top", "keep autovacuum on", "mint"]]},
         ]},
        # ================= part 5: in the table, or in an undo log
        {"part": 4, "title": "InnoDB keeps the old value in a drawer",
         "chips": ["`DB_TRX_ID` and `DB_ROLL_PTR`", "Old values in the undo log", "The old reader pays"],
         "show": FLOOR + ["undo"], "set": SET0,
         "beats": [
             {"say": "PostgreSQL keeps each old line on the tally. An old snapshot reads it directly, and the other queries pay.",
              "voice": "Postgres keeps each old line on the tally. An old snapshot reads it directly, and the other queries pay.",
              "mark": ["tally"], "notes": [["top", "PostgreSQL: the others pay", "plain"]]},
             {"say": "MySQL with InnoDB does the opposite. Anna changes the line in place and puts the old value in a drawer.",
              "voice": "My S Q L with Inno D B does the opposite. Anna changes the line in place and puts the old value in a drawer.",
              "mark": ["undo"], "set": {"undo": {"open": 1}}, "move": [[A_T, "write", 0]],
              "notes": [["right", "old value: a drawer", "sand"]]},
             {"say": "In the code, the drawer is the undo log. Each row has two hidden fields, `DB_TRX_ID` and `DB_ROLL_PTR`.",
              "voice": "In the code, the drawer is the undo log. Each row has two hidden fields, the transaction I D and the roll pointer.",
              "mark": ["undo"], "set": {"undo": {"open": 1}}, "notes": [["right", "the drawer: the undo log", "sand"]]},
             {"say": "The roll pointer points at the old values. An old reader follows the pointers back, and builds the version that it must see.",
              "mark": ["you"], "set": {"undo": {"open": 2}}},
             {"say": "The tally stays small, and the old reader pays: the older its snapshot, the longer the chain. A job called purge empties the drawer.",
              "mark": ["undo"], "set": {"undo": {"open": 2}}, "notes": [["top", "InnoDB: the old reader pays", "plain"]]},
         ]},
        {"part": 4, "title": "One open snapshot holds back the purge",
         "chips": ["`START TRANSACTION WITH CONSISTENT SNAPSHOT`", "History list at 1001", "Oracle: `snapshot too old`"],
         "show": FLOOR + ["undo"], "set": dict(SET0, undo={"open": 3}),
         "code": {"title": "MySQL, output on the test Mac", "lines": cut("box5",
             "START TRANSACTION WITH CONSISTENT SNAPSHOT;",
             "SELECT sum(amount_cents) AS total ...",
             "10000000",
             "| trx_rseg_history_len |  1001 |",
             "| 10001000 |",
             "COMMIT;")},
         "beats": [
             {"say": "You open a snapshot in MySQL and read the total, 10000000. Then 1,000 small updates commit.",
              "voice": "You open a snapshot in My S Q L and read the total, ten million. Then one thousand small updates commit.",
              "mark": ["you"], "line": [0, 1, 2], "move": [[A_T, "write", 0], [B_T, "write", 400]]},
             {"say": "The history list length counts the changes that purge did not discard yet. Make a guess: what does it show?",
              "mark": ["undo"]},
             {"say": "It shows 1001. The new total is 10001000, and you still read 10000000.",
              "voice": "It shows one thousand and one. The new total is ten million one thousand, and you still read ten million.",
              "mark": ["undo"], "line": [3, 4], "notes": [["top", "history list: 1001", "danger"]]},
             {"say": "You commit. The count stayed at 1001 for about 10 seconds, then fell to 0.",
              "voice": "You commit. The count stayed at one thousand and one for about ten seconds, then fell to zero.",
              "mark": ["you"], "line": [5], "set": {"undo": {}}},
             {"say": "Oracle also keeps old data in undo, for a set time. A long report whose undo is gone fails with snapshot too old.",
              "mark": ["undo"], "set": {"undo": {}}, "notes": [["top", "Oracle: snapshot too old", "danger"]]},
             {"say": "In PostgreSQL, the damage stays after the transaction ends. A table that grew stays large until a rewrite.",
              "voice": "In Postgres, the damage stays after the transaction ends. A table that grew stays large until a rewrite.",
              "mark": ["tally"], "set": {"undo": {}}},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Gradle, with no Docker", "13 tests fail, then pass", "Compare `xmax < horizon()`, strictly"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text run_stub run_solution",
             "cd labs",
             "./gradlew :internals:test --tests 'sfz.txn.l04.*'",
             "kotlin.NotImplementedError: An operation is not ...",
             "13 tests completed, 13 failed",
             "labs/internals/src/main/kotlin/sfz/txn/l04/MvccStore.kt",
             "./gradlew :internals:test --tests 'sfz.txn.l04.*'",
             "MvccStoreTest > a reader's snapshot stays the same...",
             "MvccStoreTest > vacuum removes only the versions...",
             "BUILD SUCCESSFUL in 1s",
             "docker compose -f env/postgres.yml exec db psql -U sfz")}},
         "beats": [
             {"say": "Now do it on your own computer: the lab needs only Gradle. From the `labs` folder, run the tests.",
              "voice": "Now do it on your own computer: the lab needs only Gradle. From the labs folder, run the tests.",
              "line": [0, 1]},
             {"say": "At first, all 13 tests fail: each method is not written yet.",
              "voice": "At first, all thirteen tests fail: each method is not written yet.",
              "line": [2, 3]},
             {"say": "Write `sees`, `isVisible` and `get` in `MvccStore.kt`. Then `checkWritable`, `put` and `delete`, and last `vacuum`.",
              "voice": "Write sees, is visible and get, in M V C C store dot K T. Then check writable, put and delete, and last vacuum.",
              "line": [4]},
             {"say": "Run the tests again. With the reference answer, all 13 passed in about one second.",
              "voice": "Run the tests again. With the reference answer, all thirteen passed in about one second.",
              "line": [5, 6, 7, 8]},
             {"say": "For the boxes of the lesson, start PostgreSQL with Docker, and open psql in two terminals.",
              "voice": "For the boxes of the lesson, start Postgres with Docker, and open P S Q L in two terminals.",
              "line": [9]},
         ]},
        {"part": 4, "title": "Back at the shop, the tally stays small",
         "chips": ["`pg_stat_activity` by `xact_start`", "The oldest open transaction", "A session idle in a transaction"],
         "show": FLOOR + ["bin"], "set": SET0,
         "code": {"title": "psql, on your server", "lines": cut("text",
             "SELECT pid, state, xact_start",
             "FROM pg_stat_activity",
             "WHERE xact_start IS NOT NULL",
             "ORDER BY xact_start;")},
         "beats": [
             {"say": "The next evening, you count while Anna and Ben sell. Nobody waits, and your total is correct.",
              "mark": ["you"], "move": [[A_T, "write", 0], [B_T, "write", 500]], "notes": [["top", "no wait, correct total", "mint"]]},
             {"say": "You commit at once. The cleaner bins the dead lines, and the tally stays small.",
              "mark": ["bin"], "notes": [["top", "commit at once", "mint"]]},
             {"say": "In your code, look for the transaction that stays open too long. On your server, sort `pg_stat_activity` by `xact_start`.",
              "voice": "In your code, look for the transaction that stays open too long. On your server, sort P G stat activity by transaction start.",
              "mark": ["you"], "line": [0, 1, 2, 3]},
             {"say": "The first row is the oldest open transaction. A pool that leaves sessions idle in a transaction holds back VACUUM for the full database.",
              "voice": "The first row is the oldest open transaction. A pool that leaves sessions idle in a transaction holds back vacuum for the full database.",
              "mark": ["bin"], "line": [0], "notes": [["top", "which one stays open?", "sand"]]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    ok_ing = {"morning", "nothing", "thing", "string", "pending", "setting", "blocking", "something", "evening"}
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
    out = ROOT / "content/story/txn-04.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    coded = sum(1 for st in STORY["steps"] if st.get("code") or (st.get("flat") or {}).get("code"))
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {coded} with code, {words} spoken words, about {words / 150:.1f} min")
