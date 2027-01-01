"""Lesson repl-03, the page of the film "50 dollars, and the page says zero" (brief/FILM.md). Run: python3 brief/gen/repl03.py

The running example is the one of the film: card 7 of Ivo at Cityline. The lab is the simulator of labs/sim (package sfz.repl.l03).
Each output is from a run with PostgreSQL 18.7 in Docker on a Mac (Apple M2 Max), 1 January 2027 (brief/runs/repl-03), or from arithmetic, or from
a source that the text names. The numbers of the tables are in repl03_run.json, copied from film.log, extra.log and page.log. EXPECT comes from
the log of the boxes (brief/runs/repl-03/boxes.log).
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
import repl03_figs as F
from repl03_parts import ANALOGY, sections
from repl03_stage import STAGE

LAB = "labs/sim/src"
PG = "https://www.postgresql.org/docs/18/"
WAIT = "https://www.postgresql.org/docs/19/sql-wait.html"
GTID = "https://dev.mysql.com/doc/refman/8.4/en/gtid-functions.html"
MONGO = "https://www.mongodb.com/docs/manual/core/read-isolation-consistency-recency/"
RUNS = ROOT / "brief/runs/repl-03"
RUN = json.loads((ROOT / "brief/gen/repl03_run.json").read_text())


def sh(src):
    return {"lang": "bash", "title": "terminal", "src": src.strip() + "\n"}


# the same code as in the solution of the lab (Lag.kt, readYourWrites), in short lines for a phone
DRILL = """fun readYourWrites(
    session: Session, replica: Replica,
    leader: Leader, now: Long,
    maxWaitMs: Long = 0): Route {
  if (!replica.alive) return Route(leader)
  val token = session.lastWritten
  if (replica.position(now) >= token)
    return Route(replica)
  // null: paused below the token
  val at = replica.reaches(token)
      ?: return Route(leader)
  val wait = at - now
  return if (wait <= maxWaitMs)
      Route(replica, wait)
    else Route(leader)
}
"""


TRIES = {
 "start": {"title": "Two databases, and a change that the copy refuses", "minutes": 4,
  "steps": ["Open a terminal in the `labs` folder. Docker must be on. Keep this terminal for all boxes.", "`up -d --wait` starts a main database and one copy in the background, and waits until both are ready. The container of the main database has the name `primary`, and the one of the copy `standby`.",
            "The box makes 100,000 cards. `-c` runs one command, and the lines between the two words `SQL` are also commands. Guess what the copy says to the last `UPDATE`."],
  "code": sh("""
docker compose -f env/postgres-ha.yml up -d --wait
main() (
  [ -t 0 ] && exec < /dev/null
  docker compose -f env/postgres-ha.yml \\
    exec -T primary psql -U sfz "$@"
)
copy() (
  [ -t 0 ] && exec < /dev/null
  docker compose -f env/postgres-ha.yml \\
    exec -T standby psql -U sfz "$@"
)
main -q <<'SQL'
SET client_min_messages = warning;
DROP TABLE IF EXISTS refunds, payments, cards;
CREATE TABLE cards (
  id bigint PRIMARY KEY, name text NOT NULL,
  balance int NOT NULL DEFAULT 0);
CREATE TABLE payments (
  id bigint GENERATED ALWAYS AS IDENTITY
    PRIMARY KEY,
  card bigint NOT NULL, amount int NOT NULL,
  at timestamptz NOT NULL DEFAULT now());
INSERT INTO cards
SELECT g, 'Rider ' || g
FROM generate_series(1, 100000) g;
VACUUM ANALYZE cards;
SQL
main -c "SELECT application_name, state, sync_state
  FROM pg_stat_replication"
