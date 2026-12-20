"""Lesson repl-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/repl01.py

The running example: the payments of one card network on three machines, a leader and the followers f1 (20 ms
away) and f2 (50 ms away), with a payment every 4 ms and a leader crash at 1,001 ms. That is the data of the lab
(labs/sim/src/main/kotlin/sfz/repl/l01) and of its demos. The demos run on a virtual clock, so they print the
same lines on each computer. Part 3 adds a real MySQL 8.4 server. Each number comes from a run on the test Mac
or from a source that the text names: see brief/retrofit/repl-01.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import sequence, figure

lab = "labs/sim/src"
read = lambda p: (ROOT / p).read_text()


def demo(main, args=None):
    a = f" -Pargs='{args}'" if args else ""
    return f"./gradlew :sim:demo -Pmain=sfz.repl.l01.demo.{main}{a} -q"


def bash(title, lines, file=None, run=None):
    c = {"lang": "bash", "title": title, "src": "\n".join(lines) + "\n"}
    if file:
        c["file"] = file
    if run:
        c["run"] = run
    return c


def block(path, start, end):
    """Lines start..end (1-based, inclusive) of a lab file, with the common indent removed."""
    import textwrap
    lines = read(path).splitlines()[start - 1:end]
    return textwrap.dedent("\n".join(lines)) + "\n"


DEMO = f"{lab}/demo/kotlin/sfz/repl/l01/demo/"
SOLUTION = f"{lab}/solution/kotlin/sfz/repl/l01/Replication.kt"
PG = "https://www.postgresql.org/docs/18/"
MYSQL = "https://dev.mysql.com/doc/refman/8.4/en/"

# ------------------------------------------------------------------ part 1
S0 = """Send each change to one machine, the leader, and let the other copies follow its log in order. Without one leader, two copies can apply the same two changes in two orders.

The example of this lesson is the payment `pay-77`. Client A sends `captured` at 0 ms, and client B sends `refunded` at 1 ms. Copy X is 2 ms from A and 9 ms from B. Copy Y is 8 ms from A and 3 ms from B.

On the test Mac, the demo of the box sent each change to both copies:

- Copy X applied `captured` at 2 ms and `refunded` at 10 ms.
- Copy Y applied `refunded` at 4 ms and `captured` at 8 ms.

So X says refunded and Y says captured. Each copy did what it was told, and no copy knows that it is wrong. Nothing repairs this later.

The fix is one writer. One machine, the leader, takes each change. It appends the change to its log, and each entry gets the next number: its position. The other machines are followers. Each one reads the log of the leader and applies the entries in position order. Two copies that start from the same data and apply the same entries in the same order end with the same data.

In the second half of the demo, copy X is the leader. It logged `captured` at position 1 and `refunded` at position 2, and Y applied them in that order. Both copies said refunded.

Writes go only to the leader. Reads can go to any copy. This is single-leader replication. PostgreSQL calls the leader the primary and a follower a standby, and its log is the write-ahead log. MySQL and Redis use the words source and replica.

Keep the picture of one numbered log, with each follower at some position in it. Each later question of this lesson is a question about positions.

Next action: run the box, and predict the second run before you read it."""

def fig0(wide):
    return sequence(
        "Sequence with four parties: client A sends captured, which reaches copy X at 2 ms and copy Y at 8 ms. Client B "
        "sends refunded, which reaches copy Y at 4 ms and copy X at 10 ms. Copy X ends with refunded, copy Y with captured.",
        [("Client A", "sky"), ("Copy X", "lilac"), ("Copy Y", "lilac"), ("Client B", "sky")],
        [("call", 0, 1, ("captured, 2 ms", "2 ms")), ("call", 3, 2, ("refunded, 4 ms", "4 ms")),
         ("call", 0, 2, ("captured, 8 ms", "captured, 8 ms")), ("call", 3, 1, ("refunded, 10 ms", "refunded, 10 ms")),
         ("note", 1, "refunded", "lilac"), ("note", 2, "captured", "acc")], wide=wide)

FIG0 = figure(
    "With no leader, two copies end with two answers",
    "The messages of the first half of the demo, from the top to the bottom, with the time each copy applies them.",
    fig0(True), fig0(False),
    "`OrderDemo` on the test Mac. With a leader, Y applies the log of X in position order, and both say refunded.")

TRY0 = bash("in the labs folder", [demo("OrderDemoKt"), demo("OrderDemoKt", "3 9")],
            DEMO + "OrderDemo.kt", demo("OrderDemoKt"))

# ------------------------------------------------------------------ part 2 (the video "async-failover" sits here)
S1 = """Choose the moment when the leader says OK, because that moment decides what a dead leader takes with it. The OK is the acknowledgement, and the client counts the payment as done.

- Asynchronous: OK when the entry is on the disk of the leader. The followers get it later.
- Synchronous: OK when each follower confirmed the entry.
- Wait for one: OK when one follower confirmed it. MySQL calls this semi-synchronous.

