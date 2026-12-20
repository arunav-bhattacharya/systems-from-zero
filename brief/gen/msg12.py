"""Lesson msg-12, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/msg12.py

The running example: payment status changes go to 20 screen servers (pub/sub), and the settlement workers share a
stream of payments through a consumer group. Each number and each output in the text comes from a run on the test Mac
(Apple M2 Max, Redis 8.10.3 in Docker, Jedis of labs/redis) or from a source that the text names. The runs are
listed in brief/retrofit/msg-12.md. Pairs lesson: each Java sample has its Kotlin twin. No stage.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, compare, figure

read = lambda p: (ROOT / p).read_text()
run = lambda name: read(f"brief/gen/runs/msg-12/{name}.txt")
D = "labs/redis/src/demo/"
CR_J, CR_K = D + "java/sfz/msg/l12/demo/CrashRecoveryDemo.java", D + "kotlin/sfz/msg/l12/demo/CrashRecoveryDemo.kt"
DL_SOL = "labs/redis/src/solution/kotlin/sfz/msg/l12/DeadLetters.kt"
CMD = "https://redis.io/docs/latest/commands/"
PUBSUB = "https://redis.io/docs/latest/develop/pubsub/"
CLI = "docker compose -f env/redis.yml exec redis redis-cli"


def span(path, start, end):
    """The lines of a lab file from the line that contains `start` to the line that contains `end`, both included."""
    lines = read(path).splitlines()
    i = next(k for k, l in enumerate(lines) if start in l)
    j = next(k for k in range(i, len(lines)) if end in lines[k])
    out = lines[i:j + 1]
    pad = min(len(l) - len(l.lstrip()) for l in out if l.strip())
    return "\n".join(l[pad:] for l in out) + "\n"


def cli(src):
    return {"lang": "bash", "title": "at a redis-cli prompt", "src": src.strip() + "\n"}


# ------------------------------------------------------------------ part 1
S0 = """Use Redis pub/sub only for messages that a listener can lose. Redis pushes each message to the listeners of that moment, and keeps no copy.

The example is a status screen. When a payment changes from waiting to approved, the screen of the customer must change too. The program that draws the screens runs on 20 servers, and each one must hear about the change.

Pub/sub does that with two commands. A server sends `SUBSCRIBE payments:status`, and its connection only listens from then on. Any other program runs `PUBLISH payments:status "p-981 approved"`. Redis pushes the message to each connection that listens on the channel at that time. PUBLISH returns how many listeners it reached. A channel is only a name: Redis stores nothing for it.

The box runs this on the test Mac, with Redis 8.10.3. With one listener, the first two PUBLISH commands returned 1, and the listener printed both messages. Then the listener connection was closed. The third PUBLISH returned 0, and `PUBSUB NUMSUB` showed 0 listeners. A new SUBSCRIBE printed only its confirmation. The message p-983 was never stored.

The Redis documentation calls this at-most-once delivery. A message that the listener cannot handle, for example after a network disconnect, is lost forever.

A slow listener loses messages too. Redis keeps the unread messages of each connection in an output buffer. On the test server, `client-output-buffer-limit` for pub/sub was 33554432 8388608 60. So Redis closes a listener whose buffer passes 32 MB, or stays above 8 MB for 60 seconds. The listener connects again, and the messages in between are gone.

So pub/sub fits "something changed, load it again", live dashboards and cache hints. A screen that misses a message loads the payment again on the next view. It does not fit "pay this shop for p-981". In Redis Cluster, sharded pub/sub (`SSUBSCRIBE`, `SPUBLISH`, from Redis 7.0 per the documentation) keeps a channel inside one shard.

Next action: run the box, and write what the third PUBLISH returns before you run it."""


def fig0(wide):
    return sequence(
        "Sequence: a screen server subscribes. The payment program publishes p-981 and Redis pushes it, PUBLISH returns 1. "
        "The screen connection closes. The next PUBLISH of p-983 returns 0, and a new subscribe gets nothing.",
        [(("Payment program", "Payments"), "sky"), ("Redis", "lilac"), (("Screen server", "Screen"), "sky")],
        [("call", 2, 1, ("SUBSCRIBE", "SUBSCRIBE")),
         ("call", 0, 1, ("PUBLISH p-981", "p-981")), ("call", 1, 2, ("push p-981", "p-981")), ("reply", 1, 0, "1"),
         ("note", 2, ("connection closed", "closed"), "stone"),
         ("call", 0, 1, ("PUBLISH p-983", "p-983")), ("reply*", 1, 0, ("0: nobody heard it", "0")),
         ("call", 2, 1, ("SUBSCRIBE again", "SUBSCRIBE")), ("reply", 1, 2, ("confirmation only", "no p-983"))], wide=wide)


FIG0 = figure(
    "PUBLISH to nobody returns 0, and p-983 is gone",
    "One screen server and the payment program, from the top to the bottom.",
    fig0(True), fig0(False),
    "Run on the test Mac with Redis 8.10.3. Redis keeps no copy of a published message.")

TRY0 = cli("""
# terminal 1: docker compose -f env/redis.yml exec redis redis-cli SUBSCRIBE payments:status
# terminal 2:
PUBLISH payments:status "p-981 approved"
PUBLISH payments:status "p-982 declined"
CLIENT KILL TYPE pubsub
PUBLISH payments:status "p-983 approved"
PUBSUB NUMSUB payments:status
# terminal 1 again: SUBSCRIBE payments:status
""")

# ------------------------------------------------------------------ part 2
S1 = """Use a Redis stream when a message must not be lost to a reader that is away. A stream is a log in one key: entries stay until you trim them.