copy -c "UPDATE cards SET balance = 50 WHERE id = 7"
""")},
 "look": {"title": "Pay, look, zero", "minutes": 4,
  "steps": ["`pay` saves 50 dollars for card 7 and prints the position after the `COMMIT`. `look` asks the copy for the balance. `delay` sets the delay of the copy.", "`-At` prints only the values, and `> /dev/null` prints nothing. `$(pay)` puts the printed position into `TOKEN`.", "First, the copy has no delay. Then it has three seconds. Guess the four numbers of `look`.", "Compare `received` and `replayed` with the token."],
  "code": sh("""
pay() {
  main -q -At <<'SQL'
BEGIN;
INSERT INTO payments (card, amount) VALUES (7, 50);
UPDATE cards SET balance = balance + 50 WHERE id = 7;
COMMIT;
SELECT pg_current_wal_insert_lsn();
SQL
}
look() {
  copy -At -c "SELECT balance FROM cards WHERE id = 7"
}
delay() {
  copy -q -c "ALTER SYSTEM SET
      recovery_min_apply_delay = '$1'" \\
    -c "SELECT pg_reload_conf()" > /dev/null
  sleep 1
}
look
TOKEN=$(pay); sleep 1; look
delay 3s
TOKEN=$(pay); echo "token $TOKEN"
look
copy -c "SELECT pg_last_wal_receive_lsn() AS received,
  pg_last_wal_replay_lsn() AS replayed"
sleep 4; look
""")},
 "report": {"title": "A clock that is wrong, and a report that holds the payments", "minutes": 4,
  "steps": ["`delay 0` takes the delay away. `age` is the question with the trap. Between the two answers, nobody pays.", "Then a report of 20 seconds runs on the copy. The `&` starts it beside the next commands, and `wait` waits for its end. Your terminal can also print a line with `[1]`: this is the report in the background.", "On the main database, 1,000 rows change, and `VACUUM` removes their old versions. Then Ivo pays.", "Guess: in which second does the copy show his payment? The limit of this copy is 5 seconds. And what happens to the report?"],
  "code": sh("""
delay 0
age() {
  copy -At -c "SELECT extract(epoch FROM now() -
      pg_last_xact_replay_timestamp())::int
    || ' seconds'"
}
pay > /dev/null; sleep 1; age
sleep 9; age
look
copy -c "SELECT count(*), pg_sleep(20) FROM cards" &
sleep 1
main -q -c "UPDATE cards SET balance = balance
  WHERE id <= 1000" -c "VACUUM cards"
pay > /dev/null
for s in 1 2 3 4 5 6 7 8; do
  echo "second $s: $(look)"; sleep 1
done
wait
""")},
 "waits": {"title": "Let the payment wait for the copy", "minutes": 3,
  "steps": ["`saved` names the copies to wait for, and what a `COMMIT` waits for. Then the main database reads its settings again. `\\timing on` shows the time of each command.", "Three payments: with no wait, with a wait for a quick copy, and with a wait for a copy that is three seconds behind. Guess the three times.", "The last two lines bring back the normal settings."],
  "code": sh("""
saved() {
  main -q -c "ALTER SYSTEM SET
      synchronous_standby_names = '$1'" \\
    -c "ALTER SYSTEM SET synchronous_commit = '$2'" \\
    -c "SELECT pg_reload_conf()" > /dev/null
  sleep 1
}
timed() {
  main -q -c '\\timing on' -c "INSERT INTO payments
    (card, amount) VALUES (8, 20)"
}
timed
saved standby1 remote_apply
timed
delay 3s
timed
saved '' on
delay 0
""")},
 "token": {"title": "Wait for the token, with a limit", "minutes": 4,
  "steps": ["`wait_for` is the loop of this part as a function in the database. You create it on the main database, and the copy gets it through the log. `PERFORM pg_sleep(0.01)` is the pause of 10 ms.", "The first payment meets a quick copy, and the second one a copy that is three seconds behind. Guess the answers, with a limit of 200 ms.", "With a limit of 5,000 ms, the same function gets to the payment. How old is the balance now?"],
  "code": sh("""
