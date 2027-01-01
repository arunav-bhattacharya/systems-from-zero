"""Lesson dist-05, the page of the film "He took the lock of somebody else" (brief/FILM.md). Run: python3 brief/gen/dist05.py

The running example is the one of the film: the job "invoices for November" on three servers, 4,000 customers, a lock with a limit of 30 seconds and a job of 40.
The boxes use a small copy of it in Docker (labs/env/night.yml), ten times quicker. The lab is a lock in Java and a store in Kotlin (labs/redis, package sfz.dist.l05).
Each output is from a run with Redis 8.10.3, PostgreSQL 18.7 and Python 3.14 in Docker on a Mac (Apple M2 Max), 1 January 2027 (brief/runs/dist-05), or from
arithmetic, or from a source that the text names. EXPECT comes from the log of the boxes (brief/runs/dist-05/boxes.log).
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
import dist05_parts as T
import dist05_figs as F
from dist05_stage import STAGE

read = lambda p: (ROOT / p).read_text()
lab = "labs/redis/src"
RUNS = ROOT / "brief/runs/dist-05"
PG = "https://www.postgresql.org/docs/18/"
REDIS_LOCKS = "https://redis.io/docs/latest/develop/clients/patterns/distributed-locks/"
KLEPPMANN = "https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html"
ANTIREZ = "https://antirez.com/news/101"
JEPSEN = "https://jepsen.io/analyses/etcd-3.4.3"
REDISSON = "https://redisson.pro/docs/data-and-services/locks-and-synchronizers/"
KERNEL = "https://docs.kernel.org/networking/ip-sysctl.html"
STRIPE = "https://docs.stripe.com/api/idempotent_requests"
for n in ("night", "lock", "repairs", "redis", "rule", "database", "repair", "order", "silent"):
    if "--draft" not in sys.argv: assert (RUNS / f"{n}.log").read_text().rstrip().endswith(f"== end of {n}.sh"), n


def sh(src):
    return {"lang": "bash", "title": "terminal", "src": src.strip() + "\n"}


TRIES = {
 "start": {"title": "Three servers, and no lock", "minutes": 4,
  "steps": ["Open a terminal in the `labs` folder. Docker must be on. Keep this terminal for all boxes, and use these commands only here.",
            "`-f` names the file that describes the parts. `up -d --wait` starts them in the background, and waits until all are ready. The first start can download three official images: Redis, PostgreSQL and Python.",
            "`\"$@\"` stands for all words after the name of a function. `--progress quiet` hides the messages of Docker. The `<` before `/dev/null` keeps a command from eating the next lines that you paste.",
            "`exec db psql` opens the console of PostgreSQL in the part `db`. `-T` runs it without a screen of its own, `-U sfz` is the login, `-d` names the database, and `-c` runs one command. `-q` hides short messages, and `-At` prints only the values.",
            "Be careful: `night` deletes all invoices, letters and locks of this lab. `TRUNCATE` empties a table, `RESTART IDENTITY` begins its numbers with 1 again, and `FLUSHALL` empties Redis. Never use them on real data.",
            "Then `night` sets two o'clock to three seconds from now, and the speed to 10.",
            "`servers` starts the job on all three servers, waits for them, and sorts the log by time. In `sort`, `-k1,1` means the first word, and `-s` keeps the order of equal times.",
            "The words after `servers` choose the repairs, and `nolock` means no lock. `press` sends a command to the print company, and `letters` counts what it got.",
            "Guess first: how many letters for 4,000 customers?"],
  "code": sh(r"""