`XADD payments * payment p-981 amount 1250` adds an entry, a small set of fields and values. The `*` asks Redis for the next ID. On the test Mac, the three IDs were `1797788392162-0`, `1797788392223-0` and `1797788392280-0`. The part before the dash is the clock of the server in milliseconds. The part after it counts the entries of the same millisecond. IDs only grow, so an ID is a position in the log and a rough time.

A read deletes nothing:

1. `XRANGE payments - +` returns the entries in order. `-` and `+` mean the lowest and the highest ID.
2. `XREAD COUNT 2 STREAMS payments 0` returns the entries after ID 0. Pass the last ID that you handled, and you get the rest.
3. `XREAD BLOCK 0 STREAMS payments $` waits for the next entry. `$` means "only entries added after this call".

Each reader keeps its own last ID, like a bookmark in the notebook. After a disconnect, it reads on from that ID and misses nothing. Any number of readers can follow one stream, and each sees each entry: fan-out without losses.

A log grows until memory is full, so trim it. On the test Mac, `XTRIM payments MAXLEN 2` printed 1, and the first entry was then p-982: trimming drops the oldest. `MAXLEN ~ 100000` keeps about 100,000 entries and lets Redis remove whole blocks, which costs less. The blocks were at most 100 entries or 4096 bytes on the test server, from `stream-node-max-entries` and `stream-node-max-bytes`.

Compare it with one Kafka partition. A stream is one ordered log in one key on one server. To spread the load, you make several streams and choose one for each key yourself. It lives in memory, so it holds what fits there. Its durability is that of Redis: on the test server, `appendonly` was `no`, and snapshots ran by the `save` rule `3600 1 300 100 60 10000`. So an XADD that Redis confirmed can be lost in a crash, as the lesson on Redis persistence showed.

Next action: run the box, and write which payment is first after the trim."""


def id_anatomy(wide):
    label = ("The entry ID 1797788392162-0 has two parts: 1797788392162, the clock of the server in milliseconds, and 0, a "
             "counter for entries of the same millisecond. The next IDs, 1797788392223-0 and 1797788392280-0, are larger.")
    if wide:
        s = Svg(700, 168, label)
        s.card(190, 16, 250, 44, "1797788392162", "acc")
        s.card(450, 16, 60, 44, "-0", "lilac")
        s.line(315, 62, 315, 86, "ln")
        s.line(480, 62, 480, 86, "ln")
        s.text(315, 104, "server clock, ms", "lbl")
        s.text(480, 104, "counter", "lbl")
        s.text(350, 140, "next: 1797788392223-0, then 1797788392280-0", "cap mute")
        s.text(350, 160, "IDs only grow", "cap sm mute")
        return s.svg()
    s = Svg(340, 200, label)
    s.card(25, 16, 230, 44, "1797788392162", "acc")
    s.card(265, 16, 60, 44, "-0", "lilac")
    s.line(135, 62, 135, 86, "ln")
    s.line(290, 62, 290, 86, "ln")
    s.text(135, 104, "server clock, ms", "lbl")
    s.text(290, 104, "counter", "lbl")
    s.text(170, 144, "next: 1797788392223-0", "cap mute")
    s.text(170, 164, "then 1797788392280-0", "cap mute")
    s.text(170, 186, "IDs only grow", "cap sm mute")
    return s.svg()


FIG1 = figure(
    "An entry ID is a clock time and a counter",
    "The first ID that XADD returned on the test Mac, and its two parts.",
    id_anatomy(True), id_anatomy(False),
    "IDs of the three XADD commands of the box, on the test Mac. Your IDs show your clock.")

TRY1 = cli("""
DEL payments
XADD payments * payment p-981 amount 1250
XADD payments * payment p-982 amount 4000
XADD payments * payment p-983 amount 990
XLEN payments
XRANGE payments - + COUNT 1
XREAD COUNT 2 STREAMS payments 0
XTRIM payments MAXLEN 2
XRANGE payments - + COUNT 1
# second terminal: XREAD BLOCK 0 STREAMS payments $
XADD payments * payment p-984 amount 2500
""")

# ------------------------------------------------------------------ part 3 (the video "redis-streams" sits here)
S2 = """Share a stream between workers with a consumer group. Redis gives each new entry to one worker, and writes each delivery in a pending list until the worker sends XACK.

