"""Lesson repl-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/repl03.py

The running example: the refund page of a café owner and the payment pages of a support team, served by followers
that lag. Parts 1, 3 and 4 use the lab simulator (labs/sim/src/main/kotlin/sfz/repl/l03, demo AnomaliesDemo, a
virtual clock). Part 2 uses a real PostgreSQL 18 primary and standby (env/postgres-ha.yml). Each number comes from a
run on the test Mac or from a source that the text names: see brief/retrofit/repl-03.md.
"""
import json, pathlib, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import bars, sequence, compare, figure

lab = "labs/sim/src"
read = lambda p: (ROOT / p).read_text()


def demo(args):
    return f"./gradlew :sim:demo -Pmain=sfz.repl.l03.demo.AnomaliesDemoKt -Pargs='{args}' -q"


def box(a, b):
    return {"lang": "bash", "title": "in the labs folder", "src": demo(a) + "\n" + demo(b) + "\n",
            "file": DEMO, "run": demo(a)}


def block(path, start, end):
    return textwrap.dedent("\n".join(read(path).splitlines()[start - 1:end])) + "\n"


DEMO = f"{lab}/demo/kotlin/sfz/repl/l03/demo/AnomaliesDemo.kt"
SOLUTION = f"{lab}/solution/kotlin/sfz/repl/l03/Lag.kt"
PG = "https://www.postgresql.org/docs/18/"
HA = "docker compose -f env/postgres-ha.yml"
RUN = json.loads((pathlib.Path(__file__).parent / "repl03_run.json").read_text())   # the measured psql output of part 2

# ------------------------------------------------------------------ part 1
S0 = """Expect each asynchronous follower to be behind the leader, by an amount that nothing limits. A read on a follower returns the data as of the position of that follower.

The demo of the box captures a payment every 100 ms until 2,000 ms. Follower r1 is 20 ms behind the leader, and r2 is 900 ms behind. On the test Mac, at 2,000 ms the leader was at position 20, r1 at 19 and r2 at 11. The leader committed `pay-15` at 1,500 ms, and r2 showed it at 2,500 ms but not at 2,000 ms.

A lag in time becomes a lag in positions, and the rate of writes decides how many. 900 ms is 9 payments at this rate. At 10,000 writes a second it is 9,000. With r2 2,500 ms behind, it was still at position 5 at 3,000 ms.

When the writes stop, each follower catches up. In the demo, r1 and r2 were both at 20 at 3,000 ms. That is all that eventual consistency promises: the copies agree in the end, with no number on "the end". An asynchronous follower of PostgreSQL or MySQL is eventually consistent, exactly as a NoSQL store is.

Each database reports the lag:

- PostgreSQL, on the primary: `replay_lag` and `replay_lsn` in `pg_stat_replication`. The box of part 2 reads them.
- MySQL: `SHOW REPLICA STATUS`, with an estimate in seconds.
- Redis: `master_repl_offset` of the primary minus the offset of each replica, in `INFO replication`.

Stale data alone is often fine. A sales total that is two seconds old surprises nobody. Trouble starts when a reader already knows of something newer than the follower. Each surprise of this lesson is such a read. And each fix has one form: the reader carries a position, and refuses a copy below it.

Next action: run the box, and predict when r2 first shows `pay-15`."""

POS = [("leader", 20, "20", "lilac"), ("r1, 20 ms behind", 19, "19", "lilac"), ("r2, 900 ms behind", 11, "11", "lilac")]
L0 = "Bars of the log position at 2,000 ms: the leader at 20, r1 at 19, r2 at 11."
FIG0 = figure(
    "At 2,000 ms, r2 is 9 payments behind",
    "The log position of each machine at 2,000 ms, with one payment every 100 ms.",
    bars(POS, 20, L0, 2), bars(POS, 20, L0, 2, wide=False),
    "`AnomaliesDemo lag` on the test Mac, a virtual clock. At 3,000 ms, after the writes stopped, all three were at 20.")