dc() {
  docker compose --progress quiet \
    -f env/night.yml "$@" < /dev/null
}
dc up -d --wait
sql() {
  dc exec -T db psql -U sfz -q -At -c "$1"
}
press() {
  dc exec -T db psql -U sfz -d print \
    -q -At -c "$1"
}
night() {
  sql "TRUNCATE invoices, payments, jobs
    RESTART IDENTITY"
  press "TRUNCATE letters RESTART IDENTITY"
  dc exec -T redis redis-cli FLUSHALL
  sql "UPDATE night SET speed = 10,
    start = clock_timestamp()
      + interval '3 s'"
}
servers() {
  ( for s in one two three; do
      dc exec -T $s python job.py $s "$@" &
    done; wait ) | sort -s -k1,1
}
letters() {
  press "SELECT 'letters each: ' || n
      || ', customers: ' || count(*)
    FROM (SELECT count(*) AS n FROM letters
      GROUP BY customer) c
    GROUP BY n ORDER BY n"
}
sql "DROP INDEX IF EXISTS one_invoice"
night
servers nolock
letters
""")},
 "lock": {"title": "Take the lock, and play the night", "minutes": 5,
  "steps": ["`DROP INDEX IF EXISTS`, also in the first box, takes the rule of part 7 away, if an earlier run made it. Do this only in this lab.",
            "`red` sends one command to Redis. `--no-raw` shows the kind of the answer, for example `(integer)` or `(nil)`.",
            "`DEL` deletes the entry of this lab. `PTTL` shows how many milliseconds are left. -1 means no limit, and -2 means that the entry is not there.",
            "First a lock with no limit, and then one with two seconds. Guess the answer of each `SET`.",
            "Then the night of November, with no repair. `servers` with no word after it is the program of this night: a lock with a limit, and a simple `DEL` at the end.",
            "Look for the second at which two servers are at work."],
  "code": sh(r"""
red() {
  dc exec -T redis redis-cli --no-raw "$@"
}
sql "DROP INDEX IF EXISTS one_invoice"
red DEL lock:invoices
red SET lock:invoices one NX
red SET lock:invoices two NX
red PTTL lock:invoices
red DEL lock:invoices
red SET lock:invoices one NX PX 2000
red SET lock:invoices two NX PX 2000
sleep 2.1
red PTTL lock:invoices
red SET lock:invoices two NX PX 2000
night
servers
letters
""")},
 "mark": {"title": "Delete only your own lock", "minutes": 4,
  "steps": ["First the gap. `GET` shows the own mark `6f1e`. Then the limit of two seconds ends, and server two writes `9c22`: guess the answer of `DEL`.",
            "`LOOK` holds the script. `EVAL` runs it: the 1 says that one name of an entry follows, and the last word is the mark.",
            "`DELEX ... IFEQ` is the same in one command. It needs Redis 8.4 or newer.",
            "Then the night with the repair `mark`. Find the line in which server one deletes nothing."],
  "code": sh(r"""
sql "DROP INDEX IF EXISTS one_invoice"
red DEL lock:invoices
red SET lock:invoices 6f1e NX PX 2000
red GET lock:invoices
sleep 2.1
red SET lock:invoices 9c22 NX PX 30000
red DEL lock:invoices
red SET lock:invoices 9c22 NX PX 30000
LOOK="if redis.call('GET', KEYS[1]) == ARGV[1]
then return redis.call('DEL', KEYS[1])
end return 0"
red EVAL "$LOOK" 1 lock:invoices 6f1e
red DELEX lock:invoices IFEQ 6f1e
red GET lock:invoices
red EVAL "$LOOK" 1 lock:invoices 9c22
night
servers mark
letters
""")},
 "helper": {"title": "The helper, and a silent Redis", "minutes": 4,
  "steps": ["The repair `helper` starts a second thread in each program. Count its messages in the log.",
            "In the other night, only server one works. `( ... ) &` runs commands beside the next one. After 1.2 seconds of the night, `pause` stops Redis, and `unpause` lets it go on four seconds later.",
            "`night` comes three seconds before two o'clock, so `sleep 4.2` ends at second 12 of the night.",
            "Guess at which second of the night the job stops. Your terminal can print a line with a number for `&`."],
  "code": sh(r"""
night
servers mark helper
letters
night
( sleep 4.2; dc pause redis
  sleep 4; dc unpause redis ) &
dc exec -T one python job.py one mark helper
wait
letters
""")},
 "stop": {"title": "Stop server one for a minute", "minutes": 5,
  "steps": ["`kill -STOP` stops a program at once, and `kill -CONT` lets it go on. The program notices nothing. Its number stands in the file `/tmp/pid`.",
            "`sleepy` does this to server one: from about second 22 to second 82 of the night.",
            "The first night has the mark and the helper. Guess how many customers get two letters.",
            "The other night also has the repair `number`. Find `UPDATE 0`, and the customer with whom the next server begins.",
            "The last line shows the row of the job: month, how far it is, the highest number, and if it is done."],
  "code": sh(r"""
