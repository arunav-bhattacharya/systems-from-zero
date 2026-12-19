"""Lesson txn-04, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/txn04.py

The running example: the small table `wallets` of the boxes (three wallets of 50000 cents, then a fourth), in the
database `sfz` of env/postgres.yml, and the table `settlements` (10,000 rows) for VACUUM and for InnoDB purge. The
lab is the multi-version store labs/internals/src/main/kotlin/sfz/txn/l04/MvccStore.kt. Each number and each output
in the text comes from a run on the test Mac (Apple M2 Max, Docker 29.5.3, PostgreSQL 18.6, MySQL 8.4.13) or from a
source that the text names. The runs are listed in brief/retrofit/txn-04.md.
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, compare, bars, figure

lab = "labs/internals/src"
read = lambda p: (ROOT / p).read_text()
PG = "https://www.postgresql.org/docs/18/"
MY = "https://dev.mysql.com/doc/refman/8.4/en/"
PSQL = "`docker compose -f env/postgres.yml exec db psql -U sfz`"
SOLUTION = f"{lab}/solution/kotlin/sfz/txn/l04/MvccStore.kt"


def box(lang, title, src):
    """The commands of a try box: the learner types them, so they live here and not in the lab."""
    return {"lang": lang, "title": title, "src": src.strip() + "\n"}


def rule_from_solution():
    """`sees` and `isVisible` of the reference answer, read from disk."""
    src = read(SOLUTION)
    m = re.search(r"    fun sees\(.*?\n\n    /\*\* The visibility rule.*?\n(    fun isVisible.*?)\n\n", src, re.S)
    sees = re.search(r"    fun sees\(.*?\n    \}\n", src, re.S).group(0)
    return {"lang": "kotlin", "title": "MvccStore.kt (reference answer)", "src": sees + "\n" + m.group(1) + "\n",
            "file": SOLUTION}


# ------------------------------------------------------------------ part 1 (the video "mvcc" sits here)
S0 = """Change a row in PostgreSQL, and the old version stays on the page. A reader that started earlier still reads the old version, so it never waits for the writer.

Picture a report that adds up all balances while payments move money between them. With one copy of each row, you get two bad choices. The report locks the table, and each payment waits. Or the report reads each row as it gets there. Then a payment that moves money from a row that it read to a later row makes the total wrong.

Multi-version concurrency control (MVCC) is the third way: keep several versions of each row. A write makes a new version and marks the old one. A reader picks the version that was current at its own moment. PostgreSQL, MySQL with InnoDB and Oracle all do this. They keep the old versions in different places, as part 5 shows.

In PostgreSQL, a table is a heap file of 8 KB pages. Each page holds row versions, called tuples, in numbered slots. Each tuple header has two transaction ids:

- `t_xmin`: the transaction that created this version.
- `t_xmax`: the transaction that deleted or replaced it, or 0.

So an UPDATE is a delete plus an insert. It writes its id into the `t_xmax` of the old version. It writes a full new version with its id in `t_xmin`. It also points the `t_ctid` of the old version at the new one, so the versions of a row make a chain.

In the box, transaction 857 inserts three wallets of 50000 cents, and transaction 858 takes 2500 from wallet 2. On the test Mac, a plain SELECT then showed three rows, with wallet 2 at address `(0,4)`. The function `heap_page_items` of the extension pageinspect showed four tuples on page 0. Slot 2 still held the old 50000, with `t_xmax` 858 and a `t_ctid` that points at slot 4.

A transaction id is a counter, and PostgreSQL gives a transaction its id at the first write. On the test Mac, `pg_current_xact_id_if_assigned()` returned nothing in a transaction that only read.

Next action: run the box, and guess the number of tuples on page 0 before you read it."""

PAGE = [("1", "50000", "857", "0", "(0,1)", "lilac"), ("2", "50000", "857", "858", "(0,4)", "acc"),
        ("3", "50000", "857", "0", "(0,3)", "lilac"), ("4", "47500", "858", "0", "(0,4)", "mint")]


def page_rows(s, x0, w, cols, y0, phone):
    for name, x in cols:
        s.text(x, y0 - 12, name, "cap sm mute" if phone else "cap mute")
    for i, row in enumerate(PAGE):
        y = y0 + i * 46
        hue = row[5]
        s.rect(x0, y, w, 38, "card " + hue)
        for (name, x), t in zip(cols, row[:len(cols)]):
            s.text(x, y + 24, t, "lbl on-acc" if hue == "acc" else "lbl")


def page_wide():
    s = Svg(700, 240, "Page 0 of wallets after the update: four slots. Slot 2 holds the old 50000 of wallet 2, with t_xmin 857, "
                      "t_xmax 858 and t_ctid pointing at slot 4. Slot 4 holds the new 47500, with t_xmin 858.")
    page_rows(s, 80, 460, [("slot", 130), ("balance", 222), ("t_xmin", 314), ("t_xmax", 406), ("t_ctid", 490)], 34, False)
    s.line(548, 99, 600, 99, "ln")
    s.line(600, 99, 600, 191, "ln")
    s.line(600, 191, 548, 191, "ln", True)
    s.text(612, 150, "t_ctid", "cap sm mute", "start")
    s.text(310, 232, "wallet 2: old version in slot 2, new version in slot 4", "cap mute")
    return s.svg()


def page_phone():
    s = Svg(340, 244, "Page 0 of wallets after the update: four slots. Slot 2 keeps the old 50000 with t_xmax 858 and points "
                      "at slot 4, which holds the new 47500 with t_xmin 858.")
    page_rows(s, 20, 280, [("slot", 50), ("balance", 120), ("t_xmin", 195), ("t_xmax", 262)], 30, True)
    s.line(304, 95, 324, 95, "ln")
    s.line(324, 95, 324, 187, "ln")
    s.line(324, 187, 306, 187, "ln", True)
    s.text(160, 236, "the arrow is t_ctid of slot 2", "cap sm mute")
    return s.svg()


FIG0 = figure(
    "The UPDATE left the old version in slot 2 and wrote wallet 2 again in slot 4",
    "The four tuples of page 0 of `wallets`, as `heap_page_items` printed them on the test Mac.",
    page_wide(), page_phone(),
    "Run of the box on the test Mac. Your transaction ids can be different. The table has `autovacuum_enabled = off`, so no cleanup ran before the read.")

TRY0 = box("postgresql", "psql", r"""
CREATE TABLE wallets (id int PRIMARY KEY, balance_cents bigint)
  WITH (autovacuum_enabled = off);
