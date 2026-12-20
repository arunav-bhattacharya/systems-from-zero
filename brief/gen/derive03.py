"""Lesson derive-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/derive03.py

The running example: a transfer of 45.00 from acc-01 to acc-02, sent from a phone through an API server, a Kafka broker
and a consumer into a PostgreSQL ledger. A lost answer makes the phone retry; one request id per tap, checked by a
unique key at the ledger, makes the retry harmless. The data of the demos and the lab
(labs/sim/src/*/kotlin/sfz/derive/l03). Each number and each output in the text comes from a run on the test Mac
(Apple M2 Max) or from a source that the text names. The runs are listed in brief/retrofit/derive-03.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, compare, figure

lab = "labs/sim/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :sim:demo -Pmain={main}"


def kt(path, main=None):
    """A Kotlin file of the lab, read from disk. main: the class to run with the demo task."""
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


def psql(title, src):
    """The psql commands of a try box: the learner types them, so they live here and not in the lab."""
    return {"lang": "postgresql", "title": title, "src": src.strip() + "\n"}


D = f"{lab}/demo/kotlin/sfz/derive/l03/demo/"
M = f"{lab}/main/kotlin/sfz/derive/l03/"
E2E = "https://web.mit.edu/Saltzer/www/publications/endtoend/endtoend.pdf"
FERAL = "https://www.bailis.org/papers/feral-sigmod2015.pdf"
ONCONF = "https://www.postgresql.org/docs/18/sql-insert.html#SQL-ON-CONFLICT"
STRIPE = "https://docs.stripe.com/api/idempotent_requests"
IETF = "https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/"
KSEM = "https://kafka.apache.org/documentation/#semantics"

# ------------------------------------------------------------------ part 1
S0 = """A phone that hears no answer must send the transfer again. If the first try worked, the money moves two times, and no layer reports an error.

The example of this lesson is one transfer of 45.00 from `acc-01` to `acc-02`. The phone sends it to the API server. The server writes it to Kafka, and a consumer writes a row to the ledger in PostgreSQL. The ledger is the list of each movement of money.

The box runs one lost answer. The server records the transfer, and the answer back to the phone is lost. The phone times out and sends the request again, on a new connection. On the test Mac:

- With a new request id for each attempt, the broker got 2 records, the ledger got 2 rows, and `acc-01` went from 1000.00 to 910.00.
- With one id for each tap and a unique id in the ledger, the broker still got 2 records. The ledger got 1 row, and `acc-01` went to 955.00.

Which part was wrong? None of them alone. TCP delivered each request one time on its connection. PostgreSQL saved each transaction one time.

The phone did what a client must do. The lesson on partial failure showed that a client cannot tell a lost request from a lost answer. A retry is the only way to make sure that the transfer happens.

The duplicate exists only at a level that none of them sees: you meant one transfer, and two arrived. The database cannot know it, because two transfers of 45.00 within 10 seconds are possible. People do pay the same amount two times.

So the knowledge that drops the duplicate exists on the phone, at the tap. The fix of this lesson gives the tap an id and carries it to the place where the money moves.

Next action: run the box, and write the number of ledger rows that you expect in each run."""


def fig0(wide):
    return sequence(
        "Sequence with three parties: the phone sends req-000001 to the server, which writes a ledger row. The answer is "
        "lost. The phone sends req-000002, and the server writes a second ledger row, so 90.00 leaves acc-01.",
        [("Phone", "sky"), (("API server", "Server"), "mint"), ("Ledger", "lilac")],
        [("call", 0, 1, ("transfer, req-000001", "req-000001")), ("call", 1, 2, ("row 1: 45.00", "row 1")),
         ("note", 0, ("answer lost", "lost"), "stone", ("timeout", "timeout")),
         ("call", 0, 1, ("retry, req-000002", "req-000002")),
         ("call*", 1, 2, ("row 2: 45.00 again", "row 2")),
         ("note", 2, ("acc-01: 910.00", "910.00"), "lilac")], wide=wide)


FIG0 = figure(
    "A lost answer turns one tap into two rows",
    "The messages of one transfer with one lost answer, from the top to the bottom.",
    fig0(True), fig0(False),
    "Run 1 of `RetryDemo` on the test Mac. With one id for each tap, the second request finds its id and writes no row.")

# ------------------------------------------------------------------ part 2
S1 = """Put the check where the application knows what correct means: at the two ends. A check in a lower layer makes the common case faster, and it cannot make the result correct.

