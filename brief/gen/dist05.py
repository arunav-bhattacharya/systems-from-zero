"""Lesson dist-05, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/dist05.py

The running example: the nightly payout job `settle` on three servers (`pod-a`, `pod-b`, `pod-c`), one lock in Redis
under `lock:settle`, and the payout file of `batch-118`, the data of the lab (labs/redis/src/*/sfz/dist/l05/). Each
number and each output in the text comes from a run on the test Mac (Apple M2 Max, Redis 8.10.3 in Docker) or from a
source that the text names. The runs are listed in brief/retrofit/dist-05.md. This lesson is a pairs lesson: each
Java sample has its Kotlin twin. No stage: another agent adds it later.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, compare, figure

read = lambda p: (ROOT / p).read_text()
lab = "labs/redis/src"
DEMO_J = f"{lab}/demo/java/sfz/dist/l05/demo/WatchdogDemo.java"
DEMO_K = f"{lab}/demo/kotlin/sfz/dist/l05/demo/WatchdogDemo.kt"
LOCK_SOL = f"{lab}/solution/java/sfz/dist/l05/RedisLock.java"
REDIS_LOCKS = "https://redis.io/docs/latest/develop/clients/patterns/distributed-locks/"
KLEPPMANN = "https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html"
ANTIREZ = "https://antirez.com/news/101"
JEPSEN = "https://jepsen.io/analyses/etcd-3.4.3"
REDISSON = "https://redisson.pro/docs/data-and-services/locks-and-synchronizers/"


def cli(title, src):
    """The redis-cli lines of a try box: the learner types them, so they live here and not in the lab."""
    return {"lang": "text", "title": title, "src": src.strip() + "\n"}


# ------------------------------------------------------------------ part 1
S0 = """Take the lock with one command, `SET lock:settle pod-a NX PX 10000`, and know its risk: Redis deletes the key after 10 seconds, also when the holder still works.

The example of this lesson is the nightly payout job `settle`. It builds the payout file of `batch-118`, the list that tells the bank what to pay each shop. The job must run one time. Three servers, `pod-a`, `pod-b` and `pod-c`, can run it, so one dead server does not stop the payouts.

Inside one JVM, a lock lives in the shared memory. The three servers share no memory, so the lock lives in Redis:

- `NX` sets the key only if it does not exist. Redis runs one command at a time, so exactly one server gets `OK`.
- `PX 10000` gives the key a deadline of 10,000 ms in the same command. A holder that crashes cannot block the job forever.
- A lock with a deadline is a lease: the right to act until a time.

The deadline protects the job from a dead holder. It does not protect the job from a slow holder. Redis deletes the key at the deadline, and nothing tells the holder.

The box replays one bad night on the test Mac. Server A took the lock, and server B got `(nil)`. A then stopped for more than 10 seconds, as in the lesson "Process pauses: when your own program stops the world".

`PTTL` then printed `-2`: the key was gone. B took the lock. A woke up and sent `DEL lock:settle`, and Redis replied `(integer) 1`. That 1 was the lock of B. Then server C took the lock while B still worked.

Three servers ran a job that must run one time. Each command did what its server asked. The lock service enforces the deadline, and no part of the system makes the holder stop.

Next action: start Redis, open two prompts, and predict each reply of the box before you run it."""

def fig0(wide):
    return sequence(
        "Sequence with four parties: server A sets the lock with a 10 second lease and gets OK. A pauses. After the "
        "lease ends, server B sets the lock and gets OK. A wakes and sends DEL, and Redis replies 1: it deleted the lock "
        "of B. Server C then sets the lock and gets OK.",
        [(("Server A", "A"), "sky"), ("Redis", "lilac"), (("Server B", "B"), "sky"), (("Server C", "C"), "sky")],
        [("call", 0, 1, ("SET NX PX 10000", "SET NX")), ("reply", 1, 0, "OK"),
         ("note", 0, ("paused 10 s", "paused"), "stone"),
         ("call", 2, 1, ("SET NX, after the lease", "SET NX")), ("reply", 1, 2, "OK"),
         ("call", 0, 1, "DEL lock:settle"), ("reply*", 1, 0, ("1: the lock of B", "1: B's lock")),
         ("call", 3, 1, "SET NX"), ("reply", 1, 3, ("OK, while B works", "OK"))], wide=wide)

FIG0 = figure(
    "A's late DEL freed the lock of B, and C got in",
    "The commands of the box, from the top to the bottom. Server A holds the lock with a 10 second lease.",
    fig0(True), fig0(False),
    "Run of the box on Redis 8.10.3 on the test Mac. The `DEL` of A replied `(integer) 1`, and A cannot tell from the reply whose key it was.")

TRY0 = cli("two redis-cli prompts (lines with # are notes)", """
# prompt A
DEL lock:settle
SET lock:settle pod-a NX PX 10000
# prompt B
SET lock:settle pod-b NX PX 10000
PTTL lock:settle
# wait 10 seconds: the lease of A ends while A is "paused"
PTTL lock:settle
SET lock:settle pod-b NX PX 30000
# prompt A: A wakes up and releases its lock
DEL lock:settle
# prompt B, now as server C
SET lock:settle pod-c NX PX 30000
GET lock:settle
""")

# ------------------------------------------------------------------ part 2
S1 = """Store a random token in the lock, and release with one script that deletes the key only if it still holds your token. Then a late holder cannot delete the lock of the next holder.

