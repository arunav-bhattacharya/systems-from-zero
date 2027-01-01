"""Lesson repl-04, the page of the film "The copy deleted them too" (brief/FILM.md). Run: python3 brief/gen/repl04.py

The running example is the one of the film: the bank accounts of 40,000 shops at Fernpay. The lab is a model in Kotlin (labs/sql, package sfz.repl.l04).
Each output is from a run with PostgreSQL 18.7 in Docker on a Mac (Apple M2 Max), 1 January 2027 (brief/runs/repl-04: film.log, promote.log, speed.log,
size.log), or from arithmetic, or from a source that the text names. EXPECT comes from the log of the boxes (brief/runs/repl-04/boxes.log).
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
import repl04_figs as F
from repl04_parts import ANALOGY, sections
from repl04_stage import STAGE

LAB = "labs/sql/src"
PG = "https://www.postgresql.org/docs/18/"
PATRONI = "https://patroni.github.io/latest/dynamic_configuration.html"
RDS = "https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/"
RUNS = ROOT / "brief/runs/repl-04"


def sh(src):
    return {"lang": "bash", "title": "terminal", "src": src.strip() + "\n"}


# the same code as in the solution of the lab (Streaming.kt, Standby.replay), in short lines for a phone
DRILL = """fun replay(upTo: Long = flushLsn) {
  val limit = minOf(upTo, flushLsn)
  for (record in wal) {
    if (record.end <= replayLsn) continue
    if (record.end > limit) break
    applyRecord(record, data)
    replayLsn = record.end
  }
}
"""


TRIES = {
 "start": {"title": "Delete all rows, and look at the copy", "minutes": 4,
  "steps": ["Open a terminal in the `labs` folder. Docker must be on. Keep this terminal for all boxes, and use these commands only here, and never in a real database.",
            "`up -d --wait` starts a main database and a copy in the background, and waits until both are ready. The containers have the names `primary` and `standby`.",
            "`db` is a short name for a long command. `main` and `copy` open the console `psql` in one of them, and `-c` runs one command.",
            "`fresh` deletes the three tables of Fernpay in this lab, and makes them new. Guess both counts after the `DELETE`."],
  "code": sh(r"""
db() {
  docker compose -f env/postgres-ha.yml "$@"
}
on() (
  [ -t 0 ] && exec < /dev/null
  db exec -T "$@"
)
main() { on primary psql -U sfz "$@"; }
copy() { on standby psql -U sfz "$@"; }
fresh() {
  db up -d --wait
  main -q <<'SQL'
SET client_min_messages = warning;
DROP TABLE IF EXISTS
  payments, bank_accounts, shops;
CREATE TABLE shops (
  id int PRIMARY KEY, name text NOT NULL);
CREATE TABLE bank_accounts (
  shop_id int PRIMARY KEY REFERENCES shops,
  account text NOT NULL);
CREATE TABLE payments (
  id bigint GENERATED ALWAYS AS IDENTITY
    PRIMARY KEY,
  shop_id int NOT NULL REFERENCES shops,
  amount int NOT NULL,
  at timestamptz NOT NULL DEFAULT now());
INSERT INTO shops SELECT g, 'Shop ' || g
  FROM generate_series(1, 40000) g;
INSERT INTO bank_accounts
  SELECT g, 'DE' || 5500000000 + g
  FROM generate_series(1, 40000) g;
SQL
}
ACCOUNTS="SELECT count(*) AS accounts
  FROM bank_accounts"
fresh
main -c "$ACCOUNTS"
main -c "DELETE FROM bank_accounts;"
main -c "$ACCOUNTS"
copy -c "$ACCOUNTS"
""")},
 "build": {"title": "Find the two marks of a copy", "minutes": 3,
  "steps": ["`fresh` makes the tables again, with all accounts.", "The copy was built with `pg_basebackup -R` when it started. The box shows the empty file and the address. `$PGDATA` is the folder with the files of the database.",
            "Then a flower shop goes into the main database. Guess what the copy says to the `DELETE`."],
  "code": sh(r"""