Saltzer, Reed and Clark of MIT published "End-to-End Arguments in System Design" in ACM Transactions on Computer Systems, November 1984. Their case is a careful file transfer from the disk of host A to the disk of host B. The paper lists the threats:

1. The disk at A returns wrong data.
2. The file system, the transfer program or the network code makes a mistake while it copies the data, at A or at B.
3. The processor or the memory has a transient error during the copy.
4. The network drops or changes a packet, or delivers it two times.
5. A host crashes in the middle.

A reliable network fixes threat 4 only. The complete check is at the ends. B computes a checksum of the file on its disk, and A compares it with the checksum of the original. On a difference, they start again. That check is necessary anyway. So the reliability inside the network only makes retries rarer: a gain in speed.

The paper applies the same argument to duplicate suppression. A network that drops its own duplicates still passes the duplicates that the application makes in its own retries. They look like new messages to the network. The paper's example is a user who gets no answer and starts a new login.

The transfer of this lesson is that example. TCP numbers the bytes of one connection, and the retry comes on a new connection. Only the code that knows the intent, the phone, can mark two requests as one.

The lower layers are still useful. The resend of TCP saves you a retry of the full transfer for each lost packet.

Next action: do the box, and find for each mechanism the first thing that it cannot see."""


def coverage(e2e):
    hops = ["disk at A", "program at A", "network", "program at B", "disk at B"]

    def draw(s, x, y):
        for i, t in enumerate(hops):
            s.card(x + 10, y + i * 40, 150, 32, t, "lilac" if "disk" in t else "mint" if "program" in t else "stone")
        if e2e:
            s.line(x + 172, y + 2, x + 172, y + 190, "axis")
            s.card(x + 182, y + 78, 132, 36, "checksum", "acc")
        else:
            s.line(x + 172, y + 82, x + 172, y + 110, "axis")
            s.card(x + 182, y + 78, 132, 36, "packet check", "stone")
    return draw


L1 = ("Two versions of one file transfer through five places: the disk at A, the program at A, the network, the program "
      "at B and the disk at B. A packet check covers only the network. An end-to-end checksum covers all five places.")
V1 = [("A check in the network", coverage(False)), ("A check at the ends", coverage(True))]
FIG1 = figure(
    "Only the check at the ends covers each fault",
    "The places of a careful file transfer. The line next to the places is the range that the check covers.",
    compare(L1, 194, *V1), compare(L1, 194, *V1, wide=False),
    "From Saltzer, Reed and Clark (1984), the careful file transfer. A bug in the program at B happens after the network check.")

# ------------------------------------------------------------------ part 3 (the video "end-to-end" sits here)
S2 = """Each layer on the path has its own guard against repeats, and each guard is correct inside its layer only. The lab injects one fault at each hop and switches the guards on one at a time.

The four faults of the lab, with the rates of the demo:

1. The network repeats a request on its connection: 2% of requests.
2. The server saves the transfer, the answer is lost, and the phone retries on a new connection: 3% of answers.
3. The broker appends the record, its acknowledgement is lost, and the producer sends it again: 2% of acks.
4. The consumer writes the ledger row and crashes before it commits its offset, so it gets the record again: 1.5% of records.

The guards:

- TCP numbers each byte of a connection and drops a repeat. It catches fault 1. The retry of fault 2 opens a new connection with new numbers.
- The idempotent producer of Kafka tags each batch with a producer id and a sequence number, and the broker drops a pair that it has. It catches fault 3. The retry of fault 2 is a new send with the next number.
- Exactly-once in Kafka saves the offset and the Kafka writes of a consumer in one transaction. The ledger row is in PostgreSQL, outside it, so fault 4 leaves a row that Kafka cannot take back.
- PostgreSQL runs each transaction all or nothing. The retry and the redelivery are each a valid new transaction.

On the test Mac, 1,000 transfers with no guard gave 103 duplicate rows and 53,025.23 of extra money. TCP numbering brought it to 78, and the idempotent producer to 47. A request id checked at the ledger brought it to 0. With the seed 7, the counts were 100, 76, 52 and 0: the counts change, and the shape stays.