The settlement workers add each payment to the payout of its shop. Each payment must go to one worker, and a dead worker must not lose one.

`XGROUP CREATE settle settlers $ MKSTREAM` makes the group `settlers`, at the end of the stream. Each worker reads with its own consumer name:

```text
XREADGROUP GROUP settlers w1 COUNT 2 STREAMS settle >
```

`>` means "entries never given to anyone in this group". Redis also writes each delivery into the pending entries list (PEL) of the group: the ID, the consumer, the time and a delivery count. The entry stays pending until the worker confirms it with `XACK settle settlers <id>`.

On the test Mac, with four entries 1-1 to 1-4:

1. w1 got 1-1 and 1-2, and w2 got 1-3 and 1-4.
2. A third read of w2 with `>` returned nil: each entry was given out once.
3. `XPENDING` showed 4 pending, 2 for w1 and 2 for w2.
4. After `XACK settle settlers 1-3 1-4`, which returned 2, the PEL held only 1-1 and 1-2 of w1, with delivery count 1.
5. w1 read again with ID `0` in place of `>`. It got its own pending 1-1 and 1-2, and their delivery count became 2.

A crashed worker leaves its entries in the PEL under its name. Nothing is lost, but `>` never gives them to anyone else. A restarted worker reads its own entries with `0` first, and switches to `>` when that read is empty.

This is at-least-once delivery. A worker that settles 1-1 and crashes before its XACK settles 1-1 again after the restart. So key the settlement by the payment id, as in the lesson on the poll loop.

A Kafka consumer group gives each partition to one member and keeps one offset for it, so order holds. A Redis group keeps a state for each delivered entry, and gives entries to each member that asks. That is the queue of the first lesson, like a share group: a slow entry holds back nobody, and entries finish in any order.

Next action: run the box, and write what the third read of w2 returns before you run it."""


def fig2(wide):
    return sequence(
        "Sequence: w1 reads with the greater-than sign and gets 1-1 and 1-2, w2 gets 1-3 and 1-4. A third read of w2 gets "
        "nil. w2 sends XACK for 1-3 and 1-4. The PEL then holds 1-1 and 1-2 under w1.",
        [("w1", "sky"), ("Redis", "lilac"), ("w2", "sky")],
        [("call", 0, 1, ("XREADGROUP >", "read >")), ("reply", 1, 0, ("1-1, 1-2", "1-1, 1-2")),
         ("call", 2, 1, ("XREADGROUP >", "read >")), ("reply", 1, 2, ("1-3, 1-4", "1-3, 1-4")),
         ("call", 2, 1, ("XREADGROUP >", "read >")), ("reply", 1, 2, "nil"),
         ("call", 2, 1, ("XACK 1-3 1-4", "XACK")),
         ("note", 1, ("PEL: 1-1, 1-2 of w1", "PEL: w1 has 2"), "acc")], wide=wide)


FIG2 = figure(
    "Each entry goes out once and waits for its XACK",
    "Two workers of the group settlers on one stream, from the top to the bottom.",
    fig2(True), fig2(False),
    "Run of the box on the test Mac with Redis 8.10.3.")

TRY2 = cli("""
DEL settle
XGROUP CREATE settle settlers $ MKSTREAM
XADD settle 1-1 payment p-1 amount 1250
XADD settle 1-2 payment p-2 amount 4000
XADD settle 1-3 payment p-3 amount 990
XADD settle 1-4 payment p-4 amount 310
XREADGROUP GROUP settlers w1 COUNT 2 STREAMS settle >
XREADGROUP GROUP settlers w2 COUNT 2 STREAMS settle >
XREADGROUP GROUP settlers w2 COUNT 2 STREAMS settle >
XPENDING settle settlers
XACK settle settlers 1-3 1-4
XPENDING settle settlers - + 10
XREADGROUP GROUP settlers w1 STREAMS settle 0
XPENDING settle settlers - + 10
""")

# ------------------------------------------------------------------ part 4
S3 = """Give each consumer group a recovery loop that claims idle entries, and a dead-letter rule. Redis counts the deliveries of an entry, but it never acts on the count.

A worker w1 reads three payments, and then the operating system kills it for its memory. Its three entries stay in the PEL under its name. Someone must take them over.

`XAUTOCLAIM settle settlers w3 30000 0-0 COUNT 100` scans the PEL. It gives w3 up to 100 entries that were idle for at least 30000 ms. It returns a cursor and the claimed entries; call it again with the cursor until the cursor is `0-0`. The idle check keeps w3 from taking an entry from a worker that is alive but slow, because each delivery resets the idle time.