Each attempt to take the lock makes a new random value, the lock token: `SET lock:settle 6f1e... NX PX 30000`. The lab uses `UUID.randomUUID()`. The Redis docs assume 20 bytes from `/dev/urandom`. The server name is not sufficient as a token. One server can take the lock two times, and its old attempt then looks like its new one.

Why not GET, compare in your code, then DEL? That is a check, then an act, with a gap between them. A sends GET and sees its own token. A then stops for a GC pause, its lease ends, and B takes the lock. A's DEL arrives and deletes the lock of B. The lesson "Serial execution: Redis MULTI, WATCH and Lua" showed the same race.

A Lua script runs as one command, and no other command runs in the middle of it:

```text
if redis.call('GET', KEYS[1]) == ARGV[1] then
    return redis.call('DEL', KEYS[1])
end
return 0
```

On Redis 8.4 and later, one command does the same: `DELEX lock:settle IFEQ <token>`. To extend a lease, use `SET lock:settle <token> IFEQ <token> PX 30000`. It changes the deadline only if the key still holds your token, and it returns nil if not. The Redis docs give the two commands with the version 8.4.0.

On the test Mac, the late release of A with the script returned `(integer) 0`, and `GET` still showed the token of B. The extend with the token of A returned `(nil)`.

Know what this fixes. A cannot delete the lock of B, so C stays out. A and B still both ran the job: the lease of A ended while A worked, and no release undoes that.

Next action: run the box, and compare the reply of the script with the reply of the plain `DEL` in the box above."""

def rel_panel(script):
    def draw(s, x, y):
        if script:
            s.card(x + 60, y, 200, 46, "EVAL compare, DEL", "sky", sub="one command")
            s.card(x + 60, y + 78, 200, 46, "key holds tok-b", "lilac", sub="no match: return 0")
            s.card(x + 60, y + 156, 200, 46, "lock of B stays", "mint", sub="C gets nil")
        else:
            s.card(x + 60, y, 200, 46, "GET: tok-a, mine", "sky", sub="command 1")
            s.card(x + 60, y + 78, 200, 46, "pause, lease ends", "stone", sub="B sets tok-b")
            s.card(x + 60, y + 156, 200, 46, "DEL lock:settle", "acc", sub="command 2: deletes B's")
        s.line(x + 160, y + 50, x + 160, y + 72, "ln", True)
        s.line(x + 160, y + 128, x + 160, y + 150, "ln", True)
    return draw

L1 = ("Two versions of the release of server A. With GET, compare and DEL, a pause between the two commands lets the "
      "lease end and B set its token, so the DEL deletes the lock of B. With one script, the compare sees the token of B "
      "and returns 0, so the lock of B stays.")
V1 = [("GET, compare, then DEL", rel_panel(False)), ("One script", rel_panel(True))]
FIG1 = figure(
    "Two commands leave a gap, one script does not",
    "The release of server A after its lease ended. Each card is one step, from the top to the bottom.",
    compare(L1, 210, *V1), compare(L1, 210, *V1, wide=False),
    "The script is the one of the Redis docs on distributed locks. On the test Mac it returned `(integer) 0` for the token of A.")

TRY1 = cli("one redis-cli prompt", """
DEL lock:settle
SET lock:settle tok-b-6f1e NX PX 30000
EVAL "if redis.call('GET', KEYS[1]) == ARGV[1] then return redis.call('DEL', KEYS[1]) end return 0" 1 lock:settle tok-a-91c2
GET lock:settle
DELEX lock:settle IFEQ tok-a-91c2
DELEX lock:settle IFEQ tok-b-6f1e
SET lock:settle tok-c-0d77 NX PX 2000
SET lock:settle tok-c-0d77 IFEQ tok-c-0d77 PX 30000
PTTL lock:settle
SET lock:settle tok-a-91c2 IFEQ tok-a-91c2 PX 30000
""")

# ------------------------------------------------------------------ part 3
S2 = """Keep the lease short and renew it while the job runs. Redisson does this with a thread that it calls the watchdog. Renewal makes the gap smaller, and it does not close it.

Why not one long lease? A 10 minute lease protects a slow job. A server that dies one second after it takes the lock then blocks the payouts for 9 minutes and 59 seconds.

Redisson is a Java library that builds locks on Redis. Its `RLock`, taken with `lock()` and no lease time, gets a lease of `lockWatchdogTimeout`. The Redisson docs give 30 seconds as the default, and the watchdog extends the lease while the Redisson instance is alive. The demo sets the timeout to 3 seconds. On the test Mac, in four runs:

- With `lock()`, `PTTL` every 500 ms stayed between 1,981 and 2,998 ms for 4 seconds. The watchdog renewed the lease about once a second.
- With `lock(2, SECONDS)`, a fixed lease, `PTTL` read 1,490, 980, 477, then `-2`: the key was gone after 2 seconds.

The watchdog is a thread in the same JVM. A stop-the-world GC pause stops it too, and so does each other cause of the lesson on process pauses. A check "do I still hold it?" before each write does not help either: the pause can start after the check.

Does a stronger lock service help? etcd and ZooKeeper copy each change to several machines, so one crashed machine loses no lock. Their locks are leases too: an etcd lock key belongs to a lease that the client keeps alive, and a frozen client stops renewing.