sql "DROP INDEX IF EXISTS one_invoice"
sleepy() {
  dc exec -T one sh -c 'sleep 5
    kill -STOP $(cat /tmp/pid); sleep 6
    kill -CONT $(cat /tmp/pid)'
}
night
sleepy &
servers mark helper
letters
night
sleepy &
servers mark helper number
letters
sql "SELECT * FROM jobs"
""")},
 "key": {"title": "A crash after the letters", "minutes": 4,
  "steps": ["`sql \"CREATE UNIQUE INDEX ...\"` adds the rule of the next part, because the repair `rule` needs it. `IF NOT EXISTS` lets you run the box again.",
            "`dies2` lets server one die after it sent the letters 1,401 to 1,500, and before it notes this.",
            "The invoices of these 100 customers are still `open`. Guess how many new letters come when they are sent again.",
            "`again.py 1` takes each invoice that is open for more than one second. In real life, take some minutes.",
            "Then server two does the rest of the job, and the last line counts all letters."],
  "code": sh(r"""
sql "TRUNCATE invoices RESTART IDENTITY"
sql "CREATE UNIQUE INDEX IF NOT EXISTS
  one_invoice ON invoices (customer, month)
  WHERE state <> 'cancelled'"
night
dc exec -T one python job.py one \
  nolock rule dies2
letters
sql "SELECT state, count(*) FROM invoices
  GROUP BY state ORDER BY state"
sleep 1.1
dc exec -T two python again.py 1
dc exec -T two python job.py two \
  nolock rule
letters
""")},
 "rule": {"title": "No lock, and a lock in PostgreSQL", "minutes": 5,
  "steps": ["The first command adds the rule, if it is not there (`IF NOT EXISTS`).",
            "Then all three servers begin at two o'clock, with no lock. Only the rule and the keys protect the customers. Guess the sum of the three numbers of invoices.",
            "`save` tries to save the invoice of Paula one more time. With no `-q`, `psql` prints `INSERT 0 1` for a new row, and `INSERT 0 0` for none. The last number counts the rows.",
            "`dblock` takes the lock in PostgreSQL in place of Redis. `kill -KILL` ends the program of server one at about second 22.",
            "Look how long the lock stays after this."],
  "code": sh(r"""
sql "CREATE UNIQUE INDEX IF NOT EXISTS
  one_invoice ON invoices (customer, month)
  WHERE state <> 'cancelled'"
night
servers nolock rule
letters
save() {
  dc exec -T db psql -U sfz -c "
    INSERT INTO invoices
      (customer, month, amount, state)
    VALUES (1500, '2026-11', 310, 'open')
    ON CONFLICT (customer, month)
      WHERE state <> 'cancelled'
      DO NOTHING"
}
save
night
dc exec -T one sh -c 'sleep 5
  kill -KILL $(cat /tmp/pid)' &
servers dblock rule
letters
""")},
 "repair": {"title": "Repair the double invoices", "minutes": 6,
  "steps": ["Be careful: `DROP INDEX` takes the rule away, so that the night of November can come again. Do this only in this lab.",
            "The `INSERT` plays the customers: 1 to 2,500 pay one invoice, and 2,501 to 2,640 pay both. `n` numbers the invoices of each customer.",
            "`rule` tries to add the rule. Guess what the database says before the repair.",
            "`cancel` keeps one invoice for each customer and month: a paid one if there is one, or else the first. `x.n > 1` are all others.",
            "`back` gives the money for paid and cancelled invoices back. Its key lets each payment go back only one time. Both run two times.",
            "Be careful: the last line, `down -v`, stops all parts of this lab, and deletes them with all their data. To run a box again after this, begin with box 1."],
  "code": sh(r"""
sql "DROP INDEX IF EXISTS one_invoice"
night
servers
letters
sql "INSERT INTO payments
  SELECT 'pay-' || id, id, amount
  FROM (SELECT *, row_number() OVER
      (PARTITION BY customer ORDER BY id) n
    FROM invoices) i
  WHERE customer <= 2500 AND n = 1
     OR customer BETWEEN 2501 AND 2640"
