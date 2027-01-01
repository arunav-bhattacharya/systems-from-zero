"""Lesson txn-02, the page of the film "Ten minus three minus two is eight" (brief/FILM.md). Run: python3 brief/gen/txn02.py

The running example is the one of the film: the ten roses of Oskar, and the sales of three and two. The lab uses the course database (the accounts of Ivy and the
table jobs). Each output is from a run with PostgreSQL 18.7 and MySQL 8.4.13 in Docker on a Mac (Apple M2 Max), 1 January 2027 (brief/runs/txn-02: film.log,
mysql.log, load.log, repair.log), or from arithmetic, or from a source that the text names. EXPECT comes from the log of the boxes (boxes.log there).
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
import txn02_parts as T
import txn02_figs as F
from txn02_stage import STAGE

LAB = "labs/sql/src"
PG = "https://www.postgresql.org/docs/18/"
HERMITAGE = "https://github.com/ept/hermitage"
RUNS = ROOT / "brief/runs/txn-02"

# ---------------------------------------------------------------- the numbers of the texts stand in the logs
log = lambda n: (RUNS / n).read_text()
for n in ("film", "mysql", "load", "repair", "limit"): assert log(n + ".log").rstrip().endswith(f"== end of {n}.sh"), n
load, repair = log("load.log"), log("repair.log")
for want in ("no cure              taken    56   lost  944   tries  1,000", "no cure              taken   929   lost   71", "tries  3,247", "tries  3,223", "tries  1,061", "tries  1,071", "18 mails for 6 bills", "sale  85"): assert want in load, want
for want in (r"2033 \| +180 \| +8\.9", r"200 \| +101 \| +0 \|", r"UPDATE 101", r"rose \| 4 \| +4", r"rose \| 5 \| +4"): assert re.search(want, repair), want


def sh(src):
    return {"lang": "bash", "title": "terminal", "src": src.strip() + "\n"}


TRIES = {
 "lose": {"title": "Lose three roses", "minutes": 5,
  "steps": ["Open a terminal in the `labs` folder. Docker must be on. Keep this terminal for all boxes, because later boxes use the names of this one.",
            "`db` is a short name for a long command: `-f` names the file that describes the database. `up -d --wait` starts it in the background, and waits until it is ready. The first time, Docker downloads PostgreSQL (about 500 MB).",
            "`\"$@\"` stands for all words that you write behind `db`. `L02` keeps the path of the folder with the files of this lesson.",
            "`psql` is the console of PostgreSQL. `exec -T` runs it in the container of the database, and `<` gives it the commands of a file. `-q` hides short messages, and `-U sfz` is the name of the login.",
            "Be careful: `greenleaf.sql` deletes the database `greenleaf` of an earlier run, and makes it again. It touches no other database.",
            "`source` reads a small file with the consoles into your terminal. `consoles` opens all three.",
            "Guess the last number before you run the box."],
  "code": sh(r"""
db() { docker compose -f env/postgres.yml "$@"; }
L02=sql/src/demo/resources/sfz/txn/l02/demo
db up -d --wait
db exec -T db psql -q -U sfz < $L02/greenleaf.sql
source $L02/consoles.sh
consoles
LOOK="SELECT n FROM plants WHERE id = 7;"
first "$LOOK"
second "$LOOK"
first "UPDATE plants SET n = 7 WHERE id = 7;"
second "UPDATE plants SET n = 8 WHERE id = 7;"
third "$LOOK"
""")},
 "late": {"title": "Look at the lock", "minutes": 4,
  "steps": ["`ten` sets all plants back to 10. `> /dev/null` hides the answer.",
            "`second_waits` sends a command that must wait, and does not wait for its answer. `second_goes_on` prints the answer when it comes.",
            "The third console asks the database who waits. `datname` is the name of the database.",
            "Guess the last number. Does the lock help?"],
  "code": sh(r"""