The 47 that stay are lost answers and consumer crashes. One happens above each layer, in the retry of the phone. The other happens in the gap between two systems.

Next action: run the box, and guess which guard removes the most duplicates."""

FIG2 = figure(
    "47 duplicates pass each guard below the ledger",
    "Duplicate ledger rows in 1,000 transfers, with the same faults, as each guard is switched on.",
    bars([("No guard", 103, "103", "stone"),
          ("TCP numbering", 78, "78", "sky"),
          ("+ idempotent producer", 47, "47", "sky"),
          ("+ id at the ledger", 0, "0", "mint")], 103,
         "Bar chart of duplicate rows: no guard 103, TCP numbering 78, plus the idempotent producer 47, plus the request id "
         "checked at the ledger 0.", 2),
    bars([("No guard", 103, "103", "stone"),
          ("TCP numbering", 78, "78", "sky"),
          ("+ idempotent producer", 47, "47", "sky"),
          ("+ id at the ledger", 0, "0", "mint")], 103,
         "Bar chart of duplicate rows: 103, 78, 47 and 0.", 2, wide=False),
    "Run of `DuplicatesDemo` on the test Mac, seed 2026. The extra money fell from 53,025.23 to 0.00.")

# ------------------------------------------------------------------ part 4
S3 = """Make one id at the tap, and carry it through each hop. Enforce it with a unique key at the final write, in the same transaction as the money.

1. Make the id where the intent is. The phone makes one id when you tap send, and keeps it for each attempt. PostgreSQL 18 has `uuidv7()`: a UUID that starts with a timestamp, so new ids go to the right edge of the index. The classic bug is an id made inside the retry loop. The lab's `Phone.send` ships with that bug.
2. Carry it through each hop: in the `Idempotency-Key` header of the HTTP request, in a header of the Kafka record, and into the ledger row. A hop that drops the id, or makes a new one, opens the hole again.
3. Enforce it at the final write. The ledger has the request id as its primary key. One statement inserts the row with `ON CONFLICT DO NOTHING` and moves the money only if a row went in.

On the test Mac, PostgreSQL 18.7 ran at `read committed`. The first run of the statement of the box printed `UPDATE 2`, and the second printed `UPDATE 0`. The ledger had 1 row, and `acc-01` held 95500 cents.

Two copies at the same time are safe too. Session A kept its transaction open for 1.5 seconds. Session B ran the same statement 0.4 seconds later. It waited on the entry of A in the unique index for 1.09 to 1.12 seconds in three runs, and then printed `UPDATE 0`.

Why a unique key, and not a check in code? A check in code is check-then-act. Without a key, two sessions each ran `INSERT ... WHERE NOT EXISTS` for the same id, at the same time. On the test Mac, the table got 2 rows in each of three runs.

Each session read before the other committed. That is the phantom of the lesson "Write skew and phantoms": no row exists yet, so nothing is locked. Bailis and others found the same fault in Rails uniqueness validations (SIGMOD 2015).

Next action: run the box, and write the two results that you expect before you run the statement."""


def fig3(wide):
    return sequence(
        "Sequence with four parties: the phone sends the transfer with Idempotency-Key k1. The server writes a Kafka record "
        "with the header k1. The consumer inserts k1 into the ledger: UPDATE 2. After a crash, the consumer gets the record "
        "again, inserts k1 again, and the ledger answers UPDATE 0.",
        [("Phone", "sky"), (("API server", "Server"), "mint"), (("Consumer", "Consumer"), "mint"), ("Ledger", "lilac")],
        [("call", 0, 1, ("Idempotency-Key: k1", "key k1")), ("call", 1, 2, ("record, header k1", "header k1")),
         ("call", 2, 3, ("INSERT k1", "INSERT k1")), ("reply", 3, 2, "UPDATE 2"),
         ("note", 2, ("crash, redelivery", "redelivery"), "stone"),
         ("call", 2, 3, ("INSERT k1 again", "INSERT k1")), ("reply*", 3, 2, "UPDATE 0")], wide=wide)


FIG3 = figure(
    "One id rides each hop to the unique key",
    "The messages of one transfer and one redelivery, from the top to the bottom.",
    fig3(True), fig3(False),
    "`UPDATE 2` and `UPDATE 0` are the outputs of the statement of the box on the test Mac, PostgreSQL 18.7.")

POST = """WITH ins AS (
    INSERT INTO derive_ledger (request_id, from_account, to_account, cents)
    VALUES ('019a5e3c-4b7d-7f21-9c3e-2d4a6b8c0e1f', 'acc-01', 'acc-02', 4500)
    ON CONFLICT (request_id) DO NOTHING
    RETURNING from_account, to_account, cents
)
UPDATE derive_accounts a
SET balance_cents = a.balance_cents
    + CASE WHEN a.account_id = ins.to_account THEN ins.cents ELSE -ins.cents END