fresh
on standby bash -c 'ls -l $PGDATA/standby.signal
  grep -o "host=[a-z]*" \
    $PGDATA/postgresql.auto.conf'
main -c "SELECT application_name, state, sync_state
  FROM pg_stat_replication"
main -c "INSERT INTO shops
  VALUES (40001, 'Flower shop')"
copy -c "SELECT * FROM shops WHERE id = 40001"
copy -c "DELETE FROM shops WHERE id = 40001"
""")},
 "saved": {"title": "Time the word saved, and lose some payments", "minutes": 5,
  "steps": ["`level` sets what a `COMMIT` waits for. With the name `standby1`, the main database waits for the copy.",
            "`pgbench` is a test program of PostgreSQL. `-n` leaves its own tables alone, `-f` names the file with the command, and `-t 2000` runs it 2,000 times.",
            "Then `saved` comes from the memory only. One program pays, and `kill` stops the main database after two seconds.",
            "The box compares the last payment that got the word saved with the last one in the table. Guess if both are equal."],
  "code": sh(r"""
level() {
  main -q -c "ALTER SYSTEM SET
      synchronous_standby_names = '$1'" \
    -c "ALTER SYSTEM SET synchronous_commit = '$2'" \
    -c "SELECT pg_reload_conf()" > /dev/null
  sleep 1
}
PAY="INSERT INTO payments (shop_id, amount)
  VALUES (7, 50)"
echo $PAY ";" | on primary tee /tmp/pay.sql > /dev/null
one() {
  on primary pgbench -n -f /tmp/pay.sql -t 2000 \
    -U sfz sfz 2> /dev/null | grep average
}
level '' off;            one
level '' on;             one
level standby1 on;       one
level '' off
SAID=$(mktemp)
yes "$PAY RETURNING id;" | head -n 90000 |
  main -q -At > $SAID 2> /dev/null &
sleep 2
db kill primary
wait
db up -d --wait primary
echo "said:  $(tail -n 1 $SAID)"
echo "table: $(main -At -c \
  'SELECT max(id) FROM payments')"
level '' on
""")},
 "take": {"title": "Take over, and make two main databases", "minutes": 4,
  "steps": ["`kill` stops the main database without a goodbye. `pg_promote()` turns the copy into a main database.", "Then the old one starts again, and both take a payment.",
            "`-At` prints only the values. Guess the numbers of the two payments.", "Never let this happen in a live service: there, lock the old computer out before you run `pg_promote()`.",
            "The last line, `down -v`, stops both databases of this lab and deletes them with all their data."],
  "code": sh(r"""
LAST="SELECT id, shop_id, amount FROM payments
  ORDER BY id DESC LIMIT 2"
main -q -c "INSERT INTO payments (shop_id, amount)
  VALUES (12, 30)"
sleep 1
db kill primary
copy -c '\timing on' -c "SELECT pg_promote()" \
  -c "INSERT INTO payments (shop_id, amount)
      VALUES (41, 20)"
db start primary; sleep 3
main -c "INSERT INTO payments (shop_id, amount)
  VALUES (88, 60)"
echo "old main database"; main -At -c "$LAST"
echo "new main database"; copy -At -c "$LAST"
db down -v
""")},
 "backup": {"title": "Make a backup, a mistake, and find its second", "minutes": 5,
  "steps": ["The last box deleted both databases, so `fresh` builds new ones. Then `pg_basebackup` makes the backup. In this lab, the folder `/archive` is the store.",
            "Shop 12 changes its account. `pg_switch_wal()` closes the piece of the log, so that it goes into the store at once.", "After the mistake, two more payments come. The restore of the next part needs them: it must see a `COMMIT` after the chosen second.",
            "`pg_waldump` prints the entries of the stored log. `uniq -c` counts the deletes of each transaction. Guess the largest count.",
            "A second run stops, because `/archive/base` is not empty. Then run `db --profile pitr down -v` first. It deletes all databases of this lab, the backup and the stored log."],
  "code": sh(r"""
fresh
on -u postgres primary pg_basebackup -U sfz \
  -D /archive/base -c fast
main -q -c "UPDATE bank_accounts
  SET account = 'DE9900000012' WHERE shop_id = 12"
