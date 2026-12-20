"""Lesson cache-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/cache01.py

The running example: the fraud check of the card payments, which looks up the details of a shop (`merchants`) for each
tap. Each number and each output comes from a run on the test Mac (Apple M2 Max, Docker engine 29.5.3, Redis 8.10.3,
JDK of the labs) or from a source that the text names. The hit-ratio example uses round numbers that the text names as
the inputs of the example. The runs are listed in brief/retrofit/cache-01.md. The cache track is a pairs track: each
Java sample has its Kotlin twin.
"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import bars, figure

read = lambda p: (ROOT / p).read_text()
DC = "docker compose -f env/redis.yml"


def demo(name):
    """A Try-it program of the lab, Java first, with its Kotlin twin."""
    j = f"labs/redis/src/demo/java/sfz/cache/l01/demo/{name}.java"
    k = f"labs/redis/src/demo/kotlin/sfz/cache/l01/demo/{name}.kt"
    return {"lang": "java", "title": f"{name}.java", "src": read(j), "file": j,
            "run": f"./gradlew :redis:demo -Pmain=sfz.cache.l01.demo.{name}",
            "alt": {"lang": "kotlin", "title": f"{name}.kt", "src": read(k), "file": k,
                    "run": f"./gradlew :redis:demo -Pmain=sfz.cache.l01.demo.{name}Kt"}}


# ------------------------------------------------------------------ part 1
S0 = """Data sits on a ladder of stores. Each rung down is bigger, cheaper per byte and slower, so a copy one rung up saves the trip down.

Start with one card payment. The fraud check needs the details of the shop: its name, its country and its kind of trade. The shops live in the table `merchants`, in a database on another computer. Each tap asks for one shop.

The `LatencyDemo` of the box measures the rungs that a JVM can reach. It follows a random chain through an array, so each read waits for the one before it. On the test Mac, an Apple M2 Max, three runs gave:

- A 16 KB array, which fits in the L1 cache of a core: 1.8 to 2.0 ns for each read.
- A 4 MB array, in the bigger CPU caches: 6.2 to 7.4 ns.
- A 256 MB array, in RAM only: 114 to 126 ns.
- A 4 KB read of a file that the operating system keeps in its page cache: 0.7 to 0.8 µs.
- One byte to another program on the same Mac and back, over TCP: 22 to 27 µs.

A small C program added the disk. It read 8 KB blocks from a 2 GB file with the file cache turned off (`F_NOCACHE`), at 91 µs for each read. That rung is about 750 RAM reads.

The code is the same on each rung; only the distance to the bytes changes. That gap is why caches exist. A **cache** is a smaller, faster store that keeps copies of some data from a bigger, slower one. A read that finds its copy there is a hit. A read that does not is a miss: it pays for the slow rung, and usually leaves a copy for the next read.

Why not copy everything up a rung? The fast rungs are small, and the data changes. The database can hold far more than the RAM of the service. So a cache holds only part of the data.

Next action: run `LatencyDemo`, and predict the ratio between the 256 MB line and the 16 KB line."""

LADDER = [(1.9, "L1 cache, 16 KB", "1.9 ns"), (6.8, "CPU caches, 4 MB", "6.8 ns"), (122, "RAM, 256 MB", "122 ns"),
          (780, "Page cache, 4 KB read", "0.8 µs"), (24000, "Loopback round trip", "24 µs"), (91000, "SSD, 8 KB read", "91 µs")]
LROWS = [(n, round(math.log10(v) + 1, 2), t, "sky") for v, n, t in LADDER]
FIG0 = figure(
    "An SSD read costs about 750 RAM reads",
    "The time of one read on each rung, on a log scale: each step of the bars is ten times slower. Means of three runs.",
    bars(LROWS, 6, "Bars on a log scale: L1 cache 1.9 ns, CPU caches 6.8 ns, RAM 122 ns, page cache 0.8 µs, loopback round trip 24 µs, SSD 91 µs.", 5),
    bars(LROWS, 6, "Bars on a log scale: L1 1.9 ns, CPU caches 6.8 ns, RAM 122 ns, page cache 0.8 µs, loopback 24 µs, SSD 91 µs.", 5, wide=False),
    "`LatencyDemo` on the test Mac (Apple M2 Max). The SSD line is a C program that read with `F_NOCACHE`. Your numbers depend on your computer.")

EXPECT0 = """One run of the Kotlin version on the test Mac:

```text
pointer chase, 16 KB array (fits in the L1 cache):      1.8 ns per load
pointer chase, 4 MB array (an L2 or L3 cache):          6.9 ns per load
pointer chase, 256 MB array (main memory):            125.6 ns per load
4 KB read from a file the OS has cached:                0.8 us per read
1-byte round trip over loopback TCP:                   22.6 us per round trip
```