INSERT INTO wallets VALUES (1, 50000), (2, 50000), (3, 50000);
SELECT ctid, xmin, xmax, * FROM wallets;

UPDATE wallets SET balance_cents = balance_cents - 2500 WHERE id = 2;
SELECT ctid, xmin, xmax, * FROM wallets;
SELECT lp, t_xmin, t_xmax, t_ctid FROM heap_page_items(get_raw_page('wallets', 0));
""")

# ------------------------------------------------------------------ part 2
S1 = """A reader sees a version when its snapshot sees the creator of the version, and does not see its deleter. The snapshot is a short note of which transactions count as finished.

Why not use the clock? Ids do not come in the order of the commits. In the box, transaction 859 starts first and commits last. Transaction 860 starts later and commits first. An id says who started first, not who finished first.

`SELECT pg_current_snapshot()` prints a snapshot in three parts. On the test Mac, the report got `859:861:859`:

1. The first number, 859, is the `xmin` of the snapshot: each id below it was finished.
2. The second number, 861, is the `xmax`: nothing from here up counts.
3. The list after the second colon holds the ids between the two that were still running: here 859 only.

A snapshot sees a transaction if that transaction committed, is below `xmax`, and is not on the list. A transaction always sees its own changes.

Apply the rule to wallet 1. The update of 859 left the old version with `xmin 857, xmax 859`. The snapshot sees 857, and 859 is on its list, so the old version is visible: the report read 50000. The new version, with `xmin 859`, stays hidden from this snapshot also after 859 commits. Wallet 4, inserted by 860, is visible, although 860 started after 859.

The snapshot cannot say if a finished transaction committed or aborted. The commit log `pg_xact` keeps that status for each id. On the test Mac, `pg_xact_status` said `aborted` for a transaction that ran ROLLBACK. Its versions stay on the page and fail the rule for each snapshot, so an abort needs no undo. COMMIT also leaves the rows alone: after 859 committed, slot 1 still had the same `t_xmax`.

When does a transaction take its snapshot? The isolation level decides. Read Committed, the default, takes a new snapshot for each statement. Repeatable Read takes one snapshot at the first statement and keeps it to the end.

Next action: open a second terminal, and run the box one statement at a time."""

IDS = [("857", "committed", "mint", "seen"), ("858", "committed", "mint", "seen"), ("859", "on the list", "acc", "not seen"),
       ("860", "committed", "mint", "seen"), ("861", "at xmax", "stone", "not seen")]


def snap_wide():
    s = Svg(700, 150, "The snapshot 859:861:859 over the ids 857 to 861. 857 and 858 are below xmin and committed: seen. 859 is on "
                      "the running list: not seen. 860 committed and is below xmax: seen. 861 is at xmax: not seen.")
    s.text(350, 18, "snapshot 859:861:859", "cap mute")
    x = 30
    for t, sub, hue, verdict in IDS:
        s.card(x, 34, 120, 48, t, hue, sub=sub)
        s.text(x + 60, 104, verdict, "lbl")
        x += 128
    s.line(30, 120, 274, 120, "ln-b")
    s.text(152, 138, "below xmin 859", "cap sm mute")
    s.line(286, 120, 542, 120, "ln-b")
    s.text(414, 138, "from xmin up to xmax", "cap sm mute")
    return s.svg()


def snap_phone():
    s = Svg(340, 5 * 52 + 30, "The snapshot 859:861:859: 857, 858 and 860 are seen; 859 on the running list and 861 at xmax are not.")
    s.text(170, 16, "snapshot 859:861:859", "cap mute")
    for i, (t, sub, hue, verdict) in enumerate(IDS):
        y = 28 + i * 52
        s.card(48, y, 160, 44, t, hue, sub=sub)
        s.text(224, y + 27, verdict, "lbl", "start")
    return s.svg()


FIG1 = figure(
    "The snapshot 859:861:859 sees 860, which started later, and not 859",
    "Each transaction id from 857 to 861, and what the snapshot of the report decides for it.",
    snap_wide(), snap_phone(),
    "The snapshot that the report printed in the box on the test Mac. 859 committed later, and the report still did not see it.")

TRY1 = box("postgresql", "two psql sessions", r"""
-- terminal 1: a slow transfer, left open
BEGIN;
UPDATE wallets SET balance_cents = balance_cents - 1000 WHERE id = 1;
SELECT pg_current_xact_id() AS writer;

-- terminal 2: a new wallet, then a report
INSERT INTO wallets VALUES (4, 50000);
BEGIN ISOLATION LEVEL REPEATABLE READ;
SELECT pg_current_snapshot();
SELECT id, balance_cents FROM wallets ORDER BY id;

-- terminal 1
COMMIT;

-- terminal 2
SELECT id, balance_cents FROM wallets ORDER BY id;
SELECT lp, t_xmin, t_xmax, t_ctid FROM heap_page_items(get_raw_page('wallets', 0));
COMMIT;
SELECT id, balance_cents FROM wallets ORDER BY id;
""")

# ------------------------------------------------------------------ part 3
S2 = """Two writers of one row take turns. The second writer waits until the first one ends, and then it continues or fails.

Readers can ignore writers, because each reader picks a version. Writers cannot ignore each other. Say that transfer A takes 700 from wallet 3 while refund B adds 100. If each writes a new version on top of the version that it read, one change is lost. That is the lost update of the lesson on row locks.

So a writer checks the version that it replaces. When A updates wallet 3, it writes its id into the `t_xmax` of the old version. In the box, B read slot 3 before A committed and saw `t_xmax` 869 already: the id of A. That stamp is the row lock. B finds a `t_xmax` of a running transaction, and it waits for that transaction. On the test Mac, `pg_stat_activity` showed the wait of B as `Lock`, `transactionid`.