Not measured here. Source: Jepsen tested etcd 3.4.3 in 2020. With lease times of 1, 2 and 3 seconds, its locks failed to keep holders apart after minutes of testing, also in healthy clusters. One test had five clients, two second leases and a pause every five seconds. The set that the lock guarded lost about 18% of the confirmed updates. Jepsen's advice: use a fencing token, such as the etcd revision of the lock key.

Next action: run `WatchdogDemo`, and find the lowest `PTTL` of the first line."""

def ttl_chart(wide):
    W = 700 if wide else 340
    H = 236 if wide else 256
    s = Svg(W, H, "A line chart of the time to live of the lock, read every 500 ms for 4 seconds. With the watchdog, it "
                  "goes between about 2,480 and 2,990 ms and never reaches 0. With a fixed 2 second lease, it falls to "
                  "1,492, 980 and 474 ms, and the key is gone at 2 seconds.")
    x0, x1 = (78, 530) if wide else (52, 326)
    y0, y1 = 30, 170
    X = lambda t: x0 + (x1 - x0) * t / 4
    Y = lambda v: y1 - (y1 - y0) * v / 3000
    s.line(x0, y0 - 6, x0, y1, "axis")
    s.line(x0, y1, x1, y1, "axis")
    for v, t in ((0, "0"), (1500, "1,500"), (3000, "3,000")):
        s.text(x0 - 6, Y(v) + 4, t, "cap sm mute", "end")
    for t in (1, 2, 3, 4):
        s.text(X(t), y1 + 18, f"{t} s", "cap sm mute")
    s.text((x0 + x1) / 2, y1 + 38, "time after lock()", "cap mute")
    s.text(x0 - 4, 16, "PTTL, ms", "cap mute", "start")
    dog = [2484, 2986, 2481, 2986, 2483, 2987, 2476, 2977]
    fix = [1492, 980, 474, -2, -2, -2]
    pts = [(X(0.5 * (i + 1)), Y(v)) for i, v in enumerate(dog)]
    for (a, b), (c, d) in zip(pts, pts[1:]):
        s.line(a, b, c, d, "ln")
    for a, b in pts:
        s.rect(a - 3, b - 3, 6, 6, "bar mint", rx=1)
    fp = [(X(0.5 * (i + 1)), Y(max(v, 0))) for i, v in enumerate(fix)]
    for (a, b), (c, d) in zip(fp, fp[1:]):
        s.line(a, b, c, d, "ln-r")
    for a, b in fp:
        s.rect(a - 3, b - 3, 6, 6, "bar sky", rx=1)
    if wide:
        s.text(x1 + 12, Y(2730) + 4, "lock(), watchdog", "lbl", "start")
        s.text(x1 + 12, Y(0) - 8, "lock(2, SECONDS)", "lbl", "start")
        s.card(X(2) - 4, Y(0) - 64, 150, 30, "key gone at 2 s", "acc")
    else:
        s.text(x1, 228, "solid: lock(), watchdog", "cap sm", "end")
        s.text(x1, 246, "dashed: lock(2, SECONDS)", "cap sm", "end")
        s.card(X(2) - 4, Y(0) - 60, 120, 28, "gone at 2 s", "acc")
    return s.svg()

FIG2 = figure(
    "The watchdog kept the lease alive; 2 s did not",
    "The time to live of the lock in ms, read every 500 ms. The watchdog timeout is 3 seconds.",
    ttl_chart(True), ttl_chart(False),
    "Run 3 of `WatchdogDemo` on the test Mac (Redisson, Redis 8.10.3). Four runs gave a lowest value between 1,981 and 2,477 ms.")

TRY2 = {"lang": "java", "title": "WatchdogDemo.java", "src": read(DEMO_J), "file": DEMO_J,
        "run": "./gradlew :redis:demo -Pmain=sfz.dist.l05.demo.WatchdogDemo",
        "alt": {"lang": "kotlin", "title": "WatchdogDemo.kt", "src": read(DEMO_K), "file": DEMO_K,
                "run": "./gradlew :redis:demo -Pmain=sfz.dist.l05.demo.WatchdogDemoKt"}}

# ------------------------------------------------------------------ part 4 (the video "fencing-tokens" sits here)
S3 = """Give each new holder a larger number, the fencing token, and make the store refuse a write with a token lower than one it accepted. The holder cannot know that its lease ended, so the store decides.

Who sees each write? Only the thing that the job writes: here the payout store of `batch-118`. This lesson calls it the resource.

1. The acquire script takes the lock and runs `INCR fence:{settle}` in the same step. Server A gets 33. B, the next holder, gets 34.
2. Each write to the store carries the token.
3. The store keeps the highest token that it accepted, and refuses a lower one.

When A wakes from its pause and writes with 33 after B wrote with 34, the store refuses the write. On the test Mac, the box played the store with a Redis hash and a script. The write of B returned 1, the write of A returned 0, and the hash kept `fence` 34 with the 4,210 payouts of B.

The numbers 33 and 34 come from the post of Martin Kleppmann on distributed locking. In a database table, the store side is one condition: `UPDATE payout_files SET content = :c, fence = :t WHERE batch = :b AND fence <= :t`. Zero rows changed means that a newer holder wrote.

The store learns about 34 only when B writes. If A writes before B, the store accepts 33, and that is correct: A is still the newest writer.

The counter needs care. It gets no deadline, so it never goes back to 0. It must stay on a Redis that does not evict it. It is only as safe as that one server. If the primary dies before its last increments reach the replica, a new holder can get a number again. A consensus store such as etcd already keeps such a number: the revision of each change.