The lab simulator runs the three choices. Follower f1 is 20 ms from the leader and f2 is 50 ms, one way. A payment arrives every 4 ms, and the leader dies at 1,001 ms. Then the simulator promotes the follower with the highest position. On the test Mac:

| The leader says OK when | Each payment waits | OKs before the crash | Lost after the crash |
|---|---|---|---|
| its own disk has it | 0 ms | 250 | 4 |
| one follower has it | 40 ms | 241 | 0 |
| both followers have it | 100 ms | 226 | 0 |

Asynchronous lost 4 payments: f1 was at position 246, and 247 to 250 were still on the wire. Each of the 4 card readers heard OK. A follower is usually a few milliseconds behind, but nothing limits the gap. A follower behind a slow link loses more.

Wait for one costs one round trip to the nearest follower, 40 ms. Wait for both costs the round trip to the farthest, 100 ms, and one frozen follower stops each payment.

"A follower has it" can mean three points. PostgreSQL lets each transaction choose with `synchronous_commit`. `remote_write` waits until the standby wrote the entry to its operating system. `on` waits until the standby flushed it to disk. `remote_apply` waits until a query on the standby sees it. The lesson on PostgreSQL replication runs them.

With f1 2 ms away and f2 70 ms away, wait for one cost 4 ms, and the asynchronous run lost 0. Both followers were near in time, so nothing was in flight. Wait for both cost 140 ms.

Next action: run the box, and explain why wait for both did not get cheaper."""

def fig1(wide):
    return sequence(
        "Sequence with three parties: the card reader sends a payment to the leader, which writes it to its disk. An "
        "asynchronous leader says OK now. A leader that waits for one sends the entry to f1 in 20 ms, f1 confirms in 20 ms, "
        "and the leader says OK at 40 ms.",
        [(("Card reader", "Reader"), "peach"), ("Leader", "lilac"), ("f1", "lilac")],
        [("call", 0, 1, "payment"), ("note", 1, "on its disk", "lilac", ("async: OK at 0 ms", "async: OK now")),
         ("call", 1, 2, ("entry, 20 ms", "20 ms")), ("reply", 2, 1, ("confirmed, 20 ms", "20 ms")),
         ("reply*", 1, 0, "OK at 40 ms")], wide=wide)

FIG1 = figure(
    "Wait for one follower: the OK is 40 ms later",
    "One payment from the top to the bottom, with the one-way delay of each message.",
    fig1(True), fig1(False),
    "`CommitDemo` on the test Mac. Wait for both adds the round trip to f2, so each payment waits 100 ms.")

TRY1 = bash("in the labs folder", [demo("CommitDemoKt"), demo("CommitDemoKt", "2 70")],
            DEMO + "CommitDemo.kt", demo("CommitDemoKt"))

# ------------------------------------------------------------------ part 3
S2 = """Find out what "wait for one" does when no follower answers. MySQL waits 10 seconds once, then stops waiting, and no client gets an error.

The box turns on semi-synchronous replication on a MySQL 8.4.13 server with no replica. On the test Mac:

- `SHOW VARIABLES` printed `rpl_semi_sync_source_timeout` 10000, in milliseconds, and `rpl_semi_sync_source_wait_for_replica_count` 1.
- The first INSERT returned after 10.011 s, 10.003 s and 10.006 s in three runs. It returned OK, with no error and no warning.
- The second INSERT returned after 4.5 ms, 3.3 ms and 2.5 ms.
- `Rpl_semi_sync_source_status` went from ON to OFF.
- The server log had one line: `Timeout waiting for reply of binlog`.

The MySQL manual says that the source "reverts to asynchronous replication" after the timeout. It turns semi-synchronous on again when a replica catches up. So between those two moments, the database is asynchronous, and each OK can be lost at failover.

The lab simulator shows the cost. With both followers stalled and a timeout of 500 ms, the first payment waited 500 ms, and each later payment waited 4 ms or less. The crash then lost 149 acknowledged payments. The setting had "synchronous" in its name all the time.

PostgreSQL does the opposite. Its docs say that commits that wait for a synchronous standby "may never be completed" if that standby crashes. It keeps its promise and stops the payments. MySQL keeps the payments going and drops its promise. Neither is wrong, but you must know which one you run.

Watch the status, not the setting. In MySQL, alert when `Rpl_semi_sync_source_status` is OFF while `rpl_semi_sync_source_enabled` is ON.

