"""Lesson cache-05, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/cache05.py

The running example: the payments app keeps idempotency keys (payment notes) for 24 hours, and a cache of copies.
Each number and each output in the text comes from a run on the test Mac (Apple M2 Max, Redis 8.10.3 in Docker, compose
project cache-05) or from a source that the text names. The runs are listed in brief/retrofit/cache-05.md. The cache
track is a pairs track.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import bars, sequence, compare, figure

read = lambda p: (ROOT / p).read_text()
DOCS = "https://redis.io/docs/latest/"
EXPIRE = DOCS + "commands/expire/"
EVICT = DOCS + "develop/reference/eviction/"
EXPIREC = "https://github.com/redis/redis/blob/8.10.3/src/expire.c"
EVICTC = "https://github.com/redis/redis/blob/8.10.3/src/evict.c"
S3FIFO = "https://jasony.me/publication/sosp23-s3fifo.pdf"
SIEVE = "https://cachemon.github.io/SIEVE-website/"
CLI = "docker compose -f env/redis.yml exec redis redis-cli"
SMALL = "docker compose -f env/redis.yml exec redis-small redis-cli"
LAB = "labs/redis/src"
DEMO = LAB + "/demo"


def cli(title, src):
    return {"lang": "text", "title": title, "src": src.strip() + "\n"}


def demo(name, run_args=""):
    """A try box code block from the lab demo, Java with its Kotlin twin."""
    j = f"{DEMO}/java/sfz/cache/l05/demo/{name}.java"
    k = f"{DEMO}/kotlin/sfz/cache/l05/demo/{name}.kt"
    a = f" -Pargs={run_args}" if run_args else ""
    return {"lang": "java", "title": f"{name}.java", "src": read(j), "file": j,
            "run": f"./gradlew :redis:demo -Pmain=sfz.cache.l05.demo.{name}{a}",
            "alt": {"lang": "kotlin", "title": f"{name}.kt", "src": read(k), "file": k,
                    "run": f"./gradlew :redis:demo -Pmain=sfz.cache.l05.demo.{name}Kt{a}"}}


# ------------------------------------------------------------------ part 1
S0 = """Give each payment note a deadline when you write it: `SET idem:7f3a pending EX 86400`. Redis deletes the key after 86,400 seconds, and no cleanup job of yours runs.

The note is an idempotency key. A card reader that loses its connection sends the same payment again, with the same ticket number. If `idem:7f3a` is there, the app sends back the first answer and does not charge the card again. After 24 hours no retry comes, so the note is garbage. At 35 payments a second, that is about 3 million notes a day.

The EXPIRE docs say that Redis stores the deadline as an absolute Unix time in milliseconds. The time that a key has left is its TTL, time to live. `TTL` gives it in seconds, and `PTTL` in milliseconds.

Most TTL bugs come from four rules. On the test Mac, the box showed each one:

- A plain `SET` replaces the value and drops the TTL. `TTL` then answers -1: the key lives forever.
- `SET ... KEEPTTL` keeps the deadline. `COMMAND DOCS SET` says that the option came in Redis 6.0.0.
- `INCR` changes the value in place and keeps the TTL.
- `EXPIRE` on a key with a TTL replaces it. `NX`, `XX`, `GT` and `LT` add a condition, since Redis 7.0.0.

`TTL` answers -2 for a key that does not exist. `PERSIST` removes the TTL. A TTL belongs to the whole key. For one field of a hash, use `HEXPIRE`, since Redis 7.4.0. On the test Mac, `HEXPIRE pay:43 60 FIELDS 1 card` gave the field `card` a TTL of 60 and left the field `status` at -1.

**A plain SET makes a key permanent. Add KEEPTTL when you mean to keep the deadline.**

Next action: run the box, and predict each TTL first."""


def set_vs_keepttl(wide):
    def panel(kind):
        def draw(s, x, y):
            s.card(x + 60, y, 200, 40, "idem:7f3a", "lilac", sub="TTL 86400")
            cmd = "SET idem:7f3a done" if kind == "plain" else "SET ... settled KEEPTTL"
            s.line(x + 160, y + 44, x + 160, y + 92, "ln", True)
            s.text(x + 160, y + 112, cmd, "cap")
            if kind == "plain":
                s.card(x + 60, y + 124, 200, 40, "TTL -1", "acc", sub="lives forever")
            else:
                s.card(x + 60, y + 124, 200, 40, "TTL 86400", "lilac", sub="same deadline")
        return draw
    label = ("Two panels. The key idem:7f3a has a TTL of 86400. After a plain SET idem:7f3a done, TTL answers -1: the key "
             "lives forever. After SET with KEEPTTL, TTL still answers 86400.")
    return compare(label, 168, ("A plain SET", panel("plain")), ("SET with KEEPTTL", panel("keep")), wide=wide)


FIG0 = figure(
    "A plain SET drops the deadline, KEEPTTL keeps it",
    "The TTL of one payment note before and after a second SET.",
    set_vs_keepttl(True), set_vs_keepttl(False),
    "From the box on the test Mac: `TTL idem:7f3a` after each SET.")

TRY0 = cli("at the redis-cli prompt", """
SET idem:7f3a pending EX 86400
TTL idem:7f3a
PTTL idem:7f3a
SET idem:7f3a done
TTL idem:7f3a
SET idem:7f3a done EX 86400
SET idem:7f3a settled KEEPTTL
TTL idem:7f3a
INCR auths:card:7
EXPIRE auths:card:7 60
INCR auths:card:7
TTL auths:card:7
EXPIRE auths:card:7 30 GT
EXPIRE auths:card:7 600 GT
EXPIRE auths:card:7 10 NX
PERSIST auths:card:7
TTL auths:card:7
TTL no:such:key
INFO keyspace
""")

# ------------------------------------------------------------------ part 2
S1 = """An expired key is invisible at once and leaves memory later. Redis has no timer per key. It deletes expired keys in two ways, both on its one thread.

