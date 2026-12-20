"""Lesson cache-06, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/cache06.py

The running example: the fraud check of the payments app reads the details of a shop (merchant m-17) through Redis.
Each number and each output in the text comes from a run on the test Mac (Apple M2 Max, Redis 8.10.3 in Docker, compose
project cache-06) or from a source that the text names. The runs are listed in brief/retrofit/cache-06.md. The cache
track is a pairs track.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import bars, sequence, compare, figure

read = lambda p: (ROOT / p).read_text()
COHERENCE = "https://docs.oracle.com/en/middleware/fusion-middleware/coherence/14.1.2/develop-applications/caching-data-sources.html"
XFETCH = "https://cseweb.ucsd.edu/~avattani/papers/cache_stampede.pdf"
SETDOC = "https://redis.io/docs/latest/commands/set/"
DELEX = "https://redis.io/docs/latest/commands/delex/"
CLI = "docker compose -f env/redis.yml exec redis redis-cli"
LAB = "labs/redis/src"
DEMO = LAB + "/demo"


def cli(title, src):
    return {"lang": "text", "title": title, "src": src.strip() + "\n"}


def demo(name):
    j = f"{DEMO}/java/sfz/cache/l06/demo/{name}.java"
    k = f"{DEMO}/kotlin/sfz/cache/l06/demo/{name}.kt"
    return {"lang": "java", "title": f"{name}.java", "src": read(j), "file": j,
            "run": f"./gradlew :redis:demo -Pmain=sfz.cache.l06.demo.{name}",
            "alt": {"lang": "kotlin", "title": f"{name}.kt", "src": read(k), "file": k,
                    "run": f"./gradlew :redis:demo -Pmain=sfz.cache.l06.demo.{name}Kt"}}


# ------------------------------------------------------------------ part 1
S0 = """Ask Redis first. On a miss, load the row from the database, store it with a TTL, and return it. This is cache-aside, and your code does all the work.

The fraud check reads the details of each shop on each payment: its name, country and category code. The rows live in the `merchants` table, and they change about once a month. A map inside each copy of the app is not enough: 20 copies load each shop 20 times, and a change leaves 20 old copies. One shared Redis holds one copy for all of them.

The read path has three steps:

1. `GET merchant:m-17`. A hit: decode the row and return it.
2. A miss: load the row from the database.
3. `SET merchant:m-17 <row> EX 3600`, and return the row.

Redis never talks to the database. It holds what your code put there, until the TTL ends.

On the test Mac, `CacheAsideDemo` used a pretend database that sleeps 120 ms. The miss took 132.57 to 137.56 ms in three runs. The hits after it took 0.49 to 1.79 ms. So the hit ratio, the share of reads that hit, decides the average. With a hit of 0.6 ms and a miss of 133 ms, 95% hits give 7.2 ms a read, and 99% give 1.9 ms.

The TTL is also your limit on stale data. A renamed shop keeps its old name in Redis until the key expires or your code deletes it. An hour is fine for a name on a screen. It is wrong for the blocked flag of a card.

**A TTL is how long a wrong answer can live. Choose it for each kind of data.**

Next action: run the demo, and predict the four times first."""


def fig0(wide):
    return sequence(
        "Sequence with three parties. The fraud check sends GET merchant:m-17 to Redis and gets nil, a miss. It sends SELECT "
        "to the database and gets the row after 133 ms. It sends SET with EX 3600 to Redis and gets OK. The next GET gets "
        "the row from Redis in 0.6 ms.",
        [(("Fraud check", "App"), "sky"), (("Redis", "Redis"), "lilac"), (("Database", "DB"), "butter")],
        [("call", 0, 1, ("GET merchant:m-17", "GET m-17")),
         ("reply", 1, 0, ("nil: a miss", "nil: miss")),
         ("call", 0, 2, ("SELECT the row", "SELECT")),
         ("reply", 2, 0, ("the row, 133 ms", "row, 133 ms")),
         ("call", 0, 1, ("SET merchant:m-17 row EX 3600", "SET EX 3600")),
         ("call", 0, 1, ("GET merchant:m-17", "GET m-17")),
         ("reply*", 1, 0, ("the row, 0.6 ms: a hit", "hit, 0.6 ms"))], wide=wide)


FIG0 = figure(
    "One miss loads the row, then reads hit",
    "The first two reads of shop m-17 through cache-aside, from the top to the bottom.",
    fig0(True), fig0(False),
    "`CacheAsideDemo` on the test Mac: the miss took 132.57 to 137.56 ms in three runs, the hits 0.49 to 1.79 ms.")

# ------------------------------------------------------------------ part 2
S1 = """Two questions tell the patterns apart. On a miss, who loads the row? On a write, who writes the database and the cache, and when?