The PostgreSQL docs say that PostgreSQL keeps no information about modified rows in memory. So no limit on the number of locked rows exists.

When A ends, the next move of B depends on how A ended, and on the level of B:

- A aborted: its `t_xmax` counts for nothing, and B updates the version that it found.
- A committed, B at Read Committed: B goes to the new version of A, checks its `WHERE` again, and applies its change there.
- A committed, B at Repeatable Read: the snapshot of B does not see the version of A, so B cannot change it. PostgreSQL aborts B with SQLSTATE 40001.

On the test Mac, the Repeatable Read round failed with `could not serialize access due to concurrent update` at the moment of A's commit. The Read Committed round waited, then returned 48700. That is 50000, minus two transfers of 700, plus 100: nothing lost.

The first transaction that stamps `t_xmax` gets the row. The lab store is simpler: it fails the second writer at once with `WriteConflict`, and it does not wait.

So MVCC frees the readers, and writers of one row still take turns. Two writers of different rows can still break a rule together: the write skew of the lesson on phantoms.

Next action: start transfer A in terminal 1, and leave it open."""

def fig2(wide):
    return sequence(
        "Sequence: transfer A updates wallet 3 and stamps t_xmax 869 on the old version. Refund B at Repeatable Read updates "
        "wallet 3 and waits for 869. A commits, and B fails with 40001.",
        [(("Transfer A", "A"), "sky"), (("wallet 3", "wallet 3"), "lilac"), (("Refund B", "B"), "sky")],
        [("call", 0, 1, ("UPDATE: minus 700", "UPDATE")), ("note", 1, "t_xmax = 869", "butter"),
         ("call", 2, 1, ("UPDATE: plus 100", "UPDATE")), ("note", 1, ("B waits for 869", "B waits"), "stone"),
         ("call", 0, 1, "COMMIT"), ("reply*", 1, 2, ("40001 at Repeatable Read", "40001"))], wide=wide)

FIG2 = figure(
    "The second writer waits for the stamp of the first, then fails at Repeatable Read",
    "The statements of the first round of the box, from the top to the bottom.",
    fig2(True), fig2(False),
    "Run of the box on the test Mac. At Read Committed, B waits in the same way, then applies its change to the new version: 48700.")

TRY2 = box("postgresql", "two psql sessions", r"""
-- terminal 1: transfer A, left open
BEGIN;
UPDATE wallets SET balance_cents = balance_cents - 700 WHERE id = 3;

-- terminal 2: refund B at REPEATABLE READ
BEGIN ISOLATION LEVEL REPEATABLE READ;
SELECT balance_cents FROM wallets WHERE id = 3;
SELECT lp, t_xmin, t_xmax FROM heap_page_items(get_raw_page('wallets', 0)) WHERE lp = 3;
UPDATE wallets SET balance_cents = balance_cents + 100 WHERE id = 3;   -- waits

-- terminal 1
COMMIT;

-- terminal 2: the UPDATE failed; end the transaction
ROLLBACK;

-- the same race at READ COMMITTED, the default, in terminal 2
-- terminal 1
BEGIN;
UPDATE wallets SET balance_cents = balance_cents - 700 WHERE id = 3;
-- terminal 2
BEGIN;
UPDATE wallets SET balance_cents = balance_cents + 100 WHERE id = 3 RETURNING balance_cents;   -- waits
-- terminal 1
COMMIT;
-- terminal 2
COMMIT;
""")

# ------------------------------------------------------------------ part 4
S3 = """VACUUM removes a dead version only when no snapshot can see it any more. One open transaction stops that cleanup, also in tables that it never read.

In the box, a table of 10,000 rows gets two updates of each row. On the test Mac, its file grew from 55 pages to 163, with 20,000 dead versions. Autovacuum, the background job that runs VACUUM, is off for this table.

A version is safe to remove when its deleter committed before each snapshot in use began. PostgreSQL keeps one number for this, the horizon: the lowest `xmin` of any snapshot or running transaction. VACUUM removes a version whose deleter committed below the horizon.

A Repeatable Read report in terminal 1 read only `wallets` and stayed open. On the test Mac, VACUUM of `settlements` then printed `20000 are dead but not yet removable`, with `removable cutoff: 886`. The cutoff is the horizon. After the report committed, the same command printed `tuples: 20000 removed` and a cutoff of 890.

VACUUM does not shrink the file. The table still had 163 pages, and only 55 of them held rows. The PostgreSQL docs say that plain VACUUM gives space back only for free pages at the end of a file. `VACUUM FULL` writes a new file, with a lock that stops each other use of the table.

The table showed one more cost: 0 of its 20,000 updates were HOT. The docs say that a HOT update needs no change of an indexed column and free space on the same page. Then it writes no new index entry. The full pages of `settlements` had no room. The five updates of `wallets` were all HOT.

VACUUM also protects the ids, which are 32 bits. The docs say that each id has 2 billion older ids and 2 billion newer ids, in a circle. VACUUM freezes old versions: it marks them as visible to each snapshot. On the test Mac, `VACUUM (FREEZE)` took the age of the table from 1 to 0, and a tuple got the flag `HEAP_XMIN_FROZEN`. Autovacuum freezes each table older than `autovacuum_freeze_max_age`, which showed 200000000. The docs say that PostgreSQL warns at 40 million ids before wraparound, and refuses new ids at fewer than 3 million.