Lazy expiry comes first. The EXPIRE docs call it passive. Each command that touches a key checks the deadline first. If the time is up, Redis deletes the key and answers as if it never existed. So no client reads an expired value. But a payment note with no second read stays in memory.

Active expiry is a cleanup round. It runs 10 times a second: `CONFIG GET hz` answered 10. The source file `expire.c` of Redis 8.10.3 gives the rules:

1. Take 20 keys that have a TTL, and delete the expired ones.
2. If more than 10% of them were expired, take 20 more.
3. Stop when a batch is mostly clean, or after 25% of the round: 25 ms.

So a few expired keys cost almost nothing. A big wave gets the thread in slices of 25 ms, and clients get turns between the slices.

On the test Mac, `ExpiryDemo` wrote 500,000 notes with one deadline, 3 seconds later. In one run, the first check after the deadline showed `GET idem:250000 -> null`, `DBSIZE 500,001` and `expired 1`. The GET deleted its own key, and the other keys were still in memory. In two other runs, the cleanup was already at work: 19,422 and 30,528 keys were gone at the first check.

A script that polled `DBSIZE` found the last of the 500,000 keys gone 1.7 to 2.1 seconds after the deadline, in three runs. `expired_time_cap_reached_count` then said 198: that many rounds stopped at the 25 ms limit. The lesson on caching patterns and stampedes shows how to spread deadlines.

Next action: run the demo, and predict the first line after 3,000 ms."""

LEFT = [("3,038 ms", 500001, "500,001", "acc"), ("3,369 ms", 383343, "383,343", "lilac"),
        ("3,706 ms", 331039, "331,039", "lilac"), ("4,063 ms", 248036, "248,036", "lilac"),
        ("4,401 ms", 152760, "152,760", "lilac"), ("4,569 ms", 110328, "110,328", "lilac")]
L1 = ("Bars of DBSIZE after the deadline at 3,000 ms: 500,001 keys at 3,038 ms, when GET already answers nil; then 383,343, "
      "331,039, 248,036, 152,760 and 110,328 at 4,569 ms.")
FIG1 = figure(
    "Expired keys stay in memory after the deadline",
    "Keys in Redis at each check after the deadline of 3,000 ms, from one run of `ExpiryDemo`.",
    bars(LEFT, 500001, L1, 0), bars(LEFT, 500001, L1, 0, wide=False),
    "At 3,038 ms, GET already answered null for its key. Your times depend on your computer and on Docker.")

# ------------------------------------------------------------------ part 3
S2 = """Give every Redis a `maxmemory`. By default, nothing in Redis stops it from growing. `CONFIG GET maxmemory` answered 0, and the eviction docs say that 0 means no limit on 64-bit systems.

Before each command that can add data, Redis compares its memory with the limit. Over the limit, the eviction policy decides. The default, `noeviction`, refuses the write and keeps each key. Reads still work, and so do `DEL` and `UNLINK`.

The lab has a small server, `redis-small`, with `maxmemory 4mb` and `noeviction`. On the test Mac it used 1,478,752 bytes when empty. `EvictionDemo` wrote 200 hot keys and then batches of 800 cold keys of 1 KB. Batch 3 stopped after 604 keys in the Java run and 582 in the Kotlin run:

```text
OOM command not allowed when used memory > 'maxmemory'.
```

For payment notes, that error is right. If a note vanishes, a retry charges the card twice, and nobody sees it. An error gets seen.

Three facts about the limit:

1. The check runs before the command, so the command can pass the limit. The server stopped at 4,218,880 bytes against 4,194,304.
2. The eviction docs say that one command that builds a big value, such as a big set intersection, can pass it by far more.
3. The limit counts `used_memory`. Linux counts `used_memory_rss`. After the fills, `INFO memory` showed 4.01M and 29.62M.

The docs also say that the buffers of replication and of the append-only file are outside the count. So set `maxmemory` well below the memory of the container, and graph both numbers.