| Pattern | Who loads on a miss | Who writes, and when |
|---|---|---|
| Cache-aside | your code | your code: commit, then `DEL` the key |
| Read-through | the cache, through a loader | one of the write patterns |
| Write-through | | the cache: the database first, then `put` returns |
| Write-behind | | the cache: now in memory, the database later |
| Refresh-ahead | the cache, before the entry expires | |

The Coherence docs describe the four that a cache product runs for you. Read-through: on a miss, the cache asks its CacheStore to load the key. Write-through: `put` returns only after the database stored the value, so each write is as slow as the database.

Write-behind writes the database after a delay, and many changes to one key in that delay become one write. The docs name the price. The database can get the changes in a different order. And until the queue is written, the cache is the system of record. Keep it away from money.

Refresh-ahead reloads early. Take an expiry of 60 seconds and a factor of 0.5. A read after 30 seconds returns the cached value and starts a reload in the background.

For payments, use cache-aside, and keep the database the one source of truth. The write path has one rule: commit, then `DEL` the key. Do not `SET` the new row. Two writers can commit v1 then v2, and their SETs can reach Redis as v2 then v1. Two deletes in any order leave the same empty key. Do not delete before the commit either: a reader that misses in between puts the old row back.

**Commit, then delete the cached copy. Never write the new row into it.**

Next action: read the figure, and find the step where the SETs swap."""


def set_vs_del(wide):
    def panel(kind):
        def draw(s, x, y):
            s.card(x + 20, y, 280, 34, "commit v1, then commit v2", "butter")
            if kind == "set":
                s.card(x + 20, y + 50, 280, 34, "SET v2 arrives, then SET v1", "stone")
                s.card(x + 20, y + 100, 280, 40, "Redis holds v1", "acc", sub="old row until the TTL ends")
            else:
                s.card(x + 20, y + 50, 280, 34, "DEL arrives, then DEL", "stone")
                s.card(x + 20, y + 100, 280, 40, "key is empty", "lilac", sub="the next read loads v2")
            s.line(x + 160, y + 36, x + 160, y + 48, "ln", True)
            s.line(x + 160, y + 86, x + 160, y + 98, "ln", True)
        return draw
    label = ("Two panels. Two writers commit v1 and then v2. If each writer SETs its row, the SETs can arrive as v2 then v1, "
             "and Redis holds the old row v1 until the TTL ends. If each writer deletes the key, the key is empty in any order, "
             "and the next read loads v2.")
    return compare(label, 144, ("Each writer SETs its row", panel("set")), ("Each writer deletes the key", panel("del")), wide=wide)


FIG1 = figure(
    "Two SETs can swap, two deletes cannot",
    "The same two commits, with SET or with DEL after each one.",
    set_vs_del(True), set_vs_del(False),
    "A race in order only, not a measured run. The lesson on keeping a cache honest shows the race that DEL leaves.")

# ------------------------------------------------------------------ part 3
S2 = """Give each TTL a random spread, and cache "not found" for 60 seconds. These fix two read patterns that hurt cache-aside when the code is right.

The first is keys that expire together. A restart loads 50,000 shops in one minute, all with `EX 3600`. An hour later, they all expire in one minute, and each read in that minute misses. The cleanup round of the lesson on expiry deletes them on the one thread of Redis. Then the reloads repeat the spike each hour.

The fix is jitter: `3600 × (1 ± 0.1)` seconds. In the box on the test Mac, 10,000 keys with a flat TTL all expired in minute 60. With jitter, 10,000 keys spread over 12 minutes, from 54 to 65. Each minute got 794 to 879 keys. Each reload draws a new TTL, so the spread holds.

The second is lookups for shops that do not exist. A partner sends payments for an unknown shop id, or a scraper tries id after id. Each lookup misses in Redis, finds nothing in the database, and caches nothing. So each one reaches the database. This is cache penetration.

The fix is negative caching. Store a marker that is never a real row, such as `<missing>`, with a short TTL of 60 seconds. A shop created a minute later then shows up soon. The read path now has three cases:

1. `nil`: not cached. Look in the database.
2. The marker: known missing. Return nothing.
3. Anything else: a row.

The lab's `MerchantCache` does both: rows get a TTL with jitter, and missing ids get the 60-second marker.