Next action: run the box, and time the first INSERT."""

def fig2(wide):
    return sequence(
        "Sequence with three parties: the app sends INSERT 1 to the MySQL source. The source waits for a replica, and no "
        "replica answers. After 10 seconds the source says OK and its semi-sync status goes OFF. INSERT 2 gets its OK after 4 ms.",
        [("App", "sky"), (("MySQL source", "Source"), "lilac"), ("Replica", "lilac")],
        [("note", 2, ("not connected", "absent"), "stone"),
         ("call", 0, 1, "INSERT 1"), ("note", 1, ("waits for a replica", "waits"), "butter", ("no reply in 10 s", "10 s")),
         ("reply", 1, 0, ("OK after 10.0 s", "OK, 10.0 s")), ("note", 1, ("semi-sync status OFF", "status OFF"), "acc"),
         ("call", 0, 1, "INSERT 2"), ("reply", 1, 0, ("OK after 4 ms", "OK, 4 ms"))], wide=wide)

FIG2 = figure(
    "MySQL waits 10 s once, then stops waiting",
    "Two INSERTs on a semi-synchronous MySQL source with no replica, from the top to the bottom.",
    fig2(True), fig2(False),
    "MySQL 8.4.13 in Docker on the test Mac, three runs. The first wait was 10.003 to 10.011 s, the second 2.5 to 4.5 ms.")

TRY2 = {"lang": "sql", "title": "mysql as root",
        "src": """INSTALL PLUGIN rpl_semi_sync_source SONAME 'semisync_source.so';
SHOW VARIABLES LIKE 'rpl_semi_sync_source%';
CREATE TABLE pay (id int PRIMARY KEY AUTO_INCREMENT, amount int);

SET GLOBAL rpl_semi_sync_source_enabled = ON;
SHOW STATUS LIKE 'Rpl_semi_sync_source_status';
INSERT INTO pay (amount) VALUES (3000);
INSERT INTO pay (amount) VALUES (3000);
SHOW STATUS LIKE 'Rpl_semi_sync_source_status';
"""}

# ------------------------------------------------------------------ part 4
S3 = """Start a new follower from a snapshot and the log position of that snapshot, then ask the leader for each entry after it. The same position lets a follower that was away catch up.

A snapshot is a copy of the data at one moment. The leader cannot stop the payments while you copy 2 TB, so it takes the snapshot while it writes, and notes the position. The new follower loads the snapshot and asks for each entry after that position. Start one entry too late, and the follower lacks a payment, with nothing to say so. Start too early, and it applies an entry two times.

The box cuts the link to f1 from 200 ms to 500 ms. A payment comes every 10 ms. On the test Mac:

1. At 199 ms, the leader and f1 were both at position 20.
2. At 515 ms, entry 52 arrived. f1 was still at 20, so it saw a gap and did not apply 52.
3. f1 asked for each entry after 20. At 525 ms, entries 21 to 53 arrived, and f1 was at 53.

The gap is the signal, and one round trip fixes it. That works only while the leader still has the entries. In the demo the leader then kept only its last 20 entries. The oldest that it still had was 81, so f1 got a new snapshot at position 100. With 90 entries kept, f1 applied 80 entries and needed no snapshot.

Each database makes this trade. A PostgreSQL replication slot is the note of the leader that says how far one follower got, and the leader keeps each entry after it. One follower that stays away fills the disk of the leader. PostgreSQL 18.7 on the test Mac has the setting `idle_replication_slot_timeout`, which gives up on such a slot. Its docs say that the default, 0, turns the check off.

Redis keeps a fixed backlog in memory. In the lesson on Redis persistence and replication, a replica that comes back sends its replication id and offset. On the test Mac, Redis 8.10.3 sent 3,700 bytes of backlog for 100 missed writes. After 1,000 missed writes with a backlog of 16 KB, it sent a full copy.

Next action: run the box, and find the line where f1 sees the gap."""

def fig3(wide):
    return sequence(
        "Sequence with two parties: the link to f1 is cut at 200 ms while the leader writes on. At 515 ms entry 52 reaches "
        "f1, which is at 20 and sees a gap. f1 asks for each entry after 20, and the leader sends entries 21 to 53.",
        [("Leader", "lilac"), ("f1", "lilac")],
        [("note", 0, ("link cut at 200 ms", "link cut, 200 ms"), "stone", ("writes 21 to 50", "writes 21 to 50")),
         ("call", 0, 1, ("entry 52, at 515 ms", "entry 52")), ("note", 1, "gap after 20", "acc"),
         ("call", 1, 0, "each entry after 20"), ("reply", 0, 1, ("entries 21 to 53, at 525 ms", "21 to 53")),
         ("note", 1, ("at 53: caught up", "at 53"), "mint")], wide=wide)

FIG3 = figure(
    "A gap tells f1 to ask for each entry after 20",
    "The link to f1 comes back at 500 ms. The messages from the top to the bottom.",
    fig3(True), fig3(False),
    "`CatchUpDemo` on the test Mac. If the leader no longer has entry 21, f1 must start again from a snapshot.")

TRY3 = bash("in the labs folder", [demo("CatchUpDemoKt"), demo("CatchUpDemoKt", "90")],
            DEMO + "CatchUpDemo.kt", demo("CatchUpDemoKt"))

# ------------------------------------------------------------------ part 5
S4 = """When the leader dies, notice the silence, choose the follower with the highest position, and send the clients to it. That is failover.