Next action: fill the small server, and predict the batch of the first error."""


def fig2(wide):
    return sequence(
        "Sequence with two parties. The demo app sends SET cold:2:603 to the 4 MB Redis and gets OK. It sends SET cold:2:604 "
        "and gets the OOM error: nothing is stored. It sends GET hot:7 and gets the value of 1,000 bytes.",
        [(("EvictionDemo", "Demo"), "sky"), (("Redis, maxmemory 4mb", "Redis 4 MB"), "lilac")],
        [("call", 0, 1, ("SET cold:2:603 (1 KB)", "SET cold:2:603")),
         ("reply", 1, 0, ("OK", "OK")),
         ("call", 0, 1, ("SET cold:2:604 (1 KB)", "SET cold:2:604")),
         ("reply*", 1, 0, ("OOM error, nothing stored", "OOM error")),
         ("call", 0, 1, ("GET hot:7", "GET hot:7")),
         ("reply", 1, 0, ("the value, 1,000 bytes", "1,000 bytes"))], wide=wide)


FIG2 = figure(
    "A full Redis refuses writes, serves reads",
    "The end of the noeviction run of `EvictionDemo`, from the top to the bottom.",
    fig2(True), fig2(False),
    "Java run on the test Mac: batch 3 wrote 604 cold keys, then got the OOM error. Hot keys left: 200 of 200.")

TRY2 = cli("at the redis-small prompt", """
INFO memory
CONFIG GET maxmemory*
STRLEN hot:7
SET one:more x
CONFIG SET maxmemory 8mb
SET one:more x
CONFIG SET maxmemory 4mb
SET two:more x
""")

# ------------------------------------------------------------------ part 4 (the video "cache-eviction" sits here)
S3 = """A cache can lose entries, so a full cache makes room. It guesses which key it needs least soon, and each policy guesses from a different part of the past.

- FIFO, first in, first out, removes the oldest key. A hit changes nothing.
- LRU, least recently used, removes the key that nobody read for longest. Each hit moves the key to the front of a list.
- LFU, least frequently used, removes the key with the fewest reads. Its counts must fade, or an old favourite stays forever.

LRU is the usual choice, and it has two weak spots. A one-time scan, such as a nightly report that reads each key once, makes each scanned key look recent. The popular keys go out. And each hit moves a key in a shared list, so busy threads take turns on it.

Many keys are read only once. The S3-FIFO paper studied 6,594 production traces. The median share of one-hit wonders was 26% over a full trace, and 72% over a stretch with 10% of the keys. S3-FIFO puts new keys in a small FIFO queue of 10% of the cache. Only a key that gets a second read moves on.

SIEVE keeps one FIFO list and one visited bit per key. A hit sets the bit and moves nothing. To make room, a hand walks from the oldest key to the newest. It clears each set bit, and removes the first key whose bit is clear. The SIEVE site reports 13 to 18% fewer misses than LRU on Zipf traffic, and twice the throughput on 16 threads.

`PolicyDemo` replays a million Zipf requests over 100,000 keys, with no Docker. With room for 10,000 keys, FIFO missed 29.8%, LRU 26.1% and SIEVE 21.6%. With a scan of 5,000 new keys after each 50,000 requests, LRU rose to 29.0%, and SIEVE stayed at 21.6%. The three runs printed the same numbers.

Next action: run the demo, and rank the three policies first."""

MISS = [("FIFO", 29.8, "29.8%", "lilac"), ("FIFO + scans", 32.2, "32.2%", "lilac"),
        ("LRU", 26.1, "26.1%", "lilac"), ("LRU + scans", 29.0, "29.0%", "lilac"),
        ("SIEVE", 21.6, "21.6%", "lilac"), ("SIEVE + scans", 21.6, "21.6%", "acc")]
L3 = ("Bars of miss ratio with room for 10,000 keys: FIFO 29.8%, with scans 32.2%; LRU 26.1%, with scans 29.0%; "
      "SIEVE 21.6%, and with scans also 21.6%.")
FIG3 = figure(
    "A scan raises LRU misses, not SIEVE misses",
    "Miss ratio on the Zipf requests, room for 10,000 keys, without and with one-time scans.",
    bars(MISS, 35, L3, 5), bars(MISS, 35, L3, 5, wide=False),
    "`PolicyDemo` on the test Mac, three runs with the same seed. With room for 1,000 keys, the scans changed little.")

# ------------------------------------------------------------------ part 5
S4 = """Redis samples. To free memory, it takes 5 random keys and keeps the best candidates in a pool of 16. It evicts the one that was idle longest. Then it repeats until memory is under the limit.

Exact LRU needs a list with two pointers per key: 16 bytes, rewritten on each read. With 50 million keys, that is 800 MB. Redis keeps 24 bits in each key instead, the last use in seconds. Those numbers come from `server.h` and `evict.c` of Redis 8.10.3. `CONFIG GET maxmemory*` showed `maxmemory-samples 5`. The eviction docs say that 10 samples come very close to true LRU.