Next action: run the box, and predict the two counts first."""

SPREAD = [("flat TTL: minute 60", 10000, "10,000", "lilac"),
          ("jitter: busiest, minute 54", 879, "879", "acc"),
          ("jitter: quietest, minute 59", 794, "794", "lilac")]
L2 = ("Bars of keys that expire in one minute: with a flat TTL, 10,000 keys in minute 60; with jitter, 879 in the busiest "
      "minute and 794 in the quietest.")
FIG2 = figure(
    "Jitter cut the busiest minute from 10,000 to 879",
    "Keys of 10,000 that expire in one minute, with a flat TTL and with 3,600 s ± 10%.",
    bars(SPREAD, 10000, L2, 1), bars(SPREAD, 10000, L2, 1, wide=False),
    "From the box on the test Mac. `math.random` gives other numbers on each run.")

TRY2 = cli("at the redis-cli prompt", """
EVAL "for i = 1, 10000 do redis.call('SET', 'flat:' .. i, 'x', 'EX', 3600) end return 1" 0
EVAL "for i = 1, 10000 do redis.call('SET', 'jit:' .. i, 'x', 'EX', math.floor(3600 * (0.9 + 0.2 * math.random()))) end return 1" 0
EVAL "local h = {} for i = 1, 10000 do local m = math.floor(redis.call('TTL', KEYS[1] .. i) / 60) h[m] = (h[m] or 0) + 1 end local out = {} for m in pairs(h) do table.insert(out, m) end table.sort(out) for i, m in ipairs(out) do out[i] = 'minute ' .. m .. ': ' .. h[m] end return out" 1 flat:
EVAL "local h = {} for i = 1, 10000 do local m = math.floor(redis.call('TTL', KEYS[1] .. i) / 60) h[m] = (h[m] or 0) + 1 end local out = {} for m in pairs(h) do table.insert(out, m) end table.sort(out) for i, m in ipairs(out) do out[i] = 'minute ' .. m .. ': ' .. h[m] end return out" 1 jit:
SET merchant:m-404 "<missing>" EX 60
GET merchant:m-404
TTL merchant:m-404
GET merchant:m-405
""")

# ------------------------------------------------------------------ part 4 (the video "cache-stampede" sits here)
S3 = """When a busy key expires, each request that misses before the reload ends goes to the database. In `StampedeDemo`, 100 requests that missed together made 100 database calls. This is a cache stampede, or thundering herd.

Take the busiest shop on a sale day, read 100 times a second by each copy of the app. Its TTL ends, and the reload takes 200 ms. No request knows about the others, so each one runs the same query. With a pool of 20 connections, 80 queries wait, and each other query of the app waits behind them.

Inside one running program, the fix is single-flight: the first miss loads, and the others wait for its result. In Java, a `ConcurrentHashMap<String, CompletableFuture<Merchant>>` does it:

1. Each thread that misses makes an empty future and calls `putIfAbsent` with it.
2. The first thread to succeed is the leader, and it queries the database.
3. The others find the future of the leader, and `join()` it.
4. The leader completes the future, and removes the entry in `finally`.

On the test Mac, single-flight took 100 database calls down to 1, and the requests finished in 212 to 224 ms, one query time.

Single-flight reaches only the threads of one program. With 4 pods, it made 4 calls, so 20 copies make 20. The copies need a shared sign, and Redis is that sign.

The copy that wins `SET lock:merchant:m-17 <token> NX PX 2000` loads the row. `NX` means only if the key is not there, and `PX 2000` deletes it after 2,000 ms. The others check the cache every 10 ms for up to a second. In the demo, that made 1 call across 4 pods, in 232 to 240 ms.

This lock only saves work. If it fails, two copies load the same row, and nothing is wrong. The lesson on leases, locks and fencing tokens covers locks that must never fail.

Next action: run the demo, and predict the database calls of each line."""


def fig3(wide):
    return sequence(
        "Sequence with four parties. Pod 1 sends SET lock NX PX 2000 to Redis and gets OK. Pod 2 sends the same and gets nil. "
        "Pod 1 sends SELECT to the database and gets the row, then sends SET of the row to Redis. Pod 2 polls GET every "
        "10 ms and gets the row, with no database call.",
        [(("Pod 1", "Pod 1"), "sky"), (("Pod 2", "Pod 2"), "sky"), (("Redis", "Redis"), "lilac"), (("Database", "DB"), "butter")],
        [("call", 0, 2, ("SET lock NX PX 2000", "SET lock NX")),
         ("reply", 2, 0, ("OK: you load", "OK")),
         ("call", 1, 2, ("SET lock NX PX 2000", "SET lock NX")),
         ("reply", 2, 1, ("nil: wait", "nil")),
         ("call", 0, 3, ("SELECT the row", "SELECT")),
         ("reply", 3, 0, ("the row", "row")),
         ("call", 0, 2, ("SET the row EX 3600", "SET row")),
         ("call", 1, 2, ("GET every 10 ms", "GET")),
         ("reply*", 2, 1, ("the row, no database call", "row"))], wide=wide)


FIG3 = figure(
    "One pod loads, the others wait for Redis",
    "Two of the four pods of `StampedeDemo` with the Redis lock, from the top to the bottom.",
    fig3(True), fig3(False),
    "On the test Mac, the lock made 1 database call for 100 requests in 4 pods. Single-flight alone made 4.")

# ------------------------------------------------------------------ part 5
S4 = """Refresh a busy key a little before it expires, and let each reader decide alone, at random. The rule is XFetch, from a paper by Vattani, Chierichetti and Lowenstein in VLDB 2015.