The 256 MB line is about 60 times slower than the 16 KB line, with the same loop. The round trip never leaves the Mac, and it still costs about 180 reads from RAM. Your numbers depend on your CPU and memory; the ratios stay in the same range."""

# ------------------------------------------------------------------ part 2
S1 = """A few keys get most of the requests. So a cache that holds a small part of the keys answers a large part of the reads.

Suppose that each shop is equally popular. Then a cache with 10% of the shops answers 10% of the lookups, a poor deal. Real traffic is not like that. A supermarket chain turns up in thousands of payments a minute, and a bicycle repair shop two times a day.

Two habits of real traffic make caches pay:

- Locality. Programs come back to data that they used recently, and read the data next to it. A declined card is often tried again within seconds. A CPU cache loads 64 bytes at a time, and PostgreSQL reads a page of 8 kB.
- Skew. A few keys get most of the requests. A key is the name that you look an item up by, here the id of a shop.

A common model of skew is the Zipf distribution. Rank the keys by popularity, 1 for the most popular. The key of rank k gets a share in proportion to 1/k^α. With α = 0, each key is equally popular; a bigger α means more skew. With α = 1, the top key gets two times the traffic of the second, and ten times that of the tenth.

`SkewDemo` works out the shares for a million shops:

| α | top 0.1% of keys | top 1% | top 10% |
|---|---|---|---|
| 0.6 | 6.0% of requests | 15.6% | 39.6% |
| 0.8 | 20.7% | 36.2% | 60.9% |
| 1.0 | 52.0% | 68.0% | 84.0% |
| 1.2 | 82.2% | 91.0% | 96.5% |

Real caches look like this. Engineers at Twitter traced 153 cache clusters for a week, about 700 billion requests. In 80% of the workloads, popularity fitted a Zipf line well, and most α values fell between 1 and 2.5. The median α was near 1.4 for workloads that mostly read, and near 0.9 for workloads that mostly write.

Skew has a long tail too. In a million requests at α = 1, the demo touched 217,407 different shops, and 69% of them came once only. A cache cannot help a key that never comes back.

Next action: run `SkewDemo`, and predict the share of the top 1% at α = 1.0."""

SKEW = [("Top 0.1% of keys", 52.0, "52.0%", "sky"), ("Top 1% of keys", 68.0, "68.0%", "sky"),
        ("Top 10% of keys", 84.0, "84.0%", "sky")]
FIG1 = figure(
    "At α = 1, the top 1% of keys get 68% of requests",
    "The share of all requests that go to the most popular keys, for a million keys with Zipf popularity at α = 1.",
    bars(SKEW, 100, "Bars: the top 0.1% of a million keys get 52.0% of requests, the top 1% get 68.0%, the top 10% get 84.0%.", 1),
    bars(SKEW, 100, "Bars: top 0.1% of keys 52.0%, top 1% 68.0%, top 10% 84.0% of requests.", 1, wide=False),
    "Worked out by `SkewDemo`, the same in each run. With no skew, the top 1% of keys get 1% of requests.")

EXPECT1 = """The output on the test Mac:

```text
alpha  top 0.1%  top 1%  top 10%   distinct keys in 1M requests  seen once
  0.6      6.0%   15.6%    39.6%                        515,714        60%
  0.8     20.7%   36.2%    60.9%                        391,415        64%
  1.0     52.0%   68.0%    84.0%                        217,407        69%
  1.2     82.2%   91.0%    96.5%                         79,708        71%
```

At α = 1.2, a million requests touched only 79,708 keys, because more traffic piles onto the top keys. The share of keys seen once stays between 60% and 71% for each α. Java and Kotlin print the same numbers, because both draw from the same seeded `java.util.Random`."""

# ------------------------------------------------------------------ part 3 (the video "hit-ratio" sits here)
S2 = """Count the misses: the database behind a cache feels only them. From 90% to 99% hits looks like nine points, and it is ten times fewer misses.

The share of requests that a cache answers is its **hit ratio**, h: the hits divided by all requests. The miss ratio is 1 − h. Two formulas give its value:

- the mean time of a lookup = h × (time of a hit) + (1 − h) × (time of a miss)
- the queries that reach the database each second = (1 − h) × the lookups each second

Here the cache is Redis, a program that keeps data in memory and hands it out over the network. Take round numbers as the inputs of the example: a lookup takes 0.5 ms from Redis and 10 ms from a busy database. At the busiest hour, the service makes 100,000 lookups a second.