# ------------------------------------------------------------------ part 2 (the video "replica-lag" sits here)
S1 = """Keep the log position of the last write of a user, and read on a follower only at or past that position. Otherwise wait up to a limit, or read on the leader. This promise is read-your-writes.

At 1,000 ms the café owner asks for a refund of `pay-41`. The leader commits it. At 1,010 ms her page reloads, and the load balancer sends the read to follower r1, which is 300 ms behind. The refund list is empty, so she taps Refund again. An idempotency key stops the second refund in the database, as in the lesson on rate limiting and idempotency keys.

There are four ways to give her the promise:

1. Read on the leader each thing that a user can change. It is correct, until most pages show the data of the user.
2. Read on the leader for one minute after each change. It fails when a follower is more than one minute behind.
3. Carry the position. After the commit, keep its log position as a token in the session. Before a read, the router compares the position of the follower with the token.
4. Make the commit wait until a standby applied it: `synchronous_commit = remote_apply` in PostgreSQL. Each read is fresh, and each commit pays.

Option 3 sends to the leader only the reads that a follower gets wrong. In PostgreSQL the token is `pg_current_wal_lsn()` after the commit, and the check on the standby is `pg_last_wal_replay_lsn() >= token`. The box does it on a real standby, with replay paused. On the test Mac, the standby received WAL past the write, `{received}`, and replayed up to `{replayed}`, so the check said `f`. Right after `pg_wal_replay_resume()` it said `{after_resume}`, and the next read showed the refund.

MySQL has `WAIT_FOR_EXECUTED_GTID_SET`, which waits until the server applied a set of transaction ids. The MongoDB docs give read-your-writes in causally consistent sessions, only with `"majority"` read and write concern.

The token has two costs. It must live where each request of the user finds it: on the server, under her account, if she uses a phone and a laptop. And a follower that never catches up must not hold a read forever, so limit the wait.

Next action: run the box, and predict which of `received` and `replayed` passed your write.""".format(**RUN["text"])

def fig1(wide):
    return sequence(
        "Sequence with three parties: the café owner sends a refund to the leader, which commits it and returns token 2. "
        "At the reload, the router asks r1, 300 ms behind, for its position: 0. The router sees 0 below 2 and sends the read to the leader, "
        "which shows the refund.",
        [(("Café owner", "Owner"), "sky"), ("Leader", "lilac"), (("r1, 300 ms behind", "r1"), "lilac")],
        [("call", 0, 1, ("refund pay-41, 1,000 ms", "refund")), ("reply", 1, 0, ("committed at 2: token 2", "token 2")),
         ("call", 0, 2, ("reload at 1,010 ms: position?", "position?")), ("reply", 2, 0, ("position 0", "0")),
         ("note", 0, ("0 is below token 2", "0 < 2"), "acc"),
         ("call", 0, 1, ("read on the leader", "read")), ("reply", 1, 0, ("refund listed", "listed"))], wide=wide)

FIG1 = figure(
    "A read below her token goes to the leader",
    "The refund and the reload of the café owner, from the top to the bottom. The router checks the token before the read.",
    fig1(True), fig1(False),
    "The case of `ReadYourWritesTest` in the lab. At 1,300 ms, r1 reaches position 2, and her reads go back to r1.")

TRY1 = {"lang": "postgresql", "title": "psql on the standby and on the primary",
        "src": textwrap.dedent("""
-- standby
SELECT pg_wal_replay_pause();
-- primary
INSERT INTO refunds (payment_id, amount_minor, reason, created_at)
VALUES (2, 1200, 'duplicate', now()) RETURNING refund_id;
SELECT pg_current_wal_lsn() AS my_write;
SELECT application_name, replay_lsn, replay_lag FROM pg_stat_replication;
-- standby: put your my_write in place of {lsn}
SELECT refund_id FROM refunds WHERE payment_id = 2 AND amount_minor = 1200;
SELECT pg_last_wal_receive_lsn() AS received, pg_last_wal_replay_lsn() AS replayed,
       pg_last_wal_replay_lsn() >= '{lsn}' AS has_my_write;
SELECT pg_wal_replay_resume();
SELECT pg_last_wal_replay_lsn() >= '{lsn}' AS has_my_write;
SELECT refund_id FROM refunds WHERE payment_id = 2 AND amount_minor = 1200;
""").strip().format(lsn=RUN["text"]["my_write"]) + "\n"}