Size the problem first. Take a key that is read 10 times a second and takes 3 seconds to recompute. When it expires, it gets about 30 recomputations: one for each read before the first ends. A fixed window, such as "reload in the last 10 seconds", has a stampede of its own.

Next to the value, store `delta`, the time of the last recompute, and the expiry. On each read, recompute early if this is true:

```text
now - delta * beta * ln(rand()) >= expiry
```

`rand()` is a random number from 0 to 1, so `-ln(rand())` is a positive random number, usually near 1 and rarely above 4. The reader moves its clock forward by `delta` times that number. Far from the expiry, almost nobody refreshes. Close to it, the odds climb fast, and one reader usually refreshes while the others read the old value. `beta`, 1 by default, scales how early.

The paper proves why the curve has this shape. Take a key rebuilt once a day, with a rebuild of one minute and 10,000 reads a minute. A fixed window must open about 50 minutes early. XFetch starts about ln 10,000 ≈ 9.2 rebuild times early, and expects a stampede of about 2.4.

`XFetchDemo` plays 10 hours of one key on a pretend clock, with no Redis. On the test Mac:

- Plain TTL: 30.8 recomputes per refresh, and 16,790 reads found nothing.
- XFetch with beta 1: 2.7 per refresh, no read found nothing, 9.0 s early on average.
- XFetch with beta 2: 1.6 per refresh, 25.3 s early.

In Redis, keep `delta` in a hash next to the value, and read the time left with `PTTL`. None of these tools makes a cached copy correct. The lesson on keeping a cache honest shows the race.