FROM ins
WHERE a.account_id IN (ins.from_account, ins.to_account);"""

TRY3 = psql("one psql session, then two", r"""
-- the tables
CREATE TABLE derive_accounts (account_id text PRIMARY KEY, balance_cents bigint NOT NULL);
CREATE TABLE derive_ledger (
    request_id   uuid PRIMARY KEY,
    from_account text   NOT NULL,
    to_account   text   NOT NULL,
    cents        bigint NOT NULL CHECK (cents > 0),
    created_at   timestamptz NOT NULL DEFAULT now()
);
INSERT INTO derive_accounts VALUES ('acc-01', 100000), ('acc-02', 0);
SHOW transaction_isolation;

-- the transfer: run it two times
""" + POST + r"""

SELECT * FROM derive_accounts ORDER BY 1;
SELECT count(*) AS ledger_rows FROM derive_ledger;

-- two at once: session A runs BEGIN, the statement with the id 019a5e3c-aaa4-7f21-9c3e-2d4a6b8c0e1f,
-- then SELECT pg_sleep(1.5); COMMIT;   session B runs \timing on and the same statement with the same id.
""")

# ------------------------------------------------------------------ part 5
S4 = """Keep each id for as long as a client can still retry it. A retry that comes after the id is gone is a new transfer.

The box sends 100,000 transfers, and 2,891 of them come again later. Most come within 30 seconds, some after an hour in the background, a few after days offline. The ledger forgets ids older than its window. On the test Mac:

- A window of 1 minute let 292 duplicates through.
- 1 hour let 184 through, and 24 hours 9.
- 7 days let 0 through.

Stripe keeps idempotency keys for at least 24 hours, and a key reused after that counts as a new request. For money, keep ids longer than the longest retry of your clients. Or let a client older than the window ask what happened, in place of a blind retry.

The memory takes space. The demo assumes 100 bytes for each id, so 24 hours at 1,000 transfers a second is 86.4 million ids and 8.6 GB. On the test Mac, a table of 1 million `uuidv7()` ids took 76 bytes for each id. Of those, 44 were in the table and 32 in its index. With `gen_random_uuid()`, a random UUID, the index took 39 to 40 bytes for each id. The insert of 1 million ids took 1.5 to 1.6 seconds with `uuidv7()` and 2.5 to 2.6 seconds with random ids, in three runs each.

Three more costs:

1. A retry wants the result of its first attempt, not a "duplicate" error. Keep the first answer under the id, as Stripe does.
2. The same id with a different request is a client bug. The IETF draft of the `Idempotency-Key` header (revision 09, November 2026, not an RFC) answers it with 422. A second request with the same key while the first runs gets 409.
3. The id must live where the effect lives, because the check is in the same transaction. If the ledger is split by account, key the id table by the account too.