p() {
  dc exec -T db psql -U sfz -c "$1" 2>&1
}
rule() {
  p "CREATE UNIQUE INDEX one_invoice
    ON invoices (customer, month)
    WHERE state <> 'cancelled'"
}
cancel() {
  p "UPDATE invoices i SET state = 'cancelled'
    FROM (SELECT v.id, row_number() OVER
        (PARTITION BY customer, month
         ORDER BY p.key IS NULL, v.id) n
      FROM invoices v LEFT JOIN payments p
        ON p.invoice = v.id
      WHERE v.state <> 'cancelled') x
    WHERE i.id = x.id AND x.n > 1"
}
back() {
  p "INSERT INTO payments
      (key, invoice, amount)
    SELECT 'back-' || i.id, i.id, -p.amount
    FROM invoices i JOIN payments p
      ON p.key = 'pay-' || i.id
    WHERE i.state = 'cancelled'
    ON CONFLICT (key) DO NOTHING"
}
rule
cancel; back
cancel; back
rule
dc down -v
""")},
}
AFTER = {
 "start": "Three times the same work: each customer has three letters. A line with `NOTICE` says that there was no rule to take away. The `OK` is the answer of `FLUSHALL`.",
 "lock": "With no limit, `PTTL` prints -1. After two seconds, the lock is gone, and `PTTL` prints -2. In the night, server two begins at second 30, and server one is still at work. Then `DEL` prints 1, and server three gets in. Who of the two waiting servers is first can change.",
 "mark": "The simple `DEL` prints 1, and the lock of server two is gone. The script and `DELEX` print 0, and `9c22` stays. In the night, server one gets a 0 too. But each customer still has two letters, because the job is longer than the limit.",
 "helper": "With the helper, each customer has one letter. In the other night, the job stops before the lock is gone, so not all customers have a letter. The next server can go on. Your seconds can be a little different.",
 "stop": "In the first night, the next server begins with customer 1, so about 2,100 customers get two letters. Server one can also send 100 more after its stop. In the other one, the next server goes on where server one stopped. The write with 1 gets `UPDATE 0`, because the row has a higher number.\n\nThe count begins with 1 here, because `night` empties Redis. The last line shows 3: the third holder wrote its number too, and then saw that the work was done. Your customers can be a little different.",
 "key": "100 invoices are open, and no new letter goes out: the print company knows the keys. At the end, each customer has one letter.",
 "rule": "The sum is 4,000, and each customer has one letter. One server can make all, or they share them. The invoice of Paula is there already, so `INSERT 0 0`. In the other night, server one dies, and another one gets the lock at once, with no wait for a limit.",
 "repair": "The rule cannot go in first. The repair cancels 4,000 invoices and gives money back to 140 customers. The next run changes nothing, and then the rule goes in. The customer in the line `DETAIL` can be another one.",
}
if (RUNS / "boxes.log").exists():      # the real output of each box, in the order of the page
    boxes = re.split(r"== box \d+\n", (RUNS / "boxes.log").read_text())[1:]
    for (k, t), out in zip(TRIES.items(), boxes): t["expect"] = "```text\n" + out.replace("== end of the boxes", "").strip("\n") + "\n```\n\n" + AFTER[k]
else:
    for k, t in TRIES.items(): t["expect"] = AFTER[k]

D = lambda t, u, k="docs": {"title": t, "url": u, "kind": k}
REFS = {
 "job": [D("Distributed locks with Redis (Redis docs)", REDIS_LOCKS)],
 "set": [D("SET: NX and PX (Redis docs)", "https://redis.io/docs/latest/commands/set/")],
 "script": [D("DELEX (Redis docs)", "https://redis.io/docs/latest/commands/delex/"), D("EVAL (Redis docs)", "https://redis.io/docs/latest/commands/eval/")],
 "helper": [D("Locks and synchronizers (Redisson docs)", REDISSON)],
 "number": [D("How to do distributed locking (Martin Kleppmann)", KLEPPMANN, "read")],
 "lost": [D("How to do distributed locking (Martin Kleppmann)", KLEPPMANN, "read"), D("Is Redlock safe? (antirez)", ANTIREZ, "read")],
 "pg": [D("PostgreSQL 18: advisory locks", PG + "explicit-locking.html#ADVISORY-LOCKS"), D("PostgreSQL 18: INSERT, ON CONFLICT", PG + "sql-insert.html")],
 "index": [D("PostgreSQL 18: partial unique index", PG + "indexes-partial.html")],
}
FIGS = {"night": F.NIGHT, "limit": F.LIMIT, "delete": F.DELETE, "helper": F.HELPER, "number": F.NUMBER, "lost": F.LOST, "rule": F.RULE, "repair": F.REPAIR}

# ------------------------------------------------------------------ code for the compare, the worked example and the drill (the lab: the job "settle" writes a payout file)
ACQ_J = """Optional<RedisLock.Lease> lease =
    lock.tryAcquire("settle",
        Duration.ofSeconds(30));