| Hit ratio | Mean time of a lookup | Database queries a second |
|---|---|---|
| 90% | 0.9 × 0.5 + 0.1 × 10 = 1.45 ms | 10,000 |
| 99% | 0.595 ms | 1,000 |
| 99.9% | 0.5095 ms | 100 |

From 90% to 99%, the database gets a tenth of the queries, and the mean lookup gets more than two times faster. From 99% to 99.9%, the mean hardly moves, because it is close to the 0.5 ms of Redis. The database load falls ten times again. "98% hits" and "2% misses" describe the same cache, and only the second says what the database sees.

Big systems build for the misses. Meta says that its cache TAO serves more than one quadrillion queries a day. Uber wrote that one workload of 6 million requests a second needed about 60,000 CPU cores without its cache. With about 99.9% hits, it needed about 3,000 Redis cores.

A request with many lookups feels the misses more. Say one payment makes 30 lookups of different keys, each with 99% hits. All 30 hit with a probability of 0.99^30, about 74%. So about one payment in four waits for at least one slow read: the tail of the lesson "Latency, percentiles and the tail".

Next action: work out the box by hand, then check it with `jshell`."""

DBQ = [("90% hits", 10000, "10,000", "sky"), ("99% hits", 1000, "1,000", "sky"), ("99.9% hits", 100, "100", "sky")]
FIG2 = figure(
    "From 90% to 99% hits, the database does a tenth",
    "Database queries a second behind a cache, for 100,000 lookups a second, at three hit ratios.",
    bars(DBQ, 10000, "Bars: at 90% hits the database gets 10,000 queries a second, at 99% 1,000, at 99.9% 100.", 1),
    bars(DBQ, 10000, "Bars: 90% hits 10,000 queries a second, 99% 1,000, 99.9% 100.", 1, wide=False),
    "Worked out from (1 − h) × 100,000, the round numbers of the example. The database never sees a hit.")

EXPECT2 = """At 95%: 0.95 × 0.3 + 0.05 × 120 = 6.3 ms on average, and 100 calls to the issuer a second. At 99%: 0.297 + 1.2 = 1.5 ms, and 20 calls a second. Four points of hit ratio cut the mean about four times and the calls five times.

With 20 lookups at 99%, 1 − 0.99^20 is about 18%. Almost one payment in five waits the full 120 ms, so the slowest payments come from the misses, and the mean looks fine."""

TRY2 = {"lang": "text", "title": "jshell", "src": """jshell> 0.95 * 0.3 + 0.05 * 120
jshell> 0.99 * 0.3 + 0.01 * 120
jshell> 1 - Math.pow(0.99, 20)
"""}

# ------------------------------------------------------------------ part 4
S3 = """Replay one stream of requests through caches of several sizes, and plot the miss ratio against the size. That plot, the miss-ratio curve, says what each extra slot buys.

The working set is each different key that a program touches in a window of time. A cache that holds all of it misses only on the first request of each key. Skewed traffic has no clean edge to its working set: a small popular group and a long tail.

A full cache needs a rule for what to throw out. The classic rule is LRU, least recently used: evict the key that has gone longest without a request. LRU bets that a key used recently comes back soon.

`MissRatioDemo` replays a million Zipf requests over 100,000 keys through LRU caches of four sizes. It does not count the first 200,000 requests, which fill the cache:

| α | 100 keys | 1,000 keys | 10,000 keys | 50,000 keys |
|---|---|---|---|---|
| 0.8 | 93.2% | 79.5% | 53.1% | 19.6% |
| 1.0 | 70.9% | 49.3% | 26.1% | 8.4% |
| 1.2 | 39.3% | 20.4% | 8.2% | 3.6% |

Read the row α = 1. A cache for 1% of the keys misses about half the requests. Ten times the memory only halves the misses again, and fifty times leaves 8.4%. At α = 1.2, 10,000 slots do what 50,000 slots do at α = 1. So the right size depends on the miss ratio that you need, and the skew decides its cost.

Curves can also have cliffs. A nightly job reads 1,001 keys in a loop through a cache of 1,000 keys. Each request misses, because LRU evicted that key just before, to make room. One more slot, and no request misses.

A bigger LRU cache always holds each key that a smaller one holds, so its miss ratio is never higher. The lab checks that, and checks your curve against Che's approximation, a formula for LRU on this kind of traffic.