ten() {
  first "UPDATE plants SET n = 10, version = 1;" \
    > /dev/null
  echo "(10 roses again, version 1)"
}
ten
first "BEGIN;"
second "BEGIN;"
first "$LOOK"
second "$LOOK"
first "UPDATE plants SET n = 7 WHERE id = 7;"
second_waits "UPDATE plants SET n = 8
  WHERE id = 7;"
third "SELECT wait_event_type, state, query
  FROM pg_stat_activity
  WHERE datname = 'greenleaf'
    AND wait_event_type = 'Lock';"
first "COMMIT;"
second_goes_on
second "COMMIT;"
third "$LOOK"
""")},
 "minus": {"title": "Minus three, minus two, and six of five", "minutes": 5,
  "steps": ["In the first part, the second console looks with a `SELECT` before it waits. Guess both numbers: the one of the `SELECT`, and the one at the end.",
            "`RETURNING n` shows the new number of the changed row.",
            "`sell` changes the number and saves the sale in one command. `$1` is the number of roses. `WITH taken AS (...)` keeps the changed rows, and the `INSERT` saves one sale for each of them.",
            "Five are left. Guess what `sell 6` answers, and then `sell 2`."],
  "code": sh(r"""
ten
first "BEGIN;"
first "UPDATE plants SET n = n - 3 WHERE id = 7;"
second "$LOOK"
second_waits "UPDATE plants SET n = n - 2
  WHERE id = 7 RETURNING n;"
first "COMMIT;"
second_goes_on
sell() {
  first "WITH taken AS (
    UPDATE plants
    SET n = n - $1, version = version + 1
    WHERE id = 7 AND n >= $1 RETURNING id)
  INSERT INTO sales (plant, pieces, seller, saved)
  SELECT id, $1, 'Oskar', now() FROM taken;"
}
sell 6
sell 2
first "$LOOK"
""")},
 "version": {"title": "Lock the row first, then check a version", "minutes": 6,
  "steps": ["In the first part, both consoles ask with `FOR UPDATE`. Guess who gets an answer at once: the second console, or the plain `SELECT` of the third one.",
            "In the next part, both consoles know version 1. Guess the answer of the second console: one row, or zero?",
            "After the zero, the second console reads again, and saves with version 2."],
  "code": sh(r"""
echo "== lock the row first"
ten
first "BEGIN;"
second "BEGIN;"
first "SELECT n FROM plants
  WHERE id = 7 FOR UPDATE;"
second_waits "SELECT n FROM plants
  WHERE id = 7 FOR UPDATE;"
third "$LOOK"
first "UPDATE plants SET n = 7 WHERE id = 7;"
first "COMMIT;"
second_goes_on
second "UPDATE plants SET n = 5 WHERE id = 7;"
second "COMMIT;"
echo "== check a version"
ten
BOTH="SELECT n, version FROM plants WHERE id = 7;"
first "$BOTH"
second "$BOTH"
first "UPDATE plants SET n = 7, version = 2
  WHERE id = 7 AND version = 1;"
second "UPDATE plants SET n = 8, version = 2
  WHERE id = 7 AND version = 1;"
second "$BOTH"
second "UPDATE plants SET n = 5, version = 3
  WHERE id = 7 AND version = 2;"
first "$BOTH"
""")},
 "load": {"title": "One name, two databases, and 1,000 sales", "minutes": 9,
  "steps": ["`race` plays the two sales with a full new number. `$1` is the command that begins a transaction. In PostgreSQL, `\\echo :SQLSTATE` prints the code of the last command.",
            "`demo` runs `Sales.kt`: 1,000 sales with 20 programs, with no cure and with each way. It needs about 15 seconds, and the first start needs more.",
            "In `demo`, `-q` hides the messages of Gradle, `-Pmain` is the name of the program, and `-Pargs=one` means: one plant. `< /dev/null` keeps it from reading the next lines that you paste.",
            "The last part needs MySQL. The first time, Docker downloads it (about 800 MB). Leave this part out if you do not want that.",
            "`consoles mysql` opens the consoles there, and `consoles` opens those of PostgreSQL again. Be careful: `REPLACE INTO` deletes an old row with the same `id`, and writes a new one.",
            "Be careful: `my down -v` stops the MySQL of the labs, and deletes it with all its data. Leave this line out if you want to keep other lessons in it.",
            "Guess the last number of both databases."],
  "code": sh(r"""