Next action: open the report in terminal 1, and leave it open."""

FIG3 = figure(
    "With one report open, VACUUM removed none of the 20,000 dead versions",
    "Dead versions of `settlements`, and how many each VACUUM removed.",
    bars([("dead versions", 20000, "20,000", "lilac"), ("removed, report open", 0, "0", "stone"),
          ("removed, after commit", 20000, "20,000", "mint")], 20000,
         "Bars: 20,000 dead versions. VACUUM with the report open removed 0. VACUUM after the report committed removed 20,000.", 1),
    bars([("dead versions", 20000, "20,000", "lilac"), ("removed, report open", 0, "0", "stone"),
          ("removed, after commit", 20000, "20,000", "mint")], 20000,
         "Bars: 20,000 dead versions; 0 removed with the report open; 20,000 removed after its commit.", 1, wide=False),
    "`VACUUM (VERBOSE)` on the test Mac. The report read only `wallets`, a different table. The file stayed at 163 pages after the cleanup.")

TRY3 = box("postgresql", "two psql sessions", r"""
-- terminal 1: a report that stays open
BEGIN ISOLATION LEVEL REPEATABLE READ;
SELECT sum(balance_cents) FROM wallets;

-- terminal 2: make 20,000 dead versions, then vacuum
CREATE TABLE settlements (id int PRIMARY KEY, amount_cents bigint)
  WITH (autovacuum_enabled = off);
INSERT INTO settlements SELECT g, 1000 FROM generate_series(1, 10000) g;
SELECT pg_relation_size('settlements') / 8192 AS pages;
UPDATE settlements SET amount_cents = amount_cents + 1;
UPDATE settlements SET amount_cents = amount_cents + 1;
SELECT pg_relation_size('settlements') / 8192 AS pages;
SELECT pg_stat_force_next_flush();
SELECT n_live_tup, n_dead_tup FROM pg_stat_user_tables WHERE relname = 'settlements';
VACUUM (VERBOSE) settlements;

-- terminal 1
COMMIT;

-- terminal 2: vacuum again, then freeze
VACUUM (VERBOSE) settlements;
SELECT pg_relation_size('settlements') / 8192 AS pages;
SELECT count(DISTINCT (ctid::text::point)[0]) AS pages_with_rows FROM settlements;
SELECT age(relfrozenxid) FROM pg_class WHERE relname = 'settlements';
VACUUM (FREEZE) settlements;
SELECT age(relfrozenxid) FROM pg_class WHERE relname = 'settlements';
SELECT t_xmin, combined_flags
FROM heap_page_items(get_raw_page('settlements', 162)),
     LATERAL heap_tuple_infomask_flags(t_infomask, t_infomask2)
WHERE lp_flags = 1 LIMIT 1;
SHOW autovacuum_freeze_max_age;
""")

# ------------------------------------------------------------------ part 5
S4 = """PostgreSQL keeps old versions in the table. InnoDB and Oracle change the row in place and keep the old values in an undo log. The place decides who pays.

In PostgreSQL, each old version is a full copy in the heap. An old snapshot reads it directly. The other queries pay. Scans step over dead versions, an update that is not HOT adds index entries, and VACUUM visits the table and its indexes.

InnoDB, the storage engine of MySQL, does the opposite. The MySQL docs give each row two hidden fields. `DB_TRX_ID` names the last transaction that inserted or updated the row. `DB_ROLL_PTR` points at an undo record with the values from before that write. A reader with an older snapshot follows these pointers back and builds the version that it must see.

The table stays compact, and the old reader pays: the older its snapshot, the longer the chain. A job called purge discards undo records that no snapshot needs. The docs advise you to commit each transaction soon, also one that only reads, or the undo log grows.

In the box, terminal 1 holds a snapshot while 1,000 small updates commit. On the test Mac, the history list length, the count of committed changes that purge did not discard yet, went to 1001. Terminal 1 still read the old total, 10000000, while the new total was 10001000. After its commit, the count stayed at 1001 for about 10 seconds, then fell to 0.

Oracle also builds old data from undo, as its docs describe. It keeps undo for a set time. A long report that needs undo that another transaction reused fails with the error `snapshot too old`.

| | PostgreSQL | MySQL (InnoDB) | Oracle |
|---|---|---|---|
| Old versions live in | the table and its indexes | the undo log | undo |
| A long transaction | holds back VACUUM | holds back purge | can lose the undo that it needs |
| The symptom | the table and its indexes grow | the history list grows | `snapshot too old` |

In PostgreSQL, the damage lasts after the transaction ends. A table that grew stays large until a rewrite, as the 163 pages of part 4 showed. Close each transaction when its work is done.

Next action: start MySQL with step 1 of the box, and open the two terminals."""


def store(innodb):
    def draw(s, x, y):
        if innodb:
            s.card(x + 20, y + 4, 280, 44, "wallet 1: 49000", "sky", sub="the row, changed in place")
            s.card(x + 20, y + 96, 280, 44, "undo record: was 50000", "acc", sub="DB_ROLL_PTR points here")
            s.line(x + 160, y + 52, x + 160, y + 92, "ln", True)
        else:
            s.card(x + 20, y + 4, 280, 44, "slot 1: 50000", "lilac", sub="old version, t_xmax 859")
            s.card(x + 20, y + 96, 280, 44, "slot 5: 49000", "sky", sub="new version, t_xmin 859")
            s.line(x + 160, y + 52, x + 160, y + 92, "ln", True)
    return draw


L4 = ("Two versions of one update of wallet 1. In PostgreSQL, the table holds the old version in slot 1 and the new version in "
      "slot 5, joined by t_ctid. In InnoDB, the row holds the new value in place, and DB_ROLL_PTR points to an undo record "
      "that holds the old value.")
V4 = [("PostgreSQL: both in the table", store(False)), ("InnoDB: the old value in undo", store(True))]
FIG4 = figure(
    "PostgreSQL keeps the old version in the table, and InnoDB keeps it in undo",
    "One update of wallet 1, from 50000 to 49000, in the two designs. An arrow is the pointer to the other version.",
    compare(L4, 150, *V4), compare(L4, 150, *V4, wide=False),
    "The PostgreSQL side is the page of part 2 on the test Mac. The InnoDB side follows the MySQL 8.4 docs on multi-versioning.")

TRY4 = box("bash", "two terminals in the labs folder", r"""
# terminal 1, inside mysql
START TRANSACTION WITH CONSISTENT SNAPSHOT;
SELECT sum(amount_cents) AS total FROM settlements;