main -q <<'SQL'
CREATE OR REPLACE FUNCTION wait_for(
  token pg_lsn, limit_ms int)
RETURNS text LANGUAGE plpgsql AS $$
DECLARE
  start timestamptz := clock_timestamp();
BEGIN
  WHILE pg_last_wal_replay_lsn() < token LOOP
    IF clock_timestamp() - start
        > limit_ms * interval '1 ms' THEN
      RETURN 'ask the main database';
    END IF;
    PERFORM pg_sleep(0.01);
  END LOOP;
  RETURN 'ready';
END $$;
SQL
wait_for() {
  copy -At -c "SELECT wait_for('$TOKEN', $1)"
}
TOKEN=$(pay); wait_for 200; look
delay 3s
TOKEN=$(pay); wait_for 200; look
main -At -c "SELECT balance FROM cards WHERE id = 7"
wait_for 5000; look
delay 0
""")},
 "back": {"title": "Count the looks that go back", "minutes": 3,
  "steps": ["The demo needs no Docker. It looks at payment `pay-9` six times, from 1,100 ms on, one look each 50 ms. The payment was captured at 1,000 ms.", "First the two copies answer in turn, and then only a copy at the token or later. `-q` hides the messages of Gradle.", "The second command makes `r2` only 40 ms behind. Guess its count."],
  "code": sh("""
anomaly() {
  ./gradlew -q :sim:demo -Pargs="$1" \\
    -Pmain=sfz.repl.l03.demo.AnomaliesDemoKt
}
anomaly "monotonic"
anomaly "monotonic 40"
""")},
 "logs": {"title": "Two logs, and then one", "minutes": 3,
  "steps": ["`shard` means: one of several main databases, each with its own log. The copy of shard 0 is 400 ms behind, and the one of shard 1 is 20 ms behind.", "The second command makes both copies 20 ms behind, and the third one makes the first copy 60 ms behind. Guess: does the fault go away?"],
  "code": sh("""
anomaly "prefix"
anomaly "prefix 20"
anomaly "prefix 60"
""")},
 "repair": {"title": "Find the double payments, and give one back", "minutes": 4,
  "steps": ["The box adds the payments of that evening. Card 91 paid 30 and 10, and card 95 paid once. Guess which cards the search finds.", "The query joins the table with itself: `a` is one payment, and `b` a later one of the same card with the same amount.", "`refund` writes the refund and takes the money off the card in one transaction. `ON_ERROR_STOP=1` stops at the first error. What happens when somebody runs it a second time?", "The last line stops both databases and deletes their data."],
  "code": sh("""
main <<'SQL'
INSERT INTO payments (card, amount, at) VALUES
  (91, 30, '2026-12-14 17:05:02+00'),
  (91, 10, '2026-12-14 17:05:05+00'),
  (95, 25, '2026-12-14 17:05:08+00'),
  (7, 50, '2026-12-14 17:05:10+00'),
  (7, 50, '2026-12-14 17:05:50+00'),
  (88, 20, '2026-12-14 17:05:55+00'),
  (88, 20, '2026-12-14 17:06:45+00');
UPDATE cards SET balance = 100 WHERE id = 7;
SELECT a.card, a.amount, b.at - a.at AS apart
FROM payments a
JOIN payments b ON b.card = a.card
  AND b.amount = a.amount AND b.at > a.at
  AND b.at <= a.at + interval '2 minutes'
WHERE a.at >= '2026-12-14 17:05:00+00'
  AND a.at < '2026-12-14 17:06:00+00'
ORDER BY a.at;
CREATE TABLE refunds (
  payment bigint PRIMARY KEY
    REFERENCES payments,
  amount int NOT NULL,
  at timestamptz NOT NULL DEFAULT now());