race() {
  first "$1"
  second "$1"
  first "$LOOK"
  second "$LOOK"
  first "UPDATE plants SET n = 7 WHERE id = 7;"
  second_waits "UPDATE plants SET n = 8
    WHERE id = 7;"
  first "COMMIT;"
  second_goes_on
}
echo "== PostgreSQL"
ten
race "BEGIN ISOLATION LEVEL REPEATABLE READ;"
second "\\echo :SQLSTATE"
second "ROLLBACK;"
first "$LOOK"
demo() {
  ./gradlew -q :sql:demo -Pargs="$2" \
    -Pmain=sfz.txn.l02.demo.$1 < /dev/null
}
demo SalesKt one
echo "== MySQL"
my() { docker compose -f env/mysql.yml "$@"; }
my up -d --wait
consoles mysql
first "SELECT @@transaction_isolation;"
first "CREATE TABLE IF NOT EXISTS plants
  (id INT PRIMARY KEY, n INT);"
first "REPLACE INTO plants VALUES (7, 10);"
race "START TRANSACTION;"
second "COMMIT;"
first "$LOOK"
close_consoles
my down -v
consoles
""")},
 "jobs": {"title": "Three workers, and one of them dies", "minutes": 6,
  "steps": ["`demo JobsKt` runs six jobs of one second with three workers, in three ways. `A1` means: worker A sent bill 1. Guess the seconds of each way.",
            "Then the three consoles play three workers. `kill_first` stops the program of the first console at once, with `kill -9`, and opens a new one. Guess which job the new one gets.",
            "`take A` prints the command that takes a job for worker A, and `$(...)` puts this text into the line. The command writes a time into the row, here 2 seconds. `sleep 3` waits until it is over, and the worker A is still not ready.",
            "Be careful: `DELETE FROM mails` deletes all rows of this table. It is only for the test, so that you can run the box again.",
            "`ON CONFLICT DO NOTHING` saves a key only if it is not there. The table `mails` plays the mail service: `INSERT 0 1` is a mail that goes out, and `INSERT 0 0` is none."],
  "code": sh(r"""
demo JobsKt
NEXT="SELECT id, what FROM jobs
  WHERE state = 'open' ORDER BY id LIMIT 1
  FOR UPDATE SKIP LOCKED;"
for c in first second third; do
  $c "BEGIN;"
  $c "$NEXT"
done
kill_first
first "$NEXT"
second "ROLLBACK;"
third "ROLLBACK;"
echo "== a long job"
take() {
  echo "UPDATE jobs SET worker = '$1',
    taken_until = now() + interval '2 seconds'
  WHERE id = (SELECT id FROM jobs
    WHERE state = 'open' AND (taken_until IS NULL
      OR taken_until < now())
    ORDER BY id LIMIT 1 FOR UPDATE SKIP LOCKED)
  RETURNING id, worker;"
}
first "$(take A)"
sleep 3
second "$(take B)"
done_by() {
  echo "UPDATE jobs SET state = 'done'
    WHERE id = 1 AND worker = '$1';"
}
first "$(done_by A)"
second "$(done_by B)"
third "CREATE TABLE IF NOT EXISTS mails
  (key text PRIMARY KEY);"
third "DELETE FROM mails;"
MAIL="INSERT INTO mails VALUES ('bill 1')
  ON CONFLICT DO NOTHING;"
first "$MAIL"
second "$MAIL"
""")},
 "circle": {"title": "Make a circle, then take one order", "minutes": 5,
  "steps": ["`move` changes one row: `$1` is the change, and `$2` is the `id`. Row 7 is the greenhouse, and row 8 is the market.",
            "In the first part, the consoles take the rows in different orders. Guess how long it takes until the error comes.",
            "Only one of the two moves is saved then. In a program, the loop begins the other one again.",
            "In the last part, both take row 7 first. Guess both numbers at the end."],
  "code": sh(r"""