`CrashRecoveryDemo` plays this with a threshold of 1000 ms. On the test Mac:

1. w1 read 3 entries and crashed. w2 read 2 and acknowledged them.
2. XPENDING showed p-1 to p-3, owner w1, idle 5 ms, 1 delivery.
3. XAUTOCLAIM at once claimed 0: the entries were not idle long enough.
4. 1.1 seconds later, it claimed 3, with next cursor `0-0`. The owner was w3, and each delivery count was 2.

An entry can also leave the stream before its XACK. On the test Mac, a stream with three pending entries was trimmed to 1 entry. A read of the pending entries returned 1-1 and 1-2 with nil in place of fields. XAUTOCLAIM then dropped them from the PEL and listed them in a third part of its reply.

Each claim adds one to the delivery count. A poison message, an entry that makes each worker fail, is claimed, fails and is claimed again without end. No timer hands an entry back by itself, and no limit archives it. A share group does both, as the lesson before showed. In Redis, that is your code.

So when the delivery count passes a limit, copy the entry to a dead-letter stream and XACK it. The lab's `DeadLetters` does both in one MULTI/EXEC, so the entry cannot end in both places or in neither.

Choose the idle threshold from your slowest normal run. If a settlement can take 20 seconds at the bank, a 5-second threshold makes two workers settle one payment.

Next action: run the box, and write how many entries the first XAUTOCLAIM claims before you read the output."""


def fig3(wide):
    return sequence(
        "Sequence: w1 reads three entries and crashes. w3 calls XAUTOCLAIM with 1000 ms at once and gets 0. 1.1 seconds later "
        "it calls again and claims 3, with delivery count 2. w3 sends XACK.",
        [("w1", "sky"), ("Redis", "lilac"), ("w3", "sky")],
        [("call", 0, 1, ("XREADGROUP >, 3 entries", "read 3")), ("note", 0, "crash", "stone"),
         ("call", 2, 1, ("XAUTOCLAIM 1000 ms", "claim")), ("reply", 1, 2, ("claimed 0", "0")),
         ("note", 2, ("1.1 s later", "1.1 s"), "stone"),
         ("call", 2, 1, ("XAUTOCLAIM 1000 ms", "claim")), ("reply*", 1, 2, ("claimed 3, count 2", "3, count 2")),
         ("call", 2, 1, ("XACK", "XACK"))], wide=wide)


FIG3 = figure(
    "Idle past the threshold, w1's entries go to w3",
    "A crashed worker and the worker that claims its entries, from the top to the bottom.",
    fig3(True), fig3(False),
    "Run of `CrashRecoveryDemo` on the test Mac, in Java and in Kotlin. The threshold was 1000 ms.")

# ------------------------------------------------------------------ part 5
S4 = """Redis 8.2 to 8.8 added stream commands that move a stream toward a queue. Each one needs that version or newer. The versions come from the command pages of the Redis documentation; the lab runs 8.10.3.

1. `XACKDEL` (8.2) acknowledges an entry and deletes it from the stream in one command. A plain XACK leaves the entry in the log. Its option says what happens to other groups. `KEEPREF`, the default, keeps their pending records. `DELREF` removes them, and `ACKED` deletes only entries that each group acknowledged.
2. `XREADGROUP ... CLAIM <min-idle>` (8.4) first returns pending entries idle for at least that time, then new entries. One loop covers new work and the work of a crashed worker.
3. `XADD ... IDMP <producer> <id>` (8.6) returns the ID of the first entry when a writer sends the same id again. A retry after a timeout adds nothing.
4. `XNACK` (8.8) gives entries back on purpose. `SILENT` subtracts one from the delivery count, `FAIL` keeps it, and `FATAL` sets it to the maximum, so the dead-letter rule catches it.

The box runs them on the `settle` stream of part 3. On the test Mac:

- `XNACK settle settlers FAIL IDS 1 1-1` returned 1. 1-1 then had owner `""`, idle -1 and delivery count 2.
- A read of w3 with `CLAIM 3600000` returned 1-1 first, with two extra values: 1797788408485 ms since its last delivery, and 2. XNACK had set its delivery time to 0. Then came the new 1-5. 1-2 was not claimed: it was idle 7 seconds, not an hour.
- Two XADD commands with `IDMP checkout-3 pay-6` returned the same ID, and XLEN stayed at 6. XINFO STREAM showed `idmp-duration` 100 and `idmp-maxsize` 100.
- `XACKDEL settle settlers IDS 2 1-1 1-5` returned 1 and 1. XLEN went down to 4, and only 1-2 of w1 stayed pending.

FAIL is the RELEASE of a share group, and FATAL with your dead-letter rule plays REJECT. IDMP is close to the idempotent producer of Kafka. But Kafka numbers its own batches, and IDMP compares an id that you give.