Next action: run `MissRatioDemo`, and predict the miss ratio at α = 1.0 with 1,000 keys."""

MRC = [("100 keys", 70.9, "70.9%", "sky"), ("1,000 keys", 49.3, "49.3%", "sky"),
       ("10,000 keys", 26.1, "26.1%", "sky"), ("50,000 keys", 8.4, "8.4%", "sky")]
FIG3 = figure(
    "Ten times the slots only halves the misses",
    "The miss ratio of an LRU cache for four sizes: a million Zipf requests over 100,000 keys at α = 1.",
    bars(MRC, 100, "Bars: an LRU cache of 100 keys misses 70.9% of requests, 1,000 keys 49.3%, 10,000 keys 26.1%, 50,000 keys 8.4%.", 2),
    bars(MRC, 100, "Bars: 100 keys 70.9% misses, 1,000 keys 49.3%, 10,000 keys 26.1%, 50,000 keys 8.4%.", 2, wide=False),
    "`MissRatioDemo`, the same in each run. Che's approximation gives 71.0%, 49.4%, 26.3% and 8.2% for the same sizes.")

EXPECT3 = """The table of the part is the output of this demo, and Java and Kotlin print the same numbers. The loop lines say:

```text
loop over 1,001 keys: cache of 1,000 misses 100%, cache of 1,001 misses 0%
loop over 2,000 keys: cache of 1,000 misses 100%, cache of 2,000 misses 0%
```

Neither loop is better: once the loop is longer than the cache, LRU gets no hit at all. A cache that kept any fixed 1,000 of the 2,000 keys hits half the time on that loop. The lesson "Expiry, eviction and memory" shows eviction rules that survive this loop."""

# ------------------------------------------------------------------ part 5
S4 = """A cache is a copy, and a copy can be lost or wrong. The official shop details live in one place, and each cache layer holds copies of them.

Follow one card payment, and count the caches on its way:

| Layer | What it holds | A hit saves | Read more in |
|---|---|---|---|
| CPU caches | pieces of 64 bytes of RAM | a trip to RAM | this lesson |
| A cache in the service (a map, Caffeine) | objects in the memory of the service | a round trip | "Expiry, eviction and memory" |
| A shared cache (Redis) | values by key, for each copy of the service | a database query | this track |
| `shared_buffers` of PostgreSQL | pages of 8 kB of tables and indexes | a read from the page cache | "The buffer pool" |
| The page cache | pieces of files | a disk read | "The page cache, writeback and fsync" |

The table `merchants` is the system of record: the store with the official version of each fact. A cached shop is derived data, worked out from the record, as in the lesson "What a data system is". When the row changes, nobody tells the copy. Three rules follow, and this track comes back to each one.

- You can lose a cache. An empty Redis loses no data, but each read misses until it fills, and the database takes the full read load. The box empties Redis and counts the misses.
- A cache can be wrong. A time to live (TTL) limits how long a copy stays wrong. Invalidation, which drops a copy when the record changes, makes that time shorter.
- Never keep the only copy in a cache. A note in Redis that a payment went through is the record, not a cache entry. It needs the settings for data that must not be lost.

Redis counts its hits and misses for you, as `keyspace_hits` and `keyspace_misses` in `INFO stats`. On the test Mac, both counters started again from 0 after a restart. The key stayed, because Redis 8.10.3 saves a snapshot when it stops.

Next action: run the box, and predict the two counters after `FLUSHALL`."""

TRY4 = {"lang": "bash", "title": "in the labs folder", "src": f"""{DC} up -d --wait
{DC} exec redis redis-cli SET shop:42 "Corner Cafe,NL,5814"
{DC} exec redis redis-cli GET shop:42
{DC} exec redis redis-cli GET shop:42
{DC} exec redis redis-cli GET shop:7
{DC} exec redis redis-cli INFO stats | grep keyspace

# the cache is empty now; the record is still in the database
{DC} exec redis redis-cli FLUSHALL
{DC} exec redis redis-cli GET shop:42
{DC} exec redis redis-cli INFO stats | grep keyspace
{DC} down -v
"""}

EXPECT4 = """On the test Mac, with Redis 8.10.3, the counters after the first block:

```text
keyspace_hits:2
keyspace_misses:1
```