move() {
  echo "UPDATE plants SET n = n $1 WHERE id = $2;"
}
ALL="SELECT id, name, n FROM plants ORDER BY id;"
echo "== two orders"
ten
first "BEGIN;"
second "BEGIN;"
first "$(move '- 4' 7)"
second "$(move '- 3' 8)"
first_waits "$(move '+ 4' 8)"
second "$(move '+ 3' 7)"
first_goes_on
first "ROLLBACK;"
second "COMMIT;"
first "$ALL"
echo "== one order"
ten
first "BEGIN;"
second "BEGIN;"
first "$(move '- 4' 7)"
second_waits "$(move '+ 3' 7)"
first "$(move '+ 4' 8)"
first "COMMIT;"
second_goes_on
second "$(move '- 3' 8)"
second "COMMIT;"
first "$ALL"
""")},
 "repair": {"title": "Find the wrong plants, and repair them", "minutes": 5,
  "steps": ["Be careful: `olddays.sql` deletes all plants and all sales of the database `greenleaf`. Then it makes 200 plants, and ten days of sales with the old program.",
            "`-d` is the name of the database. The box needs some seconds.",
            "`checked` is a view, a query with a name. It calculates the right number for each plant: what came in, minus what was sold. `coalesce(x, 0)` means: 0 if no sale is there.",
            "Guess how many of 200 plants are wrong.",
            "The `UPDATE` adds the difference, and not the full number. The next time, it finds no wrong plant, so it changes nothing.",
            "Then Oskar finds a broken pot. The box saves it as a row in `sales`, with the seller `broken`. Guess if the repair takes it back.",
            "`close_consoles` closes the consoles. The last line, `down -v`, stops the database of the labs and deletes it with all its data. Leave this line out if you want to keep your other lessons in it."],
  "code": sh(r"""
db exec -T db psql -q -U sfz -d greenleaf \
  < $L02/olddays.sql
first "CREATE OR REPLACE VIEW checked AS
  SELECT id, name, n,
    (SELECT sum(pieces) FROM deliveries d
     WHERE d.plant = p.id)
    - (SELECT coalesce(sum(pieces), 0)
       FROM sales s WHERE s.plant = p.id)
    AS right_number
  FROM plants p;"
COUNT="SELECT count(*) AS plants,
    count(*) FILTER (WHERE n <> right_number)
      AS wrong
  FROM checked;"
first "$COUNT"
first "SELECT * FROM checked
  WHERE n <> right_number
  ORDER BY id LIMIT 5;"
REPAIR="UPDATE plants p
  SET n = p.n + (c.right_number - c.n),
    version = p.version + 1
  FROM checked c
  WHERE c.id = p.id AND c.n <> c.right_number;"
first "$REPAIR"
first "$REPAIR"
first "$COUNT"
first "$LOOK"
echo "== one pot is broken"
first "WITH taken AS (
    UPDATE plants
    SET n = n - 1, version = version + 1
    WHERE id = 7 AND n >= 1 RETURNING id)
  INSERT INTO sales (plant, pieces, seller, saved)
  SELECT id, 1, 'broken', now() FROM taken;"