Ask one question about each lock. Is it for efficiency, where a double run costs some work? A single Redis key with a token is sufficient. Is it for correctness, where a double run pays the shops two times? Then the store must check a fencing token, or a unique constraint must make the second run fail.

Next action: run the box, and predict the reply of the write of A before you send it."""

def fig3(wide):
    return sequence(
        "Sequence with four parties: server A acquires the lock and gets token 33, then pauses. Server B acquires the "
        "lock after the lease ends and gets token 34. B writes the file with 34, and the store accepts it. A wakes and "
        "writes with 33, and the store refuses, because 33 is lower than 34.",
        [(("Server A", "A"), "sky"), ("Redis", "lilac"), (("Server B", "B"), "sky"), (("Payout store", "Store"), "lilac")],
        [("call", 0, 1, "acquire"), ("reply", 1, 0, "token 33"), ("note", 0, ("paused", "paused"), "stone"),
         ("call", 2, 1, "acquire"), ("reply", 1, 2, "token 34"),
         ("call", 2, 3, "write, 34"), ("reply", 3, 2, ("OK, highest is 34", "OK")),
         ("call", 0, 3, "write, 33"), ("reply*", 3, 0, ("refused: 33 < 34", "refused"))], wide=wide)

FIG3 = figure(
    "The store refuses token 33 after it accepted 34",
    "The messages of one night with fencing, from the top to the bottom.",
    fig3(True), fig3(False),
    "The lab test `with fencing, a holder that paused past its lease cannot overwrite` checks this order, and it passed on the test Mac.")

FENCE = "local f = tonumber(redis.call('HGET', KEYS[1], 'fence') or '0') if tonumber(ARGV[1]) < f then return 0 end redis.call('HSET', KEYS[1], 'fence', ARGV[1], 'content', ARGV[2]) return 1"
TRY3 = cli("one redis-cli prompt", f"""
DEL payout:batch-118
SET fence:{{settle}} 32
INCR fence:{{settle}}
INCR fence:{{settle}}
EVAL "{FENCE}" 1 payout:batch-118 34 "B: 4210 payouts"
EVAL "{FENCE}" 1 payout:batch-118 33 "A: 4198 payouts"
HGETALL payout:batch-118
""")

# ------------------------------------------------------------------ part 5
S4 = """Do not buy safety with Redlock, a lock on five Redis servers. For efficiency, one Redis is sufficient. For correctness, let the resource decide.

Why more servers? One Redis primary with a replica can lose a lock. The Redis docs give the order:

1. Client A takes the lock on the primary.
2. The primary crashes before the key reaches the replica.
3. The replica becomes the primary, without the key.
4. Client B takes the same lock.

Redlock is the answer of the Redis docs. It runs five separate primaries that copy nothing to each other. A client sends `SET key token NX PX ttl` to each of them. It holds the lock only if at least 3 said yes, and if the full attempt took less than the lease.

Not measured here. Source: the two posts of 2016.

Martin Kleppmann argued that Redlock depends on timing: bounded network delay, bounded pauses and bounded clock error. A clock jump can end a key early, and a pause can come after the last check. Redlock also gives no fencing token, because a random value has no order.

Salvatore Sanfilippo (antirez), who made Redis, replied that Redlock needs clocks that count time at about the same speed, not clocks that agree. He agreed that Redis must move to a monotonic clock.

The tools moved on. The Redis docs ask you to read the two posts and to implement fencing tokens. They also say that Redis does not use a monotonic clock for TTL expiration. The Redisson docs mark `RedLock` as deprecated, superseded by `RLock` and `RFencedLock`, because its safety is contested.

So choose by the cost of a double run:

- Efficiency: one Redis key with a token and the safe release.
- Correctness: a fencing token that the store checks, a unique constraint, or a row lock in the database. The lesson "Lost updates: row locks, SKIP LOCKED and job queues" shows the row lock.

Next action: do the box below, and choose a lock for each of its three jobs."""

def fig4(wide):
    return sequence(
        "Sequence with four parties: client A sets the lock on the primary and gets OK. The primary crashes before the key "
        "reaches the replica. The replica becomes the primary without the key. Client B sets the same lock on it and gets "
        "OK, so two clients hold the lock.",
        [(("Client A", "A"), "sky"), ("Primary", "lilac"), ("Replica", "lilac"), (("Client B", "B"), "sky")],
        [("call", 0, 1, "SET NX PX"), ("reply", 1, 0, "OK"),
         ("note", 1, "crash", "stone", ("key not copied", "not copied")),
         ("note", 2, ("now the primary", "promoted"), "lilac"),
         ("call", 3, 2, "SET NX PX"), ("reply*", 2, 3, ("OK: two holders", "OK: 2 holders"))], wide=wide)

FIG4 = figure(
    "A failover can give one lock to two clients",
    "The order that the Redis docs give for a primary with a replica, from the top to the bottom.",
    fig4(True), fig4(False),
    "Not measured on the test Mac. Source: Redis docs, \"Distributed locks with Redis\", the part on failover.")

# ------------------------------------------------------------------ code for the compare, the worked example and the drill
ACQ_J = """Optional<RedisLock.Lease> lease = lock.tryAcquire("settle", Duration.ofSeconds(30));
if (lease.isEmpty()) return;                                   // another pod runs the batch
try {
    String file = buildPayoutFile("batch-118");
    boolean written = ledger.write("batch-118", lease.get().fence(), file);   // the store checks the fence
    if (!written) log.warn("a newer holder wrote; this file is not saved");
} finally {
    lock.release(lease.get());                                 // compare and delete: never the lock of another pod
}"""
ACQ_K = """inline fun <T> RedisLock.withLock(resource: String, lease: Duration, block: (RedisLock.Lease) -> T): T? {
    val held = tryAcquire(resource, lease).orElse(null) ?: return null   // another pod runs it
    try {
        return block(held)
    } finally {
        release(held)                                          // compare and delete: never the lock of another pod
    }
}