`EvictionDemo` shows what a sample is worth. It reads the 200 hot keys before each batch of 800 cold keys. On the test Mac:

- `allkeys-lru` kept 200 of 200 hot keys in three runs. The cold batches kept about 140, 435, 800 and 800: the oldest batch went first.
- `allkeys-random` kept only 127 to 133 hot keys.
- `allkeys-lfu` kept 200 hot keys, and lost cold keys from each batch alike: each cold key had one read.

LFU uses the same 24 bits: a counter of 8 bits and a time in minutes of 16 bits. A new key starts at 5. After the LFU run, `OBJECT FREQ hot:1` answered 7 and a cold key answered 5. Redis 8.6 added LRM, least recently modified: only writes count.

Each policy comes as `allkeys-*` or `volatile-*`. A `volatile-*` policy considers only keys with a TTL. With no TTL anywhere, `volatile-lru` failed in batch 3, exactly like `noeviction`.

Data gets noeviction and an alert. A cache gets allkeys-lru. Keep them in separate Redis servers.

Next action: run the three policies, and predict the hot keys left."""

HOT = [("allkeys-lru", 200, "200", "lilac"), ("allkeys-lfu", 200, "200", "lilac"),
       ("allkeys-random", 130, "130", "acc")]
L4 = ("Bars of hot keys left of 200 after four cold batches: allkeys-lru 200, allkeys-lfu 200, allkeys-random 130.")
FIG4 = figure(
    "Random eviction lost a third of the hot keys",
    "Hot keys left of 200 after four batches of cold keys on the 4 MB server.",
    bars(HOT, 200, L4, 2), bars(HOT, 200, L4, 2, wide=False),
    "`EvictionDemo` on the test Mac. `allkeys-random` kept 133, 130 and 127 in three runs; the bar shows the middle run.")

# ------------------------------------------------------------------ the record
DRILL_J = """String chooseVictim() {
    String victim = null;
    for (int i = 0; i < samples; i++) {
        String candidate = keys.get(random.nextInt(keys.size()));   // a random key
        if (victim == null || lastUsed.get(candidate) < lastUsed.get(victim)) {
            victim = candidate;                                     // the oldest of the sample so far
        }
    }
    return victim;
}
"""
DRILL_K = """fun chooseVictim(): String =
    (1..samples)
        .map { keys[random.nextInt(keys.size)] }                     // a random key
        .minBy { lastUsed.getValue(it) }                             // the oldest of the sample