# terminal 2: 1,000 transactions, one UPDATE each
for i in $(seq 1 1000); do
  echo "UPDATE settlements SET amount_cents = amount_cents + 1 WHERE id = $i;"
done | docker compose -f env/mysql.yml exec -T db mysql course
docker compose -f env/mysql.yml exec db mysql course -e "
  SELECT name, count FROM information_schema.INNODB_METRICS WHERE name = 'trx_rseg_history_len';
  SELECT sum(amount_cents) AS total FROM settlements;"

# terminal 1
SELECT sum(amount_cents) AS total FROM settlements;
COMMIT;

# terminal 2, every 5 seconds for 30 seconds
docker compose -f env/mysql.yml exec db mysql course -e "
  SELECT name, count FROM information_schema.INNODB_METRICS WHERE name = 'trx_rseg_history_len';"
""")

# ------------------------------------------------------------------ quiz (the right choice is never the longest)
QUIZ = [
 {"q": "A snapshot is `900:905:902`. Wallet 9 has version A (`xmin 880, xmax 902`) and version B (`xmin 902, xmax 0`). Transaction 902 committed since then. Which version does this snapshot read?",
  "options": ["A: 902 is on its list, so it stays hidden",
              "B: the commit log now says that 902 committed",
              "Neither: A is deleted, and B is too new for it",
              "Both, until VACUUM removes version A from the page"],
  "answer": 0,
  "why": "The snapshot noted 902 as running, and that is final for this snapshot. The delete of A and the insert of B both stay hidden, whatever the commit log says later. In the box of part 2, the report kept 50000 for wallet 1 after 859 committed. A Read Committed statement that starts after the commit takes a new snapshot and reads B."},
 {"q": "A service updates a shop row and then, in the same transaction, waits for a bank that hangs for 40 minutes. Autovacuum visits the busy `payments` table, which the stuck transaction never touched. What occurs?",
  "options": ["Autovacuum cleans `payments` as usual, because the transaction never read it",
              "Autovacuum waits for a lock that the stuck transaction holds on `payments`",
              "Autovacuum aborts the stuck transaction to move the horizon",
              "Dead versions of `payments` stay until the transaction ends"],
  "answer": 3,
  "why": "The horizon is one number: the oldest running transaction or snapshot. VACUUM does not ask which tables a transaction touched. In the box of part 4, a report that read only `wallets` kept all 20,000 dead versions of `settlements`. Autovacuum aborts nobody. The setting `idle_in_transaction_session_timeout` can end a session that sits idle in a transaction."},
 {"q": "After a crash, PostgreSQL replays its write-ahead log, and a transaction that never committed has its new version on the page again. Why does no query see that version, with no undo step?",
  "options": ["Recovery deletes the version as its last step",
              "Its creator never committed, so it fails the rule",
              "Its page is older than the last checkpoint, so readers skip it",
              "Replay writes the version with its `t_xmax` already set"],
  "answer": 1,
  "from": "store-06",
  "why": "Visibility comes from the commit log, not from the bytes on the page. A transaction with no commit counts as aborted, so each version that it created fails the visibility rule, and VACUUM removes it later. On the test Mac, `pg_xact_status` said `aborted` for a transaction that ran ROLLBACK."},
 {"q": "You update all 10,000 rows of a table two times with autovacuum off, end each transaction, and run a plain `VACUUM`. What happens to the file of the table?",
  "options": ["It shrinks back to its size before the updates",
              "It keeps its size, and the space is free inside it",
              "It becomes a new file, under a lock that stops each other use",
              "It grows, because VACUUM copies the live rows to new pages"],
  "answer": 1,
  "why": "Plain VACUUM marks the space of dead versions as free for new versions. The docs say that it gives back only free pages at the end of the file. On the test Mac, the file had 163 pages before and after, and 55 of them held rows. A new file under an exclusive lock is `VACUUM FULL`."},
 {"q": "Two Repeatable Read transactions read card 1 and card 2 at 7500 each. Each checks that the total stays at 0 or more after a withdrawal of 10000. A takes it from card 1, and B from card 2. Both commit. Why did the stamp in `t_xmax` not stop it?",
  "options": ["It did: B fails at its commit",
              "Repeatable Read takes a new snapshot for each statement",
              "The two cards are on different pages of the table",
              "They wrote different rows, so no stamp clashed"],
  "answer": 3,
  "from": "txn-03",
  "why": "The `t_xmax` stamp only makes two writers of one version take turns. Each transaction read both rows and wrote one, and each decision used a row that the other changed. That is write skew, and snapshots allow it. The write-skew test of the lab passes for the same reason. Serializable catches it."},
]
for q in QUIZ:
    lens = [len(o) for o in q["options"]]
    assert lens[q["answer"]] < max(lens) or lens.count(max(lens)) > 1, q["q"][:40]

# ------------------------------------------------------------------ the record
L = {
 "id": "txn-04",
 "format": 2,
 "title": "MVCC: versions, snapshots and VACUUM",
 "minutes": 70,
 "goal": "By the end, you can read the versions of a row on a PostgreSQL page and say which one a snapshot sees. You can also say what one open transaction does to the cleanup in PostgreSQL and in MySQL.",
 "before": [
  {"id": "txn-01", "idea": "Read Committed takes a new snapshot for each statement, and Repeatable Read keeps one snapshot for the full transaction."},
  {"id": "store-06", "idea": "A transaction commits when its commit record reaches the write-ahead log on disk."}
 ],
 "warmup": {
  "q": "A Repeatable Read report reads the wallets. Then a transfer that started before the report commits a new balance for wallet 1. The report reads wallet 1 again. What does it get?",
  "options": ["The new balance, because the transfer committed",
              "The old balance, from its snapshot",
              "An error, because the row changed under it",
              "Nothing until the report commits"],
  "answer": 1,
  "why": "On the test Mac, the report read 50000 for wallet 1 before and after the transfer 859 committed. Its snapshot `859:861:859` listed 859 as running, so the new version stays hidden from it. The old version is still on the page. After the report committed, a new query read 49000."
 },
 "sections": [
  {"h": "Counting while people pay: keep the old row", "body": S0, "figure": FIG0,
   "refs": [{"title": "PostgreSQL 18: Concurrency control, introduction", "url": PG + "mvcc-intro.html", "kind": "docs"},
            {"title": "PostgreSQL 18: pageinspect", "url": PG + "pageinspect.html", "kind": "docs"}],
   "try": {"title": "See both versions of an updated row", "minutes": 4,
    "steps": ["From the `labs` folder, start PostgreSQL: `docker compose -f env/postgres.yml up -d --wait`.",
              f"Open psql: {PSQL}.",
              "Create the table, and read its rows with the hidden columns `xmin` and `xmax`.",
              "Update wallet 2. Guess the tuples of page 0, then read the page."],
    "code": TRY0,
    "expect": "```text\n ctid  | xmin | xmax | id | balance_cents\n-------+------+------+----+---------------\n (0,1) |  857 |    0 |  1 |         50000\n (0,2) |  857 |    0 |  2 |         50000\n (0,3) |  857 |    0 |  3 |         50000\n\n ctid  | xmin | xmax | id | balance_cents\n-------+------+------+----+---------------\n (0,1) |  857 |    0 |  1 |         50000\n (0,3) |  857 |    0 |  3 |         50000\n (0,4) |  858 |    0 |  2 |         47500\n\n lp | t_xmin | t_xmax | t_ctid\n----+--------+--------+--------\n  1 |    857 |      0 | (0,1)\n  2 |    857 |    858 | (0,4)\n  3 |    857 |      0 | (0,3)\n  4 |    858 |      0 | (0,4)\n```\n\n`ctid` is the address of a version: (page, slot). Four tuples hold three rows. Your ids can be different."}},
  {"h": "Which version a reader sees: the snapshot and its rule", "body": S1, "figure": FIG1,
   "refs": [{"title": "PostgreSQL 18: Transaction isolation", "url": PG + "transaction-iso.html", "kind": "docs"},
            {"title": "PostgreSQL 18: Transaction ID and snapshot functions", "url": PG + "functions-info.html", "kind": "docs"}],
   "try": {"title": "Watch a snapshot keep an old balance", "minutes": 5,
    "steps": [f"Open a second terminal in the `labs` folder, and run {PSQL} there.",
              "In terminal 1, start the transfer and leave it open.",
              "In terminal 2, insert wallet 4 and start the report. Guess the three parts of its snapshot.",
              "Commit terminal 1. In terminal 2, read again: guess wallet 1."],
    "code": TRY1,
    "expect": "Terminal 1 prints `writer` 859. Terminal 2 prints:\n\n```text\n pg_current_snapshot\n---------------------\n 859:861:859\n\n id | balance_cents\n----+---------------\n  1 |         50000\n  2 |         47500\n  3 |         50000\n  4 |         50000\n```\n\nAfter terminal 1 commits, the report returns the same four rows, while the page holds both versions of wallet 1:\n\n```text\n lp | t_xmin | t_xmax | t_ctid\n----+--------+--------+--------\n  1 |    857 |    859 | (0,5)\n  2 |    857 |    858 | (0,4)\n  3 |    857 |      0 | (0,3)\n  4 |    858 |      0 | (0,4)\n  5 |    859 |      0 | (0,5)\n  6 |    860 |      0 | (0,6)\n```\n\nAfter its own COMMIT, terminal 2 reads wallet 1 as 49000. Your ids can be different."}},
  {"h": "Two writers on one row: the second waits, then decides", "body": S2, "figure": FIG2,
   "refs": [{"title": "PostgreSQL 18: Explicit locking", "url": PG + "explicit-locking.html", "kind": "docs"}],
   "try": {"title": "Make a second writer wait, then fail", "minutes": 5,
    "steps": ["In terminal 1, start transfer A on wallet 3, and leave it open.",
              "In terminal 2, start refund B at Repeatable Read, read slot 3, then update. Guess if it returns.",
              "Commit terminal 1, and watch terminal 2. Roll terminal 2 back.",
              "Run the race again with Read Committed in terminal 2. Guess the balance that it returns."],
    "code": TRY2,
    "expect": "The refund reads 50000, and slot 3 already carries the id of A in `t_xmax`, before A commits:\n\n```text\n lp | t_xmin | t_xmax\n----+--------+--------\n  3 |    857 |    869\n```\n\nThe Repeatable Read UPDATE waits. When terminal 1 commits, it fails:\n\n```text\nERROR:  could not serialize access due to concurrent update\n```\n\nIn the Read Committed round, the UPDATE also waits, then works on top of the new version of A:\n\n```text\n balance_cents\n---------------\n         48700\n```\n\nYour ids can be different."}},
  {"h": "Throwing old versions away: VACUUM, the horizon and freezing", "body": S3, "figure": FIG3,
   "refs": [{"title": "PostgreSQL 18: Routine vacuuming", "url": PG + "routine-vacuuming.html", "kind": "docs"},
            {"title": "PostgreSQL 18: Heap-only tuples (HOT)", "url": PG + "storage-hot.html", "kind": "docs"}],
   "try": {"title": "Hold VACUUM back with one open report", "minutes": 6,
    "steps": ["In terminal 1, open a Repeatable Read report and run its query. Leave it open.",
              "In terminal 2, create `settlements`, update each row two times, and run `VACUUM (VERBOSE)`. Guess what it removes.",
              "Commit terminal 1, and vacuum again.",
              "Compare `age(relfrozenxid)` before and after `VACUUM (FREEZE)`."],
    "code": TRY3,
    "expect": "The table grows from 55 pages to 163:\n\n```text\n n_live_tup | n_dead_tup\n------------+------------\n      10000 |      20000\n```\n\nThe first VACUUM, with the report open, removes nothing:\n\n```text\ntuples: 0 removed, 30000 remain, 20000 are dead but not yet removable\nremovable cutoff: 886, which was 4 XIDs old when operation ended\n```\n\nAfter the report commits:\n\n```text\ntuples: 20000 removed, 10000 remain, 0 are dead but not yet removable\nremovable cutoff: 890, which was 0 XIDs old when operation ended\nvisibility map: 163 pages set all-visible, 108 pages set all-frozen (0 were all-visible)\n```\n\nThe file still has 163 pages, and `pages_with_rows` is 55. `age(relfrozenxid)` goes from 1 to 0, and a live tuple gets the flag:\n\n```text\n t_xmin |   combined_flags\n--------+--------------------\n    889 | {HEAP_XMIN_FROZEN}\n```\n\n`SHOW autovacuum_freeze_max_age` prints 200000000. Your ids can be different. At the end, drop the two tables with `DROP TABLE wallets, settlements;`."}},
  {"h": "Where the old versions live: in the table, or in an undo log", "body": S4, "figure": FIG4,
   "refs": [{"title": "MySQL 8.4: InnoDB multi-versioning", "url": MY + "innodb-multi-versioning.html", "kind": "docs"},
            {"title": "Oracle Database 19c: Data concurrency and consistency", "url": "https://docs.oracle.com/en/database/oracle/oracle-database/19/cncpt/data-concurrency-and-consistency.html", "kind": "docs"}],
   "try": {"title": "Hold back InnoDB purge with one open snapshot", "minutes": 5,
    "steps": ["From the `labs` folder, start MySQL 8.4: `docker compose -f env/mysql.yml up -d --wait`.",
              "In terminal 1, run `docker compose -f env/mysql.yml exec db mysql course`. Open the snapshot, and read the total.",
              "In terminal 2, run the 1,000 updates and the two reads. Guess the history list length.",
              "Read the total in terminal 1, commit, and watch the count. Then stop MySQL: `docker compose -f env/mysql.yml down -v`."],
    "code": TRY4,
    "expect": "Terminal 1 first reads `10000000`. After the updates, terminal 2 shows:\n\n```text\n+----------------------+-------+\n| name                 | count |\n+----------------------+-------+\n| trx_rseg_history_len |  1001 |\n+----------------------+-------+\n+----------+\n| total    |\n+----------+\n| 10001000 |\n+----------+\n```\n\nTerminal 1 still reads `10000000`. On the test Mac, after its commit, the count read 1001, 1001 and 1002 over 10 seconds, then 0 from 15 seconds on. Your times can be different."}}
 ],
 "analogy": "Picture the paper tally that two cashiers share, with one rule: nobody rubs out a line. To change a total, a cashier crosses out the old line, writes her sale number next to it, and writes the new total below. An auditor starts with a list of the sales that are still open, and skips each line that such a sale wrote or crossed out. So the auditor counts while the cashiers sell.\n\nThe picture breaks when the paper fills up, because nobody throws a page away. The database needs VACUUM to remove the lines that no auditor can need.",
 "in_your_world": "You meet MVCC each time a report runs next to live traffic, and each time a table grows with no new rows. Run `SELECT pid, state, xact_start FROM pg_stat_activity WHERE xact_start IS NOT NULL ORDER BY xact_start;` on a PostgreSQL server that you can reach. The first row is the oldest open transaction. A connection pool that leaves sessions idle in a transaction holds back VACUUM for the full database.",
 "mistake": "The usual mistake is to treat VACUUM as a chore about disk space, and to turn autovacuum off on a busy table. Dead versions then pile up, scans read through them, and the file grows. Later, autovacuum runs anyway to freeze the table, because the docs say that it runs even when it is off. Leave autovacuum on, and tune it for each table. The default `autovacuum_vacuum_scale_factor` is 0.2, a fifth of the table.",
 "compare": {
  "title": "One update of wallet 1 in PostgreSQL and in InnoDB",
  "head": ["", "PostgreSQL", "MySQL (InnoDB)"],
  "rows": [["The old version", "a full copy in the table", "the changed columns in the undo log"],
           ["An old snapshot", "reads the old copy directly", "builds the old values from undo"],
           ["A new index entry", "if the update is not HOT", "if an indexed column changes"],
           ["The cleanup", "VACUUM, of the table and its indexes", "purge, of the undo log"]],
  "note": "Both designs keep old versions for old snapshots. PostgreSQL makes each query step over dead copies until VACUUM runs. InnoDB keeps the table compact, and a reader with an old snapshot pays to rebuild the versions. The InnoDB column follows the MySQL 8.4 docs on multi-versioning."
 },
 "worked": {
  "title": "Work out what three snapshots see",
  "steps": [
   {"say": "Wallet 7 has three versions. The commit log says that 850 and 860 committed and 875 aborted. Three readers took their snapshots at different moments. For each reader, ask the two questions of the rule: does it see the creator, and does it see the deleter?", "lang": "text",
    "code": "slot 1  500.00  xmin 850  xmax 860\nslot 2  250.00  xmin 860  xmax 875\nslot 3  100.00  xmin 875  xmax 0\n\nS1 = 860:861:860     taken while 860 ran\nS2 = 875:876:875     taken while 875 ran\nS3 = 880:880:        taken after 875 aborted"},
   {"say": "S1 sees 850, and 860 is on its list. So slot 1 is visible, and S1 reads 500.00. It does not see the creators of slots 2 and 3.", "lang": "text",
    "code": "slot 1: creator 850 seen, deleter 860 on the list   -> visible\nslot 2: creator 860 on the list                      -> hidden\nslot 3: creator 875 at or above xmax 861             -> hidden"},
   {"say": "S2 sees 860, so slot 1 is deleted for it. Slot 2 has a seen creator, and its deleter 875 is on the list. S2 reads 250.00.", "lang": "text",
    "code": "slot 1: deleter 860 seen                             -> hidden\nslot 2: creator 860 seen, deleter 875 on the list    -> visible\nslot 3: creator 875 on the list                      -> hidden"},
   {"say": "S3: 875 aborted, so S3 sees it neither as a creator nor as a deleter. Slot 2 is visible again, and S3 reads 250.00. No undo ran: the commit log alone decides.", "lang": "text",
    "code": "slot 2: deleter 875 aborted, so no deleter           -> visible\nslot 3: creator 875 aborted                          -> hidden"},
   {"say": "VACUUM runs while S1 is still open. The horizon is the `xmin` of S1, 860. A deleter that committed at the horizon is not below it, so slot 1 stays. Slot 3 can go at once: its creator aborted.", "lang": "text",
    "code": "horizon = 860\nslot 1: deleter 860 committed, but 860 is not below 860   -> keep\nslot 2: deleter 875 aborted                               -> live, keep\nslot 3: creator 875 aborted                               -> remove"}
  ]
 },
 "lab": {
  "title": "Build a multi-version store with snapshots and VACUUM",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/txn/l04/MvccStore.kt"],
  "run": "./gradlew :internals:test --tests 'sfz.txn.l04.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 13 tests failed.",
   "Read the class comment of `MvccStore.kt` and the code below the line \"provided\".",
   "Write `sees`, `isVisible` and `get`. Run the tests: the tests about snapshots, own writes and aborts pass.",
   "Write `checkWritable`, `put` and `delete`. Read the write-skew test: it passes because your store allows the anomaly.",
   "Write `vacuum`, and run the tests until all 13 pass."
  ],
  "hints": [
   "In `sees`, check `xid >= snapshot.xmax` and `xid in snapshot.active` before you ask the commit log. A transaction that committed after the snapshot must stay hidden.",
   "In `get`, `put` and `delete`, get the snapshot with `statementSnapshot(tx)`, not `tx.snapshot`. That one call is the difference between Read Committed and Repeatable Read.",
   "In `vacuum`, compare `xmax < horizon()`, strictly. A version with `xmax` equal to the horizon was deleted by a transaction that ran when the oldest snapshot began."
  ],
  "done_when": "All 13 tests in `MvccStoreTest` pass."
 },
 "drill": {
  "title": "Write the visibility rule from memory",
  "minutes": 4,
  "prompt": "Close the lab. Write `sees(snapshot, xid)` and `isVisible(version, snapshot)` for a snapshot of `(owner, xmin, xmax, active)` and a version of `(xmin, xmax)`. Use `status(xid)` from the commit log. Then compare with the reference answer.",
  "answer": rule_from_solution()
 },
 "recap": [
  "In PostgreSQL, an UPDATE writes a full new version and stamps the `t_xmax` of the old one, so a reader never waits for a writer.",
  "A snapshot is `xmin:xmax:list`, and a version is visible when the snapshot sees its creator and does not see its deleter.",
  "Two writers of one row take turns: the second waits for the stamp of the first, and at Repeatable Read it fails with 40001.",
  "VACUUM removes only versions whose deleter committed below the horizon, so one open transaction holds back each table, and the file does not shrink.",
  "InnoDB and Oracle keep old values in undo, so a long transaction grows the undo log, or loses the undo that it needs."
 ],
 "quiz": QUIZ,
 "terms": [
  {"term": "MVCC", "plain": "Multi-version concurrency control: keep old versions of each row, so a reader sees one moment and no writer waits for it."},
  {"term": "Tuple", "plain": "One stored version of a row on a PostgreSQL page, with `t_xmin` and `t_xmax` in its header."},
  {"term": "Snapshot", "plain": "A note of which transactions count as finished for a reader: an `xmin`, an `xmax` and the list of running ids."},
  {"term": "Commit log (pg_xact)", "plain": "The status of each transaction id: in progress, committed or aborted."},
  {"term": "Horizon", "plain": "The oldest snapshot `xmin` or running id. VACUUM removes a version only if its deleter committed below it."},
  {"term": "Freezing", "plain": "Marking an old version as visible to each snapshot, so that its id is never compared again."},
  {"term": "Undo log", "plain": "Where InnoDB and Oracle keep the old values of changed rows, for rollback and for old snapshots."}
 ],
 "explain_back": {
  "prompt": "A friend says: \"PostgreSQL keeps old versions of rows, so it never locks rows. Two refunds of one payment cannot block each other.\" Explain what occurs.",
  "answer": "Old versions free the readers: each reader picks the version that its snapshot sees, so no reader waits for a writer. Writers still lock. An UPDATE writes its transaction id into the `t_xmax` of the old version, and that stamp is the row lock. A second refund that reaches the same version finds the id of a running transaction there, and waits for it. If the first refund commits, the second one at Read Committed applies its change to the new version. At Repeatable Read, it fails with 40001 and must run again. So the two refunds do block each other, and that is what stops a lost update."
 },
 "deeper": {
  "minutes": 8,
  "body": "Vacuum has four jobs. The PostgreSQL docs on routine vacuuming list them. VACUUM frees the space of dead versions, updates planner statistics and the visibility map, and protects against wraparound. This lesson showed the first job and the last job.\n\nThe visibility map helps index-only scans. The box of part 4 showed `163 pages set all-visible`. A page with that bit lets a query answer from the index alone, without a read of the page.\n\nHOT updates also clean up while you read. The docs say that the versions between the oldest and the newest of a HOT chain can go during normal work, also during a SELECT. Free space on each page, with a lower `fillfactor`, makes HOT updates more likely.\n\nFind the session that holds the horizon: `SELECT pid, state, backend_xmin FROM pg_stat_activity ORDER BY age(backend_xmin) DESC NULLS LAST;`. A prepared transaction in `pg_prepared_xacts` also holds it, after a restart too. The lesson on two-phase commit makes one on purpose."
 },
 "sources": [
  {"title": "PostgreSQL 18: Routine vacuuming", "url": PG + "routine-vacuuming.html"},
  {"title": "PostgreSQL 18: Heap-only tuples (HOT)", "url": PG + "storage-hot.html"},
  {"title": "PostgreSQL 18: Explicit locking", "url": PG + "explicit-locking.html"},
  {"title": "MySQL 8.4: InnoDB multi-versioning", "url": MY + "innodb-multi-versioning.html"},
  {"title": "Oracle Database 19c: Data concurrency and consistency", "url": "https://docs.oracle.com/en/database/oracle/oracle-database/19/cncpt/data-concurrency-and-consistency.html"}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/txn04_stage.py)
from txn04_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/txn-04.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
