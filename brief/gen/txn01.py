"""Lesson txn-01, the page of the film "The sum is wrong only at night" (brief/FILM.md). Run: python3 brief/gen/txn01.py

The running example is the one of the film: the report of Fernpay, and the two accounts of Ivy with 50 dollars each. The lab uses the course database, where
Ivy is customer 9 with the accounts 109 and 209 and 5,000 cents in each. Each output is from a run with PostgreSQL 18.7 in Docker on a Mac (Apple M2 Max),
1 January 2027 (brief/runs/txn-01: film.log, nights.log, refused.log, extra.log), or from arithmetic, or from a source that the text names.
EXPECT comes from the log of the boxes (brief/runs/txn-01/boxes.log).
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
import txn01_parts as T
import txn01_figs as F
from txn01_stage import STAGE

LAB = "labs/sql/src"
PG = "https://www.postgresql.org/docs/18/"
HERMITAGE = "https://github.com/ept/hermitage"
RUNS = ROOT / "brief/runs/txn-01"

# ---------------------------------------------------------------- the numbers, read from the logs
log = lambda n: (RUNS / n).read_text()
for n in ("film", "nights", "refused", "extra"): assert log(n + ".log").rstrip().endswith(f"== end of {n}.sh"), n
nights, refused = log("nights.log"), log("refused.log")
load = re.findall(r"^([\d,]+) customers, 8 programs: 8,000 transactions.*?or more: ([\d,]+)\n.*?not done: ([\d,]+)", refused, re.M)
join = lambda v: ", ".join(v[:-1]) + " and " + v[-1]
gap = re.findall(r"^ +\d+ \| +99980 \| +(\d+) \| savings +\| +(\d+) \| +(\d+) \| +-20$", nights, re.M)[-1]
VAL = {"NWRONG": F.WRONG, "NRIGHT": 100 - F.WRONG, "NLOW": F.LOW, "NHIGH": F.HIGH, "NTRANS": re.search(r"not_two_lines.*?\n[-+]+\n +(\d+) \| +0 \| +0", nights).group(1), "GAPC": gap[0], "GAPREAD": gap[1], "GAPSTART": gap[2],
       "MANY": join([r for c, r, _ in load if c == "1,000"]), "FEW": join([r for c, r, _ in load if c == "10"]), "FEWLOST": join([g for c, _, g in load if c == "10"])}
assert all(g == "0" for c, _, g in load if c == "1,000"); assert "processed: 94270" in log("extra.log")
print(VAL)
for k in range(8):
    b = getattr(T, f"P{k}")
    for a, v in VAL.items(): b = re.sub(rf"\b{a}\b", str(v), b)
    setattr(T, f"P{k}", b)


def sh(src):
    return {"lang": "bash", "title": "terminal", "src": src.strip() + "\n"}


TRIES = {
 "start": {"title": "Make the sum wrong by hand", "minutes": 5,
  "steps": ["Open a terminal in the `labs` folder. Docker must be on. Keep this terminal for all boxes, because later boxes use the names of this one.",
            "`db` is a short name for a long command: `-f` names the file that describes the database. `up -d --wait` starts it in the background, and waits until it is ready.",
            "`psql` is the console of PostgreSQL. `exec -T` runs it in the container of the database, and `<` gives it the commands of a file. `-q` hides short messages, and `-U sfz` is the name of the login.",
            "Be careful: `fernpay.sql` deletes the database `fernpay` of an earlier run, and makes it again. It touches no other database.",
            "`source` reads a small file with the two consoles into your terminal. `consoles` opens both.",
            "`transfer savings main` sends the four commands of a transfer to the second console. `$1` and `$2` are the two names.",
            "Guess both sums before you run the box."],
  "code": sh(r"""
db() { docker compose -f env/postgres.yml "$@"; }
L01=sql/src/demo/resources/sfz/txn/l01/demo
db up -d --wait
db exec -T db psql -q -U sfz < $L01/fernpay.sql
source $L01/consoles.sh
consoles
transfer() {
  second "BEGIN;"
  second "UPDATE ivy SET balance = balance - 20
    WHERE name = '$1';"
  second "UPDATE ivy SET balance = balance + 20
    WHERE name = '$2';"
  second "COMMIT;"
}
echo "== from savings to main"
first "SELECT balance FROM ivy
  WHERE name = 'main';"
transfer savings main
first "SELECT balance FROM ivy
  WHERE name = 'savings';"