lock.withLock("settle", Duration.ofSeconds(30)) { lease ->
    val written = ledger.write("batch-118", lease.fence(), buildPayoutFile("batch-118"))   // the store checks the fence
    if (!written) log.warn("a newer holder wrote; this file is not saved")
}"""
REL_J = """static final String RELEASE = \"\"\"
        if redis.call('GET', KEYS[1]) == ARGV[1] then
            return redis.call('DEL', KEYS[1])
        end
        return 0
        \"\"\";

boolean release(String key, String token) {
    return Long.valueOf(1).equals(redis.eval(RELEASE, List.of(key), List.of(token)));   // one command
}

boolean releaseOnRedis84(String key, String token) {
    return redis.delex(key, CompareCondition.valueEq(token)) == 1;                      // DELEX key IFEQ token
}
// GET then DEL is two commands: a pause between them lets the lease end, and the DEL removes the lock of the next holder"""
REL_K = """val RELEASE = \"\"\"
    if redis.call('GET', KEYS[1]) == ARGV[1] then
        return redis.call('DEL', KEYS[1])
    end
    return 0
\"\"\".trimIndent()

fun release(key: String, token: String): Boolean =
    redis.eval(RELEASE, listOf(key), listOf(token)) == 1L                                 // one command

fun releaseOnRedis84(key: String, token: String): Boolean =
    redis.delex(key, CompareCondition.valueEq(token)) == 1L                              // DELEX key IFEQ token
// GET then DEL is two commands: a pause between them lets the lease end, and the DEL removes the lock of the next holder"""