// another server does it
if (lease.isEmpty()) return;
try {
  String file =
      buildPayoutFile("batch-118");
  // the store checks the number
  boolean written = ledger.write(
      "batch-118",
      lease.get().fence(), file);
  if (!written)
    log.warn("old number, not saved");
} finally {
  // only the own lock
  lock.release(lease.get());
}"""
ACQ_K = """inline fun <T> RedisLock.withLock(
    resource: String,
    lease: Duration,
    block: (RedisLock.Lease) -> T
): T? {
  // null: another server does it
  val held =
      tryAcquire(resource, lease)
          .orElse(null) ?: return null
  try {
    return block(held)
  } finally {
    // only the own lock
    release(held)
  }
}

lock.withLock("settle",
    Duration.ofSeconds(30)) { lease ->
  // the store checks the number
  val written = ledger.write(
      "batch-118", lease.fence(),
      buildPayoutFile("batch-118"))
  if (!written)
    log.warn("old number, not saved")
}"""
REL_J = """static final String RELEASE = \"\"\"
    if redis.call('GET', KEYS[1])
        == ARGV[1] then
      return redis.call('DEL', KEYS[1])
    end
    return 0
    \"\"\";

boolean release(
    String key, String token) {
  Object deleted = redis.eval(RELEASE,
      List.of(key), List.of(token));
  return Long.valueOf(1)
      .equals(deleted);
}

// Redis 8.4: DELEX key IFEQ token
boolean releaseInOne(
    String key, String token) {
  return redis.delex(key,
    CompareCondition.valueEq(token)
  ) == 1;
}
// GET, then DEL: the limit can end
// in between, and DEL hits the next
// lock."""
REL_K = """val RELEASE = \"\"\"
    if redis.call('GET', KEYS[1])
        == ARGV[1] then
      return redis.call('DEL', KEYS[1])
    end
    return 0
    \"\"\".trimIndent()

fun release(
    key: String, token: String) =
  redis.eval(RELEASE,
      listOf(key), listOf(token)) == 1L

// Redis 8.4: DELEX key IFEQ token
fun releaseInOne(
    key: String, token: String) =
  redis.delex(key,
    CompareCondition.valueEq(token)
  ) == 1L
// GET, then DEL: the limit can end
// in between, and DEL hits the next
// lock."""