Next action: run the box, and find the shortest window with no duplicates."""

FIG4 = figure(
    "A 24-hour memory still lets 9 retries through",
    "Duplicate rows in 100,000 transfers, by how long the ledger keeps each id. Stripe keeps keys for at least 24 hours.",
    bars([("1 minute", 292, "292", "stone"),
          ("1 hour", 184, "184", "stone"),
          ("24 hours", 9, "9", "stone"),
          ("7 days", 0, "0", "mint")], 292,
         "Bar chart of duplicate rows by window: 1 minute 292, 1 hour 184, 24 hours 9, 7 days 0.", 2),
    bars([("1 minute", 292, "292", "stone"),
          ("1 hour", 184, "184", "stone"),
          ("24 hours", 9, "9", "stone"),
          ("7 days", 0, "0", "mint")], 292,
         "Bar chart of duplicate rows: 292, 184, 9 and 0.", 2, wide=False),
    "Run of `WindowDemo` on the test Mac. 2,891 transfers came again, after delays from seconds to three days.")

# ------------------------------------------------------------------ the record
L = {
 "id": "derive-03",
 "format": 2,
 "title": "The end-to-end argument: idempotence from client to storage",
 "minutes": 60,
 "goal": "By the end, you can say where the guard of each layer against repeats stops. You can also carry one id from a tap to a unique key at the final write, and size the memory of the ids.",
 "before": [
  {"id": "dist-01", "idea": "A client that hears no answer cannot tell a lost request from a lost answer, so it must retry."},
  {"id": "msg-10", "idea": "Exactly-once in Kafka covers the reads and writes of Kafka itself, with the offset in the same transaction."},
  {"id": "cache-08", "idea": "An idempotency key lets a server recognize a retry and give the first answer again."}
 ],
 "warmup": {
  "q": "A transfer goes over TLS to the server, then through Kafka with the idempotent producer and exactly-once on, then into PostgreSQL at SERIALIZABLE. The answer to the phone is lost after the save, and the phone sends the transfer again with a new request id. How many transfers does the ledger record?",
  "options": ["One, because each layer promises exactly once",
              "Two, because no layer can tell the retry from a new transfer",
              "One, because TCP drops the repeated request",
              "None, because the timeout cancels the first transfer"],
  "answer": 1,
  "why": "On the test Mac, `RetryDemo` with a new id for each attempt wrote 2 ledger rows and moved 90.00. The retry is a new connection, a new Kafka send with a new sequence number, and a new valid transaction."
 },
 "sections": [
  {"h": "A retry moves the money twice", "body": S0, "figure": FIG0,
   "try": {"title": "Lose one answer", "minutes": 3,
    "steps": ["Read the comment at the top of `RetryDemo.kt`: one transfer, and the first answer is lost.",
              "Write how many broker records and ledger rows you expect in each run.",
              "Run the demo with the command of the box.",
              "In the second run, the broker still has 2 records. Write why that is fine."],
    "code": kt(D + "RetryDemo.kt", "sfz.derive.l03.demo.RetryDemoKt"),
    "expect": "```text\na new request id per attempt, no unique check:\n  attempts sent: 2, ids req-000001, req-000002\n  records in the broker: 2\n  ledger row: req-000001 acc-01 -> acc-02 45.00\n  ledger row: req-000002 acc-01 -> acc-02 45.00\n  acc-01 1000.00 -> 910.00, moved 90.00\none request id per tap, UNIQUE (request_id) in the ledger:\n  attempts sent: 2, ids req-000001, req-000001\n  records in the broker: 2\n  ledger row: req-000001 acc-01 -> acc-02 45.00\n  acc-01 1000.00 -> 955.00, moved 45.00\n```\n\nThe 2 records are fine: the ledger is the place where the money moves, and it drops the second id."}},
  {"h": "The end-to-end argument", "body": S1, "figure": FIG1,
   "refs": [{"title": "Saltzer, Reed and Clark: End-to-End Arguments in System Design (ACM TOCS, 1984)", "url": E2E, "kind": "read"}],
   "try": {"title": "Where each guard stops", "minutes": 4,
    "steps": ["Take the first two mechanisms: TCP numbering (1), and TLS from the phone to the load balancer (2).",
              "Take the next three: the idempotent producer (3), exactly-once in Kafka (4), and a request id with a unique key (5).",
              "For each one, write what it protects, and the first thing on the path that it cannot see."],
    "expect": "1. Repeated bytes on one connection. It cannot see a retry on a new connection.\n2. Reading and changing of bytes between the phone and the load balancer. It cannot see the data after TLS ends, inside the bank.\n3. A resend of a batch after a lost ack. It cannot see a second send of the same transfer, which gets a new sequence number.\n4. The reads, writes and offset of a consumer inside Kafka. It cannot see a write to PostgreSQL.\n5. Each retry of one tap, at any hop. Its limit is time: a retry after the id is gone is new again."}},
  {"h": "Exactly-once stops at each edge", "body": S2, "figure": FIG2,
   "refs": [{"title": "Apache Kafka documentation: message delivery semantics", "url": KSEM, "kind": "docs"}],
   "try": {"title": "Switch the guards on one at a time", "minutes": 3,
    "steps": ["Read the comment at the top of `DuplicatesDemo.kt`: the four fault rates.",
              "Guess which guard removes the most duplicates, and how many stay before the last guard.",
              "Run the demo with the command of the box.",
              "Run it again with `-Pargs=7` at the end. Write which numbers change."],
    "code": kt(D + "DuplicatesDemo.kt", "sfz.derive.l03.demo.DuplicatesDemoKt"),
    "expect": "```text\nvariant       duplicate rows      extra money\nNONE                     103        53,025.23\nTRANSPORT                 78        38,375.76\nBROKER                    47        23,215.72\nEND_TO_END                 0             0.00\n```\n\nWith `-Pargs=7`: 100, 76, 52 and 0, with 50,480.96 of extra money for no guard. The counts change with the seed, and only the last guard reaches 0."}},
  {"h": "One id from the tap to a unique key", "body": S3, "figure": FIG3,
   "refs": [{"title": "PostgreSQL 18: INSERT, the ON CONFLICT clause", "url": ONCONF, "kind": "docs"},
            {"title": "Bailis et al.: Feral Concurrency Control (SIGMOD 2015)", "url": FERAL, "kind": "read"}],
   "try": {"title": "Post one transfer twice", "minutes": 5,
    "steps": ["From the `labs` folder, start PostgreSQL and open psql: `docker compose -f env/postgres.yml up -d --wait`, then `docker compose -f env/postgres.yml exec db psql -U sfz`.",
              "Make the tables, and run the transfer statement two times. Read the two results and the balances.",
              "Open a second psql. Run the two sessions of the last comment, B within 1.5 seconds of A.",
              "Stop with `docker compose -f env/postgres.yml down -v`."],
    "code": TRY3,
    "expect": "```text\n transaction_isolation\n-----------------------\n read committed\nUPDATE 2\nUPDATE 0\n account_id | balance_cents\n------------+---------------\n acc-01     |         95500\n acc-02     |          4500\n ledger_rows\n-------------\n           1\n```\n\nIn session B, on the test Mac:\n\n```text\nTiming is on.\nUPDATE 0\nTime: 1117.451 ms (00:01.117)\n```\n\nB waits for the commit of A, then finds the id and moves nothing. Your wait depends on when you start B."}},
  {"h": "What the id costs", "body": S4, "figure": FIG4,
   "refs": [{"title": "Stripe API reference: idempotent requests", "url": STRIPE, "kind": "docs"},
            {"title": "IETF draft: The Idempotency-Key HTTP Header Field", "url": IETF, "kind": "docs"}],
   "try": {"title": "How long must the ledger remember?", "minutes": 3,
    "steps": ["Read the comment at the top of `WindowDemo.kt`: the delays of the retries.",
              "Guess the duplicates for a window of 1 hour: more or less than 1 in 1,000 transfers.",
              "Run the demo with the command of the box.",
              "Find the shortest window with no duplicates, and its size at 1,000 transfers a second."],
    "code": kt(D + "WindowDemo.kt", "sfz.derive.l03.demo.WindowDemoKt"),
    "expect": "```text\n100,000 transfers, 2,891 sent again later\nwindow       duplicate rows        id table at 1,000/s\n1 minute                292           60,000 ids, 6 MB\n1 hour                  184      3,600,000 ids, 360 MB\n24 hours                  9     86,400,000 ids, 8.6 GB\n7 days                    0   604,800,000 ids, 60.5 GB\n```\n\n184 in 100,000 is more than 1 in 1,000. In this run, 7 days is the shortest window with 0. The sizes use the 100 bytes for each id that the demo assumes; the test Mac measured 76 for a bare table of `uuidv7()` ids."}}
 ],
 "analogy": "Picture the coffee counter of the lesson on idempotency keys. You order a latte, hear nothing, and order again, so the barista makes two and charges two. The cashier, the rail and the barista each check their own slips, and each sees a new order. Now you keep the number of your first slip and say it again. The till that takes the money looks for that number and charges one time. The picture breaks at time: the till throws away old slips, and a customer who comes back after that is a new order.",
 "in_your_world": "You meet this in each payment, order or booking API that a mobile app calls. Check where the request id is made: in the retry loop, or one time for each tap. Follow it through each hop, and check that the final write has a unique key on it, in the same transaction as the effect. Set the time that you keep ids from the longest retry of your clients.",
 "mistake": "The usual mistake is to trust the exactly-once of a lower layer, or to make the request id inside the retry loop. Each attempt then has its own id, and nothing further on can match them. Make the id one time for each tap, carry it to the final write, and enforce it with a unique key. Do not replace the key with a SELECT before the INSERT: two sessions can both find nothing.",
 "worked": {
  "title": "Find where a duplicate gets through",
  "steps": [
   {"say": "Trace one tap with a lost answer. Write each hop, and the id that each hop sees.", "lang": "text",
    "code": "attempt 1: phone req-1 -> server -> record (producer 7, seq 41) -> ledger row req-1\n           answer lost\nattempt 2: phone req-2 -> server -> record (producer 7, seq 42) -> ledger row req-2"},
   {"say": "Ask each guard. TCP: a new connection. The broker: a new sequence number. The database: a new valid transaction. Each guard lets attempt 2 through.", "lang": "text",
    "code": "TCP numbering       new connection       -> passes\nidempotent producer (7, 42) is new      -> passes\nPostgreSQL          valid transaction    -> passes"},
   {"say": "Fix the phone: one id for each tap. Then the ledger key sees req-1 two times and moves the money one time.", "lang": "text",
    "code": "attempt 1: req-1 -> INSERT ... ON CONFLICT DO NOTHING -> UPDATE 2\nattempt 2: req-1 -> INSERT ... ON CONFLICT DO NOTHING -> UPDATE 0"}
  ]
 },
 "lab": {
  "title": "Count the duplicates of each guard, then fix it end to end",
  "minutes": 15,
  "needs": [],
  "files": [M + "Hops.kt", M + "Pipeline.kt", M + "Faults.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.derive.l03.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 12 tests failed.",
   "Read `Pipeline.kt` and `Faults.kt`. They are given: the server, the consumer and a fixed plan of faults.",
   "In `Hops.kt`, write `Connection.receive` and `Broker.append` from their comments.",
   "Write `Ledger.postOnce`: refuse an id that is in `seen`; else record it and post the row.",
   "Fix `Phone.send`: one id for each tap. Run the tests: all 12 pass, with 103, 78, 47 and 0 duplicates."
  ],
  "hints": [
   "`Connection.receive`: return null when `seq` is not above `highestDelivered`.",
   "`Broker.append`: when `idempotent`, return the old offset of a known (producer, seq) pair before you append.",
   "If END_TO_END stays above 0 while the ledger test passes, the phone still makes a new id for each attempt."
  ],
  "done_when": "All 12 tests in `HopsTest` and `PipelineTest` pass."
 },
 "drill": {
  "title": "The end-to-end write, from memory",
  "minutes": 4,
  "prompt": "Close the lesson. Write the SQL statement that inserts a ledger row with a request id and moves the money only if the row went in. Then compare with the answer.",
  "answer": {"lang": "sql", "src": POST + "\n"}
 },
 "recap": [
  "A lost answer makes the phone retry, and with a new id the ledger gets two rows and no layer reports an error.",
  "The end-to-end argument puts the complete check at the ends; a lower-layer check only makes the common case faster.",
  "TCP, the idempotent producer, Kafka exactly-once and the database each stop a repeat inside their own layer only.",
  "One id made at the tap, carried through each hop and enforced by a unique key at the final write removes each duplicate.",
  "The ledger must keep each id longer than the longest retry, and that memory costs space and one more index write."
 ],
 "quiz": [
  {"q": "Exactly-once is on in Kafka, and there is no request id. The consumer crashes after its insert into PostgreSQL and before it commits its offset. How many ledger rows?",
   "options": ["One, because exactly-once covers the consumer", "Two, because the insert is outside the Kafka transaction",
               "None, because the crash rolls back the insert", "One, because the broker drops the redelivery"],
   "answer": 1,
   "why": "Exactly-once in Kafka saves the offset and the Kafka writes together. The PostgreSQL insert committed outside that transaction, so the redelivered record writes a second row. Only an id checked at the ledger stops it.",
   "from": "msg-10"},
  {"q": "A gateway adds a new Idempotency-Key to each request that it receives. The logs show a key on each request. What does that give against retries?",
   "options": ["Each retry is caught at the ledger", "Nothing: a retry gets a new key too",
               "Retries are caught only within 24 hours", "Retries are caught only on one connection"],
   "answer": 1,
   "why": "The gateway cannot tell a retry from a new request; that is the problem. Only the code that knows the intent, before the first attempt, can make the id."},
  {"q": "A service checks `SELECT ... WHERE request_id = $1` and inserts if no row is found, at read committed. Two copies of one request arrive at the same moment. What happens?",
   "options": ["The second waits for the lock of the first", "The second fails with a serialization error",
               "Both can find nothing, and both insert", "PostgreSQL merges the two inserts"],
   "answer": 2,
   "why": "On the test Mac, two sessions with `INSERT ... WHERE NOT EXISTS` for one id gave 2 rows in each of three runs. No row exists yet, so nothing is locked. A unique key makes the second insert wait and then do nothing."},
  {"q": "Your ledger forgets request ids after 1 hour. Some phones retry after a night offline. What do you do?",
   "options": ["Nothing: 1 hour covers almost all retries", "Make the phone send a new id after 1 hour",
               "Keep ids longer than the longest retry, or let old clients ask first", "Move the check to TCP"],
   "answer": 2,
   "why": "A retry after the id is gone is a new transfer. In the demo, a 1-hour window let 184 of 100,000 through, and 7 days let 0 through. A client older than the window can ask what happened in place of a blind retry."},
  {"q": "Why does the end-to-end argument still keep a reliable network?",
   "options": ["It is needed for correctness", "It makes retries of the full job rarer, a gain in speed",
               "It replaces the checksum at the ends", "It stops duplicates that the application makes"],
   "answer": 1,
   "why": "The paper says that a lower-layer version of the function is worth having as a performance enhancement. The check at the ends stays necessary for correctness."}
 ],
 "terms": [
  {"term": "End-to-end argument", "plain": "A function can be complete and correct only at the ends, where the application knows what correct means."},
  {"term": "Duplicate suppression", "plain": "Recognizing a repeat and not acting on it a second time."},
  {"term": "Idempotent", "plain": "Safe to repeat: a second run has the same effect as the first."},
  {"term": "Idempotency key (request id)", "plain": "One id for one intent, made at the client and sent with each attempt."},
  {"term": "Idempotent producer", "plain": "Kafka's guard: the broker drops a batch with a producer id and sequence number that it has."},
  {"term": "Check-then-act", "plain": "A read followed by a write that depends on it. Two copies at the same time can both pass the check."},
  {"term": "Window", "plain": "How long the final write remembers each id. A retry after it is a new request."},
  {"term": "UUIDv7", "plain": "A UUID that starts with a timestamp, so new ids go to the right edge of an index."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"Kafka is exactly-once and the database is SERIALIZABLE, so a transfer cannot be recorded two times.\" Explain why it can, and what fixes it.",
  "answer": "Each guarantee holds inside its own layer. A phone that loses an answer sends the transfer again on a new connection, so TCP sees new bytes, Kafka sees a new send, and the database sees a new valid transaction. Only the phone knows that the two requests are one transfer. So the phone makes one id at the tap, each hop carries it, and the ledger has a unique key on it, checked in the same transaction as the money. In our lab, that took the duplicates from 47 to 0."
 },
 "deeper": {
  "minutes": 10,
  "body": "Read the paper of Saltzer, Reed and Clark. It is 12 pages, and it also applies the argument to encryption, delivery acknowledgement and recovery from crashes.\n\nRead the section \"Quantifying Uniqueness Anomalies\" of \"Feral Concurrency Control\". It measures how many duplicates a Rails uniqueness validation lets through, with and without a database index.\n\nThe lesson \"Durable execution: workflows that survive crashes\" shows the same edge for a workflow engine. It records the result of each step one time, and a step can still run more than one time."
 },
 "sources": [
  {"title": "Saltzer, Reed and Clark: End-to-End Arguments in System Design (ACM TOCS 2(4), 1984)", "url": E2E},
  {"title": "Bailis et al.: Feral Concurrency Control (SIGMOD 2015)", "url": FERAL},
  {"title": "Stripe API reference: idempotent requests", "url": STRIPE},
  {"title": "IETF draft: The Idempotency-Key HTTP Header Field (revision 09)", "url": IETF},
  {"title": "PostgreSQL 18: INSERT, the ON CONFLICT clause", "url": ONCONF}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/derive03_stage.py), added by another agent
from derive03_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/derive-03.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