# ------------------------------------------------------------------ the record
L = {
 "id": "dist-05",
 "format": 2,
 "title": "Leases, locks and fencing tokens",
 "minutes": 60,
 "goal": "By the end, you can build a Redis lock that never deletes the lock of another server. You can explain why a lease cannot stop a paused holder. You can also make the store refuse a late writer with a fencing token.",
 "before": [
  {"id": "dist-04", "idea": "A GC pause, a page fault or a stopped VM can freeze a program at any line, also after its last check."},
  {"id": "cache-02", "idea": "Redis runs one command at a time, so one command or one Lua script is atomic."}
 ],
 "warmup": {
  "q": "Server A holds `lock:settle` with a 10 second lease, pauses for longer, and server B takes the lock. A wakes up and sends `DEL lock:settle`. What does Redis reply?",
  "options": ["`(integer) 0`, because the key now belongs to B",
              "`(integer) 1`, and the lock of B is gone",
              "An error, because A no longer holds the lock",
              "`(integer) 1`, but Redis keeps the key of B"],
  "answer": 1,
  "why": "On the test Mac, the `DEL` of A replied `(integer) 1`, and server C then took the lock while B still worked. `DEL` does not know who owns a key. The fix is a token in the key and a release that compares it."
 },
 "sections": [
  {"h": "A Redis lock and its deadline", "body": S0, "figure": FIG0,
   "refs": [{"title": "Distributed locks with Redis (Redis docs)", "url": REDIS_LOCKS, "kind": "docs"},
            {"title": "SET: NX and PX (Redis docs)", "url": "https://redis.io/docs/latest/commands/set/", "kind": "docs"}],
   "try": {"title": "Let a lease end, then delete B's lock", "minutes": 4,
    "steps": ["From the `labs` folder, start Redis: `docker compose -f env/redis.yml up -d --wait`.",
              "Open two prompts with `docker compose -f env/redis.yml exec redis redis-cli`, one for A and one for B.",
              "Run the box line by line. Wait 10 seconds at the note.",
              "Predict each reply before you send the line."],
    "code": TRY0,
    "expect": "```text\n(integer) 0\nOK\n(nil)\n(integer) 9843\n(integer) -2\nOK\n(integer) 1\nOK\n\"pod-c\"\n```\n\nThe first `PTTL` shows the ms that are left, a little under 10000. After the wait, `-2` means that the key is gone. The `DEL` of A returns 1: it deleted the lock of B. Then C gets `OK` while B still works. The first `DEL` prints 1 if an earlier run left the key."}},
  {"h": "Release only your own lock", "body": S1, "figure": FIG1,
   "refs": [{"title": "DELEX (Redis docs)", "url": "https://redis.io/docs/latest/commands/delex/", "kind": "docs"},
            {"title": "SET: IFEQ (Redis docs)", "url": "https://redis.io/docs/latest/commands/set/", "kind": "docs"}],
   "try": {"title": "Release by token", "minutes": 3,
    "steps": ["At a redis-cli prompt, clear the key, and let server B take the lock with the token `tok-b-6f1e`.",
              "Play the late release of A with the script and the old token of A. Then try `DELEX` with each token.",
              "Take the lock as C with a 2 second lease, extend it, then try to extend it with the token of A."],
    "code": TRY1,
    "expect": "```text\n(integer) 1\nOK\n(integer) 0\n\"tok-b-6f1e\"\n(integer) 0\n(integer) 1\nOK\nOK\n(integer) 29908\n(nil)\n```\n\nThe script returns 0, and the key still holds the token of B. `DELEX` with the token of A returns 0, and with the token of B it returns 1. The extend sets the 2 second lease to 30 seconds. The extend with the token of A returns nil and changes nothing. The first `DEL` prints 0 if no key was left."}},
  {"h": "Renew the lease: the watchdog", "body": S2, "figure": FIG2,
   "refs": [{"title": "Locks and synchronizers (Redisson docs)", "url": REDISSON, "kind": "docs"},
            {"title": "Jepsen: etcd 3.4.3", "url": JEPSEN, "kind": "read"}],
   "try": {"title": "Watch the watchdog renew a lease", "minutes": 3,
    "steps": ["With Redis on, run the demo from the `labs` folder with the command of the box. It takes about 8 seconds.",
              "Read the first `PTTL` line. Find the lowest value, and how often the value goes up again.",
              "Read the second line, with a fixed 2 second lease, and find the first `-2`."],
    "code": TRY2,
    "expect": "One run on the test Mac:\n\n```text\nlock() with the watchdog. Redis holds a hash: {cb59f3ab-...:3=1}\n  PTTL every 500 ms for 4 s: 2484 2986 2481 2986 2483 2987 2476 2977\nlock(2, SECONDS), no watchdog.\n  PTTL every 500 ms for 3 s: 1492 980 474 -2 -2 -2   (-2: the key is gone)\n  isHeldByCurrentThread() = false\nRFencedLock tokens for two acquisitions: 5, 6\n```\n\nThe watchdog puts the value back near 3,000 about once a second. In another run, the lowest value was 1,981. The tokens of the last line grow by 2 with each run, and they start at 1 on a new Redis. Your numbers can be different."}},
  {"h": "Fencing tokens: the store says no", "body": S3, "figure": FIG3,
   "refs": [{"title": "How to do distributed locking (Martin Kleppmann)", "url": KLEPPMANN, "kind": "read"},
            {"title": "etcd API guarantees: revisions", "url": "https://etcd.io/docs/v3.6/learning/api_guarantees/", "kind": "docs"}],
   "try": {"title": "Fence a write by hand", "minutes": 3,
    "steps": ["At a redis-cli prompt, clear the hash, set the counter to 32, and take two tokens: one for A, one for B.",
              "Let B write with its token. Then let A write with its older token.",
              "Read the hash. Predict what the write of A returns if B never wrote."],
    "code": TRY3,
    "expect": "```text\n(integer) 0\nOK\n(integer) 33\n(integer) 34\n(integer) 1\n(integer) 0\n1) \"fence\"\n2) \"34\"\n3) \"content\"\n4) \"B: 4210 payouts\"\n```\n\nThe write of A returns 0, because 33 is lower than 34. If B never wrote, the write of A returns 1: fencing refuses a holder only after a newer holder wrote."}},
  {"h": "Redlock and the argument about it", "body": S4, "figure": FIG4,
   "refs": [{"title": "How to do distributed locking (Martin Kleppmann)", "url": KLEPPMANN, "kind": "read"},
            {"title": "Is Redlock safe? (antirez)", "url": ANTIREZ, "kind": "read"}],
   "try": {"title": "Choose a lock for three jobs", "minutes": 3,
    "steps": ["Job 1 sends a reminder email each night. Two emails cost nothing but a complaint.",
              "Job 2 builds the payout file. Job 3 moves a payment row from `pending` to `sent` in PostgreSQL.",
              "For each job, write the lock and the check that you choose."],
    "expect": "Job 1: one Redis key with a token, for efficiency. Job 2: a lock with a fencing token that the payout store checks. Job 3: no Redis lock at all: `SELECT ... FOR UPDATE SKIP LOCKED` on the row, or `UPDATE ... WHERE status = 'pending'`, so the database refuses the second run."}}
 ],
 "analogy": "Picture Anna and Ben, the two cashiers who share one paper tally and one pen. The pen is now in the office, and the manager lends it for 10 minutes: a lease. Anna takes it and gets a long phone call. After 10 minutes, the manager gives Ben a second pen, and Anna still writes when she hangs up. So each pen gets a number, 33 and 34. The tally gets a rule: no line with a pen number lower than the last one.\n\nThe picture breaks in one place. A real manager can walk over and take the pen, and Redis cannot reach into a paused server.",
 "in_your_world": "You meet this lock in each scheduled job that runs on more than one pod. Examples are a nightly settlement, a cleanup with `@Scheduled` and ShedLock, and a leader election in Kubernetes. Ask what the job writes, and whether that store can check a number. A Kafka producer epoch and a Raft term do the work of a fencing token too. If the job writes to PostgreSQL, a row lock or a unique key is often simpler than a Redis lock.",
 "mistake": "The usual mistake is to trust the lock and fence nothing, because the job \"has the lock\". A GC pause after the lock check, or a slow job, lets the lease end, and two servers write. No error shows: the payout file is just wrong. The fix is a fencing token that the store checks, or a unique constraint that makes the second run fail.",
 "compare": {
  "title": "Take the lock, write with the fence, release: Java and Kotlin",
  "java": {"title": "SettlementJob.java", "src": ACQ_J},
  "kotlin": {"title": "SettlementJob.kt", "src": ACQ_K},
  "note": "Both send the same two scripts to Redis: the acquire (SET NX PX, then INCR the fence) and the compare and delete release. Java repeats the try and finally at each place that takes the lock. Kotlin writes it one time, as an inline extension function, so no caller can forget the release. Neither version trusts the lock alone: the write carries the fence, and the store decides."
 },
 "worked": {
  "title": "Build the lock one failure at a time",
  "steps": [
   {"say": "First one wins. `NX` creates the key only if it does not exist. It fails the first time a holder crashes: the key stays forever.", "lang": "text",
    "code": "SET lock:settle pod-a NX"},
   {"say": "Add a deadline in the same command. Add a new random token for each attempt, so the holder can prove later that the lock is its own.", "lang": "java",
    "code": "String token = UUID.randomUUID().toString();\nboolean got = redis.set(\"lock:settle\", token, SetParams.setParams().nx().px(30_000)) != null;   // \"OK\" or null",
    "alt_lang": "kotlin",
    "alt_code": "val token = UUID.randomUUID().toString()\nval got = redis.set(\"lock:settle\", token, SetParams.setParams().nx().px(30_000)) != null   // \"OK\" or null"},
   {"say": "Release only your own lock: compare and delete in one command. On Redis 8.4 and later that is `DELEX`.", "lang": "java",
    "code": "boolean released = redis.delex(\"lock:settle\", CompareCondition.valueEq(token)) == 1;   // DELEX ... IFEQ token",
    "alt_lang": "kotlin",
    "alt_code": "val released = redis.delex(\"lock:settle\", CompareCondition.valueEq(token)) == 1L   // DELEX ... IFEQ token"},
   {"say": "Number the holders. The acquire script adds one to a counter only when the SET worked, so a failed attempt uses no number.", "lang": "text",
    "code": "if redis.call('SET', KEYS[1], ARGV[1], 'NX', 'PX', ARGV[2]) then\n    return redis.call('INCR', KEYS[2])     -- KEYS[2] = fence:{settle}, no TTL\nend\nreturn 0"},
   {"say": "Make the store check the number. This step protects the data, and it lives in your database, not in Redis.", "lang": "sql",
    "code": "UPDATE payout_files\n   SET content = :content, fence = :fence\n WHERE batch = :batch\n   AND fence <= :fence;     -- 0 rows: a newer holder wrote; stop"}
  ]
 },
 "lab": {
  "title": "A Redis lock with tokens and fencing, and the store that checks it",
  "minutes": 12,
  "needs": ["Docker"],
  "files": [f"{lab}/main/java/sfz/dist/l05/RedisLock.java", f"{lab}/main/kotlin/sfz/dist/l05/PayoutLedger.kt"],
  "run": "./gradlew :redis:test --tests 'sfz.dist.l05.*'",
  "steps": [
   "Run the tests from the `labs` folder. Testcontainers starts Redis 8.10. On the test Mac, all 13 tests failed.",
   "In `RedisLock.java`, write the `ACQUIRE` script and `tryAcquire`, from their Javadoc.",
   "Write the `RELEASE` script, then `extend` with one `SET ... IFEQ`. Run `RedisLockTest` again.",
   "In `PayoutLedger.kt`, write `write` with one call to `compute`. Run all 13 tests."
  ],
  "hints": [
   "`if redis.call('SET', KEYS[1], ARGV[1], 'NX', 'PX', ARGV[2]) then return redis.call('INCR', KEYS[2]) end return 0`. The Lua number arrives in Java as a `Long`.",
   "`redis.set(key, token, SetParams.setParams().condition(CompareCondition.valueEq(token)).px(ms))` returns null when the condition was false.",
   "Inside `compute`, return `old` to keep the stored file, or `PayoutFile(fence, content)` to replace it. A `var written = false` outside the lambda records the branch."
  ],
  "done_when": "All 13 tests in `sfz.dist.l05` pass."
 },
 "drill": {
  "title": "Safe release from memory",
  "minutes": 4,
  "prompt": "Close the lab. Write `release(key, token)` two times: with the compare and delete Lua script, and with the Redis 8.4 command. Then write one sentence on why GET in your code and then DEL is not safe.",
  "answer": {"lang": "java", "src": REL_J, "alt": {"lang": "kotlin", "src": REL_K}}
 },
 "recap": [
  "`SET key token NX PX ms` takes a lease in one command, and Redis ends it at the deadline also when the holder still works.",
  "A random token and a compare and delete script (or `DELEX ... IFEQ`) stop a late holder from deleting the next lock.",
  "A watchdog renews the lease while the JVM runs, but a pause stops the watchdog too, and etcd locks are leases as well.",
  "A fencing token grows with each holder, and the store refuses a write with a token lower than one it accepted.",
  "Redlock depends on timing and gives no fencing token, so use one Redis for efficiency and a check in the store for correctness."
 ],
 "quiz": [
  {"q": "A job releases its Redis lock with `GET`, a compare in Kotlin, and then `DEL`. In production, two pods sometimes run the job at once. What is the most likely cause?",
   "options": ["The UUID tokens of two pods are equal", "A pause between GET and DEL lets the lease end, and the DEL deletes the next lock",
               "Redis runs two `SET NX` commands at the same moment", "The lease is too short for the Redis clock"],
   "answer": 1,
   "why": "GET and DEL are two commands with a gap. If the lease ends in the gap and another pod takes the lock, the DEL deletes that lock, and a third pod can get in. One script, or `DELEX ... IFEQ`, has no gap."},
  {"q": "A team moves its lock from Redis to etcd, which copies each change to three machines. A GC pause of 20 seconds still lets two holders write. Why?",
   "options": ["etcd copies changes too slowly", "etcd keeps no lease, so the lock never ends",
               "The lock is still a lease, and the paused holder does not know that it ended", "Three machines need a fourth to agree"],
   "answer": 2,
   "why": "The etcd lock key belongs to a lease that the client keeps alive. A paused client stops renewing, the lease ends, and a new holder takes the lock. No lock service can stop the old holder from writing when it wakes. Jepsen saw this in etcd 3.4.3, and advised a fencing token."},
  {"q": "The payout store accepted a write with token 34. A write with token 35 arrives. What does the store do?",
   "options": ["It accepts the write, and 35 is now the highest token", "It refuses the write, because 34 still holds the lock",
               "It asks Redis whether 35 holds the lock", "It accepts the write, but keeps 34 as the highest token"],
   "answer": 0,
   "why": "The rule is: refuse a token lower than the highest that the store accepted. 35 is higher, so it comes from a newer holder. The store saves the write and keeps 35."},
  {"q": "The fence counter `fence:{settle}` has a TTL of one day, and Redis runs with `maxmemory-policy volatile-lru`. What can go wrong?",
   "options": ["Nothing, because INCR resets the TTL", "Redis can evict the counter or let it expire, and the next holder gets token 1 again",
               "The counter grows past the size of a 64-bit number", "The acquire script fails, because a key with a TTL cannot be incremented"],
   "answer": 1,
   "why": "A counter that goes back to 1 gives a new holder a token lower than the one that the store accepted. The store then refuses the correct holder. The counter needs no TTL, and `volatile-*` policies evict only keys with a TTL.",
   "from": "cache-05"},
  {"q": "A nightly job sends one summary email to each shop. Two emails on a rare night cost only a complaint. Which lock fits?",
   "options": ["Redlock on five Redis servers", "A lock with a fencing token that the mail server checks",
               "One Redis key with a token and a safe release", "A PostgreSQL row lock held during the full run"],
   "answer": 2,
   "why": "This lock is for efficiency: a rare double run costs little. One Redis key with a token is sufficient. Redlock costs five servers and gives no fencing token, and a mail server cannot check a token."}
 ],
 "terms": [
  {"term": "Lease", "plain": "A lock with a deadline: the right to act until a time, which the lock service enforces."},
  {"term": "Lock token", "plain": "A random value in the lock key, so a holder can release or extend only its own lock."},
  {"term": "Compare and delete", "plain": "A release that deletes the key only if it still holds your token, in one command."},
  {"term": "Watchdog", "plain": "A thread in Redisson that extends a lease while the program that holds the lock runs."},
  {"term": "Fencing token", "plain": "A number that grows with each new holder; the resource refuses a write with a lower number."},
  {"term": "Resource", "plain": "The thing that the job writes, such as a file store or a table: the only party that sees each write."},
  {"term": "Redlock", "plain": "A lock on five separate Redis primaries that a client holds when 3 of them say yes in time."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"Our settlement job holds a Redis lock with a 30 second lease and a watchdog, so it can never run twice.\" Explain what can still happen, and what you add.",
  "answer": "The watchdog is a thread in the same JVM, so a long GC pause stops it, and the lease ends while the job still believes it holds the lock. Another pod takes the lock and writes the payout file, and then the first pod wakes and writes its old file. No lock service can stop that write. I add a fencing token: each holder gets a larger number with the lock, each write carries it, and the store refuses a number lower than the last one it accepted."
 },
 "deeper": {
  "minutes": 10,
  "body": "Google's Chubby lock service has fencing from the start. A holder asks for a sequencer, and passes it with each write. The sequencer names the lock and the number of times it changed hands.\n\nThe same number has other names. Raft numbers each leader with a term, and a Kafka producer gets a higher epoch each time it starts again. Both do the work of a fencing token, and the tracks \"Consistency and consensus\" and \"Messaging\" come back to them.\n\nIf the resource is a database, its own locks avoid two systems. `SELECT ... FOR UPDATE` holds a row lock until the transaction ends, and `pg_advisory_lock` gives a named lock that ends with the session. If the connection dies, PostgreSQL rolls back the transaction and frees the lock, and no clock decides when it ends.\n\nRedisson's `RFencedLock` returns a token with each lock: `lockAndGetToken()` or `tryLockAndGetToken()`. Its docs say that the guarded service must refuse a token lower than the highest that it accepted, the rule of the lab's `PayoutLedger`."
 },
 "sources": [
  {"title": "Distributed locks with Redis (Redis docs)", "url": REDIS_LOCKS},
  {"title": "How to do distributed locking (Martin Kleppmann, 2016)", "url": KLEPPMANN},
  {"title": "Is Redlock safe? (antirez, 2016)", "url": ANTIREZ},
  {"title": "Jepsen: etcd 3.4.3 (2020)", "url": JEPSEN},
  {"title": "Locks and synchronizers (Redisson docs)", "url": REDISSON}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/dist05_stage.py)
from dist05_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/dist-05.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