# ------------------------------------------------------------------ the record
L = {
 "id": "dist-05",
 "format": 2,
 "title": "Leases, locks and fencing tokens",
 "film": "dist-05",
 "terminal": {"dir": "labs"},
 "minutes": 75,
 "lead": "Paula gets two letters with the same invoice. Only one server may do the job of the night, and it had a lock. But the lock ended after 30 seconds, and the job needed 40.",
 "goal": "By the end, you can build a lock for many servers, and name the fault that each repair stops. You can let the database refuse an old holder. And you can say when a rule in a table is better than a lock.",
 "before": [
  {"id": "dist-01", "idea": "No answer does not mean no. A key for each piece of work makes a second try harmless."},
  {"id": "dist-04", "idea": "A program can stop at any line, go on later, and notice nothing."},
  {"id": "txn-02", "idea": "`UPDATE 0` is no error. The program must look at it."}
 ],
 "warmup": {
  "q": "Server one has a lock with a limit of 30 seconds. Its job needs 40, so server two gets the lock at second 30. At second 40, server one sends `DEL lock:invoices`. What does Redis do?",
  "options": ["It answers 0, because the lock belongs to server two",
              "It answers 1, and the lock of server two is gone",
              "It gives an error, because server one has no lock any more",
              "It answers 1, and keeps the lock of server two"],
  "answer": 1,
  "why": "`DEL` does not know who wrote an entry. In the test, the answer was 1, and then server three also got the lock. The cure is a mark in the lock, and a script that looks at it before it deletes."
 },
 "sections": T.sections(FIGS, TRIES, REFS),
 "analogy": T.ANALOGY,
 "in_your_world": "You have this lock in each job with a timer that runs on more than one server: an invoice run, a clean-up, a report. Libraries such as ShedLock give you the lock with a limit, and you choose the limit.\n\nFind one such job. Write down what happens if two servers do it at once. If the answer is double money, write the rule that must be true, and put it into the table. Then compare the limit with the longest run of the last months.",
 "mistake": "The usual mistake is to trust the lock: \"only one can be here\". A long stop, a slow run or a Redis that starts again breaks this, and no error comes. So ask at each write: what if two are here? The answer is a number, a unique rule or a key, at the place where the data is.",
 "compare": {
  "title": "Take the lock, write with the number, delete the lock: Java and Kotlin",
  "java": {"title": "SettlementJob.java", "src": ACQ_J},
  "kotlin": {"title": "SettlementJob.kt", "src": ACQ_K},
  "note": "The lab has another job, `settle`: it writes one payout file for the shops. The number of the holder is `fence` in the code. Both versions send the same two scripts to Redis. Java repeats `try` and `finally` at each place that takes the lock. Kotlin writes them one time, in `withLock`, so nobody can forget to delete the lock. And both look at the answer of `write`."
 },
 "worked": {
  "title": "Build the lock one fault at a time",
  "steps": [
   {"say": "The first one wins: `NX` writes the entry only if it is not there. The fault: if the holder dies, the entry stays for ever.", "lang": "text",
    "code": "SET lock:settle one NX"},
   {"say": "Add a limit in the same command, and a new random mark for each try. In the code, the mark is `token`.", "lang": "java",
    "code": "String token =\n    UUID.randomUUID().toString();\n// \"OK\", or null\nboolean got = redis.set(\n    \"lock:settle\", token,\n    SetParams.setParams()\n        .nx().px(30_000)) != null;",
    "alt_lang": "kotlin",
    "alt_code": "val token =\n    UUID.randomUUID().toString()\n// \"OK\", or null\nval got = redis.set(\n    \"lock:settle\", token,\n    SetParams.setParams()\n        .nx().px(30_000)) != null"},
   {"say": "Delete only your own lock: look and delete in one command. In Redis 8.4 and newer, this is `DELEX`.", "lang": "java",
    "code": "boolean released = redis.delex(\n  \"lock:settle\",\n  CompareCondition.valueEq(token)\n) == 1;",
    "alt_lang": "kotlin",
    "alt_code": "val released = redis.delex(\n    \"lock:settle\",\n    CompareCondition.valueEq(token)\n  ) == 1L"},
   {"say": "Give each holder a number. The script adds one only if the `SET` worked, so a `no` uses no number. `KEYS[2]` is the count, with no limit.", "lang": "text",
    "code": "if redis.call('SET', KEYS[1],\n    ARGV[1], 'NX', 'PX',\n    ARGV[2]) then\n  return redis.call(\n    'INCR', KEYS[2])\nend\nreturn 0"},
   {"say": "Let the database check the number. Zero rows mean: a newer holder was here, so stop.", "lang": "sql",
    "code": "UPDATE payout_files\nSET content = :content,\n    fence = :fence\nWHERE batch = :batch\n  AND fence <= :fence;"}
  ]
 },
 "lab": {
  "title": "A lock with a mark and a number, and the store that checks it",
  "minutes": 15,
  "needs": ["Docker"],
  "files": [f"{lab}/main/java/sfz/dist/l05/RedisLock.java", f"{lab}/main/kotlin/sfz/dist/l05/PayoutLedger.kt"],
  "run": "./gradlew :redis:test --tests 'sfz.dist.l05.*'",
  "steps": [
   "Run the tests from the `labs` folder. They start a Redis of their own in Docker. Before your work, all 13 fail.",
   "Read the names first. In the code, the mark is `token`, the number of the holder is `fence`, and the limit is `lease`. The store is `PayoutLedger`.",
   "In `RedisLock.java`, write the script `ACQUIRE` and then `tryAcquire`. The text above each one says what it must do.",
   "Write the script `RELEASE` and use it in `release`. Then write `extend` with one `SET ... IFEQ`. Run `RedisLockTest` again.",
   "In `PayoutLedger.kt`, write `write` with one call of `compute`. Run all 13 tests."
  ],
  "hints": [
   "`if redis.call('SET', KEYS[1], ARGV[1], 'NX', 'PX', ARGV[2]) then return redis.call('INCR', KEYS[2]) end return 0`. In Java, the number arrives as a `Long`.",
   "`redis.set(key, token, SetParams.setParams().condition(CompareCondition.valueEq(token)).px(ms))` gives null when the mark is another one.",
   "Inside `compute`, return `old` to keep the file, or `PayoutFile(fence, content)` to replace it. A `var written = false` before it remembers the way."
  ],
  "done_when": "All 13 tests in `sfz.dist.l05` pass."
 },
 "drill": {
  "title": "Delete your own lock, from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write `release(key, token)` two times: with the script, and with the command of Redis 8.4. Then write one sentence: why is a `GET` in your code, and then a `DEL`, not safe?",
  "answer": {"lang": "java", "src": REL_J, "alt": {"lang": "kotlin", "src": REL_K}}
 },
 "recap": [
  "A lock for many servers is one entry in a place that all can reach. The limit belongs into the same command, or a dead server blocks the work.",
  "A limit can end while the holder still works. Nobody tells the holder.",
  "Write a random mark into the lock, and look and delete in one script. Then nobody deletes the lock of somebody else.",
  "A helper makes the limit new while the job works. With no yes, the job must stop before the limit.",
  "A full stop of the program also stops the helper. Only the database can refuse the late write, with a higher number for each holder.",
  "If a table can check what must be true, begin with a unique rule. A lock only saves work."
 ],
 "quiz": [
  {"q": "A job looks at its lock with `GET`, compares the mark in the program, and then sends `DEL`. Sometimes two servers do the job at once. What can be the reason?",
   "options": ["Two servers made the same random mark", "The limit ended between `GET` and `DEL`, and the `DEL` hit the next lock",
               "Redis worked on two `SET ... NX` at the same moment", "The clock of Redis is slower than the one of the server"],
   "answer": 1,
   "why": "Between two commands is a gap. If the limit ends there and another server takes the lock, `DEL` deletes this new lock. One script, or `DELEX ... IFEQ`, has no gap."},
  {"q": "A team takes its lock from etcd in place of Redis. etcd saves each change on most of its three computers. A program stops for 20 seconds, and two holders write again. Why?",
   "options": ["etcd copies its changes too slowly", "The locks of etcd have no limit, so they never end",
               "This lock also ends when its holder is silent, and the holder does not know it", "Three computers are not enough, it needs four"],
   "answer": 2,
   "why": "A stopped program cannot say \"still at work\", so its lock ends. More computers help when a computer dies, and not when the holder stops. The writes still need a number that the store checks."},
  {"q": "The row of the job has the number 34. A write with 35 arrives. What does the database do?",
   "options": ["It saves the write, and the row now has 35", "It refuses, because 34 still has the lock",
               "It asks Redis if 35 has the lock", "It saves the write, and keeps 34"],
   "answer": 0,
   "why": "The condition is `number <= 35`, and 34 is not higher. A higher number comes from a newer holder. The database does not know the lock, and it does not need to."},
  {"q": "The entry `number:invoices` gets a limit of one day, \"to keep Redis clean\". What can go wrong?",
   "options": ["Nothing, because `INCR` makes the limit new", "The count begins again with 1, and the database refuses the right holder",
               "The count gets too large for Redis", "The script fails, because `INCR` needs an entry with no limit"],
   "answer": 1,
   "why": "After the entry is gone, `INCR` begins with 1. The row still has 34, so each write of the new holder gets `UPDATE 0`. The count must never go back.",
   "from": "cache-05"},
  {"q": "Server one saved the invoice as `open`, and then it died. Nobody knows if the letter went out. What is right?",
   "options": ["Delete the invoice, so that the next server makes it again", "Write `sent`, because most letters go out",
               "Send the letter again with the same key", "Send the letter again with a new key"],
   "answer": 2,
   "why": "With the same key, the print company prints a missing letter, and prints nothing if it knows the key. A new key looks like a new letter.",
   "from": "dist-01"}
 ],
 "terms": [
  {"term": "Lease", "plain": "A lock with a limit, for example 30 seconds. Then it ends by itself."},
  {"term": "Lock token", "plain": "On this page, the mark: a random text in the lock, so that a holder can find out if the lock is its own."},
  {"term": "Script (Lua)", "plain": "Some commands that Redis does as one step. No other command comes in between."},
  {"term": "Watchdog", "plain": "On this page, the helper: a part of the program that makes the limit new while the job works."},
  {"term": "Fencing token", "plain": "On this page, the number of the holder. It gets higher with each new holder, and the store refuses a lower one."},
  {"term": "Unique index", "plain": "A rule of a table: no two rows with the same values in these columns."},
  {"term": "Advisory lock", "plain": "A lock in PostgreSQL with a number that you choose. It ends with its connection."},
  {"term": "Redlock", "plain": "A lock on five separate Redis programs. At least three must say yes."}
 ],
 "explain_back": {
  "prompt": "A colleague says: \"Our job has a lock in Redis with 30 seconds and a helper. So it can never run two times.\" Explain what can still happen, and what you add.",
  "answer": "The helper is a part of the same program. If the program stops for a minute, the helper stops too, and the lock ends. Another server takes it. Then the first one goes on, and it still believes that it has the lock. Redis can also die and lose the lock. So I ask what must be true, and I let the store check it: a unique rule for the invoices, or a higher number for each holder. For a letter or a payment outside, I send a key. The lock stays, because it saves double work."
 },
 "deeper": {
  "minutes": 8,
  "body": "The same number has other names. Raft counts its leaders with a term. A Kafka producer with a fixed name gets a higher epoch when it starts again. Both let others refuse an old one.\n\netcd gives each change a revision, a number that only goes up. You can use the revision of the lock as the number of the holder. Jepsen tested the locks of etcd 3.4.3 in 2020, with limits of 1 to 3 seconds. Two holders were there at the same time, also in healthy clusters. In one test with stops, about 18% of the saved changes were lost. The advice is the one of this lesson: a number that the store checks.\n\nRedisson has `RFencedLock`, which gives a number with each lock. Its page calls the older `RedLock` deprecated, so do not use it for new work. `WatchdogDemo` in the lab shows the helper of Redisson with a limit of three seconds. Start Redis with `docker compose -f env/redis.yml up -d --wait`, and then run `./gradlew -q :redis:demo -Pmain=sfz.dist.l05.demo.WatchdogDemo`.\n\nIn PostgreSQL, a job can also be a row, \"taken until 10:15\". The lesson \"Lost updates\" shows it. This is a lock with a limit too, so its last write needs a condition: only if the job is still mine."
 },
 "sources": [
  {"title": "Distributed locks with Redis (Redis docs)", "url": REDIS_LOCKS},
  {"title": "How to do distributed locking (Martin Kleppmann, 2016)", "url": KLEPPMANN},
  {"title": "Is Redlock safe? (antirez, 2016)", "url": ANTIREZ},
  {"title": "Jepsen: etcd 3.4.3 (2020)", "url": JEPSEN},
  {"title": "Linux kernel documentation: IP sysctl, tcp_keepalive_time", "url": KERNEL}
 ]
}
L["stage"] = STAGE
dest = ROOT / "content/lessons/dist-05.json"
dest.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(dest.relative_to(ROOT))