`GET shop:7` printed an empty line, `(nil)` in a terminal. After `FLUSHALL`, the same `GET shop:42` printed an empty line too, and the counters said `keyspace_hits:2` and `keyspace_misses:2`. The service now has to read the shop from `merchants`, and so does each other read until the cache fills again."""

# ------------------------------------------------------------------ the record
L = {
 "id": "cache-01",
 "format": 2,
 "title": "Why caches work: latency, locality and hit ratios",
 "minutes": 60,
 "goal": "By the end, you can say why a small copy close by answers most reads. You can work out what a hit ratio means for the database behind it. You can also measure how big a cache must be.",
 "before": [
  {"id": "store-03", "idea": "A buffer pool keeps pages of the files in memory, so that the next read of a page needs no disk."},
  {"id": "found-01", "idea": "A system of record holds the official version of each fact; derived data is worked out from it and can be rebuilt."},
  {"id": "found-02", "idea": "A mean hides the slow requests; the tail percentiles show them."}
 ],
 "warmup": {
  "q": "A cache answers 99 of each 100 shop lookups. A change makes it 999 of each 1,000. What happens to the database behind it?",
  "options": ["It gets about 1% fewer queries", "It gets a tenth of the queries", "It gets the same queries, faster",
              "Nothing: past 99%, a cache is as good as it gets"],
  "answer": 1,
  "why": "The database sees only the misses, and they fall from 1 in 100 to 1 in 1,000: a tenth of the queries. The mean lookup moves much less, because it is already close to the time of a hit. The third part works this out."
 },
 "sections": [
  {"h": "The ladder: from a CPU cache to an SSD", "body": S0, "figure": FIG0,
   "refs": [{"title": "Colin Scott: Latency numbers every programmer should know", "url": "https://colin-scott.github.io/personal_website/research/interactive_latency.html", "kind": "read"}],
   "try": {"title": "Measure the ladder on your computer", "minutes": 3,
    "steps": ["From the `labs` folder, run `LatencyDemo` with the command under the code. It needs no Docker.",
              "Before it prints, predict how many times slower the 256 MB line is than the 16 KB line.",
              "Compare the round trip with the RAM line: how many RAM reads fit in one round trip?"],
    "code": demo("LatencyDemo"), "expect": EXPECT0}},
  {"h": "A few keys get most of the requests", "body": S1, "figure": FIG1,
   "refs": [{"title": "Yang et al., A large scale analysis of hundreds of in-memory cache clusters at Twitter (OSDI 2020)", "url": "https://www.usenix.org/system/files/osdi20-yang.pdf", "kind": "read"}],
   "try": {"title": "Change α and watch the top keys", "minutes": 3,
    "steps": ["Run `SkewDemo` from the `labs` folder.",
              "Before it prints, predict the share of the top 1% at α = 1.0.",
              "Read the last column, the keys seen once. Does it move much with α?"],
    "code": demo("SkewDemo"), "expect": EXPECT1}},
  {"h": "Count the misses, not the hits", "body": S2, "figure": FIG2,
   "refs": [{"title": "Meta Engineering: Cache made consistent", "url": "https://engineering.fb.com/2022/06/08/core-infra/cache-made-consistent/", "kind": "read"},
            {"title": "Uber: How Uber serves over 40 million reads per second using an integrated cache", "url": "https://www.uber.com/blog/how-uber-serves-over-40-million-reads-per-second-using-an-integrated-cache/", "kind": "read"}],
   "try": {"title": "Price a cache for card lookups", "minutes": 4,
    "steps": ["The service also looks up the bank of each card. Redis answers in 0.3 ms; a miss asks the bank over the internet in 120 ms.",
              "Work out the mean time and the calls to the bank a second, at 95% and at 99% hits, for 2,000 lookups a second.",
              "One payment makes 20 lookups at 99% hits. What share of payments meets at least one miss?",
              "Check the three numbers in `jshell`."],
    "code": TRY2, "expect": EXPECT2}},
  {"h": "Size a cache with a miss-ratio curve", "body": S3, "figure": FIG3,
   "refs": [{"title": "Caffeine wiki: Efficiency", "url": "https://github.com/ben-manes/caffeine/wiki/Efficiency", "kind": "read"}],
   "try": {"title": "Draw the curve, then find the cliff", "minutes": 4,
    "steps": ["Run `MissRatioDemo` from the `labs` folder.",
              "Before it prints, predict the miss ratio at α = 1.0 with 1,000 keys.",
              "Before the loop lines, predict: is a loop of 2,000 keys worse for LRU than a loop of 1,001?"],
    "code": demo("MissRatioDemo"), "expect": EXPECT3}},
  {"h": "A copy can be lost or wrong", "body": S4,
   "no_figure": "The layers are a table: five rows, each with what it holds and what a hit saves. A drawing of the same stack adds no relation that the table does not show.",
   "refs": [{"title": "Redis: INFO", "url": "https://redis.io/docs/latest/commands/info/", "kind": "docs"},
            {"title": "Designing Data-Intensive Applications, 2nd edition", "url": "https://dataintensive.net/", "kind": "read"}],
   "try": {"title": "Count hits, then empty the cache", "minutes": 4,
    "steps": ["From the `labs` folder, start Redis and run the first block.",
              "Read the two counters.",
              "Predict the counters after `FLUSHALL` and one more `GET`. Then run the rest."],
    "code": TRY4, "expect": EXPECT4}}
 ],
 "analogy": "Picture the café notebook of the lesson \"What a data system is\". It stays in the back office, and it holds the official details of each shop. By the till, a sticky note holds the name and country of the shop that pays most often. A cashier who finds the shop on a note reads it at once: a hit. A cashier who does not walks to the back office and opens the notebook: a miss. On the way back, the cashier writes a new note.\n\nThe picture breaks at the size. The till has room for a few notes, and a real cache holds millions. The notes also go stale: when the owner changes the notebook, nobody updates the note.",
 "in_your_world": "Find the cache of one service that you run, and read its misses a second, not only its hit ratio. In Redis, read `keyspace_misses` in `INFO stats` two times, a minute apart. Then work out the database queries that one empty cache sends, and ask if the database can take them.",
 "mistake": "The usual mistake is to read 98% hits as \"nearly perfect\". But 98% hits is 2% misses, and 2% of 20,000 lookups a second is 400 database queries a second. At 99.5% hits it is 100. Report misses a second next to the hit ratio.",
 "compare": {
  "title": "An LRU map from LinkedHashMap, in Java and Kotlin",
  "java": {"title": "LruMap.java", "src": """// an LRU map: access order plus a size check after each put