echo "== from main to savings"
second "UPDATE ivy SET balance = 50;"
first "SELECT balance FROM ivy
  WHERE name = 'main';"
transfer main savings
first "SELECT balance FROM ivy
  WHERE name = 'savings';"
first "SELECT sum(balance) FROM ivy;"
""")},
 "kill": {"title": "Kill a transfer in the middle", "minutes": 4,
  "steps": ["`kill_first` stops the program of the first console at once, with `kill -9`, and opens a new one. This is like a crash of your program.",
            "First with no `BEGIN`, and then with it. Guess the two balances after each crash.",
            "In the last part, the second console is in the middle of a transfer. Guess what the first one reads, before and after the `COMMIT`."],
  "code": sh(r"""
LOOK="SELECT * FROM ivy ORDER BY name;"
echo "== no BEGIN"
first "UPDATE ivy SET balance = 50;"
first "UPDATE ivy SET balance = balance - 20
  WHERE name = 'savings';"
kill_first
first "$LOOK"
echo "== with BEGIN"
first "UPDATE ivy SET balance = 50;"
first "BEGIN;"
first "UPDATE ivy SET balance = balance - 20
  WHERE name = 'savings';"
kill_first
first "$LOOK"
echo "== what others see"
second "BEGIN;"
second "UPDATE ivy SET balance = balance - 20
  WHERE name = 'savings';"
first "$LOOK"
second "UPDATE ivy SET balance = balance + 20
  WHERE name = 'main';"
second "COMMIT;"
first "$LOOK"
""")},
 "nights": {"title": "Two levels, and five nights", "minutes": 5,
  "steps": ["The first console reads two times in one transaction, and a transfer comes in between. First at the normal level, and then at Repeatable Read. Guess all four numbers.",
            "Then the demo runs the full report for five nights, two reports side by side: one at each level. `-q` hides the messages of Gradle, `-Pmain` is the name of the program, and `-Pargs` is the number of nights.",
            "`< /dev/null` keeps the program from reading the next lines that you paste. The demo needs about 20 seconds, and the first start needs more."],
  "code": sh(r"""
read_twice() {
  second "UPDATE ivy SET balance = 50;" > /dev/null
  first "$1"
  first "SELECT balance FROM ivy
    WHERE name = 'main';"
  transfer savings main > /dev/null
  echo "(20 dollars went from savings to main)"
  first "SELECT balance FROM ivy
    WHERE name = 'savings';"
  first "COMMIT;"
}
read_twice "BEGIN;"
read_twice "BEGIN ISOLATION LEVEL REPEATABLE READ;"
demo() {
  ./gradlew -q :sql:demo -Pargs="$2" \
    -Pmain=sfz.txn.l01.demo.$1 < /dev/null
}
demo ReportKt 5
""")},
 "acid": {"title": "A rule that is written, and one that is not", "minutes": 4,
  "steps": ["The first part takes 60 dollars out of an account with 50, in the middle of a transaction. Guess what the `COMMIT` answers.",
            "The next part takes 20 out, and puts 30 in. Guess if an error comes.",
            "Be careful: `db kill db` stops the database of this lab hard, like a loss of power for the program. Never do it with a real database. `db up` starts it again, and `consoles` opens new consoles."],
  "code": sh(r"""
echo "== a written rule"
first "UPDATE ivy SET balance = 50;"
first "BEGIN;"
first "UPDATE ivy SET balance = balance + 60
  WHERE name = 'main';"
first "UPDATE ivy SET balance = balance - 60
  WHERE name = 'savings';"
first "$LOOK"
first "COMMIT;"
echo "== no rule for the sum"
first "BEGIN;"
first "UPDATE ivy SET balance = balance - 20
  WHERE name = 'savings';"
first "UPDATE ivy SET balance = balance + 30
  WHERE name = 'main';"
first "COMMIT;"
first "SELECT sum(balance) FROM ivy;"
echo "== the database dies after COMMIT"
second "UPDATE ivy SET balance = 50;"
transfer savings main
db kill db
db up -d --wait
consoles
first "$LOOK"
first "SHOW synchronous_commit;"
""")},
 "levels": {"title": "Two programs write at the same moment", "minutes": 5,
  "steps": ["`lost` plays two programs at one level: both read main, then one writes 70, and the other one writes 40. Right is 60.",
            "`rule` plays two payments of 40. The rule says that 50 dollars must stay in both accounts together.",
            "Guess the last number of each part. An error is right in two of the four parts."],
  "code": sh(r"""