# ------------------------------------------------------------------ part 3
S2 = """Never serve a session below the highest position it already saw. Without that rule, two followers at two positions can show a payment go back in time. This promise is monotonic reads.

`pay-9` was authorized at 0 ms and captured at 1,000 ms. A support agent keeps its page open and reloads it every 50 ms. Two followers answer in turn: r1 is 20 ms behind and r2 is 900 ms behind. On the test Mac, the demo of the box printed:

- At 1,100 ms, r1 at position 2: captured.
- At 1,150 ms, r2 at position 1: authorized.
- Then the same again. Six reloads went back in time 3 times.

The capture appears, goes away and comes back. An agent who acts on the second screen can capture the payment a second time. The agent changed nothing, so read-your-writes says nothing here. Monotonic reads says: after you saw some state, your later reads never show an older state.

With r2 only 40 ms behind, the six reloads went back 0 times. A small lag makes the surprise rare, not impossible: a burst of writes or a replay of a large change makes the lag large again.

The usual fix is sticky routing. Send each read of one user to the same follower, chosen by a hash of the user id. The position of one follower only moves forward.

Sticky routing has two costs. The load is uneven when some users read much more. And it breaks at the worst moment: when the sticky follower dies, the user moves to another follower, which can be behind the first one. The lab test shows that case.

The full fix is the token of part 2 with one more rule. The session remembers the highest position of each read, and the router never serves it below that or below its last write. It tries the sticky follower first, then any follower at or past the token, then the leader. In the demo, the token kept the agent on r1, and the six reloads went back 0 times. The MongoDB docs list monotonic reads as a promise of the same causally consistent sessions.

Next action: run the box, and count the steps back in time."""

def fig2(wide):
    return sequence(
        "Sequence with three parties: the agent reloads pay-9. r1, at position 2, says captured at 1,100 ms. r2, at "
        "position 1, says authorized at 1,150 ms: the payment went back. r1 says captured again at 1,200 ms.",
        [(("Support agent", "Agent"), "sky"), (("r1, 20 ms behind", "r1"), "lilac"), (("r2, 900 ms behind", "r2"), "lilac")],
        [("call", 0, 1, ("reload, 1,100 ms", "1,100 ms")), ("reply", 1, 0, ("at 2: captured", "captured")),
         ("call", 0, 2, ("reload, 1,150 ms", "1,150 ms")), ("reply*", 2, 0, ("at 1: authorized", "authorized")),
         ("call", 0, 1, ("reload, 1,200 ms", "1,200 ms")), ("reply", 1, 0, ("at 2: captured", "captured"))], wide=wide)

FIG2 = figure(
    "The second reload shows pay-9 before its capture",
    "Three reloads of one payment page, sent to two followers in turn, from the top to the bottom.",
    fig2(True), fig2(False),
    "`AnomaliesDemo monotonic` on the test Mac. With the session token, all six reloads went to r1.")