Next action: run the demo, and predict the plain TTL number first."""

XF = [("plain TTL", 30.8, "30.8", "lilac"), ("XFetch, beta 0.5", 6.8, "6.8", "lilac"),
      ("XFetch, beta 1", 2.7, "2.7", "acc"), ("XFetch, beta 2", 1.6, "1.6", "lilac")]
L4 = ("Bars of recomputes per refresh: plain TTL 30.8, XFetch with beta 0.5 6.8, beta 1 2.7, beta 2 1.6.")
FIG4 = figure(
    "XFetch cut a refresh from 31 recomputes to 3",
    "Recomputes per refresh of one hot key over 10 hours, on a pretend clock.",
    bars(XF, 31, L4, 2), bars(XF, 31, L4, 2, wide=False),
    "`XFetchDemo` on the test Mac, seed 42; Java and Kotlin printed the same numbers. Beta 0.5 is from a copy with the last line changed.")

# ------------------------------------------------------------------ the record
DRILL_J = """V load(String key, Supplier<V> loader) {
    CompletableFuture<V> mine = new CompletableFuture<>();
    CompletableFuture<V> running = flights.putIfAbsent(key, mine);   // exactly one caller gets null
    if (running != null) {
        try { return running.join(); }
        catch (CompletionException e) { throw e.getCause() instanceof RuntimeException r ? r : e; }
    }
    try {
        V value = loader.get();
        mine.complete(value);
        return value;
    } catch (RuntimeException e) {
        mine.completeExceptionally(e);
        throw e;
    } finally {
        flights.remove(key, mine);                                    // the next miss loads again
    }
}
"""
DRILL_K = """fun load(key: String, loader: () -> V): V {
    val mine = CompletableFuture<V>()
    val running = flights.putIfAbsent(key, mine)          // exactly one caller gets null
    if (running != null) {
        try { return running.join() } catch (e: CompletionException) { throw e.cause ?: e }
    }
    try {
        return loader().also { mine.complete(it) }
    } catch (e: Throwable) {
        mine.completeExceptionally(e)
        throw e
    } finally {
        flights.remove(key, mine)                         // the next miss loads again
    }
}
"""

L = {
 "id": "cache-06",
 "format": 2,
 "title": "Caching patterns and stampedes",
 "minutes": 55,
 "goal": "By the end, you can tell five cache patterns apart by who loads and who writes. You can put Redis in front of a slow database with a limit on stale data. You can also stop the expiry of a busy key from sending a hundred queries to the database.",
 "before": [
  {"id": "cache-05", "idea": "A TTL is a deadline stored with the key, and a cleanup round on the one thread deletes expired keys."},
  {"id": "cache-01", "idea": "A cache keeps copies close by, and the hit ratio decides the average time of a read."}
 ],
 "warmup": {
  "q": "A shop's row is in Redis with `EX 3600` and read 100 times a second. Loading it takes 200 ms. The key expires, and 100 requests arrive together. The rule: ask Redis, and on a miss load from the database. How many database queries?",
  "options": ["1: the first request reloads it, and the rest find it in Redis",
              "About 20: one for each 10 ms of the load",
              "100: each request that misses before the reload ends asks the database",
              "0: Redis reloads expired keys by itself"],
  "answer": 2,
  "why": "Nothing tells the other requests that a load is under way. In `StampedeDemo` on the test Mac, 100 requests that missed together made 100 database calls. Redis never loads anything: your code does."
 },
 "sections": [
  {"h": "Ask Redis first: cache-aside", "body": S0, "figure": FIG0,
   "refs": [{"title": "SET: EX, NX and PX (Redis docs)", "url": SETDOC, "kind": "docs"}],
   "try": {"title": "Time a miss and three hits", "minutes": 3,
    "steps": ["From the `labs` folder, start Redis: `docker compose -f env/redis.yml up -d --wait`.",
              "Run `CacheAsideDemo` or `CacheAsideDemoKt` with the command shown. Predict the four times.",
              "Run it again. The demo deletes the key first, so what do you expect?"],
    "code": demo("CacheAsideDemo"),
    "expect": "On the test Mac:\n\n```text\nread 1: m-17|Fietsen Utrecht|NL|5940    132.57 ms  (database calls so far: 1)\nread 2: m-17|Fietsen Utrecht|NL|5940      0.67 ms  (database calls so far: 1)\nread 3: m-17|Fietsen Utrecht|NL|5940      0.53 ms  (database calls so far: 1)\nread 4: m-17|Fietsen Utrecht|NL|5940      0.49 ms  (database calls so far: 1)\nTTL merchant:m-17 = 3600 s\n```\n\nThe first hit is often the slowest: the JVM makes code faster after it runs a few times. Each run starts with one miss, because the demo deletes the key. Your times depend on your computer."}},
  {"h": "Five patterns: who loads, who writes", "body": S1, "figure": FIG1,
   "refs": [{"title": "Coherence: caching data sources (read-through, write-through, write-behind, refresh-ahead)", "url": COHERENCE, "kind": "docs"}]},
  {"h": "Spread deadlines, cache the misses", "body": S2, "figure": FIG2,
   "refs": [{"title": "SET: EX (Redis docs)", "url": SETDOC, "kind": "docs"}],
   "try": {"title": "See jitter spread the deadlines", "minutes": 4,
    "steps": [f"Open the prompt: `{CLI}`. Run the first two EVALs: 10,000 flat keys, 10,000 with jitter.",
              "The next two EVALs count, for each family, the keys that expire in each minute. Predict both.",
              "Run the last four lines. Which GET means known missing, and which means not cached?"],
    "code": TRY2,
    "expect": "On the test Mac:\n\n```text\n(integer) 1\n(integer) 1\n1) \"minute 60: 10000\"\n 1) \"minute 54: 879\"\n 2) \"minute 55: 800\"\n 3) \"minute 56: 857\"\n 4) \"minute 57: 850\"\n 5) \"minute 58: 841\"\n 6) \"minute 59: 794\"\n 7) \"minute 60: 831\"\n 8) \"minute 61: 801\"\n 9) \"minute 62: 838\"\n10) \"minute 63: 845\"\n11) \"minute 64: 805\"\n12) \"minute 65: 859\"\nOK\n\"<missing>\"\n(integer) 60\n(nil)\n```\n\nThe marker means known missing: return nothing. `(nil)` means not cached: ask the database. Your jitter counts differ a little."}},
  {"h": "A hundred misses at once: the stampede", "body": S3, "figure": FIG3,
   "refs": [{"title": "SET: NX and PX (Redis docs)", "url": SETDOC, "kind": "docs"},
            {"title": "DELEX: delete if the value matches (Redis docs)", "url": DELEX, "kind": "docs"}],
   "try": {"title": "Count the database calls", "minutes": 4,
    "steps": ["Run `StampedeDemo` or `StampedeDemoKt`. It sends 100 requests at once for a missing key, four times.",
              "Predict the database calls of each line: no protection, single-flight in 1 and 4 pods, and the lock.",
              "Read `redisLock()`. What happens to the waiting pods if the lock holder crashes?"],
    "code": demo("StampedeDemo"),
    "expect": "On the test Mac, one Java run printed:\n\n```text\nno protection, 1 pod                     database calls: 100    225 ms\nsingle-flight, 1 pod                     database calls:   1    224 ms\nsingle-flight, 4 pods                    database calls:   4    224 ms\nRedis lock (SET NX PX), 4 pods           database calls:   1    232 ms\n```\n\nIn four runs, each line took 212 to 240 ms, one query time. The lock costs a little more, because the losers check every 10 ms. The pretend database never slows down under load; a real one does. If the holder crashes, the lock expires after 2,000 ms, and the waiters load the row after about a second."}},
  {"h": "Refresh early, at random: XFetch", "body": S4, "figure": FIG4,
   "refs": [{"title": "Vattani, Chierichetti and Lowenstein, Optimal probabilistic cache stampede prevention (VLDB 2015)", "url": XFETCH, "kind": "read"}],
   "try": {"title": "Count recomputes with XFetch", "minutes": 3,
    "steps": ["Run `XFetchDemo` or `XFetchDemoKt`. It needs no Redis.",
              "Predict the per refresh number of the plain TTL from 10 reads a second and 3 seconds.",
              "Change `beta` on the last line to 0.5, and run it again. Predict the change first."],
    "code": demo("XFetchDemo"),
    "expect": "On the test Mac, Java and Kotlin printed:\n\n```text\nA hot key, 10 hours: ~10 reads/s, 3 s to recompute, TTL 60 s\nplain TTL         per refresh: 30.8 recomputes (max 48)   reads that missed: 16790   recomputes per hour: 1679\nXFetch, beta 1    per refresh:  2.7 recomputes (max 16)   reads that missed:     0   recomputes per hour:  188   started 9.0 s early on average\nXFetch, beta 2    per refresh:  1.6 recomputes (max  8)   reads that missed:     0   recomputes per hour:  164   started 25.3 s early on average\n```\n\nWith beta 0.5, the last line said 6.8 recomputes per refresh (max 34), 288 reads that missed, 403 an hour, and 2.4 s early. A later refresh brings part of the stampede back."}}
 ],
 "analogy": "Use the café notebook of the lesson on keeping a cache honest. The notebook is the database, and a sticky note by the till holds a copy of one line: the cache entry. A clerk reads the note first, and opens the notebook only when the note is gone. A note with a date on it is a TTL.\n\nWhen the note of the busiest shop comes down, ten clerks open the notebook for the same line: the stampede. Single-flight is the first clerk who says: I am on it, wait. Across shops, that sign goes on a shared board. The picture breaks at the board: clerks see each other, and copies of an app see nothing of each other.",
 "in_your_world": "You meet this in front of each slow lookup: product pages, user profiles, feature flags, prices. The stampede shows up at the top of the hour after a deploy, or when a hot key expires on a sale day. Single-flight covers one JVM, and a Redis lock or an early refresh covers the copies.",
 "mistake": "The usual mistake is to write the new row into the cache after a save: `SET merchant:m-17 <new row>`. Two saves can reach Redis in the opposite order from their commits, and the old row stays until the TTL ends. Commit, then delete the key, and let the next read load it.",
 "compare": {
  "title": "Cache-aside with a negative marker, in Java and Kotlin",
  "java": {"title": "MerchantCache.java", "src": """public Merchant get(String id) {
    String cached = redis.get("merchant:" + id);
    if (cached != null) {                                       // a hit: a row or the marker
        return MISSING.equals(cached) ? null : Merchant.decode(cached);
    }
    Merchant m = repository.find(id);                           // a miss: the slow part
    if (m == null) {
        redis.set("merchant:" + id, MISSING, SetParams.setParams().ex(60));
    } else {
        redis.set("merchant:" + id, m.encode(), SetParams.setParams().ex(jitteredTtl(3_600, 0.1, random)));
    }
    return m;
}"""},
  "kotlin": {"title": "MerchantCache.kt", "src": """fun get(id: String): Merchant? {
    redis.get("merchant:$id")?.let { cached ->                  // a hit: a row or the marker
        return if (cached == MISSING) null else Merchant.decode(cached)
    }
    val m: Merchant? = repository.find(id)                      // a miss: the slow part
    if (m == null) {
        redis.set("merchant:$id", MISSING, SetParams.setParams().ex(60))
    } else {
        redis.set("merchant:$id", m.encode(), SetParams.setParams().ex(jitteredTtl(3_600, 0.1, random)))
    }
    return m
}"""},
  "note": "Both send one GET, and on a miss one SET with a TTL that depends on the answer of the database. Kotlin turns the hit into an early return with `?.let`. Its types show the three cases: `String?` is not cached, the marker is a null `Merchant?`, and the rest is a row. Neither version stops a stampede. The lab's solution puts single-flight in front of the database call."
 },
 "worked": {
  "title": "Stop a stampede across copies with a Redis lock",
  "steps": [
   {"say": "Only a miss needs a lock. On a miss, try to be the one copy that loads. `SET ... NX PX 2000` succeeds for exactly one caller, because one thread runs each command to the end.",
    "lang": "java",
    "code": "String v = redis.get(key);\nif (v != null) return v;\nString token = UUID.randomUUID().toString();\nboolean leader = redis.set(\"lock:\" + key, token, SetParams.setParams().nx().px(2_000)) != null;",
    "alt_lang": "kotlin",
    "alt_code": "redis.get(key)?.let { return it }\nval token = UUID.randomUUID().toString()\nval leader = redis.set(\"lock:$key\", token, SetParams.setParams().nx().px(2_000)) != null"},
   {"say": "The leader loads, fills the cache, and releases only its own lock. `DELEX ... IFEQ` deletes the key only if the value is still your token. `COMMAND DOCS DELEX` says that it came in Redis 8.4.0. On the test Mac, `DELEX lock:m-17 IFEQ tok-b` answered 0 for a lock with `tok-a`.",
    "lang": "java",
    "code": "if (leader) {\n    try {\n        String row = loadFromDatabase(key);\n        redis.set(key, row, SetParams.setParams().ex(jitteredTtl(3_600, 0.1, random)));\n        return row;\n    } finally {\n        redis.delex(\"lock:\" + key, CompareCondition.valueEq(token));\n    }\n}",
    "alt_lang": "kotlin",
    "alt_code": "if (leader) {\n    try {\n        return loadFromDatabase(key).also {\n            redis.set(key, it, SetParams.setParams().ex(jitteredTtl(3_600, 0.1, random)))\n        }\n    } finally {\n        redis.delex(\"lock:$key\", CompareCondition.valueEq(token))\n    }\n}"},
   {"say": "The others wait for the cache. Check every 10 ms for up to a second. If the leader is gone, load the row yourself: a second load is wasted work, not a wrong answer.",
    "lang": "java",
    "code": "for (int i = 0; i < 100; i++) {\n    Thread.sleep(10);\n    String row = redis.get(key);\n    if (row != null) return row;\n}\nreturn loadFromDatabase(key);                 // the leader is gone or slow",
    "alt_lang": "kotlin",
    "alt_code": "repeat(100) {\n    Thread.sleep(10)\n    redis.get(key)?.let { return it }\n}\nreturn loadFromDatabase(key)                  // the leader is gone or slow"},
   {"say": "Measure it. In `StampedeDemo`, 4 pods made 4 calls with single-flight and 1 with the lock, at about the same speed. In a real app, use both: single-flight first, so one thread per copy asks for the lock.",
    "lang": "", "code": ""}
  ]
 },
 "lab": {
  "title": "Single-flight, then cache-aside with jitter",
  "minutes": 15,
  "needs": ["Docker"],
  "files": [f"{LAB}/main/kotlin/sfz/cache/l06/SingleFlight.kt", f"{LAB}/main/java/sfz/cache/l06/MerchantCache.java"],
  "run": "./gradlew :redis:test --tests 'sfz.cache.l06.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 15 failed: 6 single-flight, 2 jitter, 7 cache.",
   "In `SingleFlight.kt`, write `load`: claim with `putIfAbsent`, then follow or lead. Run `SingleFlightTest`.",
   "In `MerchantCache.java`, write `jitteredTtl` and `invalidate`. Run `JitteredTtlTest`.",
   "Write `get`: GET, decode a hit, and on a miss go through `flights.load`. Inside, GET again first.",
   "Run all 15 tests. The fake database in the tests sleeps and counts its calls."
  ],
  "hints": [
   "`flights.putIfAbsent(key, mine)` returns null when you claimed the key. In Kotlin: `val running = flights.putIfAbsent(key, mine) ?: return lead(...)`.",
   "`join()` wraps the exception of the leader in a `CompletionException`. Catch it and `throw e.cause ?: e`.",
   "Remove the entry in `finally` with `flights.remove(key, mine)`: the two-argument form removes only your own future.",
   "In Java, `flights.load(id, () -> { ... return m; })` works, because a Kotlin `() -> V` is a `Function0<V>`."
  ],
  "done_when": "All 15 tests in `sfz.cache.l06` pass."
 },
 "drill": {
  "title": "Single-flight from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write `load(key, loader)` for single-flight with a `ConcurrentHashMap<String, CompletableFuture<V>>`. One loader call per key at a time. Followers get the value or the exception of the leader, and the entry goes when the load ends. Then compare. Which line makes sure that only one caller leads?",
  "answer": {"lang": "java", "src": DRILL_J, "alt": {"lang": "kotlin", "src": DRILL_K}}
 },
 "recap": [
  "Cache-aside: GET from Redis, and on a miss load from the database and SET with a TTL. The TTL is how long a wrong answer can live.",
  "The patterns differ in who loads and who writes. Write-behind leaves the cache as the only copy until its queue is written.",
  "On a write, commit, then DEL the key. Two SETs can arrive in the wrong order.",
  "Jitter on each TTL spreads keys that were loaded together. A short negative entry stops lookups for missing ids.",
  "Single-flight stops a stampede inside one program, a Redis lock stops it across copies, and XFetch refreshes early at random."
 ],
 "quiz": [
  {"q": "A cache library uses write-behind with a delay of 5 seconds. The machine of the cache crashes 3 seconds after 40 balance updates. What does the database hold?",
   "options": ["All 40: a cache writes its queue before it stops",
               "None of the 40: the cache held the only copy",
               "The last of the 40",
               "All 40, because write-behind writes both at once"],
   "answer": 1,
   "why": "The Coherence docs say that write-behind makes the cache the system of record until its queue is written. A crash runs no shutdown code, so the 40 updates are gone. Writing both at once is write-through."},
  {"q": "With XFetch and beta 1, the last recompute took 200 ms, and the key expires in 2 s. A reader draws `rand()` = 0.0001, so `-ln(rand())` is about 9.2. What does it do?",
   "options": ["Recomputes: each reader in the last 2 s does",
               "Deletes the key",
               "Keeps the cached value: 0.2 × 9.2 = 1.84 s is short of 2 s",
               "Waits for another reader"],
   "answer": 2,
   "why": "The reader moves its clock forward by 1.84 s, which is still before the expiry. A draw that small comes once in 10,000 reads. XFetch never deletes keys and never makes readers wait."},
  {"q": "A partner sends payments for the same 50 unknown shop ids, each 100 times a second. With a negative entry of 60 seconds, about how many database queries a minute do they cost?",
   "options": ["About 50", "About 300,000", "About 5,000", "0"],
   "answer": 0,
   "why": "Each unknown id misses once and stores the marker for 60 seconds: one query per id per minute. Without the marker, it is 300,000. It is not 0, because the markers expire, and a new shop must show up."},
  {"q": "Each of 20 copies of the app has a correct single-flight. A busy key expires, and each copy gets 100 misses at once. How many database queries?",
   "options": ["2,000", "100", "1", "20"],
   "answer": 3,
   "why": "Single-flight works inside one program. In `StampedeDemo`, 4 pods made 4 calls. To get 1, the copies need a shared sign, such as `SET lock:<key> <token> NX PX` in Redis."},
  {"q": "A restart loaded 50,000 shops in one minute, all with `EX 3600`. An hour later, what extra work lands on Redis in that minute?",
   "options": ["None: a background thread deletes expired keys",
               "The cleanup round deletes 50,000 keys on the main thread, in slices of up to 25 ms",
               "Redis evicts 50,000 other keys",
               "Redis blocks each client until the keys are gone"],
   "answer": 1,
   "why": "Keys with one deadline expire together, and the cleanup round deletes them on the thread that runs commands. Clients get turns between the slices. Jitter spreads both the misses and the deletes.",
   "from": "cache-05"}
 ],
 "terms": [
  {"term": "Cache-aside", "plain": "Your code reads the cache, loads from the database on a miss, and stores the row with a TTL."},
  {"term": "Hit ratio", "plain": "The share of reads that find their key in the cache."},
  {"term": "Jitter", "plain": "A random spread on each TTL, so keys loaded together expire at different times."},
  {"term": "Negative caching", "plain": "Storing a marker for \"not found\" with a short TTL."},
  {"term": "Cache stampede", "plain": "Many requests that miss one key at once, and all load it from the database."},
  {"term": "Single-flight", "plain": "One load per key at a time in a program; the other callers wait for its result."}
 ],
 "explain_back": {
  "prompt": "The database of the fraud check spikes at the top of each hour, after a deploy. Explain the cause, and two fixes.",
  "answer": "The deploy loads the cache in one minute, and each row gets EX 3600, so the rows expire together an hour later. Each read in that minute misses, and busy keys stampede: each request that misses before the reload ends queries the database. Jitter on the TTL spreads the deadlines over 12 minutes. Single-flight in each copy and a Redis lock across copies make one load per key. XFetch can refresh the busiest keys before they expire."
 },
 "deeper": {
  "minutes": 6,
  "body": "XFetch trades a little more work for small stampedes. In `XFetchDemo`, beta 1 recomputed 188 times an hour, and the plain TTL 1,679. XFetch makes more refreshes, each with fewer recomputes, and no read finds nothing.\n\nBeta 0.5 shows the other side. On the test Mac, a copy of the demo with beta 0.5 gave 6.8 recomputes per refresh and 288 reads that found nothing. It started 2.4 s early on average. The paper proves that the exponential rule is optimal: no rule that does not know the read rate does better.\n\nRefresh-ahead in a cache product is the fixed-window form of the same idea. The Coherence docs give the factor 0.5 example: a read in the second half of the expiry starts a reload in the background."
 },
 "sources": [
  {"title": "SET (Redis docs)", "url": SETDOC},
  {"title": "DELEX (Redis docs)", "url": DELEX},
  {"title": "Coherence: caching data sources", "url": COHERENCE},
  {"title": "Optimal probabilistic cache stampede prevention (VLDB 2015)", "url": XFETCH}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/cache06_stage.py), added by another agent
from cache06_stage import STAGE
L["stage"] = STAGE

out = ROOT / "content/lessons/cache-06.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