1. Notice. Nothing tells a follower that the leader is dead. It only sees that the entries and the heartbeats stop. A heartbeat is a small message that says "I am here". So each system waits for a timeout. The MongoDB docs give 10 seconds by default. They say that the median time to elect a new primary is usually 12 seconds or less.
2. Choose. The follower with the highest position loses the least. With wait for one, the follower that confirmed has each acknowledged payment. The other followers must agree on the choice, also when some of them cannot reach the others. That agreement is consensus, the subject of the track "Consistency and consensus".
3. Redirect. The clients must now reach the new leader. A DNS name moves to it, or a proxy sends each request to the leader, or a client library asks each machine. When the old leader comes back, it must join as a follower.

Each timeout is a bet. A long timeout means that writes fail for the full time. A short timeout replaces a leader that was only slow, for example in a long garbage collection pause. The new leader then gets the full load, and it can be slow too. The lesson "Detecting failure: timeouts, heartbeats and gray failure" shows why no timeout fits each case. For this reason, many teams fail over by hand.

In the lab simulator, the leader dies at 1,001 ms at position 250. f1 is at 246 and f2 at 238, so the simulator promotes f1. Its next id is 247.

The next part shows what that number 247 does.

Next action: read the figure, and find the step where a client can still send to the dead leader."""

def fig4(wide):
    return sequence(
        "Sequence with four parties: the leader sends heartbeats, then dies. f1 hears nothing for the timeout. f1 asks f2 for "
        "its vote with its position 246, and f2, at 238, says yes. f1 is the new leader, and the card reader sends the next "
        "payment to f1.",
        [("Leader", "lilac"), ("f1", "lilac"), ("f2", "lilac"), (("Card reader", "Reader"), "peach")],
        [("call", 0, 1, "heartbeat"), ("note", 0, ("dies at 250", "dies"), "stone"),
         ("note", 1, ("no heartbeat: timeout", "timeout"), "butter"),
         ("call", 1, 2, ("vote for me: 246", "vote: 246")), ("reply", 2, 1, ("yes, I am at 238", "yes: 238")),
         ("note", 1, "new leader", "acc"), ("call", 3, 1, ("next payment", "payment"))], wide=wide)

FIG4 = figure(
    "Silence, a timeout, a vote, then a new leader",
    "The three steps of a failover from the top to the bottom: notice, choose, redirect.",
    fig4(True), fig4(False),
    "Positions from `FailoverDemo` on the test Mac. The vote is the step that consensus makes safe.")

# ------------------------------------------------------------------ part 6
S5 = """Expect a failover under asynchronous replication to lose acknowledged writes and to give their ids to new rows. Fence the old leader before you promote a new one, or you get two leaders.

The box crashes the leader of the lab. On the test Mac, the clients heard OK for 250 payments, and f1 had 246. So `pay-247` to `pay-250` exist on no running machine. Then the new leader stored four refunds as ids 247 to 250. A cache saved `id 247 -> pay-247` when the card reader heard OK. Now id 247 means a payment in the cache and a refund in the database.

GitHub had this problem in September 2012. Its post says that an out-of-date MySQL server became the leader. The ids that Redis held no longer matched the rows, and for seven minutes some users saw 16 private repositories of other people.

With wait for one, the same crash loses nothing. Clients heard OK for 241 payments, and f1 had each of them. No reused id is in the cache, because no client heard of a payment 247.

Two leaders are worse. A leader that is only cut off can still take writes from clients that reach it. Then two machines take writes and give out the same ids. That is split brain.

Fencing fixes it: make sure that the old leader cannot write before the new one starts. Turn it off, cut its network, or let its lease end. The lesson "Leases, locks and fencing tokens" builds this.

The GitHub outage of 21 October 2018 had both problems. The network between its East Coast hub and its main East Coast data centre was cut for 43 seconds. Its failover tool promoted leaders on the West Coast, and the West Coast took writes for nearly 40 minutes. The old leaders held writes that the West never got. GitHub restored and merged the two histories, and the service was degraded for 24 hours and 11 minutes. Then it stopped promotion across regions.