main -q -c "SELECT pg_switch_wal()" > /dev/null
main -q -c "$PAY"; sleep 3
main -c "DELETE FROM bank_accounts;"
sleep 3; main -q -c "$PAY" -c "$PAY"
main -q -c "SELECT pg_switch_wal()" > /dev/null
sleep 2
on -u postgres primary bash -c '
  cd /archive; ls | grep -E "^0.{23}$"
  for f in $(ls | grep -E "^0.{23}$"); do
    pg_waldump $f
  done > /tmp/log.txt 2> /dev/null
  grep "desc: DELETE" /tmp/log.txt |
    grep -o "tx: *[0-9]*" | sort | uniq -c |
    sort -rn | head -n 1 | tee /tmp/tx.txt'
WHEN=$(on primary bash -c '
  TX=$(grep -o "[0-9]*$" /tmp/tx.txt)
  grep "tx: *$TX,.*COMMIT" /tmp/log.txt |
    grep -o "20.*UTC"')
GOOD=$(main -At -c "SELECT timestamptz '$WHEN'
  - interval '1 second'")
echo "mistake: $WHEN"
echo "good:    $GOOD"
""")},
 "restore": {"title": "Stop before the mistake, and bring the rows back", "minutes": 5,
  "steps": ["`back_to` starts a third database with the files of the backup and the stored log, up to one second. With another second, it deletes its own files and begins again. It never touches the main database.",
            "The first `INSERT` is for the two shops that type their account again before the repair.",
            "First comes a second that is too late, and then the good one. Guess both counts.", "`COPY ... TO STDOUT` writes the rows into a file. On the main database, they go into the extra table `back`, and then only the lost ones go into `bank_accounts`. `DROP TABLE back` deletes the extra table at the end.", "`ON CONFLICT (shop_id) DO NOTHING` leaves each row alone that is already there."],
  "code": sh(r"""
back_to() {
  TARGET_TIME="$1" db --profile pitr \
    up -d --wait restore
}
restored() { on restore psql -U sfz "$@"; }
main -q -c "INSERT INTO bank_accounts
  VALUES (300, 'DE5500000300'), (301, 'DE5500000301')"
LATE=$(main -At -c "SELECT timestamptz '$WHEN'
  + interval '1 second'")
back_to "$LATE"
restored -c "$ACCOUNTS"
back_to "$GOOD"
restored -c "$ACCOUNTS"
restored -c "SELECT * FROM bank_accounts
  WHERE shop_id = 12"
ROWS=$(mktemp)
restored -c "COPY bank_accounts TO STDOUT" > $ROWS
main -q -c "CREATE TABLE back (LIKE bank_accounts)"
main -c "COPY back FROM STDIN" < $ROWS
main -c "INSERT INTO bank_accounts
  SELECT * FROM back
  ON CONFLICT (shop_id) DO NOTHING"
main -q -c "DROP TABLE back"
main -c "$ACCOUNTS"
copy -c "$ACCOUNTS"
""")},
 "hole": {"title": "Make a hole in the stored log", "minutes": 4,
  "steps": ["The box hides one piece of the stored log under another name.", "`pg_verifybackup` checks each file of the backup against its list. Guess if it finds the hole.", "Then the restore runs, and the last lines of its messages show the end. An error is right here.", "After that, the piece comes back, and the restore runs again."],
  "code": sh(r"""
PIECE=$(on primary bash -c 'ls /archive |
  grep -E "^0.{23}$" | tail -n 2 | head -n 1')
on primary mv /archive/$PIECE /archive/hidden
on -u postgres primary pg_verifybackup /archive/base
back_to "$LATE" > /dev/null 2>&1
db --profile pitr logs restore 2>&1 |
  grep -o "FATAL: .*" | tail -n 1
on primary mv /archive/hidden /archive/$PIECE
back_to "$LATE"
restored -c "SELECT count(*) AS payments,
  now() - max(at) AS newest FROM payments"
main -c "SELECT failed_count,
    now() - last_archived_time AS last_piece
  FROM pg_stat_archiver"
""")},
 "begin": {"title": "Three guards before the next DELETE", "minutes": 4,
  "steps": ["First the good way by hand: `BEGIN`, look at the number, `ROLLBACK`.", "Then a login that can only read. `-U mia` opens the console as Mia.", "Then the script with a count. It gets the condition as its value. Guess what happens with an empty one.", "The last line stops all databases of this lab and deletes their data, also the backup."],
  "code": sh(r"""
main <<'SQL'
BEGIN;
DELETE FROM bank_accounts;
ROLLBACK;
CREATE ROLE mia LOGIN;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO mia;
SQL
on primary psql -U mia -d sfz \
  -c "DELETE FROM bank_accounts;"
delete_one() {
  main -q <<SQL
DO \$\$
DECLARE n bigint;
BEGIN
  DELETE FROM bank_accounts $1;
  GET DIAGNOSTICS n = ROW_COUNT;
  IF n <> 1 THEN
    RAISE EXCEPTION 'stopped: % rows', n;
  END IF;
  RAISE NOTICE 'deleted: % row', n;
END \$\$;
SQL
}
delete_one ""
delete_one "WHERE shop_id = 7"
main -c "$ACCOUNTS"
main -c "DELETE FROM shops;"
db --profile pitr down -v
""")},
}
AFTER = {
 "start": "The database gives no error. The copy got the same change from the log, before your question.",
 "build": "`standby.signal` is empty: only its name counts. `host=primary` is the address. `async` means: the main database does not wait for this copy.",
 "saved": "The three times are for `off`, for the disk of the main database, and for the disk of the copy. Both databases are on your computer, so the last wait is short. Then the database starts again, and the last payments with the word saved are not in the table. Your numbers are different. Your terminal can also print a line with `[1]`: this is the program in the background.",
 "take": "`pg_promote()` needs about a tenth of a second. Then both databases give out the same number for two different payments. PostgreSQL jumps over some numbers, because it takes them in groups.",
 "backup": "One transaction has 40,000 deletes. Its `COMMIT` has the time of the mistake, and the good second is one second earlier. Your times are different.",
 "restore": "One second after the mistake, the count is 0. One second before it, all accounts are there, and shop 12 has its new one. The rows of the shops 300 and 301 were there already, so 39,998 rows go back. The copy gets them through the log.",
 "hole": "The files of the backup are all right, so `pg_verifybackup` finds nothing. The restore stops at the hole. `failed_count` is 0 too: the main database stored this piece without an error, and it does not know that somebody took it away later.",
 "begin": "The script stops at 40,000 rows, and nothing is deleted. With the condition, it deletes one row. The table of the shops defends itself with its foreign keys.",
}
if (RUNS / "boxes.log").exists():      # the real output of each box, in the order of the page
    boxes = re.split(r"== box \d+\n", (RUNS / "boxes.log").read_text())[1:]
    for (k, t), out in zip(TRIES.items(), boxes): t["expect"] = "```text\n" + out.strip("\n") + "\n```\n\n" + AFTER[k]
else:
    for k, t in TRIES.items(): t["expect"] = AFTER[k]

D = lambda t, u: {"title": t, "url": u, "kind": "docs"}
REFS = {
 "repl": [D("PostgreSQL 18: Log-shipping standby servers", PG + "warm-standby.html")],
 "base": [D("PostgreSQL 18: pg_basebackup", PG + "app-pgbasebackup.html")],
 "sync": [D("PostgreSQL 18: synchronous_commit", PG + "runtime-config-wal.html#GUC-SYNCHRONOUS-COMMIT"), D("PostgreSQL 18: Synchronous replication", PG + "warm-standby.html#SYNCHRONOUS-REPLICATION")],
 "fail": [D("PostgreSQL 18: Failover", PG + "warm-standby-failover.html"), D("PostgreSQL 18: pg_rewind", PG + "app-pgrewind.html"), D("Patroni: Dynamic configuration settings", PATRONI)],
 "arch": [D("PostgreSQL 18: Continuous archiving and point-in-time recovery", PG + "continuous-archiving.html"), D("PostgreSQL 18: pg_waldump", PG + "pgwaldump.html")],
 "pitr": [D("PostgreSQL 18: Recovery target settings", PG + "runtime-config-wal.html#RUNTIME-CONFIG-WAL-RECOVERY-TARGET")],
 "test": [D("PostgreSQL 18: pg_verifybackup", PG + "app-pgverifybackup.html"), D("PostgreSQL 18: recovery_min_apply_delay", PG + "runtime-config-replication.html#GUC-RECOVERY-MIN-APPLY-DELAY")],
 "guard": [D("PostgreSQL 18: Privileges", PG + "ddl-priv.html"), D("Amazon RDS: Restoring a DB instance to a specified time", RDS + "USER_PIT.html")],
}
FIGS = {"same": F.SAME, "build": F.BUILD, "places": F.PLACES, "two": F.TWO, "store": F.STORE, "stop": F.STOP, "time": F.TIME}

L = {
 "id": "repl-04",
 "format": 2,
 "title": "PostgreSQL replication, backups and failover",
 "film": "repl-04",
 "terminal": {"dir": "labs"},
 "minutes": 85,
 "lead": "Mia runs DELETE with no WHERE, and 40,000 bank accounts are gone. The team has a copy of the database. Some milliseconds later, the copy is empty too. Only the backup of last night can help.",
 "goal": "By the end, you can build a copy and say what the word saved waits for. You can let the copy take over without two main databases. And you can bring a table back to the second before a mistake.",
 "before": [
  {"id": "repl-01", "idea": "One database takes all changes, and its copies follow. When it dies, a copy can take over, and the old one must stay out."},
  {"id": "store-06", "idea": "A database writes each change into its log before it changes the table. After a crash, it reads the log and makes the changes again."},
  {"id": "sql-10", "idea": "A transaction holds changes that belong together. COMMIT saves all of them, and ROLLBACK takes all of them back."}
 ],
 "warmup": {
  "q": "A backup was made at 02:00. At 10:15, a shop changes its bank account. At 14:31, somebody deletes all accounts. You restore only the backup. What do you get for this shop?",
  "options": ["No account", "The account from before 10:15", "The account from 10:15", "An error from the database"],
  "answer": 1,
  "why": "The backup shows the moment 02:00. The change of 10:15 came later, so it is only in the log. With the old account, the money of this shop goes to the wrong place."
 },
 "sections": sections(FIGS, TRIES, REFS),
 "analogy": ANALOGY,
 "in_your_world": "Find three things for your most important database. Where is the last backup, and where is the stored log? When did somebody last restore it, and how long did it take? And which people and programs can delete all rows of a table today?\n\nIf the second answer is \"never\", begin there: restore it on an empty computer, and count the rows of one table.",
 "mistake": "The usual mistake is a green list: \"backup made\", each night, for two years. It says that a program wrote files. It does not say that the log is complete, or that somebody knows the commands. Only a restore shows this. So let a program do one each week, and let it call a person when the count is wrong.",
 "compare": {
  "title": "What helps against what",
  "head": ["You have", "A computer breaks", "A wrong DELETE"],
  "rows": [["A copy, no wait", "ready quickly, the last payments can be lost", "no help"],
           ["A copy, with a wait", "ready quickly, no payment is lost", "no help"],
           ["A copy that is one hour late", "slow: one hour of log is open", "only in this hour"],
           ["Only a backup", "back to last night", "back to last night"],
           ["Backup and stored log", "about one minute is lost, after a long restore", "back to the second before"]],
  "note": "Most services need two lines of this table: a copy, and a backup with the stored log."
 },
 "worked": {
  "title": "Which second, in numbers",
  "steps": [
   {"say": "These are three lines from the stored log of the film, made shorter. Each one has the number of a transaction, the time of its `COMMIT`, and what it did.", "lang": "text",
    "code": "810 14:31:05.456 1 payment\n811 14:31:08.124 40,000 rows\n812 14:45:00.115 2 accounts"},
   {"say": "A restore with a time makes each transaction whose `COMMIT` is at this time or earlier. With 14:31:07, this is 810, and not 811.", "lang": "text",
    "code": "14:31:05.456 <= 14:31:07\n  make it\n14:31:08.124 >  14:31:07\n  stop before it"},
   {"say": "With 14:31:09, transaction 811 is earlier than the chosen time. So the restored database makes the mistake again, and stops before 812.", "lang": "text",
    "code": "14:31:08.124 <= 14:31:09\n  make it\n14:45:00.115 >  14:31:09\n  stop before it"}
  ]
 },
 "lab": {
  "title": "A model of the log, the takeover and the restore",
  "minutes": 15,
  "needs": [],
  "files": [f"{LAB}/main/kotlin/sfz/repl/l04/Streaming.kt", f"{LAB}/main/kotlin/sfz/repl/l04/Failover.kt"],
  "run": "./gradlew :sql:test --tests 'sfz.repl.l04.*'",
  "steps": [
   "Run the tests from the `labs` folder, with no Docker. Before your work, all 27 fail. In the code, the main database is the `Primary`, a copy is a `Standby`, and an entry of the log is a `WalRecord`.",
   "Write `Standby.replay` in `Streaming.kt`. It makes each full entry after `replayLsn`, up to `upTo`, and never more than `flushLsn`, the part that is on the disk.",
   "Write `Cluster.isAcknowledged`: has the word saved come? Compare the position of the named copy with the end of the entry.",
   "Write `Primary.checkpoint`. A slot is a bookmark of a copy: the main database keeps the log from there on. Mark a slot as lost if it is too far behind, and remove the log that no other slot needs.",
   "In `Failover.kt`, write `failover` and `recover`. A hole in the stored log must be an error. Run the tests until all 27 pass."
  ],
  "hints": [
   "`replay`: `val limit = minOf(upTo, flushLsn)`. Jump over entries with `end <= replayLsn`, stop at the first one with `end > limit`, and make the others.",
   "`checkpoint`: the log must begin at the smallest `restartLsn` of the slots that are not lost. With no slot, it begins at `currentLsn`.",
   "`failover`: take the running copy with the highest `flushLsn` and call its `replay()`. The lost payments end after its `flushLsn`."
  ],
  "done_when": "All 27 tests in `StreamingTest` and `FailoverTest` pass."
 },
 "drill": {
  "title": "Follow the log up to a position",
  "minutes": 4,
  "prompt": "Close the lab. Write `Standby.replay(upTo)`. It makes each full entry of the log after `replayLsn` and at or before `upTo`. It never goes further than `flushLsn`.",
  "answer": {"lang": "kotlin", "title": "Streaming.kt", "src": DRILL}
 },
 "recap": [
  "A copy follows each change, also a mistake. In the test, 40,000 rows were gone there after about 16 milliseconds.",
  "The word saved can come at five places, from the memory of the main database to a visible row on the copy. Normally, it waits for the disk of the main database.",
  "When the main computer dies, first lock it out. Then `pg_promote()` makes the copy the new main database.",
  "A backup has all files of one moment. With the stored log, you can get to each second after it.",
  "Restore beside the real database, stop before the mistake, and bring only the lost rows back.",
  "A backup that nobody restored is a hope. Restore one each week, count, and write down the time."
 ],
 "quiz": [
  {"q": "A command deleted all prices of a shop at 09:12:30. You restore a database beside the real one. Which time do you choose for the first try?",
   "options": ["09:12:31, because the COMMIT must be over", "09:12:29, and then you look", "The time of the last backup, and no log", "Now, because the stored log is complete"],
   "answer": 1,
   "why": "The restore makes each transaction up to the chosen time. A time after the mistake makes the mistake again, and then you must begin from the files. A time that is a bit too early is safe: from there, you can go on."},
  {"q": "The restored database has the lost rows. Why do you not make it the new main database?",
   "options": ["It can only read for ever", "It is slower than the old one", "The changes since the mistake are only in the real database", "The copy cannot follow it"],
   "answer": 2,
   "why": "People paid after the mistake. In the film, 500 payments came in, and the restored database does not have them. So only the lost rows go back."},
  {"q": "The main database does not wait for its copy. A payment gets the word saved, and then the computer burns. Is the payment on the copy?",
   "options": ["Yes, because saved means that all databases have it", "Perhaps not, if it was not sent yet", "Yes, because the copy asks for it later", "No, because a copy takes only full pieces of the log"],
   "answer": 1,
   "why": "Saved means here: on the disk of the main database. In eight of ten tests, one to four of about 25,000 payments were missing on the copy. With a wait for the disk of the copy, none was missing."},
  {"q": "At night, the copy took over. In the morning, somebody switches the old computer on, and its database starts. What is the danger?",
   "options": ["It deletes the new payments", "It takes payments too, and gives out the same numbers", "It slows the new main database down", "No danger, because it becomes a copy by itself"],
   "answer": 1,
   "why": "Nobody told the old database about the change, so it still thinks that it is the main one. In the film, both gave out the number 9034. Lock the old computer out before the copy takes over."},
  {"q": "One address of your company goes to three databases: one main and two copies. A person saves a bank account, and the next page shows the old one. What is a right cure?",
   "options": ["A backup each hour", "A longer timeout for the page", "Read only from a copy that has the position of this change", "A foreign key on the table"],
   "answer": 2,
   "why": "The page read from a copy that was a bit behind. The position of the log after the change goes with the person, and a copy below it may not answer.",
   "from": "repl-03"}
 ],
 "terms": [
  {"term": "Primary, standby", "plain": "The words of PostgreSQL for the main database and its copy."},
  {"term": "WAL", "plain": "Write-ahead log: the list on the disk into which a database writes each change first."},
  {"term": "synchronous_commit", "plain": "The setting that says what a COMMIT waits for, before it answers."},
  {"term": "Failover", "plain": "A copy becomes the main database, because the old one is gone."},
  {"term": "Fencing", "plain": "To lock the old main database out, so that it can take no change."},
  {"term": "Base backup", "plain": "All files of a database from one moment. Here it is called the backup."},
  {"term": "WAL archive", "plain": "The stored log: the full pieces of the log, on another computer."},
  {"term": "Point-in-time recovery (PITR)", "plain": "A restore from the backup and the stored log, up to a chosen second."}
 ],
 "explain_back": {
  "prompt": "A manager asks: \"We pay for a copy of the database that is always up to date. Why do we need a backup too?\" Explain it in some sentences.",
  "answer": "The copy helps when a computer breaks: it has the same rows, and it can take over in a moment. But it makes each change of the main database, also a wrong one. If a person deletes all bank accounts, they are gone on the copy some milliseconds later. A backup stays as it was at night. Together with the stored log, it gets us to the second before the mistake. Then we bring only the lost rows back. And we must try this each week, because we often see a hole in the stored log only on the bad day."
 },
 "deeper": {
  "minutes": 6,
  "body": "Since version 17, PostgreSQL can make a small backup with only the blocks that changed since the last one: `pg_basebackup --incremental`. Before you can use it, switch `summarize_wal` on. In the test, the full backup had 1.5 GB, and the small one after 1,500,000 new payments had 139 MB. Before a restore, `pg_combinebackup` makes one full backup from both. So you need all of them, and no one may be missing.\n\nA copy that is switched off for days needs the old log from the main database. A replication slot is a bookmark that keeps it there. The price: the disk of the main database fills up. Set `max_slot_wal_keep_size` as a limit, and delete the slot of a copy that does not come back.\n\nLogical replication sends the changed rows, and not the bytes of the pages. So the two databases can have different versions. It is no backup either: it sends a DELETE too."
 },
 "sources": [
  {"title": "PostgreSQL 18: Log-shipping standby servers", "url": PG + "warm-standby.html"},
  {"title": "PostgreSQL 18: Continuous archiving and point-in-time recovery", "url": PG + "continuous-archiving.html"},
  {"title": "PostgreSQL 18: pg_rewind", "url": PG + "app-pgrewind.html"},
  {"title": "Patroni: Dynamic configuration settings", "url": PATRONI},
  {"title": "Amazon RDS: Restoring a DB instance to a specified time", "url": RDS + "USER_PIT.html"}
 ]
}
L["stage"] = STAGE
dest = ROOT / "content/lessons/repl-04.json"
dest.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(dest.relative_to(ROOT))