"""

L = {
 "id": "cache-05",
 "format": 2,
 "title": "Expiry, eviction and memory",
 "minutes": 60,
 "goal": "By the end, you can give keys a deadline that survives updates, and say when an expired key leaves memory. You can also choose a memory limit and an eviction policy for data and for a cache.",
 "before": [
  {"id": "cache-02", "idea": "One thread runs each command, so work that Redis does for itself makes each client wait."},
  {"id": "cache-01", "idea": "A cache keeps copies close by, and a miss costs one trip to the database."}
 ],
 "warmup": {
  "q": "A program wrote 500,000 payment notes, each with a TTL of 3 seconds. Just after the deadline, it sends `GET idem:250000`. What comes back, and is the memory free?",
  "options": ["The old value: Redis deletes expired keys once a second",
              "Nothing, and the memory of all 500,000 notes is already free",
              "Nothing, but many of the notes are still in memory",
              "The old value, until a SCAN reaches the note"],
  "answer": 2,
  "why": "The GET checks the deadline and deletes that one key. The cleanup rounds delete the rest in slices of at most 25 ms. On the test Mac, the last key left memory 1.7 to 2.1 seconds after the deadline."
 },
 "sections": [
  {"h": "Give a key a deadline: TTLs", "body": S0, "figure": FIG0,
   "refs": [{"title": "EXPIRE: options, and how Redis expires keys (Redis docs)", "url": EXPIRE, "kind": "docs"}],
   "try": {"title": "Set, keep and lose a TTL", "minutes": 4,
    "steps": [f"From the `labs` folder, start Redis: `docker compose -f env/redis.yml up -d --wait`. Open the prompt: `{CLI}`.",
              "Type the lines one at a time. Before the second `TTL idem:7f3a`, predict what the plain SET did.",
              "Before each `EXPIRE ... GT` and `EXPIRE ... NX`, predict 1 (changed) or 0 (not changed)."],
    "code": TRY0,
    "expect": "On the test Mac:\n\n```text\nOK\n(integer) 86400\n(integer) 86399999\nOK\n(integer) -1\nOK\nOK\n(integer) 86400\n(integer) 1\n(integer) 1\n(integer) 2\n(integer) 60\n(integer) 0\n(integer) 1\n(integer) 0\n(integer) 1\n(integer) -1\n(integer) -2\n# Keyspace\ndb0:keys=2,expires=1,avg_ttl=0,subexpiry=0\n```\n\nThe plain SET makes the TTL -1. `EXPIRE ... 30 GT` answers 0, because 30 seconds is not later than 60. `INFO keyspace` counts two keys, and one of them has a TTL."}},
  {"h": "When an expired key leaves memory", "body": S1, "figure": FIG1,
   "refs": [{"title": "expire.c in Redis 8.10.3 (the cleanup round)", "url": EXPIREC, "kind": "read"},
            {"title": "EXPIRE: how Redis expires keys (Redis docs)", "url": EXPIRE, "kind": "docs"}],
   "try": {"title": "Watch 500,000 keys expire", "minutes": 4,
    "steps": ["With Redis running, run `ExpiryDemo` or `ExpiryDemoKt` from the `labs` folder with the command shown.",
              "It writes 500,000 keys with one Lua script, so they share one deadline. Then it checks every 150 ms.",
              "Before it prints, predict the first line after 3,000 ms: the GET, DBSIZE and expired."],
    "code": demo("ExpiryDemo"),
    "expect": "On the test Mac, the demo wrote the keys in 525 to 582 ms, and `used_memory` was 39 MB. Before 3,000 ms, the GET answers `done`. In one run, the first check after the deadline printed:\n\n```text\nt= 3038 ms  GET idem:250000 -> null   DBSIZE 500,001  expired       1  used_memory  39 MB\n```\n\nThen DBSIZE fell by 20,000 to 70,000 per check. At the last check, at about 4,570 ms, 40,000 to 110,000 keys were still there. The two other keys are from the first box. Your times depend on your computer."}},
  {"h": "A full Redis says no: noeviction", "body": S2, "figure": FIG2,
   "refs": [{"title": "Key eviction: maxmemory and policies (Redis docs)", "url": EVICT, "kind": "docs"}],
   "try": {"title": "Fill a 4 MB Redis until it says no", "minutes": 5,
    "steps": ["Start the small server: `docker compose -f env/redis.yml --profile small up -d --wait redis-small`.",
              "Run `EvictionDemo` with `-Pargs=noeviction`, as shown. Predict the batch of the first error.",
              f"Open its prompt: `{SMALL}`. Run the lines, and predict which ones fail."],
    "code": TRY2,
    "expect": "The demo printed `batch 3: wrote 604 cold keys, then: OOM command not allowed when used memory > 'maxmemory'.`, then `hot keys left: 200 of 200` and `evicted_keys: 0`. At the prompt, on the test Mac, `INFO memory` showed `used_memory_human:4.01M`, `maxmemory_human:4.00M` and `maxmemory_policy:noeviction`. `CONFIG GET maxmemory*` listed `maxmemory-samples` 5. Then:\n\n```text\n(integer) 1000\n(error) OOM command not allowed when used memory > 'maxmemory'.\nOK\nOK\nOK\n(error) OOM command not allowed when used memory > 'maxmemory'.\n```\n\nThe read works. Back at 4mb, the data is still over the limit, so the last SET fails. Leave the small server on for the last box."}},
  {"h": "What to throw away: LRU, LFU, SIEVE", "body": S3, "figure": FIG3,
   "refs": [{"title": "Yang et al., FIFO queues are all you need for cache eviction (S3-FIFO, SOSP 2023)", "url": S3FIFO, "kind": "read"},
            {"title": "SIEVE: an eviction algorithm simpler than LRU (NSDI 2024)", "url": SIEVE, "kind": "read"}],
   "try": {"title": "Race FIFO, LRU and SIEVE", "minutes": 4,
    "steps": ["Run `PolicyDemo` or `PolicyDemoKt` from the `labs` folder. It needs no Docker.",
              "Before it prints, rank the three policies on plain Zipf traffic. Which one do the scans hurt most?",
              "Read `Sieve.evict()`. Where does a key that the hand spares end up?"],
    "code": demo("PolicyDemo"),
    "expect": "On the test Mac, Java and Kotlin printed the same table:\n\n```text\nmiss ratio on the Zipf requests (alpha 1.0, 100,000 keys)\ncache     workload        FIFO     LRU   SIEVE\n 1,000    Zipf            53.5%   49.3%   40.0%\n 1,000    Zipf + scans    53.6%   49.6%   40.0%\n10,000    Zipf            29.8%   26.1%   21.6%\n10,000    Zipf + scans    32.2%   29.0%   21.6%\n```\n\nScan keys arrive with a clear bit, so the hand removes them before any key that got a hit. A key that the hand spares keeps its place, with its bit cleared."}},
  {"h": "How Redis picks a victim: a sample", "body": S4, "figure": FIG4,
   "refs": [{"title": "Key eviction: approximated LRU, LFU and LRM (Redis docs)", "url": EVICT, "kind": "docs"},
            {"title": "evict.c in Redis 8.10.3 (the pool and the LFU counter)", "url": EVICTC, "kind": "read"}],
   "try": {"title": "Compare LRU, random and LFU", "minutes": 5,
    "steps": ["With the small server on, run `EvictionDemo` with `-Pargs=allkeys-lru`, then `allkeys-random`, then `allkeys-lfu`.",
              "Before each run, predict the hot keys left of 200, and which cold batch loses most.",
              f"After the LFU run, run `OBJECT FREQ hot:1` and `OBJECT FREQ cold:3:700` at `{SMALL}`."],
    "code": demo("EvictionDemo", "allkeys-lru"),
    "expect": "Each run takes about 5 seconds: the demo waits a second between batches, because the idle clock of Redis moves once a second. On the test Mac:\n\n```text\nallkeys-lru     hot keys left: 200 of 200   cold keys left per batch: 141, 438, 800, 800\nallkeys-random  hot keys left: 133 of 200   cold keys left per batch: 521, 522, 529, 674\nallkeys-lfu     hot keys left: 200 of 200   cold keys left per batch: 502, 515, 499, 664\n```\n\nEach run evicted about 1,020 keys. `OBJECT FREQ hot:1` answered 7, and the cold key answered 5. Under a policy that is not LFU, `OBJECT FREQ` fails with `ERR An LFU maxmemory policy is not selected`. When you are done: `docker compose -f env/redis.yml --profile small down -v`."}}
 ],
 "analogy": "Use the desk of the lesson on the buffer pool. A small desk has a few places for open books, and a shelf across the room has the rest. The desk is the memory of Redis, a book is a key, and the shelf is the database. Some books carry a return-by slip: the TTL. You read the slip when you pick a book up, and you check a few books now and then: the two kinds of expiry.\n\nA full desk needs a rule. A desk of papers that you cannot lose takes no new book: noeviction. A desk of copies sends one back to the shelf: Redis picks five books at random and sends back the one untouched longest. The picture breaks on scale: Redis checks thousands of keys in a millisecond.",
 "in_your_world": "You meet this in each Redis that you run. Idempotency keys, sessions and rate-limit counters carry a TTL, and a plain SET in a refactor can turn them into a leak. A cache in front of a database needs maxmemory and allkeys-lru. A Redis that holds data that nobody can rebuild needs noeviction and an alert at 80% of maxmemory.",
 "mistake": "The usual mistake is a quick fix for an OOM error: set allkeys-lru on the Redis that holds the payment notes. Under pressure, Redis then evicts the keys that were idle longest, often notes close to 24 hours old. The next retry of that payment finds no note, and the card is charged twice. Give data its own Redis with noeviction, and give that Redis more memory.",
 "compare": {
  "title": "A TTL that survives the update, in Java and Kotlin",
  "java": {"title": "IdempotencyKeys.java", "src": """// a new payment request: claim its note for 24 hours, only if nobody has