public class LruMap<K, V> extends LinkedHashMap<K, V> {
    private final int capacity;

    public LruMap(int capacity) {
        super(16, 0.75f, true);              // true: iterate from least to most recently used
        this.capacity = capacity;
    }

    @Override
    protected boolean removeEldestEntry(Map.Entry<K, V> eldest) {
        return size() > capacity;            // called after each put: drop the LRU entry if over
    }
}

LruMap<String, MerchantProfile> profiles = new LruMap<>(10_000);"""},
  "kotlin": {"title": "LruMap.kt", "src": """// an LRU map: access order plus a size check after each put
class LruMap<K, V>(private val capacity: Int) : LinkedHashMap<K, V>(16, 0.75f, true) {
    override fun removeEldestEntry(eldest: MutableMap.MutableEntry<K, V>): Boolean =
        size > capacity                      // called after each put: drop the LRU entry if over
}

val profiles = LruMap<String, MerchantProfile>(10_000)"""},
  "note": "Both use `LinkedHashMap` of the Java standard library. The third argument, `true`, keeps the keys in the order of use. `removeEldestEntry` runs after each `put`. Neither map is safe for several threads: each `get` moves an entry in one shared list. Real services use a library such as Caffeine; this map is for tests and small tools."
 },
 "worked": {
  "title": "Size the shop cache from its miss-ratio curve",
  "steps": [
   {"say": "The fraud check makes 20,000 shop lookups a second, and the shop database is comfortable at 2,000 queries a second. So the cache can miss at most 10% of lookups. There are 100,000 shops."},
   {"say": "Before you have real traffic, model it as Zipf over 100,000 keys at α = 1, and measure the curve with the lab code. The first 200,000 requests warm the cache and do not count.",
    "lang": "java",
    "code": "int[] trace = new ZipfGenerator(100_000, 1.0, 7).trace(1_000_000);\nList<CurvePoint> curve = MissRatioCurve.measure(trace, List.of(1_000, 5_000, 10_000, 20_000, 50_000), 200_000);\ncurve.forEach(p -> System.out.printf(\"%d keys: miss ratio %.3f%n\", p.getSize(), p.getMissRatio()));\nSystem.out.println(MissRatioCurve.smallestSizeFor(curve, 0.10));",
    "alt_lang": "kotlin",
    "alt_code": "val trace = ZipfGenerator(100_000, 1.0, 7).trace(1_000_000)\nval curve = MissRatioCurve.measure(trace, listOf(1_000, 5_000, 10_000, 20_000, 50_000), warmup = 200_000)\ncurve.forEach { println(\"${it.size} keys: miss ratio %.3f\".format(it.missRatio)) }\nprintln(MissRatioCurve.smallestSizeFor(curve, 0.10))"},
   {"say": "On the test Mac it printed 0.493, 0.334, 0.261, 0.187 and 0.084, then 50000. So the cache needs half of all shops. With α = 1.2, the miss ratio at 10,000 keys was 0.082, so the skew moved the answer five times."},
   {"say": "Then price it. 50,000 shops of about 1 KB each are about 50 MB, so here you cache all 100,000. The curve earns its place when the data is big: for 50 million cards, it tells you if 5 GB is enough."}
  ]
 },
 "lab": {
  "title": "Make skewed traffic, build LRU and measure its curve",
  "minutes": 15,
  "needs": [],
  "files": ["labs/redis/src/main/kotlin/sfz/cache/l01/ZipfGenerator.kt", "labs/redis/src/main/java/sfz/cache/l01/LruCache.java",
            "labs/redis/src/main/kotlin/sfz/cache/l01/MissRatioCurve.kt"],
  "run": "./gradlew :redis:test --tests 'sfz.cache.l01.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 16 failed. They need no Docker.",
   "In `ZipfGenerator.kt`, write `buildCdf`, `probability` and `next`. One test expects 13.36% for key 1 of 1,000 keys at α = 1.",
   "In `LruCache.java`, write `access`. The map keeps its keys in order of use, so `get` already moves a key to the newest end.",
   "In `MissRatioCurve.kt`, write `missRatio`, `measure` and `smallestSizeFor`. A test compares your curve with Che's approximation, within 2 points.",
   "Run all tests again until the 16 pass."
  ],
  "hints": [
   "`buildCdf`: keep a running sum and store it after each addition. `probability(1)` is `cdf[0]`; for another rank it is `cdf[rank - 1] - cdf[rank - 2]`.",
   "`access`: `entries.get(key) != null` is the hit test. `containsKey` does not move the key to the newest end.",
   "Evict `entries.keySet().iterator().next()` before you `put`, only when `entries.size() >= capacity`."
  ],
  "done_when": "All 16 tests in `sfz.cache.l01` pass."
 },
 "drill": {
  "title": "Write LRU's access from memory",
  "minutes": 4,
  "prompt": "Close the lab. You have a `LinkedHashMap<K, Boolean> entries` in access order and an `int capacity`. Write `boolean access(K key)`, which returns true on a hit. On a miss, it evicts the least recently used key if the cache is full, inserts the new key and returns false. Why must the hit test use `get` and not `containsKey`?",
  "answer": {"lang": "java",
   "src": "boolean access(K key) {\n    if (entries.get(key) != null) return true;          // get() also makes the key the newest\n    if (entries.size() >= capacity) {\n        K oldest = entries.keySet().iterator().next();  // access order: the first key is the LRU one\n        entries.remove(oldest);\n    }\n    entries.put(key, Boolean.TRUE);                     // a new key starts as the newest\n    return false;\n}",
   "alt": {"lang": "kotlin",
    "src": "fun access(key: K): Boolean {\n    if (entries[key] != null) return true                // get() also makes the key the newest\n    if (entries.size >= capacity) {\n        entries.remove(entries.keys.first())             // access order: the first key is the LRU one\n    }\n    entries[key] = true                                  // a new key starts as the newest\n    return false\n}"}}
 },
 "recap": [
  "Data sits on a ladder. On the test Mac, a read took about 2 ns from L1, 120 ns from RAM and 91 µs from the SSD.",
  "A cache pays because traffic is skewed: at α = 1, the top 1% of a million keys get 68% of the requests.",
  "The database sees (1 − h) × the lookups, so 90% to 99% hits cuts its load ten times. Count the misses.",
  "A request with n lookups sees no miss with a probability of h^n, so requests with many lookups feel the misses.",
  "A miss-ratio curve says what each extra slot buys; on Zipf traffic it falls fast, then flattens.",
  "A cache is a copy: it can be lost or wrong, and it never holds the only copy of a fact."
 ],
 "quiz": [
  {"q": "One card payment makes 50 lookups of different keys, each with 99% hits. About what share of payments meets at least one miss?",
   "options": ["1%", "5%", "About 40%", "99%"],
   "answer": 2,
   "why": "All 50 hit with a probability of 0.99^50, about 0.61. So about 39% of payments wait for a slow read. 1% is the miss ratio of one lookup, not of a payment with fifty."},
  {"q": "A million cards are each looked up equally often. The cache holds 100,000 of them. What hit ratio can it reach?",
   "options": ["About 10%", "About 50%", "About 84%, as with Zipf at α = 1", "Close to 100%, once it is full"],
   "answer": 0,
   "why": "With no skew, each card is equally likely to come next. So 10% of the cards answer 10% of the lookups. The 84% of Zipf at α = 1 needs skew."},
  {"q": "A hit ratio rises from 95% to 99%. What happens to the queries that reach the database?",
   "options": ["They fall by about 4%", "They fall by about half", "They stay the same; only the speed changes", "They fall to a fifth"],
   "answer": 3,
   "why": "The database sees only the misses. They fall from 5% of requests to 1%, so it gets a fifth of the queries."},
  {"q": "A nightly job reads the same 1.2 million keys in the same order, again and again, through an LRU cache of 1 million keys. What hit ratio does it get after the first pass?",
   "options": ["About 83%, the share of keys that fit", "About 0%", "About 50%", "100%"],
   "answer": 1,
   "why": "When a key comes back, 1.2 million other keys came since, and LRU had room for 1 million. So LRU evicted it just before it came back, and each request misses. `MissRatioDemo` showed 100% misses on a loop one key longer than the cache."},
  {"q": "In the lesson \"The buffer pool\", PostgreSQL keeps pages in `shared_buffers`. A Redis cache in front of the shops restarts empty. What happens?",
   "options": ["The shop details are lost until a backup is restored", "Nothing: Redis loads the shops from PostgreSQL",
               "No data is lost, but each lookup misses until the cache fills, so PostgreSQL takes the full read load",
               "PostgreSQL serves the reads from `shared_buffers` with no extra work"],
   "answer": 2,
   "why": "The cache holds derived data, so `merchants` still has everything. The service fills Redis on misses, and Redis never reads PostgreSQL by itself. `shared_buffers` helps PostgreSQL, but each query still costs a parse, a plan and a round trip.",
   "from": "store-03"}
 ],
 "terms": [
  {"term": "Cache", "plain": "A smaller, faster store that keeps copies of some data from a bigger, slower one."},
  {"term": "Hit ratio", "plain": "The hits divided by all requests. The miss ratio is one minus it."},
  {"term": "Locality", "plain": "The habit of programs to reuse data that they used recently, and data next to it."},
  {"term": "Zipf distribution", "plain": "Popularity where the key of rank k gets a share in proportion to 1/k^α. A bigger α means more skew."},
  {"term": "Working set", "plain": "Each different key that a program touches in a window of time."},
  {"term": "Miss-ratio curve", "plain": "The miss ratio of one stream of requests, plotted against the size of the cache."},
  {"term": "LRU", "plain": "Least recently used: when the cache is full, evict the key that has gone longest without a request."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"Our shop cache hits 98% of the time, so doubling its memory is a waste.\" Explain what you check before you agree.",
  "answer": "98% hits is 2% misses, and the misses are what the database and the slow requests feel. At 20,000 lookups a second, 2% is 400 database queries a second; 99.5% gives 100. A payment with 30 lookups at 98% meets at least one miss about 45% of the time. Whether more memory helps is a question for the miss-ratio curve: I replay a day of real lookups through caches of today's size and of two times that size. Skewed traffic gives a curve that flattens, and only the replay says how much. Last, I check the misses themselves: first requests for keys that never come back stay misses at any size."
 },
 "deeper": {
  "minutes": 10,
  "body": "The lab checks your LRU against Che's approximation, which assumes that each request is drawn independently. It uses one number T: the requests that it takes for C different keys to come, where C is the size of the cache. A key with request probability p is in the cache if it came within the last T requests, with probability 1 − e^(−pT). Solve Σ(1 − e^(−p·T)) = C for T, and the hit ratio is Σ p·(1 − e^(−p·T)). For 100,000 keys at α = 1, it gives 49.4% misses at 1,000 slots, and the demo measured 49.3%. It knows nothing of loops or bursts.\n\nYou do not have to replay a trace once for each size. A bigger LRU cache holds each key that a smaller one holds. So for each request, count the different keys used since the last request for the same key: its stack distance. A cache of size C hits the requests whose stack distance is below C, and one pass gives the whole curve.\n\nThe chain in `LatencyDemo` visits the array in a random order on purpose. Walk the same 256 MB array in order, and each read gets far cheaper. The CPU loads 64 bytes at a time and loads the next pieces before the program asks (prefetching). The random chain defeats both, so it shows the cost of going to RAM.\n\nIn a running system, watch misses a second next to the hit ratio. Caffeine counts them when a cache is built with `recordStats()`."
 },
 "sources": [
  {"title": "Yang et al., A large scale analysis of hundreds of in-memory cache clusters at Twitter (OSDI 2020)", "url": "https://www.usenix.org/system/files/osdi20-yang.pdf"},
  {"title": "Meta Engineering: Cache made consistent", "url": "https://engineering.fb.com/2022/06/08/core-infra/cache-made-consistent/"},
  {"title": "Uber: How Uber serves over 40 million reads per second using an integrated cache", "url": "https://www.uber.com/blog/how-uber-serves-over-40-million-reads-per-second-using-an-integrated-cache/"},
  {"title": "Redis: INFO", "url": "https://redis.io/docs/latest/commands/info/"}
 ]
}
out = ROOT / "content/lessons/cache-01.json"
# the stage: the lesson in steps, at the top of the page (brief/gen/cache01_stage.py)
from cache01_stage import STAGE
L["stage"] = STAGE

out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