begin_both() {
  echo "== $1, $2"
  second "UPDATE ivy SET balance = 50;" > /dev/null
  first "BEGIN ISOLATION LEVEL $1;"
  second "BEGIN ISOLATION LEVEL $1;"
}
lost() {
  begin_both "$1" "one number"
  first "SELECT balance FROM ivy
    WHERE name = 'main';"
  second "SELECT balance FROM ivy
    WHERE name = 'main';"
  first "UPDATE ivy SET balance = 70
    WHERE name = 'main';"
  first "COMMIT;"
  second "UPDATE ivy SET balance = 40
    WHERE name = 'main';"
  second "COMMIT;"
  first "SELECT balance FROM ivy
    WHERE name = 'main';"
}
rule() {
  begin_both "$1" "two payments"
  first "SELECT sum(balance) FROM ivy;"
  second "SELECT sum(balance) FROM ivy;"
  first "UPDATE ivy SET balance = balance - 40
    WHERE name = 'main';"
  second "UPDATE ivy SET balance = balance - 40
    WHERE name = 'savings';"
  first "COMMIT;"
  second "COMMIT;"
  first "SELECT sum(balance) FROM ivy;"
}
lost "READ COMMITTED"
lost "REPEATABLE READ"
rule "REPEATABLE READ"
rule "SERIALIZABLE"
""")},
 "bank": {"title": "Count the refused payments, and the calls to the bank", "minutes": 4,
  "steps": ["The demo is `Refused.kt`, in the folder `labs/sql/src/demo/kotlin/sfz/txn/l01/demo`. Its function `atMostFive` is the loop of this part.",
            "First, eight programs make 8,000 payments for 1,000 customers, and then for only 10 customers. This needs about 15 seconds.",
            "Then the same payment of 20 dollars calls a small test bank: first inside the transaction, and then after `COMMIT`. Guess how many dollars the bank sends each time.",
            "At its end, the demo sets all balances back to the sum of their bookings."],
  "code": sh(r"""
demo RefusedKt all
""")},
 "normal": {"title": "One query that gives its rows in portions", "minutes": 3,
  "steps": ["The first command shows the level of a transaction that does not name one.",
            "`DECLARE ... CURSOR` opens one query, and `FETCH 1` gives its next row. Between the two rows, a transfer comes in. Guess the two balances, and remember that the level is the normal one.",
            "At the end, both consoles change the same row, and the database calculates. The second console waits for the first one. Here, `first` and `second` run one after the other, so you do not see the wait."],
  "code": sh(r"""
first "SHOW default_transaction_isolation;"
echo "== a cursor"
second "UPDATE ivy SET balance = 50;"
first "BEGIN;"
first "DECLARE report CURSOR FOR
  SELECT * FROM ivy ORDER BY name;"
first "FETCH 1 FROM report;"
transfer savings main > /dev/null
echo "(20 dollars went from savings to main)"
first "FETCH 1 FROM report;"
first "COMMIT;"
echo "== the database calculates"
second "UPDATE ivy SET balance = 50;"
first "UPDATE ivy SET balance = balance + 20
  WHERE name = 'main';"
second "UPDATE ivy SET balance = balance - 10
  WHERE name = 'main';"
first "$LOOK"
""")},
 "old": {"title": "Repair your five nights", "minutes": 4,
  "steps": ["`ask` sends one question to the database. `-d` is the name of the database, and `-c` runs one command. This box needs the nights of box 3.",
            "The first two questions prove that no money was lost: each transfer makes 0, and each balance is the sum of its bookings. Guess the two numbers for `wrong`.",
            "The last question shows each night again: the sum of the report, and the sum of all bookings before the report began.",
            "`close_consoles` closes both consoles. The last line, `down -v`, stops the database of the labs and deletes it with all its data. Leave this line out if you want to keep your other lessons in it."],
  "code": sh(r"""
ask() {
  db exec -T db psql -U sfz -d fernpay \
    -c "$1" < /dev/null
}
ask "SELECT count(*) AS transfers,
    count(*) FILTER (WHERE total <> 0) AS wrong
  FROM (SELECT sum(amount) AS total FROM bookings
    WHERE transfer > 0 GROUP BY transfer) t"