SQL
refund() {
  main -q -v ON_ERROR_STOP=1 <<'SQL'
BEGIN;
INSERT INTO refunds (payment, amount)
SELECT id, amount FROM payments
WHERE card = 7 AND at = '2026-12-14 17:05:50+00';
UPDATE cards SET balance = balance - 50
WHERE id = 7 RETURNING balance;
COMMIT;
SQL
}
refund
refund
main -At -c "SELECT balance FROM cards WHERE id = 7"
docker compose -f env/postgres-ha.yml down -v
""")},
}
AFTER = {
 "start": "`async` means: the main database does not wait for this copy. The copy takes no change from you, only from the log.",
 "look": "With no delay, one second is long enough. With three seconds, the first `look` is too early. `received` is equal to the token, and `replayed` is smaller: the payment is on the copy, but not yet made. Your positions are different.",
 "report": "The second age is some seconds higher, and the copy missed nothing. It can be less than nine seconds higher, because PostgreSQL also saves some work of its own. Then the payment waits for about five seconds behind the report. After that, the copy stops the report with an error, and goes on. In a live service, `VACUUM` starts by itself, so nobody sees why the copy is behind.",
 "waits": "The second payment is nearly as quick as the first one, because the copy is quick. The third one waits for the full delay. `INSERT` is one command with its own `COMMIT`.",
 "token": "With a quick copy, the answer is `ready`. With the delay, 200 ms are not long enough: the copy still shows the old balance, and the main database has the right one. With a limit of 5,000 ms, the person waits for about three seconds.",
 "back": "With no token, half of the looks come from `r2`, and each of them goes back. With the token, all six come from `r1`. When `r2` is only 40 ms behind, it has the payment before the first look, so nothing goes back. So a test with quick copies does not show this fault.",
 "logs": "When both copies are equal, the count is 0, also with two logs. So the order was only luck: with 60 ms, the fault is back. With one log for each payment, the count is always 0.",
 "repair": "The search finds the cards 7 and 88, and not 91 and 95. The first refund gives 50. The second one stops at the primary key, before the balance changes, so the card keeps its 50 dollars.",
}
if (RUNS / "boxes.log").exists():      # the real output of each box, in the order of the page
    boxes = re.split(r"== box \d+\n", (RUNS / "boxes.log").read_text())[1:]
    for (k, t), out in zip(TRIES.items(), boxes): t["expect"] = "```text\n" + out.strip("\n") + "\n```\n\n" + AFTER[k]
else:
    for k, t in TRIES.items(): t["expect"] = AFTER[k]

D = lambda t, u: {"title": t, "url": u, "kind": "docs"}
REFS = {
 "repl": [D("PostgreSQL 18: Log-shipping standby servers", PG + "warm-standby.html")],
 "pos": [D("PostgreSQL 18: Recovery information functions", PG + "functions-admin.html#FUNCTIONS-RECOVERY-CONTROL"), D("PostgreSQL 18: recovery_min_apply_delay", PG + "runtime-config-replication.html#GUC-RECOVERY-MIN-APPLY-DELAY")],
 "lag": [D("PostgreSQL 18: Handling query conflicts", PG + "hot-standby.html#HOT-STANDBY-CONFLICT")],
 "sync": [D("PostgreSQL 18: synchronous_commit", PG + "runtime-config-wal.html#GUC-SYNCHRONOUS-COMMIT")],
 "wait": [D("PostgreSQL 19: WAIT", WAIT), D("MySQL 8.4: GTID functions", GTID)],
 "mono": [D("MongoDB: Causal consistency", MONGO)],
 "kafka": [D("PostgreSQL 18: Transaction isolation", PG + "transaction-iso.html")],
 "key": [D("PostgreSQL 18: RETURNING", PG + "dml-returning.html")],
}
N = RUN["numbers"]
FIGS = {"gap": F.GAP, "sides": F.SIDES, "behind": F.behind(N["report60_ms"], N["big_ms"], N["report6_ms"], N["quiet_ms"]), "price": F.price(N["alone"], N["full"], N["copy"]),
        "token": F.TOKEN, "again": F.AGAIN, "logs": F.LOGS}

L = {
 "id": "repl-03",
 "format": 2,
 "title": "When followers lag: read-your-writes, monotonic reads and consistent prefix",
 "film": "repl-03",
 "terminal": {"dir": "labs"},
 "minutes": 70,
 "lead": "Ivo loads 50 dollars on his travel card, and the app says paid. The page of his card says zero, so he pays again. Both payments were right. The page read from a copy that was three seconds behind.",
 "goal": "By the end, you can put a copy behind on purpose and see which changes it has. You can name three surprises of such a copy. You can cure two of them with one position, and the third one with one log.",
 "before": [
  {"id": "repl-01", "idea": "One database takes all changes, and its copies follow. Without a wait for the copies, \"saved\" comes before they have the change."},
  {"id": "store-06", "idea": "A database writes each change into its log before it changes the table. A position says how far the log goes."},
  {"id": "cache-08", "idea": "An idempotency key is a name for one request. The same request with the same key is saved only once."}
 ],
 "warmup": {
  "q": "The main database is at position 41. Copy A is at 41, and copy B at 38. A payment stands at position 40. Two looks go to copy A and then to copy B. What does the person see?",
  "options": ["The payment two times", "The payment, and then no payment", "No payment, and then the payment", "An error from copy B"],
  "answer": 1,
  "why": "Copy A is at 41, so it has the change at 40. Copy B is at 38, so it does not have it. It gives an old answer, and no error."
 },
 "sections": sections(FIGS, TRIES, REFS, RUN["text"]),
 "analogy": ANALOGY,
 "in_your_world": "You meet this in each service with read replicas: a managed PostgreSQL with a read address, a MongoDB secondary, a replica of Redis. Look for the place in your code that chooses the database for a question. Does it know who has just saved something?\n\nThen look at the harm. Is there a page where an old value lets a person pay, order or delete two times? Begin with this page.",
 "mistake": "The usual mistake is a fixed time: read from the main database for one minute after each change, and then from a copy. All tests pass, because a copy in a test is some milliseconds behind. Then somebody switches the limit for reports off, and one long report holds the copy for longer than a minute. People see old values again. Compare positions, and not clocks.",
 "compare": {
  "title": "Five ways to show the own change",
  "head": ["Way", "Right?", "Price"],
  "rows": [["Read from the main database", "always", "less time for payments"],
           ["One minute on the main database", "only if the copy is quicker", "work for nothing on most days"],
           ["The payment waits (`remote_apply`)", "on the named copies", "a slow copy slows each payment"],
           ["Token with a limit", "always", "one value for each person, and a short wait"],
           ["Show the answer of the payment", "on this one page", "none"]],
  "note": "The token sends only those people to the main database whose copy is behind."
 },
 "worked": {
  "title": "One look with a token, in numbers",
  "steps": [
   {"say": "These are the numbers of a test of the lab (`ReadYourWritesTest`), which plays with a clock of its own. The leader is the main database, and `r1` is a copy that is 300 ms behind. At 1,000 ms, a person asks for a refund. It gets position 2, and this is the token.", "lang": "text",
    "code": "token            = 2\nr1 at 1,010 ms   = position 0"},
   {"say": "At 1,010 ms, the person looks. Copy `r1` is below the token. It gets to position 2 at 1,300 ms, so the wait is 290 ms. With a limit of 100 ms, this is too long.", "lang": "text",
    "code": "1,300 - 1,010 = 290 ms\n290 > 100     : ask the leader"},
   {"say": "With a limit of 500 ms, the look waits for 290 ms and stays on the copy. Another person with no token reads from the copy at once.", "lang": "text",
    "code": "290 <= 500    : wait, then r1\ntoken 0       : r1, no wait"}
  ]
 },
 "lab": {
  "title": "Write the two rules of the token, and choose one log",
  "minutes": 15,
  "needs": [],
  "files": [f"{LAB}/main/kotlin/sfz/repl/l03/Lag.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.repl.l03.*'",
  "steps": [
   "Run the tests from the `labs` folder, with no Docker. Before your work, 14 of 18 fail. The 4 that pass show the faults.",
   "Read `Lag.kt`. Here, the main database is the `Leader`, and a copy is a `Replica`. The position comes from the log and from `lagMs`, and `pause()` stops a copy.",
   "Write `readYourWrites`: the copy if it has the last change, a wait of at most `maxWaitMs`, or the leader. Run `ReadYourWritesTest`.",
   "Write `monotonicReads`: no copy below the higher one of the last change and the last look. Try the copy of this person first. Run `MonotonicReadsTest`.",
   "Write `shardFor`: all events of one payment go into one log. Then `ConsistentPrefixTest` and `SessionPropertyTest` pass too."
  ],
  "hints": [
   "`readYourWrites`: look at `replica.alive`, and then at `replica.position(now) >= session.lastWritten`. `replica.reaches(...)` gives the time when the copy gets there, or `null` if it is paused below it.",
   "`monotonicReads`: the token is `maxOf(session.lastSeen, session.lastWritten)`. Put the result of `stickyReplica` in front of the other live copies, and take the first one that is at the token or later.",
   "`shardFor`: `Math.floorMod(event.paymentId.hashCode(), shards)`. With `%`, the result can be negative."
  ],
  "done_when": "All 18 tests in `ReadYourWritesTest`, `MonotonicReadsTest`, `ConsistentPrefixTest` and `SessionPropertyTest` pass."
 },
 "drill": {
  "title": "Choose the database for one look",
  "minutes": 4,
  "prompt": "Close the lab. Write `readYourWrites(session, replica, leader, now, maxWaitMs)`. It gives the copy if it has the last change of the session. It gives the copy with a wait, if the wait is not longer than `maxWaitMs`. If not, it gives the leader.",
  "answer": {"lang": "kotlin", "title": "Lag.kt", "src": DRILL}
 },
 "recap": [
  "A copy is always a little behind, and nobody promises how much. In the tests, it was some milliseconds, two seconds behind a large change, and 30 seconds behind a report.",
  "After a payment, take the position of the log as a token. Use only a copy that is at the token or later.",
  "Each wait needs a limit. After it, ask the main database.",
  "Each look brings a token too, so that no later look goes back.",
  "One log keeps the order, and two logs do not. Put a payment and its refund into one log.",
  "After the repair of the program, search for the people with harm, and ask them."
 ],
 "quiz": [
  {"q": "For 60 seconds after each change, a page reads from the main database. After that, it reads from a copy. When does a person miss the own change?",
   "options": ["Never, because 60 seconds are longer than each delay", "When the copy is more than 60 seconds behind", "Only when the main database stops", "When two people change the same row"],
   "answer": 1,
   "why": "A fixed time is a guess about the copy. In the test, a report of 80 seconds held the copy, and after 61 seconds the balance was still 0. A token compares positions, so it is right for each delay."},
  {"q": "On a copy, `pg_last_wal_receive_lsn()` is equal to your token, and `pg_last_wal_replay_lsn()` is smaller. Does a query on this copy show your payment?",
   "options": ["Yes, because the copy received it", "No, because a query sees only changes that are made", "Yes, but only in a new connection", "No, because the copy lost its connection"],
   "answer": 1,
   "why": "The entry is in the log of the copy, but it is not yet made in the table. In the film, the balance was 0 at this moment. So compare your token with the replayed position."},
  {"q": "Each person always reads from the same copy. Then the copy of one person fails, and the next look goes to another copy. What can this person see?",
   "options": ["Nothing new, because all copies are equal", "An older balance than in the last look", "An error until the first copy is back", "A balance that is newer than the main database"],
   "answer": 1,
   "why": "The other copy can be further behind. The lab has this case: a payment goes back from captured to authorized. With a token from the last look, this copy may not answer."},
  {"q": "Payments and refunds are in two main databases. All copies are mostly some milliseconds behind. Can the help desk still see a refund with no payment?",
   "options": ["No, because some milliseconds are too short", "No, because each log keeps its order", "Yes, when the copy of the payments falls behind", "Yes, but only if a refund is saved before its payment"],
   "answer": 2,
   "why": "Each log keeps only its own order. The small delay makes the fault rare, and a report on one copy brings it back. One log for both removes the cause."},
  {"q": "A phone sends one payment, gets no answer, and sends the same payment again. What stops the second one?",
   "options": ["A token from the last look", "An idempotency key", "A copy that is quick", "A longer limit for the wait"],
   "answer": 1,
   "why": "This is one wish that is sent two times, so both have the same key, and the database saves one. Ivo is another case: he wished to pay two times, and each payment had a key of its own.",
   "from": "cache-08"}
 ],
 "terms": [
  {"term": "Replication lag", "plain": "How far a copy is behind the main database: in bytes of the log, or in time."},
  {"term": "LSN", "plain": "A position in the log of PostgreSQL. It counts bytes, and a larger one is later."},
  {"term": "Eventual consistency", "plain": "With no new changes, all copies become equal at some point. Nobody says when."},
  {"term": "Read your writes", "plain": "After you change something, you see your change in each later look."},
  {"term": "Monotonic reads", "plain": "You never see something older than in your last look."},
  {"term": "Consistent prefix", "plain": "A copy shows the first part of the log with no hole in it, so a cause comes before its effect."},
  {"term": "Token", "plain": "The position that a person has seen. It goes with each question, and no copy below it may answer."},
  {"term": "Heartbeat", "plain": "A row with the time, new each second. Its age on the copy shows how far the copy is behind."}
 ],
 "explain_back": {
  "prompt": "A colleague says: \"After a payment, some people see the old balance and pay again. So we read everything from the main database.\" Explain the cause, the price of this idea, and your way.",
  "answer": "The payment is saved in the main database, and the page reads from a copy that does not have it yet. To read everything from the main database is right, but its time is then missing for the payments, and the copies have nothing to do. I take the position of the log after the payment and send it with the answer. The next page brings it back. If the copy is at this position or later, it answers. If not, the page waits for up to 200 ms, and then it asks the main database. Each look brings a new position too. And I search for the people who have already paid two times, and ask them if they want one payment back."
 },
 "deeper": {
  "minutes": 6,
  "body": "What happens to a token when the main database changes? After a failover, a copy becomes the new main database. Some of the last entries of the old one can be missing there, and the new one writes other entries at the same positions. The documentation of `WAIT` says it clearly: the command compares only the number, and it does not know to which history it belongs. The lesson on failover has this case.\n\nMongoDB gives four promises for a session with causal consistency: read your writes, monotonic reads, monotonic writes, and writes follow reads. They hold with the read and write setting `\"majority\"`.\n\nThe track \"Consistency and consensus\" has stronger promises. With linearizability, a system of many copies behaves like one single database: each look sees the newest change of all people. The price is more waiting for each change or each look."
 },
 "sources": [
  {"title": "PostgreSQL 18: Recovery information functions", "url": PG + "functions-admin.html#FUNCTIONS-RECOVERY-CONTROL"},
  {"title": "PostgreSQL 18: Hot standby, query conflicts", "url": PG + "hot-standby.html#HOT-STANDBY-CONFLICT"},
  {"title": "PostgreSQL 18: synchronous_commit", "url": PG + "runtime-config-wal.html#GUC-SYNCHRONOUS-COMMIT"},
  {"title": "PostgreSQL 19: WAIT", "url": WAIT},
  {"title": "MongoDB: Read isolation, consistency and recency", "url": MONGO}
 ]
}
L["stage"] = STAGE
dest = ROOT / "content/lessons/repl-03.json"
dest.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(dest.relative_to(ROOT))