Next action: run the box, and predict the ids of the four refunds."""

def fig5(wide):
    return sequence(
        "Sequence with four parties: the card reader sends pay-247 to the old leader and hears OK, id 247. It saves 247 = "
        "pay-247 in the cache. The old leader dies. The card reader sends refund-1 to the new leader, which stores it as id 247.",
        [(("Card reader", "Reader"), "peach"), (("Old leader", "Old"), "lilac"), ("Cache", "butter"), (("New leader", "New"), "lilac")],
        [("call", 0, 1, "pay-247"), ("reply", 1, 0, "OK, id 247"), ("call", 0, 2, ("save 247 = pay-247", "247 = pay-247")),
         ("note", 1, ("dies at 1,001 ms", "dies"), "stone"), ("call", 0, 3, "refund-1"),
         ("reply*", 3, 0, ("stored as id 247", "id 247"))], wide=wide)

FIG5 = figure(
    "The new leader gives id 247 to a refund",
    "One id across a failover with asynchronous replication, from the top to the bottom.",
    fig5(True), fig5(False),
    "`FailoverDemo` on the test Mac. With wait for one, no client heard of pay-247, so the cache never saved it.")

TRY5 = bash("in the labs folder", [demo("FailoverDemoKt"), demo("FailoverDemoKt", "sync")],
            DEMO + "FailoverDemo.kt", demo("FailoverDemoKt"))

# ------------------------------------------------------------------ the record
L = {
 "id": "repl-01",
 "format": 2,
 "title": "One leader, many followers: sync, async and failover",
 "minutes": 65,
 "goal": "By the end, you can name what each OK rule costs, start a follower from a snapshot, and fail over with no lost acknowledged write.",
 "before": [
  {"id": "found-01", "idea": "A log is the notebook of a system: each record goes on the next line, and nobody rubs a line out."},
  {"id": "found-03", "idea": "A fault is one part that goes wrong; a failure is the full system that stops serving its users."}
 ],
 "warmup": {
  "q": "A MySQL 8.4 source runs semi-synchronous replication with its default settings, and no replica is connected. An app sends two INSERTs, one after the other. What occurs?",
  "options": ["The two INSERTs fail at once with an error, because no replica is there",
              "The first INSERT waits about 10 s and returns OK; the second returns in a few milliseconds",
              "Each INSERT waits about 10 s and then returns OK",
              "The two INSERTs wait until a replica connects"],
  "answer": 1,
  "why": "On the test Mac, the first INSERT returned OK after 10.003 to 10.011 s in three runs, and the second after 2.5 to 4.5 ms. After the timeout, MySQL reverts to asynchronous replication and sets `Rpl_semi_sync_source_status` to OFF. No client sees an error."
 },
 "sections": [
  {"h": "One leader puts the changes in order", "body": S0, "figure": FIG0,
   "try": {"title": "Two copies with and without a leader", "minutes": 3,
    "steps": ["From the `labs` folder, run the first command. It needs no Docker: a virtual clock runs it.",
              "Read the two halves: no leader, then copy X as the leader.",
              "Before the second command, predict: do the copies agree with no leader when B is 3 ms from X?"],
    "code": TRY0,
    "expect": "The first command prints:\n\n```text\nNo leader: each client writes to both copies\n    2 ms  copy X applies captured  (from client A)\n    4 ms  copy Y applies refunded  (from client B)\n    8 ms  copy Y applies captured  (from client A)\n   10 ms  copy X applies refunded  (from client B)\n  copy X says pay-77 is refunded, copy Y says captured\n```\n\nThe second half ends with `leader X says pay-77 is refunded, follower Y says refunded`. With `-Pargs='3 9'`, the two copies hear the changes in the same order and both say refunded. That is luck: the next pair of changes can come in the other order. With a leader, the order is in the log."}},
  {"h": "When the leader says OK", "body": S1, "figure": FIG1,
   "refs": [{"title": "PostgreSQL 18: Synchronous replication", "url": PG + "warm-standby.html#SYNCHRONOUS-REPLICATION", "kind": "docs"}],
   "try": {"title": "What each OK rule costs", "minutes": 4,
    "steps": ["From the `labs` folder, run the first command, and read the table.",
              "Read the last block: semi-sync with both followers stalled and a timeout of 500 ms.",
              "Run the second command. Find the choices that got cheaper."],
    "code": TRY1,
    "expect": "The first command prints:\n\n```text\nmode                        commit p50 commit max  said OK  new leader  lost\nasync                             0 ms       0 ms      250   f1 at 246     4\nsync, 1 of 2 followers           40 ms      40 ms      241   f1 at 246     0\nsync, both followers            100 ms     100 ms      226   f1 at 246     0\nsemi-sync, timeout 500 ms        40 ms      40 ms      241   f1 at 246     0\n\nThe same semi-sync leader, with both followers stalled (600 and 700 ms away):\nsemi-sync, timeout 500 ms         4 ms     500 ms      250   f1 at 101   149\n  semi-sync switched itself off at 500 ms and stayed off: every later commit returned at once\n```\n\nWith `-Pargs='2 70'`, wait for one costs 4 ms and async loses 0. Wait for both costs 140 ms, because it still waits for f2, now 70 ms away."}},
  {"h": "Semi-sync on a bad day", "body": S2, "figure": FIG2,
   "refs": [{"title": "MySQL 8.4: Semisynchronous replication", "url": MYSQL + "replication-semisync.html", "kind": "docs"},
            {"title": "PostgreSQL 18: Synchronous replication", "url": PG + "warm-standby.html#SYNCHRONOUS-REPLICATION", "kind": "docs"}],
   "try": {"title": "Make MySQL stop waiting", "minutes": 4,
    "steps": ["From the `labs` folder, start MySQL: `docker compose -f env/mysql.yml up -d --wait`.",
              "Open a root prompt: `docker compose -f env/mysql.yml exec db mysql -uroot -psfz course`.",
              "Run the box. Count the seconds of the first INSERT.",
              "Stop the server: `docker compose -f env/mysql.yml down -v`."],
    "code": TRY2,
    "expect": "`SHOW VARIABLES` lists `rpl_semi_sync_source_timeout` 10000 and `rpl_semi_sync_source_wait_for_replica_count` 1. The status is ON. The two INSERTs print:\n\n```text\nQuery OK, 1 row affected (10.01 sec)\nQuery OK, 1 row affected (0.00 sec)\n```\n\nThe first one waits about 10 seconds, and the second returns at once. The last status is OFF. No statement prints an error."}},
  {"h": "A new follower: snapshot and position", "body": S3, "figure": FIG3,
   "refs": [{"title": "PostgreSQL 18: Replication settings (idle_replication_slot_timeout)", "url": PG + "runtime-config-replication.html", "kind": "docs"}],
   "try": {"title": "A follower falls behind and catches up", "minutes": 3,
    "steps": ["From the `labs` folder, run the first command. The link to f1 is cut from 200 to 500 ms.",
              "Before you read the output, write what f1 asks the leader for when the link comes back.",
              "Run the second command, where the leader keeps its last 90 entries. Does f1 need a snapshot?"],
    "code": TRY3,
    "expect": "```text\n  199 ms  leader at  20, f1 at  20   (the link to f1 is cut at 200 ms)\n  499 ms  leader at  50, f1 at  20   (the link comes back at 500 ms)\n  516 ms  leader at  52, f1 at  20   (entry 52 arrived at 515: f1 sees a gap after 20 and asks for everything after 20)\n  526 ms  leader at  53, f1 at  53   (entries 21 to 53 arrived at 525)\n 1000 ms  leader at 100, f1 at 100\n\nAgain, but the leader keeps only its last 20 log entries when f1 comes back:\n  f1 asks for entries after 20: leader: entries after 20 are gone (oldest kept: 81); rebuild from a snapshot\n  f1 restored from a snapshot at position 100; rows match the leader: true\n```\n\nWith `-Pargs='90'`, the last line is `f1 asks for entries after 20: applied 80, now at 100`. No snapshot."}},
  {"h": "Failover: notice, choose, redirect", "body": S4, "figure": FIG4,
   "refs": [{"title": "MongoDB: Replica set elections", "url": "https://www.mongodb.com/docs/manual/core/replica-set-elections/", "kind": "docs"}]},
  {"h": "What a failover breaks", "body": S5, "figure": FIG5,
   "refs": [{"title": "GitHub: October 21 post-incident analysis", "url": "https://github.blog/news-insights/company-news/oct21-post-incident-analysis/", "kind": "read"},
            {"title": "GitHub: GitHub availability this week (September 2012)", "url": "https://github.blog/news-insights/the-library/github-availability-this-week/", "kind": "read"}],
   "try": {"title": "Lose four payments, reuse four ids", "minutes": 3,
    "steps": ["From the `labs` folder, run the first command. A cache saves `id -> payment` at each OK.",
              "Predict the ids of the four refunds after the crash.",
              "Run the second command, where the leader waits for one follower. Compare."],
    "code": TRY5,
    "expect": "```text\nmode: asynchronous\n1,001 ms  the leader dies at position 250; clients have heard OK for 250 payments\n          f1 has applied up to position 246\n          f2 has applied up to position 238\n          promote f1, the most up to date; its next id is 247\n          acknowledged but not on f1: [pay-247, pay-248, pay-249, pay-250]\n\n 1101 ms  the new leader stores refund-1 as id 247  <- the cache says id 247 is pay-247\n```\n\nThe next three lines give ids 248 to 250 the same way. With `sync`, the clients heard OK for 241 payments, and the list is `[none]`."}}
 ],
 "analogy": "Picture the café notebook again, now copied at two other branches. Only the head clerk writes in it, and she numbers each line. Each branch copies her lines in number order and never writes its own.\n\nA customer who pays waits until the clerk says \"noted\". She can say it when her ink is dry, or when a branch phones back with \"we have line 247\". If the head shop burns down, the branch with the most lines takes over, and its next line is 247 again.\n\nThe picture breaks at the phone. A clerk hears a dead line at once. A database sees only silence, and it cannot tell a dead leader from a slow one.",
 "in_your_world": "You meet this each time a managed database fails over: RDS, Cloud SQL or a Patroni cluster. Ask two questions of each one. When does a commit return: before or after a standby has the WAL? And what happens to commits when the standby goes away: do they wait, or does the database quietly turn asynchronous? On MySQL, put `Rpl_semi_sync_source_status` on a dashboard. On PostgreSQL, read `synchronous_standby_names` and `synchronous_commit`.",
 "mistake": "The usual mistake is to promote a follower while the old leader can still take writes. Two leaders then give out the same ids, and the two histories cannot be merged by a tool. Fence first: turn the old leader off, cut its network or let its lease end. Then promote. Also check each database id that a cache or another service keeps across a failover. Asynchronous replication can give the same id to a new row.",
 "compare": {
  "title": "The three OK rules at failover",
  "head": ["The leader says OK when", "Each payment waits (lab)", "Lost after the crash (lab)", "When no follower answers"],
  "rows": [["its own disk has it", "0 ms", "4", "nothing changes"],
           ["one follower has it", "40 ms", "0", "MySQL: falls back to async after 10 s; PostgreSQL: waits"],
           ["each follower has it", "100 ms", "0", "each payment waits"]],
  "note": "Lab numbers from `CommitDemo` on the test Mac (f1 20 ms, f2 50 ms, one way). The last column comes from the MySQL run of part 3 and the PostgreSQL 18 docs."
 },
 "worked": {
  "title": "Choose the OK rule for a payments database",
  "steps": [
   {"say": "Write the facts: two followers, f1 in another building of the region and f2 in another region. A lost acknowledged payment means money that nobody can find.", "lang": "text",
    "code": "leader -> f1   2 ms one way\nleader -> f2  70 ms one way\nlost OK       not allowed"},
   {"say": "Asynchronous loses each payment that is on the wire at the crash. The lab lost 0 with f1 at 2 ms and 4 with f1 at 20 ms.", "lang": "text",
    "code": "async          0 ms wait     loses what is in flight"},
   {"say": "Wait for both costs the round trip to f2, and one frozen follower stops each payment. Wait for one costs the round trip to f1, and loses nothing at a crash.", "lang": "text",
    "code": "wait for both  140 ms        stops when f2 freezes\nwait for one     4 ms        loses 0 (lab, '2 70')"},
   {"say": "Choose wait for one, and decide what occurs when f1 is gone. On MySQL, alert on the status OFF. On PostgreSQL, list f2 as a second candidate in `synchronous_standby_names`.", "lang": "text",
    "code": "choice: wait for one, with a second candidate and an alert"}
  ]
 },
 "lab": {
  "title": "A leader, two followers and a failover, on a virtual clock",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/repl/l01/Replication.kt", f"{lab}/main/kotlin/sfz/repl/l01/Sim.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.repl.l01.*'",
  "steps": [
   "Run the tests from the `labs` folder. They need no Docker, because `Sim` runs a virtual clock. On the test Mac, all 22 tests failed.",
   "Read `Replication.kt`. `Cluster` already sends entries with a delay, keeps each link in order, drops messages of crashed machines and answers catch-up requests.",
   "Write `Node.apply`: apply entries in position order, skip each entry that the node has, and stop at a gap. `CatchUpTest` checks it.",
   "Write `Cluster.isAcknowledged` for the three modes. Semi-sync switches itself off after its timeout. `AckTest` checks the waits of this lesson.",
   "Write `Cluster.failover`: promote the live follower with the highest position, reset its id counter, and list the lost acknowledged writes."
  ],
  "hints": [
   "`apply`: `continue` when `entry.position <= position`, `break` when `entry.position != position + 1`. Otherwise put the row, add the entry to `log` and move `position`.",
   "`isAcknowledged`: write a local `fun has(f: Node) = (confirmed[f.name] ?: 0) >= entry.position`. For semi-sync, check in this order: switched off, any follower has it, then the timeout.",
   "`failover`: compute `acknowledged.filter { it.entry.position > chosen.position }` before you call `promote`. If a property test fails, jqwik prints the smallest case: copy it into a plain test."
  ],
  "done_when": "All 22 tests in `CatchUpTest`, `AckTest`, `FailoverTest` and `FailoverPropertyTest` pass."
 },
 "drill": {
  "title": "The OK rule, from memory",
  "minutes": 4,
  "prompt": "Close the lab. Write `isAcknowledged(entry, waitedMs)` for three modes: asynchronous, synchronous to N followers, and semi-synchronous with a timeout that switches the leader to asynchronous. `confirmed[name]` is the highest position that each follower confirmed. Then compare with the answer.",
  "answer": {"lang": "kotlin", "title": "Replication.kt", "src": block(SOLUTION, 257, 272), "file": SOLUTION}
 },
 "recap": [
  "One leader appends each change to a numbered log, and each follower applies it in position order, so the copies agree.",
  "The OK rule sets the cost: asynchronous waits 0 ms and lost 4 payments, wait for one waited 40 ms and lost none.",
  "MySQL semi-sync waits 10 seconds once and then turns asynchronous with no error; PostgreSQL keeps commits waiting.",
  "A new or returning follower starts from a snapshot and a position, while the leader still has the entries after it.",
  "Failover notices silence after a timeout, chooses the follower with the highest position and redirects the clients.",
  "An asynchronous failover loses acknowledged writes and reuses their ids, and two leaders need fencing."
 ],
 "quiz": [
  {"q": "The leader is asynchronous. It dies at position 250, and f1 is at 246. f1 becomes the leader. What occurs to the payments 247 to 250?",
   "options": ["f1 gets them from f2 after the promotion", "They are lost, although each card reader heard OK",
               "The card readers get an error and send them again", "f1 waits for the old leader to come back"],
   "answer": 1,
   "why": "Asynchronous means OK when the leader's own disk has the entry. f2 was at 238, so nobody has 247 to 250. The lab run lost exactly these 4 payments."},
  {"q": "A team turns on semi-synchronous replication in MySQL and treats each OK as safe on two machines. The replica is down for an hour. What is true of that hour?",
   "options": ["Each INSERT waits 10 seconds and returns OK", "Each INSERT fails, so no OK is unsafe",
               "After the first INSERT waits 10 seconds, the source is asynchronous", "The source refuses new connections"],
   "answer": 2,
   "why": "After `rpl_semi_sync_source_timeout`, 10,000 ms by default, MySQL reverts to asynchronous replication and sets the status OFF. On the test Mac the second INSERT took 4.5 ms or less. Each OK of that hour is on one machine only."},
  {"q": "A follower comes back after one day and asks for each entry after position 4,812. The leader keeps only the last hour of its log. What must the follower do?",
   "options": ["Apply the entries from the oldest that the leader still has", "Start again from a new snapshot",
               "Ask another follower for the newest entries only", "Skip the gap and apply the new entries"],
   "answer": 1,
   "why": "A follower that applies entries after a gap lacks payments forever. In the demo the oldest entry left was 81 and f1 was at 20, so f1 restored a snapshot at position 100."},
  {"q": "A network cut isolates the leader for 43 seconds, and a tool promotes a follower in another region. Clients that reach the old leader still write to it. What is this state?",
   "options": ["Replication lag", "A lost update", "Split brain", "Presumed abort"],
   "answer": 2,
   "why": "Two machines take writes and give out ids, so the two histories differ. GitHub had this in October 2018. Fencing fixes it: the old leader must not write before the new one starts."},
  {"q": "A Redis replica comes back after a short break. The backlog of the primary still holds each byte after the offset of the replica. What does the replica get?",
   "options": ["A full copy of the data set", "Only the bytes after its offset",
               "Nothing: it serves its old data until a restart", "The newest key of each type"],
   "answer": 1,
   "why": "The replica sends its replication id and offset. If the backlog still has each byte after the offset, the primary sends only those bytes. On the test Mac, Redis 8.10.3 sent 3,700 bytes for 100 missed writes. This is the snapshot-and-position idea of part 4.",
   "from": "cache-09"}
 ],
 "terms": [
  {"term": "Leader and follower", "plain": "The one machine that takes each write and orders it in a log, and the machines that apply that log. PostgreSQL: primary and standby."},
  {"term": "Log position", "plain": "The number of an entry in the log of the leader. A follower is at the position of the last entry that it applied."},
  {"term": "Asynchronous replication", "plain": "The leader says OK when its own disk has the entry, and sends it to the followers later."},
  {"term": "Semi-synchronous replication", "plain": "The leader says OK when one follower confirmed the entry. MySQL falls back to asynchronous after a timeout."},
  {"term": "Snapshot", "plain": "A copy of all the data at one log position, from which a new follower starts."},
  {"term": "Failover", "plain": "The steps after the leader dies: notice, choose a new leader, redirect the clients."},
  {"term": "Split brain", "plain": "Two machines that each act as the leader and take writes."},
  {"term": "Fencing", "plain": "Making sure that the old leader cannot write before a new leader starts."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"We use semi-synchronous replication, so a failover never loses a payment.\" Explain when that is true, when it is false, and what to check.",
  "answer": "It is true while a replica confirms each transaction: then each OK is on two machines, and the promoted replica has it. It is false after the replica goes away for longer than `rpl_semi_sync_source_timeout`, 10 seconds by default. MySQL then reverts to asynchronous replication with no error, and each later OK is on the source only. On the test Mac, the first INSERT waited 10 s and the next ones took a few milliseconds. So check `Rpl_semi_sync_source_status`, alert when it is OFF, and promote only the replica that confirmed the last transactions."
 },
 "deeper": {
  "minutes": 10,
  "body": "Wait for a majority in place of one follower, and the choice in failover becomes safe too. That is the idea of Raft, in the lesson \"Consensus with Raft\". A leader commits an entry when a majority has it, and a new leader must have each committed entry.\n\nThe names change from product to product. PostgreSQL: primary, standby, WAL, replication slot. MySQL: source, replica, binary log, GTID. MongoDB: primary, secondary, oplog. Redis: master or primary, replica, replication backlog. The questions of this lesson are the same for each one.\n\nRead the GitHub analysis of October 2018 in full. It shows each part of this lesson in one night. A short cut, a failover tool that obeyed its rules, two histories, and a choice of data over uptime."
 },
 "sources": [
  {"title": "PostgreSQL 18: Log-shipping standby servers and synchronous replication", "url": PG + "warm-standby.html"},
  {"title": "MySQL 8.4: Semisynchronous replication", "url": MYSQL + "replication-semisync.html"},
  {"title": "MongoDB: Replica set elections", "url": "https://www.mongodb.com/docs/manual/core/replica-set-elections/"},
  {"title": "GitHub: October 21 post-incident analysis", "url": "https://github.blog/news-insights/company-news/oct21-post-incident-analysis/"},
  {"title": "GitHub: GitHub availability this week (2012)", "url": "https://github.blog/news-insights/the-library/github-availability-this-week/"}
 ]
}
from repl01_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/repl-01.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