String claimed = redis.set(key, "pending", SetParams.setParams().nx().ex(86_400));
if (claimed == null) {
    return Outcome.DUPLICATE;                       // SET NX returns null when the key exists
}
// ... authorize with the issuer ...
// record the result, and keep the deadline from above
redis.set(key, "done:" + paymentId, SetParams.setParams().xx().keepTtl());
long secondsLeft = redis.ttl(key);                  // about 86,400, not -1"""},
  "kotlin": {"title": "IdempotencyKeys.kt", "src": """// a new payment request: claim its note for 24 hours, only if nobody has
val claimed: String? = redis.set(key, "pending", SetParams.setParams().nx().ex(86_400))
if (claimed == null) {
    return Outcome.DUPLICATE                        // SET NX returns null when the key exists
}
// ... authorize with the issuer ...
// record the result, and keep the deadline from above
redis.set(key, "done:$paymentId", SetParams.setParams().xx().keepTtl())
val secondsLeft = redis.ttl(key)                    // about 86,400, not -1"""},
  "note": "Both send `SET ... NX EX 86400`, then `SET ... XX KEEPTTL`. On the test Mac, the first SET answered `OK`, a second claim answered null, and `TTL` after the update said 86400. Without `keepTtl()`, `TTL` said -1. Kotlin must declare `claimed` as `String?`, because Jedis returns null when `NX` finds the key."
 },
 "worked": {
  "title": "Size and guard the store of payment notes",
  "steps": [
   {"say": "Measure the cost of one note. `MEMORY USAGE` leaves out the share of the tables of Redis, so compare `used_memory` before and after 100,000 notes. On the test Mac, that gave 166 bytes a note in three runs. `MEMORY USAGE` of one note said 126.",
    "lang": "java",
    "code": "long before = stat(redis, \"memory\", \"used_memory\");\nfor (int i = 0; i < 100_000; i++) {\n    redis.set(\"idem:\" + UUID.randomUUID(), \"{\\\"status\\\":201,\\\"payment\\\":\\\"pay_8xk2\\\",\\\"amount\\\":1250}\",\n              SetParams.setParams().ex(86_400));\n}\nlong perKey = (stat(redis, \"memory\", \"used_memory\") - before) / 100_000;   // 166 on the test Mac",
    "alt_lang": "kotlin",
    "alt_code": "val before = redis.stat(\"memory\", \"used_memory\")\nrepeat(100_000) {\n    redis.set(\"idem:${UUID.randomUUID()}\", \"\"\"{\"status\":201,\"payment\":\"pay_8xk2\",\"amount\":1250}\"\"\",\n              SetParams.setParams().ex(86_400))\n}\nval perKey = (redis.stat(\"memory\", \"used_memory\") - before) / 100_000   // 166 on the test Mac"},
   {"say": "Work out the steady state. With one fixed TTL, new notes arrive as fast as old ones expire. Live notes = rate × TTL = 35 × 86,400, about 3 million. At 166 bytes, that is about 502 MB. Size for the busiest day.",
    "lang": "", "code": ""},
   {"say": "Choose the settings. The notes are data, so `noeviction`. Set `maxmemory` above the steady state, here 1 GB. Give the container more again, for the buffers that the limit does not count.",
    "lang": "properties", "code": "maxmemory 1gb\nmaxmemory-policy noeviction"},
   {"say": "Watch it from the app. A health check reads `INFO memory` and warns at 80%. With `noeviction`, the other first sign is a payment that fails with the OOM error.",
    "lang": "java",
    "code": "double used = stat(redis, \"memory\", \"used_memory\");\ndouble max = stat(redis, \"memory\", \"maxmemory\");\nif (max > 0 && used / max > 0.8) {\n    log.warn(\"idempotency Redis at {}% of maxmemory\", Math.round(100 * used / max));\n}",
    "alt_lang": "kotlin",
    "alt_code": "val used = redis.stat(\"memory\", \"used_memory\").toDouble()\nval max = redis.stat(\"memory\", \"maxmemory\").toDouble()\nif (max > 0 && used / max > 0.8) {\n    log.warn(\"idempotency Redis at {}% of maxmemory\", (100 * used / max).roundToInt())\n}"}
  ]
 },
 "lab": {
  "title": "Build sampled LRU, then fill a real Redis",
  "minutes": 15,
  "needs": ["Docker"],
  "files": [f"{LAB}/main/java/sfz/cache/l05/SampledLru.java", f"{LAB}/main/kotlin/sfz/cache/l05/EvictionProbe.kt"],
  "run": "./gradlew :redis:test --tests 'sfz.cache.l05.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 13 failed: 7 in `SampledLruTest` and 6 in `EvictionProbeTest`.",
   "In `SampledLru.java`, write `chooseVictim`: sample `samples` keys at random, and return the oldest.",
   "Write `access`: move the clock one tick, then stamp a hit, or evict and insert on a miss.",
   "In `EvictionProbe.kt`, write `fill`, `touch` and `stat`. `fill` stops at the first OOM error.",
   "Run all 13 tests. The LRU test takes about 5 seconds: it waits for the idle clock of Redis."
  ],
  "hints": [
   "Sampling: `keys.get(random.nextInt(keys.size()))`, `samples` times, and keep the smallest `lastUsed.get(...)`. A key picked two times is fine.",
   "In `access`, a hit is `lastUsed.containsKey(key)`. On a miss, evict first, and only when `keys.size() >= capacity`.",
   "Jedis throws `JedisDataException` for the OOM error. Check `e.message?.startsWith(\"OOM\") == true`, and throw each other error on.",
   "`EvictionProbeTest` starts its own Redis with `maxmemory 4mb`, so the shared lab Redis keeps its settings."
  ],
  "done_when": "All 13 tests in `sfz.cache.l05` pass."
 },
 "drill": {
  "title": "Write chooseVictim from memory",
  "minutes": 4,
  "prompt": "Close the lab. You have a `List<String> keys`, a `Map<String, Long> lastUsed`, an `int samples` and a `Random random`. Write `String chooseVictim()` the way Redis samples. Then compare. Why does Redis sample, and not keep its keys in order of use?",
  "answer": {"lang": "java", "src": DRILL_J, "alt": {"lang": "kotlin", "src": DRILL_K}}
 },
 "recap": [
  "A TTL is a fixed deadline stored with the key. A plain SET drops it, KEEPTTL keeps it, and INCR leaves it alone.",
  "Lazy expiry hides an expired key at once. Cleanup rounds of at most 25 ms free the memory later: 500,000 keys took 1.7 to 2.1 seconds on the test Mac.",
  "maxmemory is 0, no limit, by default. noeviction refuses writes when memory is full, and reads still work.",
  "LRU trusts the last read, so one scan can fool it. SIEVE and S3-FIFO ask a new key to prove itself first.",
  "Redis samples 5 keys into a pool of 16 and evicts the oldest. Use noeviction for data and allkeys-lru for a cache, in separate servers."
 ],
 "quiz": [
  {"q": "A refactor changes `SET key v KEEPTTL` to `SET key v`. What happens to the payment notes?",
   "options": ["Nothing: SET keeps the TTL that the key has",
               "Each note with the second SET loses its deadline and stays forever",
               "The SET fails, because the key has a TTL",
               "Redis deletes the note at once"],
   "answer": 1,
   "why": "A plain SET replaces the value and drops the TTL. On the test Mac, `TTL` then answered -1. The notes pile up until memory is full."},
  {"q": "Under noeviction, the server reaches maxmemory. Which command still works?",
   "options": ["SET of a new key",
               "INCR of a new counter",
               "GET of a key that is there",
               "LPUSH to a new list"],
   "answer": 2,
   "why": "noeviction refuses commands that can add data. Reads, DEL and UNLINK still work. On the test Mac, `STRLEN hot:7` answered 1000 while `SET one:more x` failed with the OOM error."},
  {"q": "No key on the server has a TTL, and the policy is volatile-lru. What happens when memory is full?",
   "options": ["Redis evicts the least recently used keys",
               "Redis evicts random keys",
               "Writes fail with the OOM error, as under noeviction",
               "Redis gives each key a TTL"],
   "answer": 2,
   "why": "A volatile policy considers only keys with a TTL. With none, it has nothing to evict. On the test Mac, the demo failed in batch 3 with `evicted_keys: 0`."},
  {"q": "A nightly report reads each key of a cache once. Which policy loses the fewest popular keys?",
   "options": ["SIEVE", "LRU", "FIFO", "They all lose the same"],
   "answer": 0,
   "why": "Scan keys arrive with a clear visited bit, so the SIEVE hand removes them first. In `PolicyDemo`, SIEVE stayed at 21.6% with scans, while LRU rose from 26.1% to 29.0%."},
  {"q": "A cleanup round deletes many expired keys at once. Why do other clients wait?",
   "options": ["The cleanup runs on the one thread that runs each command",
               "Redis locks each key that has a TTL",
               "Expired keys are copied to disk first",
               "The clients wait for the next second"],
   "answer": 0,
   "why": "The cleanup round runs on the main thread, in slices of up to 25 ms. On the test Mac, 198 rounds hit that limit while 1.5 million keys expired.",
   "from": "cache-02"}
 ],
 "terms": [
  {"term": "TTL", "plain": "Time to live: the time that a key has left before Redis deletes it."},
  {"term": "Lazy expiry", "plain": "The check of the deadline when a command touches a key. An expired key is deleted then."},
  {"term": "Active expiry", "plain": "The cleanup round, 10 times a second, that deletes expired keys that nobody reads."},
  {"term": "maxmemory", "plain": "The memory limit of Redis. 0, the default, means no limit."},
  {"term": "Eviction policy", "plain": "The rule that says what Redis does at maxmemory: refuse writes, or remove which keys."},
  {"term": "One-hit wonder", "plain": "A key that is read once and never again."}
 ],
 "explain_back": {
  "prompt": "A colleague wants allkeys-lru on the Redis that holds the payment notes, to stop the OOM errors. Explain what goes wrong, and what to do instead.",
  "answer": "Under allkeys-lru, a full Redis evicts the keys that were idle longest. Payment notes are written once and read only on a retry, so old notes go first. A retry of that payment then finds no note and charges the card twice. The OOM error is the safe failure: it gets seen. Keep the notes on a Redis with noeviction, give it a maxmemory above the steady state, and alert at 80%. Put the cache on another Redis with allkeys-lru."
 },
 "deeper": {
  "minutes": 8,
  "body": "The cleanup round has a fast mode. The source file `expire.c` says that it runs for at most 1 ms, before Redis waits for commands again. The setting `active-expire-effort` goes from 1 to 10. A higher value gives more keys per batch and a bigger share of time to each round.\n\n`INFO stats` keeps the score. After the three polling runs on the test Mac, `expired_keys` and `expired_keys_active` both said 1,500,000. Nobody read those keys, so the cleanup rounds did all of it. `expired_time_cap_reached_count` said 198.\n\nThe EXPIRE docs say that replicas do not expire keys on their own. The primary sends a DEL to them when a key expires.\n\nThe 24 bits of a key hold seconds, from `server.h`, so the clock wraps after about 194 days. `OBJECT IDLETIME` shows the idle time in seconds. In the demo, it said 3 for a hot key after the last batch.\n\nThe eviction docs describe `BLESS SET`, from Redis 8.12, which protects one key from each policy. The lab image is 8.10.3, and there `BLESS GET` failed with `ERR unknown command`."
 },
 "sources": [
  {"title": "EXPIRE (Redis docs)", "url": EXPIRE},
  {"title": "Key eviction (Redis docs)", "url": EVICT},
  {"title": "expire.c in Redis 8.10.3", "url": EXPIREC},
  {"title": "S3-FIFO (SOSP 2023)", "url": S3FIFO},
  {"title": "SIEVE (NSDI 2024)", "url": SIEVE}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/cache05_stage.py), added by another agent
from cache05_stage import STAGE
L["stage"] = STAGE

out = ROOT / "content/lessons/cache-05.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