# ------------------------------------------------------------------ part 4
S3 = """Put writes that depend on each other in one log. A follower of one log shows a prefix of its history, but two logs copied apart can show an effect before its cause. The promise is consistent prefix reads.

Inside one log, a follower at position 41 shows each entry up to 41, in order, and nothing after it. If the authorization of `pay-1` is position 40 and its capture is 41, no follower shows the capture alone. Single-leader replication gives this for free.

It stops when related writes go to different logs. The Partitioning track splits data into shards, each with its own leader, log and followers. Nothing orders the log of shard 0 against the log of shard 1.

In the demo of the box, authorizations go to shard 0 and captures to shard 1. Payment n is authorized at n × 50 ms and captured 30 ms later. The follower of shard 0 is 400 ms behind, and the follower of shard 1 is 20 ms behind. A fraud dashboard reads both followers every 10 ms. On the test Mac:

- At 100 ms, the dashboard showed `pay-1` captured, with no authorization.
- Over 201 refreshes, it counted 700 captures with no authorization: 20 captures, each seen for 350 ms.
- With shards split by payment id, it counted 0.

The lag decides how often you see it, and the two logs cause it. With both followers 20 ms behind, the count was 0. With 60 ms and 20 ms, it was 20.

So keep the events of one payment in one log: split the shards by payment id, not by kind of event. Kafka keeps order only inside one partition. So a producer gives each message the payment id as its key, and each message of a payment goes to one partition. The lesson on producers and partitions builds that.

This covers each event that shares the key. A daily total of a shop, made from payments on many shards, can still mix shards at different positions. The general fix tracks dependencies: each write carries the positions that it depends on. That is causal consistency, in the track "Consistency and consensus".

Next action: run the box, and predict the count with both followers 20 ms behind."""

def logs(per_payment):
    def draw(s, x, y):
        if per_payment:
            s.card(x + 10, y + 4, 140, 40, "auth pay-1", "peach")
            s.card(x + 170, y + 4, 140, 40, "capture pay-1", "peach")
            s.card(x + 60, y + 66, 200, 42, "shard of pay-1", "lilac", sub="one log, 400 ms behind")
            s.line(x + 80, y + 48, x + 120, y + 62, "ln", True)
            s.line(x + 240, y + 48, x + 200, y + 62, "ln", True)
            s.card(x + 60, y + 130, 200, 42, "dashboard", "sky", sub="auth, then capture")
            s.line(x + 160, y + 112, x + 160, y + 126, "ln", True)
        else:
            s.card(x + 10, y + 4, 140, 40, "auth pay-1", "peach")
            s.card(x + 170, y + 4, 140, 40, "capture pay-1", "peach")
            s.card(x + 10, y + 66, 140, 42, "shard 0", "lilac", sub="400 ms behind")
            s.card(x + 170, y + 66, 140, 42, "shard 1", "lilac", sub="20 ms behind")
            s.line(x + 80, y + 48, x + 80, y + 62, "ln", True)
            s.line(x + 240, y + 48, x + 240, y + 62, "ln", True)
            s.card(x + 60, y + 130, 200, 42, "dashboard", "acc", sub="capture, no auth")
            s.line(x + 80, y + 112, x + 120, y + 126, "ln", True)
            s.line(x + 240, y + 112, x + 200, y + 126, "ln", True)
    return draw

L3 = ("Two versions of one payment. With a shard per kind of event, the authorization goes to shard 0, 400 ms behind, "
      "and the capture to shard 1, 20 ms behind, so the dashboard sees the capture with no authorization. With a shard "
      "per payment, both go to one log, and the dashboard sees them in order.")
V3 = [("A shard per kind of event", logs(False)), ("A shard per payment", logs(True))]
FIG3 = figure(
    "Two logs let the capture arrive before its cause",
    "The authorization and the capture of `pay-1` on the way to the fraud dashboard. A card is an event, a log or a reader.",
    compare(L3, 176, *V3), compare(L3, 176, *V3, wide=False),
    "`AnomaliesDemo prefix` on the test Mac: 700 captures with no authorization in 201 refreshes, and 0 with one log per payment.")