ask "SELECT count(*) AS accounts,
    count(*) FILTER (WHERE balance <> total)
      AS wrong
  FROM accounts JOIN (
    SELECT customer, name, sum(amount) AS total
    FROM bookings GROUP BY customer, name) b
  USING (customer, name)"
ask "SELECT report, level, total AS printed,
    (SELECT sum(amount) FROM bookings
     WHERE at < began) AS repaired
  FROM reports ORDER BY report"
close_consoles
db down -v
""")},
}
AFTER = {
 "start": "50 + 30 = 80, and then 50 + 70 = 120. The last line asks for the sum in one query, and it is 100. So no dollar is missing.",
 "kill": "With no `BEGIN`, 20 dollars are gone. With `BEGIN`, both accounts have 50 again. And the first console never reads 50 and 30 while the transfer is open.",
 "nights": "At the normal level, 50 and 30. At Repeatable Read, 50 and 50. Your nights can be different, because the transfers come by chance. Some nights at Read Committed are right by luck. Repeatable Read is right each time.",
 "acid": "After the error, `COMMIT` answers `ROLLBACK`, and nothing is saved. The sum of 110 is saved with no error. After the hard stop, the transfer is still there: 70 and 30.",
 "levels": "40, 70, 20 and 60. At Read Committed, 20 dollars are lost. At Repeatable Read, the late program is refused, but the two payments both pass. Only Serializable refuses one of them.",
 "bank": "Your numbers are different each time. With few customers, many more payments are refused, because they meet on the same rows. The bank gets two calls in both lines, but with the number of the order it sends only 20 dollars.",
 "normal": "Both rows of the cursor have 50, also at Read Committed, because it is one query with one snapshot. The last balance of main is 50 + 20 - 10 = 60.",
 "old": "Both `wrong` are 0. In the last table, `repaired` is 100000 for each night, also where `printed` is wrong. Your number of transfers is different.",
}
if (RUNS / "boxes.log").exists():      # the real output of each box, in the order of the page
    boxes = re.split(r"== box \d+\n", log("boxes.log"))[1:]
    for (k, t), out in zip(TRIES.items(), boxes): t["expect"] = "```text\n" + out.strip("\n") + "\n```\n\n" + AFTER[k]
else:
    for k, t in TRIES.items(): t["expect"] = AFTER[k]

D = lambda t, u, k="docs": {"title": t, "url": u, "kind": k}
ISO = D("PostgreSQL 18: Transaction isolation", PG + "transaction-iso.html")
REFS = {
 "tutorial": [D("PostgreSQL 18 tutorial: Transactions", PG + "tutorial-transactions.html")],
 "tutorial2": [D("PostgreSQL 18: BEGIN", PG + "sql-begin.html")],
 "iso": [ISO],
 "commit": [D("PostgreSQL 18: Asynchronous commit", PG + "wal-async-commit.html"), D("PostgreSQL 18: Constraints", PG + "ddl-constraints.html")],
 "retry": [D("PostgreSQL 18: Serialization failure handling", PG + "mvcc-serialization-failure-handling.html")],
 "others": [D("MySQL 8.4: Consistent nonlocking reads", "https://dev.mysql.com/doc/refman/8.4/en/innodb-consistent-read.html"),
            D("Oracle 19c: Data concurrency and consistency", "https://docs.oracle.com/en/database/oracle/oracle-database/19/cncpt/data-concurrency-and-consistency.html"),
            D("SQL Server: SET TRANSACTION ISOLATION LEVEL", "https://learn.microsoft.com/en-us/sql/t-sql/statements/set-transaction-isolation-level-transact-sql"),
            D("Hermitage: testing transaction isolation levels", HERMITAGE, "read")],
 "ddia": [D("Designing Data-Intensive Applications, 2nd edition, chapter 8 (Kleppmann and Riccomini)", "https://dataintensive.net/", "read")],
}
FIGS = {"eighty": F.EIGHTY, "killed": F.KILLED, "nights": F.NIGHTS, "refuse": F.REFUSE, "order": F.ORDER, "map": F.MAP}

L = {
 "id": "txn-01",
 "format": 2,
 "title": "What a transaction promises: ACID and isolation levels",
 "film": "txn-01",
 "terminal": {"dir": "labs"},
 "minutes": 75,
 "lead": "Each night, a report adds up all accounts, and on many nights, some dollars are missing. In the morning, the same report is right. The money was never gone.",
 "goal": "By the end, you can put changes that belong together into one transaction. You can say what each isolation level of PostgreSQL lets through. And you can write a loop that repeats a refused transaction, and pays one time only.",
 "before": [
  {"id": "sql-10", "idea": "A program opens a connection to the database and sends its commands there. A transaction holds changes that belong together."},
  {"id": "store-06", "idea": "A database writes each change into its log before it changes the table. After a crash, it reads the log and makes the changes again."},
  {"id": "sql-02", "idea": "A table has rules. `CHECK` refuses a row with a wrong value, and `UNIQUE` refuses a value that is there already."}
 ],
 "warmup": {
  "q": "Ivy has 50 dollars in her main account and 50 in her savings. A report reads main. Then 20 dollars go from savings to main. Then the report reads savings. Which sum does it print?",
  "options": ["100, because the money only moved", "80, because it read main before and savings after the transfer", "120, because it counted the 20 dollars two times", "It gets an error, because a row changed"],
  "answer": 1,
  "why": "Main was 50 at the first read, and savings was 30 at the next one: 50 + 30 = 80. The 20 dollars are in no number. No error comes, because each query alone is right. In the other direction, the sum is 120."
 },
 "sections": T.sections(FIGS, TRIES, REFS),
 "analogy": T.ANALOGY,
 "in_your_world": "Look for a report, an export or a dashboard that reads with more than one query. Look also for a program that reads a total first, and then writes one row.\n\nRun `SHOW default_transaction_isolation;` on your PostgreSQL. If nobody changed it, it says `read committed`. Then each query of your report has a snapshot of its own. Put the queries into one transaction at Repeatable Read, and compare both sums on a busy day.",
 "mistake": "The usual mistake is to send only the failed command again after 40001. Its number comes from the old snapshot, so the lost change is back. Call `rollback()`, and begin again from `BEGIN`, with all queries. The next mistake is a call to a bank or a mail inside the loop: each try sends it again. Save an order in the transaction, and call after `COMMIT`, with its number.",
 "compare": {
  "title": "The same name, and other work",
  "head": ["Level", "Database", "Lost change", "Two payments break a rule"],
  "rows": [["Read Committed", "PostgreSQL, Oracle, SQL Server", "possible", "possible"],
           ["Repeatable Read", "PostgreSQL", "refused", "possible"],
           ["Repeatable Read", "MySQL InnoDB", "possible", "possible"],
           ["Serializable", "Oracle", "refused", "possible"],
           ["Serializable", "PostgreSQL, MySQL, SQL Server", "stopped", "stopped"]],
  "note": "The lines of PostgreSQL are measured here. The others are from the table of Hermitage, a set of tests by Martin Kleppmann. For PostgreSQL, Oracle and SQL Server, Read Committed is the normal level, and for MySQL it is Repeatable Read."
 },
 "worked": {
  "title": "One payment, and each error that it can get",
  "steps": [
   {"say": "A payment of Ivy runs in the loop. These are the errors that it can see, with their codes.", "lang": "text",
    "code": "40001  could not serialize\n40P01  deadlock detected\n08006  the connection broke\n23505  duplicate key value\n23514  violates check"},
   {"say": "For each error, ask one question: is the payment saved? With 40001 and 40P01, nothing is saved. With a code that begins with 08, nobody knows, because the connection can break after the COMMIT. With 23514, a rule is broken, and it will be broken again.", "lang": "text",
    "code": "40001  not saved  begin again\n40P01  not saved  begin again\n08006  not known  same number\n23505  it is there  read it\n23514  not saved  show error"},
   {"say": "The code 08006 needs the number of the payment. The first try was saved, and only its answer got lost. The next try sends the same number, and the UNIQUE rule refuses it. This error breaks the transaction, so first comes ROLLBACK. Then the program reads the saved row, and Ivy pays one time.", "lang": "text",
    "code": "try 1: INSERT 7001\n  saved, answer lost\ntry 2: INSERT 7001\n  23505, it is there\n  ROLLBACK\n  SELECT 7001: 20, done"}
  ]
 },
 "lab": {
  "title": "Stop the double withdrawal, then write the loop",
  "minutes": 15,
  "needs": ["Docker"],
  "files": [f"{LAB}/main/resources/sfz/txn/l01/withdraw.sql", f"{LAB}/main/kotlin/sfz/txn/l01/Retry.kt"],
  "run": "./gradlew :sql:test --tests 'sfz.txn.l01.*'",
  "steps": [
   "Run the tests from the `labs` folder. Before your work, 7 of the 10 tests fail. They run your SQL file in two consoles at the same time.",
   "Read `withdraw.sql`. Ivy is customer 9 here, with 5,000 cents in account 109 and in 209. One account can go below zero, but not both together.",
   "Repair `withdraw.sql`: change its level, or lock the rows of the rule before the UPDATE. Run the tests.",
   "Write `serializable` in `Retry.kt`. Its comment says what it must do: no autocommit, the level Serializable, the work, COMMIT, and a new try after 40001 and 40P01.",
   "Run the tests until all 10 pass. The last one runs two real withdrawals at the same time."
  ],
  "hints": [
   "`BEGIN ISOLATION LEVEL SERIALIZABLE;` repairs the first file with one line. The tests begin again after 40001, and the new try sees the first withdrawal.",
   "The way with a lock stays at Read Committed. Before the UPDATE: `SELECT 1 FROM accounts WHERE customer_id = (SELECT customer_id FROM accounts JOIN withdrawal USING (account_id)) FOR UPDATE;`",
   "In `serializable`, call `conn.commit()` inside the `try`. Catch `SQLException`, call `rollback()`, and throw the error again, unless `e.sqlState` is 40001 or 40P01 and tries are left."
  ],
  "done_when": "All 10 tests in `IsolationTest` pass."
 },
 "drill": {
  "title": "The table of the levels, with the page closed",
  "minutes": 4,
  "prompt": "Close the page. Write what happens at the three levels of PostgreSQL. Take four cases: a change before its COMMIT, a later query, two programs that write one number, and two payments that break a rule together. Then write one sentence: when is it safe to send a payment again, after the answer to COMMIT got lost?",
  "answer": {"lang": "text", "src": "RC: Read Committed\nRR: Repeatable Read\nS:  Serializable\n\n              RC    RR    S\nearly look    no    no    no\nnew values    yes   no    no\nlost change   yes   40001 40001\nbroken rule   yes   yes   40001\n\nIt is safe if each try sends\nthe same number, and a UNIQUE\nrule takes it only one time."}
 },
 "recap": [
  "A report with many queries reads many moments. If money moves in between, its sum is wrong, with no error.",
  "A transaction makes all its changes count, or none. A crash before `COMMIT` takes nothing away.",
  "Read Committed takes a new snapshot for each query. Repeatable Read takes one, with the first query, and keeps it.",
  "ACID promises the rules that you wrote, and only as much isolation as your level.",
  "Two payments can each be right and break a rule together. Only Serializable refuses one of them, with 40001.",
  "After 40001, begin again from `BEGIN`, at most five times. Call the bank after `COMMIT`, with the number of the order."
 ],
 "quiz": [
  {"q": "At Read Committed, a transaction counts the bookings of an account two times. Between the two counts, another program adds a booking and commits. What does the later count return?",
   "options": ["The same as the first: a transaction sees one moment", "One more than the first: each query takes a new snapshot", "An error, because rows changed while it ran", "The same as the first, if the transaction began with BEGIN"],
   "answer": 1,
   "why": "Read Committed takes a new snapshot for each query, so the later count sees the new booking. `BEGIN` does not change this. At Repeatable Read, both counts are equal."},
  {"q": "A new database says \"Full ACID\" on its home page. Two requests read the total of one customer, and each takes money from a different account. What do these words tell you about them?",
   "options": ["They work as if they ran one after the other", "They cannot lose a change, because of the I in ACID", "Nothing yet: find out what its normal level lets through", "Nothing can go wrong if both run in a transaction"],
   "answer": 2,
   "why": "ACID promises some isolation, and does not say which level. In PostgreSQL, the normal level is Read Committed, and two such payments both passed in the test. Look for the normal level, and for its limits in the manual."},
  {"q": "A transaction at Repeatable Read fails at its third command with 40001. What must the program do?",
   "options": ["Call rollback, and run all of it again from BEGIN", "Send the third command again in the same transaction", "Send only this command at Read Committed", "Nothing, because PostgreSQL repeats it by itself"],
   "answer": 0,
   "why": "After an error, the transaction takes only `ROLLBACK`. And the numbers that it read are old. So the new try must read again too. Only the last command again writes a number from the old snapshot."},
  {"q": "A shop can take at most 1,000 dollars a day. On Oracle at Serializable, each payment adds up the payments of today, and saves a new one if it fits. Two card machines pay at the same moment. What can happen?",
   "options": ["Nothing bad, because Serializable stops all such cases", "One INSERT always fails with an error", "The later SELECT waits until the first transaction commits", "Both are saved, and the shop is over its limit"],
   "answer": 3,
   "why": "In Hermitage, Serializable of Oracle works with one snapshot. Both payments read the same total and add different rows, so no row has two writers. Let each payment lock one row that all of them need, for example the row of the shop."},
  {"q": "A program sends COMMIT for a payment, and the connection breaks. The error has the code 08006. What must it do?",
   "options": ["Pay again with a new number, because the old try failed", "Pay again with the same number, and a UNIQUE rule on it", "Tell the customer that nothing was paid", "Send COMMIT again on a new connection"],
   "answer": 1,
   "why": "The payment can be saved already, and only the answer is lost. With the same number, the database saves it if it is not there, and finds it if it is. A new number can pay two times. A `COMMIT` on a new connection saves nothing, because a transaction lives in one connection.",
   "from": "sql-09"}
 ],
 "terms": [
  {"term": "Transaction", "plain": "A group of changes and queries between BEGIN and COMMIT. All of its changes count, or none."},
  {"term": "Autocommit", "plain": "Each command is a transaction of its own. This is the normal way of psql and of a new JDBC connection."},
  {"term": "ACID", "plain": "Four promises: atomic, consistent, isolated, durable."},
  {"term": "Snapshot", "plain": "All rows as they were committed at one moment. A query reads from it, and sees nothing that came later."},
  {"term": "Isolation level", "plain": "It says how much a transaction sees from the work of others, and what the database refuses."},
  {"term": "Lost change", "plain": "Two programs read one number and both write it. The later one writes over the first one. Also: lost update."},
  {"term": "Serializable", "plain": "The strongest level: the result is as if the transactions ran one after the other."},
  {"term": "40001", "plain": "The code for a refused transaction: nothing was saved, begin again. Also: serialization failure."}
 ],
 "explain_back": {
  "prompt": "A colleague says: \"Our report runs in a transaction, and PostgreSQL has ACID. So its sum must be right.\" Explain in some sentences why this can be wrong, and what you change.",
  "answer": "BEGIN and COMMIT make the changes of a transaction complete, but a report changes nothing. What it sees depends on its level. The normal level of PostgreSQL is Read Committed, and there, each query has a snapshot of its own. If a transfer comes between two queries, the report reads one account before it and one after it. So money is missing, or it is counted two times. I begin the report at Repeatable Read. Then all queries read from one snapshot. If the report needs only the sum, one query is enough."
 },
 "deeper": {
  "minutes": 8,
  "body": "A report at Repeatable Read never gets 40001 if it only reads. At Serializable, also a report can be refused. PostgreSQL has a special form for it: `BEGIN ISOLATION LEVEL SERIALIZABLE READ ONLY DEFERRABLE`. It waits at its start until it has a safe snapshot, and then nothing refuses it.\n\nIs a report at Repeatable Read always as if one after the other? No. In rare cases, it sees a state that no order of the writers explains. The documentation of PostgreSQL shows it with a list that is closed, and one late entry. For a sum of accounts with complete transfers, one snapshot is enough.\n\nAt Read Committed, an `UPDATE` has its own rule. It waits for a row that somebody else is about to change, takes the newest value, and checks its `WHERE` again. So `balance = balance - 10` loses nothing. A number that your program calculated before is not checked.\n\nSerializable notes what each transaction reads, and it sometimes notes more than one row at a time. So it also refuses some transactions that do no harm. The lesson \"Concurrency control: locks, deadlocks and SSI\" shows how this works."
 },
 "sources": [
  {"title": "PostgreSQL 18: Transaction isolation", "url": PG + "transaction-iso.html"},
  {"title": "PostgreSQL 18: Serialization failure handling", "url": PG + "mvcc-serialization-failure-handling.html"},
  {"title": "PostgreSQL 18: Asynchronous commit", "url": PG + "wal-async-commit.html"},
  {"title": "MySQL 8.4: Consistent nonlocking reads", "url": "https://dev.mysql.com/doc/refman/8.4/en/innodb-consistent-read.html"},
  {"title": "Hermitage: testing transaction isolation levels", "url": HERMITAGE}
 ]
}
L["stage"] = STAGE
dest = ROOT / "content/lessons/txn-01.json"
dest.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(dest.relative_to(ROOT), [len(s["body"].split()) for s in L["sections"]])