first "$REPAIR"
first "$LOOK"
close_consoles
db down -v
""")},
}
AFTER = {
 "lose": "Both commands work, and the last number is 8. Right is 5.",
 "late": "The second console waits, so a lock is there. After the `COMMIT`, it writes its 8 all the same.",
 "minus": "The `SELECT` gives the saved 10. But the `UPDATE` waits, takes the new 7, and gives 5. `INSERT 0 0` means that no sale was saved, because only five were left. `INSERT 0 1` is one saved sale.",
 "version": "Only the second console waits. The plain `SELECT` reads 10 at once. With a version, the second console gets `UPDATE 0`. It reads 7, and saves 5.",
 "load": "PostgreSQL refuses with 40001, and 7 stays until the program begins again. MySQL writes 8 with no error. Your times and tries are different. With no cure, about 950 of 1,000 sales are lost, and with each way 0.",
 "jobs": "About 6, 6 and 2 seconds. With the plain `SELECT`, each bill goes out three times. The new console gets job 1, because the dead worker did not finish it. In the last part, worker A gets `UPDATE 0`, and only one mail goes out.",
 "circle": "After about one second, one console gets `deadlock detected`. The other move is saved: 13 and 7. With one order, both moves are saved: 9 and 11.",
 "repair": "Your numbers are the same, because the test makes its chance in the same way each time. After the repair, no plant is wrong, and the rose has 5. The broken pot makes it 4, and the next repair changes nothing, because the sum sees the row. A real app has a table of its own for broken plants.",
}
if (RUNS / "boxes.log").exists():      # the real output of each box, in the order of the page
    boxes = re.split(r"== box \d+\n", log("boxes.log").rstrip().removesuffix("== end of the boxes"))[1:]
    for (k, t), out in zip(TRIES.items(), boxes): t["expect"] = "```text\n" + out.strip("\n") + "\n```\n\n" + AFTER[k]
else:
    for k, t in TRIES.items(): t["expect"] = AFTER[k]

D = lambda t, u, k="docs": {"title": t, "url": u, "kind": k}
ISO = D("PostgreSQL 18: Transaction isolation", PG + "transaction-iso.html")
LOCK = D("PostgreSQL 18: Explicit locking", PG + "explicit-locking.html")
SELECT = D("PostgreSQL 18: SELECT, the locking clause", PG + "sql-select.html#SQL-FOR-UPDATE-SHARE")
MY = D("MySQL 8.4: Consistent nonlocking reads", "https://dev.mysql.com/doc/refman/8.4/en/innodb-consistent-read.html")
REFS = {"iso": [ISO], "lock": [LOCK], "update": [ISO, D("PostgreSQL 18: UPDATE", PG + "sql-update.html")], "select": [SELECT], "mysql": [MY, D("Hermitage: testing transaction isolation levels", HERMITAGE, "read")],
        "ddia": [D("Designing Data-Intensive Applications, 2nd edition, chapter 8 (Kleppmann and Riccomini)", "https://dataintensive.net/", "read")]}
FIGS = {"eight": F.EIGHT, "late": F.LATE, "after": F.AFTER, "version": F.VERSION, "load": F.BARS, "jobs": F.JOBS, "circle": F.CIRCLE, "repair": F.REPAIR}
solution = lambda f: "\n".join(l.split("--")[0].rstrip() for l in (ROOT / LAB / "solution/resources/sfz/txn/l02" / f).read_text().splitlines() if l.split("--")[0].strip()) + "\n"

L = {
 "id": "txn-02",
 "format": 2,
 "title": "Lost updates: row locks, SKIP LOCKED and job queues",
 "film": "txn-02",
 "terminal": {"dir": "labs"},
 "minutes": 75,
 "lead": "Oskar has ten roses. He sells three, and Mila sells two at the same time. The app says eight. Both sales are saved, and no error came.",
 "goal": "By the end, you can find the place in a program where a change gets lost, and stop it in four ways. You can let many workers share one list of jobs. And you can change two rows so that no circle is possible.",
 "before": [
  {"id": "txn-01", "idea": "A transaction is a group of commands between BEGIN and COMMIT. Its level decides which snapshot it reads. At Repeatable Read, PostgreSQL refuses a late write with the code 40001."},
  {"id": "os-05", "idea": "A lock lets one go on, and the others wait. If two wait for each other, this is a deadlock."},
  {"id": "cache-08", "idea": "A key makes a second try harmless: the receiver knows the key, and does the work one time."}
 ],
 "warmup": {
  "q": "Ten roses are there. Two programs read 10. One wants to write 7, and the other one wants to write 8, each in a transaction. The second write waits for the lock of the first one. Which number stays at the end?",
  "options": ["5, because the lock puts the two sales in order", "8, because the number was ready before the wait", "7, because the first write wins", "The second write gets an error"],
  "answer": 1,
  "why": "The lock puts the two writes in order, but it does not calculate again. The second program calculated 10 - 2 = 8 before it waited. An error comes only at a stronger level, and not at the normal one."
 },
 "sections": T.sections(FIGS, TRIES, REFS),
 "analogy": T.ANALOGY,
 "in_your_world": "Search your code for a number that a program loads, changes and saves: a stock, a balance, a counter, a limit. Code with an object mapper hides it well: `plant.n = plant.n - 3`, and then `save(plant)`. The command that goes to the database is often `SET n = 7`.\n\nLook at the log of the SQL commands. If the command has the finished number, and two people can be there at the same time, put the minus into the `UPDATE`. Many object mappers have a version column for forms. In JPA, it is the annotation `@Version`.",
 "mistake": "The usual mistake is to use a cure, and not to look at its answer. `UPDATE ... WHERE id = 7 AND n >= 6` changes no row, and gives no error. If the program goes on, it saves a sale of six plants, and only five are there. So read the number of changed rows each time. In JDBC, it is the result of `executeUpdate()`.\n\nThe next mistake is one old program with no cure. It writes its full number over the work of all others.",
 "compare": {
  "title": "The same two sales, and four ways",
  "head": ["Way", "What the second sale does", "At the end"],
  "rows": [["no cure", "waits, and writes its old 8", "8, and 3 are lost"],
           ["`n = n - 2`", "waits, takes the new 7, and calculates", "5"],
           ["`SELECT ... FOR UPDATE`", "waits at the read, and reads 7", "5"],
           ["`AND version = 1`", "changes 0 rows, and reads again", "5"],
           ["Repeatable Read, PostgreSQL", "gets 40001, and begins again", "5"],
           ["Repeatable Read, MySQL", "waits, and writes its old 8", "8, and 3 are lost"]],
  "note": "Each line is measured, with PostgreSQL 18.7 and MySQL 8.4.13."
 },
 "worked": {
  "title": "Choose the way for four programs",
  "steps": [
   {"say": "These are four programs of Greenleaf. Each one reads something, and then writes.", "lang": "text",
    "code": "1 views of a page: plus one\n2 a sale with a price rule\n3 a new text for a plant\n4 a worker that sends bills"},
   {"say": "Ask who calculates, and how long it takes. Number 1 is only a plus. In number 2, the program needs the number, and it takes milliseconds. In number 3, a person writes for minutes. Number 4 wants any free job.", "lang": "text",
    "code": "1 SET views = views + 1\n2 SELECT ... FOR UPDATE\n3 WHERE version = 4\n4 FOR UPDATE SKIP LOCKED"},
   {"say": "Then ask what the program does when it does not work. A new text with 0 rows needs the person. A worker with no row has nothing to do now, so it waits one second, and looks again.", "lang": "text",
    "code": "1 0 rows: no such page\n2 too few: say it, ROLLBACK\n3 0 rows: show both texts\n4 no row: wait, look again"}
  ]
 },
 "lab": {
  "title": "A list of jobs with no wait, and transfers with no circle",
  "minutes": 15,
  "needs": ["Docker"],
  "files": [f"{LAB}/main/resources/sfz/txn/l02/claim_job.sql", f"{LAB}/main/resources/sfz/txn/l02/transfer.sql"],
  "run": "./gradlew :sql:test --tests 'sfz.txn.l02.*'",
  "steps": [
   "Run the tests from the `labs` folder. Before your work, 6 of the 10 tests fail: 4 for the jobs, and 2 for the transfers.",
   "Read `claim_job.sql`. One worker takes one job with it. With two workers, the second one waits, and then takes the same job.",
   "Repair it, so that a worker jumps over each job that another worker holds. Run the tests.",
   "Repair `transfer.sql`: lock both accounts before the first `UPDATE`, the smaller `account_id` first. Run the tests.",
   "Run the tests until all 10 pass. The last one checks that transfers of other accounts do not wait."
  ],
  "hints": [
   "Put `FOR UPDATE SKIP LOCKED` at the end of the inner `SELECT`, after `LIMIT 1`.",
   "For the transfer, add one command after `BEGIN`: `SELECT a.account_id FROM accounts a, transfer t WHERE a.account_id IN (t.from_account, t.to_account) ORDER BY a.account_id FOR UPDATE OF a;`",
   "`OF a` locks only the rows of the accounts, and not the row of the small table `transfer`."
  ],
  "done_when": "All 10 tests in `RowLocksTest` pass."
 },
 "drill": {
  "title": "The next free job, with the page closed",
  "minutes": 5,
  "prompt": "Close the page. Write the command that takes the oldest open job of the table `jobs`, so that many workers never wait, and never get the same one. It marks the job, and returns it. Then compare it with the answer. In the lab, an open job has the status `queued`, and `run_after` says from when on it may run.",
  "answer": {"lang": "sql", "title": "claim_job.sql", "src": solution("claim_job.sql")}
 },
 "recap": [
  "Two programs read one number, both calculate, and both write the result. The last write wins, and one change is lost with no error.",
  "The lock of an `UPDATE` comes after the calculation, so it does not help. Send `n = n - 3`, and the database calculates with the newest number.",
  "Look at the number of changed rows. `UPDATE 0` is no error: too few are left, or somebody was there before you.",
  "`FOR UPDATE` locks the row before the program calculates. A version helps when a person has a page open for minutes.",
  "With `FOR UPDATE SKIP LOCKED`, each worker takes the next free job. A job can still run two times, so it needs a key.",
  "Lock two rows always in the same order. And repair a wrong number with the difference, and not with the full number."
 ],
 "quiz": [
  {"q": "Three workers take jobs with `SELECT ... ORDER BY id LIMIT 1 FOR UPDATE`, and hold the transaction during each job of one second. Six jobs are open. How long does it take, and what makes it quicker?",
   "options": ["About 2 seconds, because each worker locks another row", "About 6 seconds, and SKIP LOCKED makes it about 2", "About 6 seconds, and a fourth worker makes it quicker", "It never ends, because the workers wait in a circle"],
   "answer": 1,
   "why": "All three want the oldest open job, so one works and the others wait. In the test, this took 6.1 seconds, and 2.0 with `SKIP LOCKED`. A fourth worker waits at the same row. And it is no circle, because nobody holds something that the working one needs."},
  {"q": "A program counts on Repeatable Read of PostgreSQL: it gets 40001, and begins again. The team moves it to MySQL 8.4, with the level of the same name. What changes?",
   "options": ["Nothing, because the level has the same name", "MySQL gives another code, and the loop must know it", "MySQL lets the second SELECT wait", "The late write works with no error, and a change is lost"],
   "answer": 3,
   "why": "In the test, MySQL 8.4 wrote 8 over 7 with no error. Hermitage shows the same. In MySQL, use `n = n - 2` or `FOR UPDATE`. Both gave 5 in the test."},
  {"q": "Two programs change the same accounts in groups, one UPDATE for each account. Some times a day, one of them gets the code 40P01. What is the best repair?",
   "options": ["Both sort their accounts by id, and change them in this order", "A longer deadlock_timeout", "The level Serializable for both", "An index on the id"],
   "answer": 0,
   "why": "40P01 is a deadlock: both lock the same rows in different orders. With one order, the second one waits before the first common row, and holds nothing that the other one needs. A longer timeout only makes each deadlock last longer."},
  {"q": "`UPDATE plants SET n = 8, version = 2 WHERE id = 7 AND version = 1` answers `UPDATE 0`. The row is there. What does this mean?",
   "options": ["The row is locked, so send the same command again", "Somebody changed the row after you read it", "The database is broken, so tell the customer about an error", "The new number was the same as the old one"],
   "answer": 1,
   "why": "The version is not 1 any more, because another program changed the row. Read it again, and show both numbers. The same command again changes 0 rows each time. And a locked row makes you wait, it does not give a zero."},
  {"q": "At Repeatable Read, a sale gets the error 40001 at its UPDATE. What must the program do?",
   "options": ["Send only the UPDATE again", "Send the UPDATE again at Read Committed", "ROLLBACK, and begin again with all its reads", "Send COMMIT again after one second"],
   "answer": 2,
   "why": "The number that it read is old, so it must read again. Only the last command again writes the old number. After an error, the transaction takes only `ROLLBACK`.",
   "from": "txn-01"}
 ],
 "terms": [
  {"term": "Lost change", "plain": "Two programs read one number, and both write a full new one. The last write wins. Also: lost update."},
  {"term": "Row lock", "plain": "One transaction may change the row, and other writers wait until it ends. A plain SELECT does not wait."},
  {"term": "FOR UPDATE", "plain": "Words at the end of a SELECT. They lock the rows that it reads, as an UPDATE does."},
  {"term": "Version", "plain": "A column that gets one higher with each change. A write checks it, and changes 0 rows if it is not the same. Also: optimistic locking."},
  {"term": "SKIP LOCKED", "plain": "A SELECT with FOR UPDATE jumps over rows that another transaction holds."},
  {"term": "Job and worker", "plain": "A job is work that waits as a row in a table. A worker is a program that takes jobs, one after the other."},
  {"term": "Deadlock", "plain": "Transactions wait for each other in a circle. PostgreSQL ends one of them with the code 40P01."}
 ],
 "explain_back": {
  "prompt": "A colleague says: \"Two sales cannot disturb each other. The database locks the row, so the second one waits.\" Explain in some sentences why a sale can still be lost, and what you change.",
  "answer": "The lock is there, and the second sale waits. But its program read the number before, and calculated the new one. After the wait, it writes this old result over the first sale. So the lock only puts two writes in order. I move the calculation into the database: SET n = n - 2, with the condition n >= 2. After the wait, the database takes the newest row and calculates with it. And my program looks at the number of changed rows, because 0 is no error."
 },
 "deeper": {
  "minutes": 8,
  "body": "PostgreSQL has four kinds of row locks. `FOR UPDATE` is the strongest. `FOR NO KEY UPDATE` is enough if you do not delete the row, and do not change its key. An `UPDATE` of a normal column takes this weaker one.\n\nWhy does it matter? A new row that points to the plant, for example a sale with a foreign key, takes a small lock on the plant. This small lock waits for `FOR UPDATE`, and not for `FOR NO KEY UPDATE`.\n\n`NOWAIT` is the third way at a locked row: not wait, and not jump, but an error at once, with the code 55P03. It is good for a button: \"somebody works on this now\". And `SET lock_timeout = '2s'` ends each wait after two seconds, with the same code.\n\nAt Read Committed, a `SELECT ... FOR UPDATE` with `ORDER BY` can give rows in a wrong order. It sorts first, and then it waits. If the other transaction changed the sorted column, the order is old. For a list of jobs that is sorted by `id`, this does not happen, because nobody changes an `id`.\n\nMany services have a queue outside of the database. A table with jobs has one large advantage: the sale and its job are saved in one transaction. So no bill is missing, and no bill goes out for a sale that was never saved."
 },
 "sources": [
  {"title": "PostgreSQL 18: Explicit locking", "url": PG + "explicit-locking.html"},
  {"title": "PostgreSQL 18: SELECT, the locking clause", "url": PG + "sql-select.html"},
  {"title": "PostgreSQL 18: Transaction isolation", "url": PG + "transaction-iso.html"},
  {"title": "MySQL 8.4: Consistent nonlocking reads", "url": "https://dev.mysql.com/doc/refman/8.4/en/innodb-consistent-read.html"},
  {"title": "Hermitage: testing transaction isolation levels", "url": HERMITAGE}
 ]
}
L["stage"] = STAGE
dest = ROOT / "content/lessons/txn-02.json"
dest.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(dest.relative_to(ROOT), [len(s["body"].split()) for s in L["sections"]])