# ------------------------------------------------------------------ the record
L = {
 "id": "repl-03",
 "format": 2,
 "title": "When followers lag: read-your-writes, monotonic reads and consistent prefix",
 "minutes": 55,
 "goal": "By the end, you can name the three surprises of a lagging follower, cause one on a real standby, and fix each with a position.",
 "before": [
  {"id": "repl-01", "idea": "A follower is at some position in the log of the leader, and an asynchronous follower can be far behind."},
  {"id": "cache-08", "idea": "An idempotency key makes a repeated request harmless: the second refund with the same key does nothing."}
 ],
 "warmup": {
  "q": "A support agent reloads a payment page every 50 ms. Two followers answer in turn, one 20 ms and one 900 ms behind. The payment was captured at 1,000 ms. In six reloads from 1,100 ms, how many times does the page go back to \"authorized\"?",
  "options": ["0, because each follower is eventually consistent", "1, then the slow follower catches up",
              "3, each time the slow follower answers", "6, because the load balancer prefers the slow follower"],
  "answer": 2,
  "why": "On the test Mac, the demo printed captured, authorized, captured, authorized, captured, authorized: 3 steps back. The follower 900 ms behind was still at position 1 until 1,900 ms."
 },
 "sections": [
  {"h": "Followers lag, with no limit", "body": S0, "figure": FIG0,
   "refs": [{"title": "PostgreSQL 18: pg_stat_replication", "url": PG + "monitoring-stats.html#MONITORING-PG-STAT-REPLICATION-VIEW", "kind": "docs"}],
   "try": {"title": "Positions over time", "minutes": 3,
    "steps": ["From the `labs` folder, run the first command. It needs no Docker.",
              "Predict when r2 first shows `pay-15`, which the leader committed at 1,500 ms.",
              "Run the second command, where r2 is 2,500 ms behind. How long is \"eventually\" now?"],
    "code": box("lag", "lag 2500"),
    "expect": "```text\na payment captured every 100 ms; r1 is 20 ms behind, r2 is 900 ms behind\n    time   leader         r1         r2             pay-15 on r2\n  500 ms        5          4          0                not there\n 1000 ms       10          9          1                not there\n 1500 ms       15         14          6                not there\n 2000 ms       20         19         11                not there\n 2500 ms       20         20         16                 captured\n 3000 ms       20         20         20                 captured\n```\n\nWith `lag 2500`, r2 is at 0 up to 2,500 ms and at 5 at 3,000 ms, and `pay-15` is not there yet."}},
  {"h": "Read your own writes", "body": S1, "figure": FIG1,
   "refs": [{"title": "PostgreSQL 18: Recovery control functions", "url": PG + "functions-admin.html#FUNCTIONS-RECOVERY-CONTROL", "kind": "docs"},
            {"title": "MySQL 8.4: GTID functions", "url": "https://dev.mysql.com/doc/refman/8.4/en/gtid-functions.html", "kind": "docs"},
            {"title": "MongoDB: Causal consistency and read and write concerns", "url": "https://www.mongodb.com/docs/manual/core/read-isolation-consistency-recency/", "kind": "docs"}],
   "try": {"title": "Lose your own refund on a standby", "minutes": 6,
    "steps": [f"From the `labs` folder, start a primary and a standby: `{HA} up -d --wait`.",
              f"Open psql on each, in two windows: `{HA} exec primary psql -U sfz -d course` and `{HA} exec standby psql -U sfz -d course`.",
              "Run the box, and change windows at each comment. Put your `my_write` in place of the position in the box."],
    "code": TRY1,
    "expect": RUN["expect"]}},
  {"h": "Never go back in time", "body": S2, "figure": FIG2,
   "try": {"title": "Count the steps back in time", "minutes": 3,
    "steps": ["From the `labs` folder, run the first command. It reloads `pay-9` six times, in turn, then with a session token.",
              "Predict the second command, where r2 is only 40 ms behind. Does the page still go back?"],
    "code": box("monotonic", "monotonic 40"),
    "expect": "```text\nround robin, no token:\n   1100 ms  r1     at position 2: pay-9 is captured\n   1150 ms  r2     at position 1: pay-9 is authorized <- went back\n   1200 ms  r1     at position 2: pay-9 is captured\n   1250 ms  r2     at position 1: pay-9 is authorized <- went back\n   1300 ms  r1     at position 2: pay-9 is captured\n   1350 ms  r2     at position 1: pay-9 is authorized <- went back\n  went back 3 times\nwith a session token (never below the highest position seen):\n   1100 ms  r1     at position 2: pay-9 is captured\n```\n\nWith the token, each of the six reloads goes to r1, and the count is 0. With `monotonic 40`, r2 is at position 2 by 1,150 ms, and both counts are 0."}},
  {"h": "Causes before effects", "body": S3, "figure": FIG3,
   "try": {"title": "Split by event, then by payment", "minutes": 3,
    "steps": ["From the `labs` folder, run the first command. It writes 20 payments two times, with two ways to split the shards.",
              "Predict the second command, where both followers are 20 ms behind.",
              "Run `prefix 60` too. Is the cause the lag, or the two logs?"],
    "code": box("prefix", "prefix 20"),
    "expect": "```text\na shard per event type (shard 0's follower 400 ms behind, shard 1's 20 ms):\n  at 100 ms the dashboard shows pay-1 captured, with no authorization\n  captures without an authorization, summed over 201 refreshes: 700\na shard per payment (shard 0's follower 400 ms behind, shard 1's 20 ms):\n  no capture ever appears before its authorization\n  captures without an authorization, summed over 201 refreshes: 0\n```\n\nWith `prefix 20`, both counts are 0: each capture comes 30 ms after its authorization, and both followers are equally behind. With `prefix 60`, the split by event counts 20. The two logs cause the surprise, and the lag decides how often you see it."}}
 ],
 "analogy": "Picture the café notebook again, with copies at two branches. Each branch copy is right as of the last page that it got. When you give the head clerk a change, she writes it on line 2, and you put a bookmark at line 2 in your pocket. At a branch you look at its last line first. Line 0: your change is not there yet, so you wait or go to the head shop. Line 2 or later: read there.\n\nThe picture breaks at the date. A branch page shows how old it is, but an answer from a follower carries no position unless the program asks for one.",
 "in_your_world": "You meet these surprises each time a service reads from replicas. Examples: an RDS read replica, a MongoDB secondary with `secondaryPreferred`, a Redis replica. Search your code for the router that picks the replica. If it picks by round robin or by \"fresh enough\" time, a user can lose their own change or see a payment go back. Put the position of the last write in the session, and graph `replay_lag` next to your error rate.",
 "mistake": "The usual mistake is to read from the leader for a fixed time after each write, such as one minute. Tests pass, because lag in tests is small. Then a follower restarts and replays for longer, and each change in that window vanishes from the screen of its user. Compare positions, not clocks. Carry the log position of the last write, and send the read to the leader only while the follower is below it.",
 "compare": {
  "title": "Three surprises, three fixes",
  "head": ["Surprise", "What the user sees", "Fix", "What it costs"],
  "rows": [["Read-your-writes", "their own change is missing", "a token of their last write, or the leader", "some reads on the leader; a token for each user"],
           ["Monotonic reads", "data goes back in time", "a sticky follower and a highest-seen token", "uneven load; a reroute when the follower dies"],
           ["Consistent prefix", "an effect before its cause", "one log (one shard key) for related writes", "a choice of key; order across keys is still open"]],
  "note": "Each fix makes the view of one user hang together. None makes a follower show a change the moment it commits."
 },
 "worked": {
  "title": "Route one read with a token",
  "steps": [
   {"say": "The session of the café owner holds `lastWritten = 2` after her refund. The router gets a read at 1,010 ms, and r1 is 300 ms behind.", "lang": "text",
    "code": "session.lastWritten = 2\nr1.position(1010)   = 0"},
   {"say": "0 is below 2. r1 reaches position 2 at 1,300 ms, so the wait is 290 ms. With `maxWaitMs = 100`, that is too long.", "lang": "text",
    "code": "r1.reaches(2) = 1300   wait = 290 ms > 100 ms   ->  Route(leader)"},
   {"say": "With `maxWaitMs = 500`, the router waits 290 ms on r1. A support agent with `lastWritten = 0` reads on r1 at once.", "lang": "text",
    "code": "maxWaitMs = 500      ->  Route(r1, wait = 290)\nagent, token 0       ->  Route(r1)"}
  ]
 },
 "lab": {
  "title": "Cause the three surprises, then route around them",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/repl/l03/Lag.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.repl.l03.*'",
  "steps": [
   "Run the tests from the `labs` folder. They need no Docker. On the test Mac, 14 of 18 failed, and the 4 that pass are the bug reports.",
   "Read `Lag.kt`. The position of a `Replica` comes from the log and its lag, and `pause()` freezes it, as `pg_wal_replay_pause()` does.",
   "Write `readYourWrites`: the follower if it has the last write, a wait of at most `maxWaitMs`, or the leader. Run `ReadYourWritesTest`.",
   "Write `monotonicReads`: never below the larger of the last write and the highest read, sticky follower first. Run `MonotonicReadsTest`.",
   "Write `shardFor`: each event of a payment in one shard. `ConsistentPrefixTest` counts 0, and `SessionPropertyTest` tries 200 random histories."
  ],
  "hints": [
   "`readYourWrites`: check `replica.alive`, then `replica.position(now) >= session.lastWritten`. `replica.reaches(...)` gives the moment it gets there, or null when paused below it.",
   "`monotonicReads`: `val token = maxOf(session.lastSeen, session.lastWritten)`, then `listOfNotNull(sticky) + replicas.filter { it.alive && it !== sticky }` and `firstOrNull { it.position(now) >= token }`.",
   "`shardFor`: `Math.floorMod(event.paymentId.hashCode(), shards)`. `hashCode() % shards` can be negative."
  ],
  "done_when": "All 18 tests in `ReadYourWritesTest`, `MonotonicReadsTest`, `ConsistentPrefixTest` and `SessionPropertyTest` pass."
 },
 "drill": {
  "title": "Route a read for read-your-writes",
  "minutes": 4,
  "prompt": "Close the lab. Write `readYourWrites(session, replica, leader, now, maxWaitMs)`. It returns the follower when it has the last write of the session. It returns the follower with a wait when the wait is at most `maxWaitMs`, and otherwise the leader.",
  "answer": {"lang": "kotlin", "title": "Lag.kt", "src": block(SOLUTION, 129, 135), "file": SOLUTION}
 },
 "recap": [
  "An asynchronous follower is behind by an amount that nothing limits, and a read on it shows the data at its position.",
  "Read-your-writes carries the position of the last write and reads on the leader while the follower is below it.",
  "Monotonic reads never serves a session below the highest position it saw, with a sticky follower tried first.",
  "Consistent prefix keeps related writes in one log, because two logs copied apart can show an effect first."
 ],
 "quiz": [
  {"q": "The router sends a read to the leader for 60 seconds after each write, then to any follower. When does a user lose their own change on the screen?",
   "options": ["Never, because 60 seconds is longer than any lag", "When a follower is more than 60 seconds behind",
               "Only when the leader dies", "When two users write the same row"],
   "answer": 1,
   "why": "A timer guesses the lag. A follower that replays a large change, or restarts, can be behind by more than 60 seconds. The token compares positions, so it holds at any lag."},
  {"q": "On a standby with replay paused, `pg_last_wal_receive_lsn()` is past your write and `pg_last_wal_replay_lsn()` is below it. Can a query on the standby see your write?",
   "options": ["Yes, because the standby received it", "No, because a query sees only replayed WAL",
               "Yes, but only in a new session", "No, because the standby never receives WAL while paused"],
   "answer": 1,
   "why": "On the test Mac, the standby received WAL past the write and showed 0 rows until replay went on. Received is on disk; replayed is what a query sees."},
  {"q": "A team uses sticky routing for monotonic reads. The sticky follower of a user dies, and the next read goes to another follower. What can the user see?",
   "options": ["Nothing new: sticky routing guarantees monotonic reads", "Older data than the last read",
               "An error until the follower comes back", "Only data newer than the leader"],
   "answer": 1,
   "why": "The new follower can be behind the old one. The lab test shows a payment that goes from captured back to authorized after the reroute. A highest-seen token fixes it."},
  {"q": "Authorizations go to one Kafka partition and captures to another. A consumer reads both. Which change gives consistent prefix for each payment?",
   "options": ["More consumers", "A shorter linger time on the producer", "The payment id as the message key for both events", "A larger partition count"],
   "answer": 2,
   "why": "Kafka orders messages only inside one partition. With the payment id as key, each event of a payment goes to one partition. The shard per payment of the demo did the same, and counted 0."},
  {"q": "A refund request is sent two times because the page did not show the first refund. What stops the second refund in the database?",
   "options": ["Read-your-writes on the follower", "An idempotency key on the request", "Monotonic reads", "A longer replication timeout"],
   "answer": 1,
   "why": "Read-your-writes fixes the screen, so the owner does not tap again. The idempotency key protects the money: the second request with the same key does nothing.",
   "from": "cache-08"}
 ],
 "terms": [
  {"term": "Replication lag", "plain": "The distance between the position of the leader and the position of a follower, in bytes, entries or time."},
  {"term": "Eventual consistency", "plain": "If the writes stop, each copy reaches the same data, at no promised time."},
  {"term": "Read-your-writes", "plain": "After you change something, your own reads show the change."},
  {"term": "Monotonic reads", "plain": "After you saw some state, your later reads never show an older state."},
  {"term": "Consistent prefix reads", "plain": "A reader sees writes in the order in which they occurred, never an effect before its cause."},
  {"term": "Session token", "plain": "A log position that the session keeps, such as `pg_current_wal_lsn()` after a commit, so that the router refuses a copy below it."}
 ],
 "explain_back": {
  "prompt": "A product manager reports: \"After a refund, the page sometimes shows no refund, and the café owner taps again.\" Explain the cause, and the fix that costs least.",
  "answer": "The page reads from a follower that has not yet applied the refund: the leader committed it, but the follower is behind. The fix with the lowest cost is read-your-writes with a token. After the commit, the service keeps the log position in the session of the owner. Before a read, the router compares the position of the follower with that token, and sends the read to the leader only while the follower is below it. Keep the token on the server, so a phone and a laptop share it. The idempotency key still protects the money when a second tap happens."
 },
 "deeper": {
  "minutes": 10,
  "body": "The MongoDB docs list four promises of a causally consistent session: read your writes, monotonic reads, monotonic writes and writes follow reads. Each one holds only with `\"majority\"` read and write concern.\n\nRead the PostgreSQL docs on hot standby. A long query on a standby can hold back replay, or replay can cancel the query. The lesson on PostgreSQL replication runs that conflict.\n\nThe track \"Consistency and consensus\" names stronger models. Linearizability makes all copies act as one: each read sees the newest write of anyone. The price is a round trip to a majority."
 },
 "sources": [
  {"title": "PostgreSQL 18: Recovery control functions", "url": PG + "functions-admin.html#FUNCTIONS-RECOVERY-CONTROL"},
  {"title": "PostgreSQL 18: pg_stat_replication", "url": PG + "monitoring-stats.html#MONITORING-PG-STAT-REPLICATION-VIEW"},
  {"title": "MySQL 8.4: GTID functions", "url": "https://dev.mysql.com/doc/refman/8.4/en/gtid-functions.html"},
  {"title": "MongoDB: Read isolation, consistency and recency", "url": "https://www.mongodb.com/docs/manual/core/read-isolation-consistency-recency/"}
 ]
}
from repl03_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/repl-03.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