The limit stays: a stream lives in one key, in memory, on one server. A history that many teams read again belongs in Kafka.

Next action: run the box, and write which entries the CLAIM read returns, in which order."""


def acked(kind):
    def draw(s, x, y):
        for i, e in enumerate(["1-1", "1-2", "1-3"]):
            cx = x + 20 + i * 96
            if i == 0 and kind == "del":
                s.card(cx, y, 88, 36, "deleted", "acc")
            else:
                s.card(cx, y, 88, 36, e, "lilac")
        s.text(x + 160, y + 62, "XACK 1-1" if kind == "ack" else "XACKDEL 1-1", "lbl")
        s.text(x + 160, y + 84, "PEL clear, entry stays in the log" if kind == "ack" else "PEL clear, entry gone", "cap mute")
    return draw


L4 = ("Two versions of the same stream with entries 1-1, 1-2, 1-3. After XACK 1-1, the entry stays in the stream. After "
      "XACKDEL 1-1, the entry is deleted from the stream. In both, the pending record of the group is cleared.")
V4 = [("XACK: the log way", acked("ack")), ("XACKDEL: the queue way", acked("del"))]
FIG4 = figure(
    "XACKDEL acknowledges and deletes in one step",
    "One stream after the group finished entry 1-1, with each command.",
    compare(L4, 96, *V4), compare(L4, 96, *V4, wide=False),
    "Run of the box on the test Mac: after XACKDEL of two entries, XLEN went from 6 to 4.")

TRY4 = cli("""
XNACK settle settlers FAIL IDS 1 1-1
XPENDING settle settlers - + 10
XADD settle 1-5 payment p-5 amount 700
XREADGROUP GROUP settlers w3 COUNT 10 CLAIM 3600000 STREAMS settle >
XPENDING settle settlers - + 10
XADD settle IDMP checkout-3 pay-6 * payment p-6 amount 2500
XADD settle IDMP checkout-3 pay-6 * payment p-6 amount 2500
XLEN settle
XACKDEL settle settlers IDS 2 1-1 1-5
XPENDING settle settlers - + 10
XLEN settle
""")

# ------------------------------------------------------------------ code from the lab
CMP_J = span(CR_J, "var early = redis.xautoclaim", "+ \", next cursor \"")
CMP_K = span(CR_K, "val early = redis.xautoclaim", "next cursor ${claimed.key}")
dl = read(DL_SOL).splitlines()
i = next(k for k, l in enumerate(dl) if "fun sweep()" in l)
DRILL_K = "\n".join(l[4:] for l in dl[i:-1]) + "\n"

CRASH_OUT = run("crash")

# ------------------------------------------------------------------ the record
L = {
 "id": "msg-12",
 "format": 2,
 "title": "A lighter log: Redis pub/sub and Streams",
 "minutes": 65,
 "goal": "By the end, you can place Redis pub/sub and Redis Streams next to the queues and logs of this track. You can also build a group of workers that settles each payment at least once, when a worker crashes in the middle of a batch.",
 "before": [
  {"id": "msg-01", "idea": "A queue gives each message to one reader and redelivers it without an acknowledgement."},
  {"id": "msg-02", "idea": "A log keeps each record in order, and each reader keeps its own position in it."},
  {"id": "msg-11", "idea": "A share group locks each record, counts its deliveries, and archives it at the limit."}
 ],
 "warmup": {
  "q": "A screen server listens on a Redis pub/sub channel. Its connection drops, and one message is published while it is away. It subscribes again. What does it get?",
  "options": ["The missed message, then new ones", "Only new messages: the missed one is gone", "An error until the missed message is acknowledged", "The missed message, but only if it was published less than 60 seconds ago"],
  "answer": 1,
  "why": "Redis keeps no copy of a published message. On the test Mac, PUBLISH returned 0 while nobody listened, and a new SUBSCRIBE printed only its confirmation."
 },
 "sections": [
  {"h": "Pub/sub keeps nothing", "body": S0, "figure": FIG0,
   "refs": [{"title": "Redis pub/sub: delivery semantics", "url": PUBSUB, "kind": "docs"}],
   "try": {"title": "Publish to nobody", "minutes": 4,
    "steps": ["From `labs`, start Redis 8.10.3: `docker compose -f env/redis.yml up -d --wait`.",
              "Open two terminals with `" + CLI + "`. Start the listener of the box in terminal 1.",
              "Run the commands in terminal 2. Write what the third PUBLISH returns before you run it."],
    "code": TRY0,
    "expect": "The first two PUBLISH commands print `(integer) 1`, and terminal 1 prints each message. `CLIENT KILL` closes the listener. The third PUBLISH prints `(integer) 0`, and `PUBSUB NUMSUB` prints `payments:status` and 0. The new SUBSCRIBE prints only `subscribe`, `payments:status`, 1."}},
  {"h": "A stream is a log in one key", "body": S1, "figure": FIG1,
   "refs": [{"title": "Redis command XADD", "url": CMD + "xadd/", "kind": "docs"}],
   "try": {"title": "Append, read, trim and wait", "minutes": 4,
    "steps": ["At a prompt (`" + CLI + "`), run the commands of the box down to the second XRANGE.",
              "Write which payment is first after `XTRIM payments MAXLEN 2`.",
              "In a second terminal, run `XREAD BLOCK 0 STREAMS payments $`. Add p-984 in the first terminal."],
    "code": TRY1,
    "expect": "`DEL` prints 0, or 1 after an earlier run. Each XADD prints an ID such as `1797788392162-0`; yours show your clock. `XLEN` prints 3. `XRANGE ... COUNT 1` returns p-981, and `XREAD ... 0` returns p-981 and p-982. `XTRIM` prints 1, and the first entry is then p-982. The waiting XREAD returns p-984 as soon as you add it."}},
  {"h": "A group and its pending list", "body": S2, "figure": FIG2,
   "refs": [{"title": "Redis command XREADGROUP", "url": CMD + "xreadgroup/", "kind": "docs"}],
   "try": {"title": "Split a stream between two workers", "minutes": 4,
    "steps": ["At a prompt, run the commands of the box down to the first XPENDING.",
              "Write what the third read of w2 returns.",
              "Run the rest. Compare the delivery counts in the two lists of XPENDING.",
              "Keep the `settle` stream: part 5 uses it."],
    "code": TRY2,
    "expect": "w1 gets 1-1 and 1-2, w2 gets 1-3 and 1-4, and the third read of w2 prints `(nil)`. The summary shows 4 pending, from 1-1 to 1-4, 2 for w1 and 2 for w2. `XACK` prints 2. The list then shows 1-1 and 1-2, owner w1, delivery count 1. After the read with `0`, the count of each is 2."}},
  {"h": "Claim a dead worker's entries", "body": S3, "figure": FIG3,
   "refs": [{"title": "Redis command XAUTOCLAIM", "url": CMD + "xautoclaim/", "kind": "docs"}],
   "try": {"title": "Crash a worker and recover its entries", "minutes": 4,
    "steps": ["Read `CrashRecoveryDemo`. w1 reads three payments and never acknowledges them.",
              "Write how many entries the first XAUTOCLAIM claims, with a 1000 ms threshold.",
              "Run the Java or the Kotlin command of the box. The demo uses port 6379, or the port in `REDIS_PORT`."],
    "code": {"lang": "java", "title": "CrashRecoveryDemo.java", "src": read(CR_J), "file": CR_J,
             "run": "./gradlew :redis:demo -Pmain=sfz.msg.l12.demo.CrashRecoveryDemo",
             "alt": {"lang": "kotlin", "title": "CrashRecoveryDemo.kt", "src": read(CR_K), "file": CR_K,
                     "run": "./gradlew :redis:demo -Pmain=sfz.msg.l12.demo.CrashRecoveryDemoKt"}},
    "expect": "```text\n" + CRASH_OUT + "```\n\nThe Kotlin run printed the same lines, with idle 7 ms in the first list."}},
  {"h": "Redis 8.2 to 8.8: toward a queue", "body": S4, "figure": FIG4,
   "refs": [{"title": "Redis command XNACK", "url": CMD + "xnack/", "kind": "docs"},
            {"title": "Redis command XACKDEL", "url": CMD + "xackdel/", "kind": "docs"}],
   "try": {"title": "Hand back, claim, add twice, delete", "minutes": 4,
    "steps": ["Go on at the same prompt with the `settle` stream of part 3: w1 still holds 1-1 and 1-2.",
              "Write which entries the read with `CLAIM 3600000` returns, and in which order.",
              "Run the commands of the box.",
              "Stop Redis and delete its data: `docker compose -f env/redis.yml down -v`."],
    "code": TRY4,
    "expect": "`XNACK` prints 1, and 1-1 then shows owner `\"\"`, idle -1 and count 2. The CLAIM read returns 1-1 first, with a large number of ms and 2, then the new 1-5 with 0 and 0. The two IDMP XADD commands print the same ID, and `XLEN` prints 6. `XACKDEL` prints 1 and 1. The PEL then holds only 1-2 of w1, and `XLEN` prints 4."}}
 ],
 "analogy": "Picture the café. A barista calls out each drink when it is ready. A customer who is away at that moment misses it, and nobody calls it twice. That is pub/sub.\n\nA stream is the café notebook: each order is written down, and each reader keeps a bookmark. In a consumer group, the baristas write their initials next to each line that they take, and cross it out when it is done. A line with old initials stays there until another barista takes it over. The picture breaks at the count: nobody in a café counts how many times a line was taken over, but Redis does.",
 "in_your_world": "You meet this when a service uses Redis already and needs a small job queue or live events. Run `SCAN 0 TYPE stream` to find the streams of your server. Then run `XINFO GROUPS <stream>` on each one, and look at `pending` and `lag`. A group with old pending entries and no claim loop has stuck work.",
 "mistake": "The usual mistake is to read a group with `>` only, and never claim. Entries of a crashed worker then stay pending for ever, and nothing shows it. Add a loop with XAUTOCLAIM or `XREADGROUP ... CLAIM`, and a dead-letter rule on the delivery count.",
 "compare": {
  "title": "The claim of CrashRecoveryDemo in Java and Kotlin",
  "java": {"title": "CrashRecoveryDemo.java", "src": CMP_J},
  "kotlin": {"title": "CrashRecoveryDemo.kt", "src": CMP_K},
  "note": "The two versions make the same Jedis calls: `xautoclaim` with a minimum idle time of 1000 ms, a cursor `0-0` and `count(100)`. The reply is a pair: the next cursor as its key, the claimed entries as its value. Java reads them with `getKey()` and `getValue()`, Kotlin with `key` and `value`."
 },
 "worked": {
  "title": "Follow one poison payment",
  "steps": [
   {"say": "A payment p-9 in a currency that the workers do not accept arrives as 1-9. w1 reads it and fails. It stays pending.", "lang": "text",
    "code": "1-9  owner w1  deliveries 1"},
   {"say": "After the idle threshold, w2 claims it with XAUTOCLAIM. Each claim adds one to the count. w2 fails too.", "lang": "text",
    "code": "1-9  owner w2  deliveries 2"},
   {"say": "The claims go on. Redis never stops them: it only counts.", "lang": "text",
    "code": "1-9  owner w3  deliveries 6"},
   {"say": "The dead-letter sweep sees a count over its limit of 5. In one MULTI/EXEC it copies the entry with its origin to the dead-letter stream, and acknowledges it.", "lang": "text",
    "code": "MULTI\nXADD settle:dead * payment p-9 original-id 1-9 group settlers deliveries 6\nXACK settle settlers 1-9\nEXEC"}
  ]
 },
 "lab": {
  "title": "A settlement worker and its dead letters",
  "minutes": 12,
  "needs": ["Docker"],
  "files": ["labs/redis/src/main/java/sfz/msg/l12/SettlementWorker.java", "labs/redis/src/main/kotlin/sfz/msg/l12/DeadLetters.kt"],
  "run": "./gradlew :redis:test --tests 'sfz.msg.l12.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 10 failed. The tests start Redis 8 with Testcontainers.",
   "In `SettlementWorker.java`, write `processNew`: XREADGROUP with `>`, handle each entry, XACK it. Leave a failed entry pending.",
   "Write `recoverAbandoned`: XAUTOCLAIM page by page from cursor `0-0`, handle and acknowledge each entry.",
   "In `DeadLetters.kt`, write `sweep`: move each entry over the delivery limit to the dead-letter stream, in one MULTI/EXEC.",
   "Run the tests until all 10 pass."
  ],
  "hints": [
   "Catch the exception of the handler, and do not send XACK for that entry: it must stay pending for the next claim.",
   "Call XAUTOCLAIM again with the cursor of the reply, until the cursor is `0-0`.",
   "Use the extended XPENDING (`-`, `+`, a count) to get the delivery count of each entry."
  ],
  "done_when": "All 10 tests in `SettlementWorkerTest` and `DeadLettersTest` pass."
 },
 "drill": {
  "title": "The dead-letter sweep from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write `sweep` from memory. List the pending entries and skip those at or under the limit. Copy the others with their origin, and XACK them in one MULTI/EXEC. Then answer: why must the copy and the XACK be in one block? Compare with the answer.",
  "answer": {"lang": "kotlin", "src": DRILL_K, "solo": True}
 },
 "recap": [
  "Pub/sub pushes a message to the listeners of that moment and keeps no copy, so a listener that is away loses it.",
  "A stream is a log in one key: entries stay until a trim, and each reader reads on from its last ID.",
  "A consumer group gives each entry to one worker and keeps it pending until XACK, so delivery is at least once.",
  "XAUTOCLAIM gives idle entries of a dead worker to another, and the delivery count needs your dead-letter rule.",
  "Redis 8.2 to 8.8 added XACKDEL, CLAIM in XREADGROUP, IDMP and XNACK, which move a stream toward a queue."
 ],
 "quiz": [
  {"q": "A queue broker gives a message to a reader that dies before its acknowledgement. What does the broker do with the message?",
   "options": ["Deletes it", "Gives it to another reader", "Keeps it for the dead reader until it returns", "Sends it to each reader"],
   "answer": 1,
   "why": "A queue redelivers a message without an acknowledgement. A Redis group does not do it by itself: the entry waits in the PEL until a worker claims it.",
   "from": "msg-01"},
  {"q": "A worker of a Redis group reads entries with `>` and crashes before XACK. A new worker joins and reads with `>`. What does it get?",
   "options": ["Only entries never given to anyone in the group", "The entries of the crashed worker", "An error until the PEL is empty", "Each entry of the stream from the start"],
   "answer": 0,
   "why": "`>` never gives an entry out twice. The entries of the crashed worker stay pending under its name until it reads them with `0`, or another worker claims them."},
  {"q": "w3 calls XAUTOCLAIM with a minimum idle time of 1000 ms right after w1 crashed. What does it get?",
   "options": ["Each pending entry of w1", "An error, because w1 still owns them", "Nothing: the entries are not idle for 1000 ms yet", "Only the oldest entry"],
   "answer": 2,
   "why": "In `CrashRecoveryDemo`, the first XAUTOCLAIM claimed 0. 1.1 seconds later it claimed 3, and their delivery count became 2."},
  {"q": "An entry makes each worker fail, and the group has a claim loop with a 30-second threshold. What happens without a dead-letter rule?",
   "options": ["Redis archives it after 5 deliveries", "Redis deletes it after the threshold", "It blocks the other entries of the stream", "It is claimed and fails again without end, and its count grows"],
   "answer": 3,
   "why": "Redis counts the deliveries but never acts on the count. A share group archives at its limit; in Redis, the sweep of the lab moves the entry to a dead-letter stream."},
  {"q": "A program retries an XADD after a timeout with the same `IDMP checkout-3 pay-6`. What does the second XADD do?",
   "options": ["Adds a second entry", "Returns the ID of the first entry and adds nothing", "Fails with an error", "Replaces the first entry"],
   "answer": 1,
   "why": "On the test Mac, both XADD commands printed the same ID, and XLEN stayed at 6. The window was 100 ids for 100 seconds, from `idmp-maxsize` and `idmp-duration`."}
 ],
 "terms": [
  {"term": "Pub/sub", "plain": "PUBLISH and SUBSCRIBE: Redis pushes a message to the listeners of that moment and keeps no copy."},
  {"term": "Stream", "plain": "A Redis key that holds a log of entries, each with fields and a growing ID."},
  {"term": "Entry ID", "plain": "The position of a stream entry: the clock of the server in milliseconds, a dash, and a counter."},
  {"term": "Consumer group (Redis)", "plain": "A group of consumers on one stream that gets each new entry once, with a pending list of deliveries."},
  {"term": "Pending entries list (PEL)", "plain": "The deliveries of a group that wait for XACK: ID, consumer, idle time and delivery count."},
  {"term": "XAUTOCLAIM", "plain": "A command that gives pending entries idle for a minimum time to another consumer."},
  {"term": "Poison message", "plain": "An entry that makes each worker fail, so it is claimed again and again."},
  {"term": "XNACK", "plain": "A command of Redis 8.8 that gives pending entries back to the group at once."}
 ],
 "explain_back": {
  "prompt": "A colleague wants to settle payments with Redis pub/sub, because the app already uses Redis. Explain why pub/sub does not fit, what fits, and what the team must add.",
  "answer": "Pub/sub keeps no copy: a worker that is away, slow or reconnecting loses the messages of that time, and nobody is told. A stream keeps each payment until a trim. A consumer group gives each payment to one worker and keeps it pending until XACK, so a crash does not lose it. The team must add a claim loop with XAUTOCLAIM, or CLAIM in XREADGROUP, so a crashed worker's entries go to another. It must add a dead-letter rule on the delivery count, because Redis only counts. And the settlement must be idempotent by payment id, because delivery is at least once."
 },
 "deeper": {
  "minutes": 10,
  "body": "Durability decides how much a stream can lose. On the test server, `appendonly` was `no` and the `save` rule was `3600 1 300 100 60 10000`, so a crash loses the entries since the last snapshot. With the append-only file on, the loss shrinks to what `appendfsync` allows. A replica also gets the entries after the primary confirmed them, so a failover can lose confirmed entries.\n\nThe XREADGROUP page of the Redis documentation lists two options from 8.10. `MAXCOUNT` caps the entries of one read over many streams. `MAXSIZE` caps the bytes of the reply. Not tested here.\n\nThe XACKDEL page recommends `XACKDEL` with `ACKED` in place of XACK and XDEL when several groups read one stream."
 },
 "sources": [
  {"title": "Redis pub/sub", "url": PUBSUB},
  {"title": "Redis command XREADGROUP", "url": CMD + "xreadgroup/"},
  {"title": "Redis command XACKDEL", "url": CMD + "xackdel/"},
  {"title": "Redis command XNACK", "url": CMD + "xnack/"},
  {"title": "Redis command XADD", "url": CMD + "xadd/"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/msg12_stage.py)
from msg12_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/msg-12.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
