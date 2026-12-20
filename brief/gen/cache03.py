"""Lesson cache-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/cache03.py

The running example: the payments app and its keys in Redis (`payment:43`, `merchants:approved`, `flagged:cards`).
Each number and each output in the text comes from a run on the test Mac (Apple M2 Max, Redis 8.10.3 in Docker,
compose project cache-03) or from a source that the text names. The runs are listed in brief/retrofit/cache-03.md.
The cache track is a pairs track: each Java sample has its Kotlin twin.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, compare, figure

read = lambda p: (ROOT / p).read_text()
DOCS = "https://redis.io/docs/latest/"
TYPES = DOCS + "develop/data-types/"
ZSETS = DOCS + "develop/data-types/sorted-sets/"
CONF = "https://raw.githubusercontent.com/redis/redis/8.10/redis.conf"
VALKEY = "https://valkey.io/blog/new-hash-table/"
UNLINK = DOCS + "commands/unlink/"
SCAN = DOCS + "commands/scan/"
CLI = "docker compose -f env/redis.yml exec redis redis-cli"


def cli(title, src):
    """The redis-cli lines of a try box: the learner types them, so they live here and not in the lab."""
    return {"lang": "text", "title": title, "src": src.strip() + "\n"}


# ------------------------------------------------------------------ part 1
S0 = """Choose the type by the operation that your code does most. Redis has five core types, and each one has commands that change a value on the server.

The payments app keeps five kinds of data in Redis:

| Job | Type | Example key | Main commands |
|---|---|---|---|
| A counter of today's approvals | string | `auths:today` | `INCRBY`, `GET` |
| One payment with its fields | hash | `payment:43` | `HSET`, `HGETALL` |
| Settlement batches, first in, first out | list | `settlement:queue` | `RPUSH`, `LPOP` |
| Cards that the fraud team flagged | set | `fraud:flagged` | `SADD`, `SISMEMBER` |
| Shops ranked by approvals | sorted set | `merchants:approved` | `ZINCRBY`, `ZRANGE` |

Why does the type matter? Take the payment. As a JSON string, a status change is a GET, a change in your code, and a SET of the full value. Between the two commands, another client can write, and its change is lost. As a hash, `HSET payment:43 status settled` changes one field in one command. The other fields stay as they are.

The cost of a command matters too, because one thread runs each command. The Redis docs give it in Big-O: N is the number of items in the key. `HGET`, `SADD`, `RPUSH` and `LPOP` are O(1): the work does not grow with the key. `HGETALL` and `SMEMBERS` are O(N). `ZADD` and `ZINCRBY` are O(log N).

Name keys `type:id`, as in `payment:43`. Redis does not care, but `SCAN MATCH payment:*` then finds the full family.

In the box, a GET on the hash failed with `WRONGTYPE Operation against a key holding the wrong kind of value`. Each command works on one type only.

Next action: open redis-cli, and run the box line by line."""


def json_vs_hash(wide):
    def panel(kind):
        def draw(s, x, y):
            s.card(x + 90, y, 140, 34, "your code", "sky")
            sub = "one JSON string" if kind == "json" else "hash, 3 fields"
            s.card(x + 60, y + 112, 200, 46, "payment:43", "lilac", sub=sub)
            if kind == "json":
                s.line(x + 120, y + 108, x + 120, y + 40, "ln-r", True)
                s.text(x + 112, y + 78, "GET all", "cap", "end")
                s.line(x + 200, y + 40, x + 200, y + 108, "ln", True)
                s.text(x + 208, y + 78, "SET all", "cap", "start")
            else:
                s.line(x + 104, y + 40, x + 104, y + 108, "ln", True)
                s.card(x + 116, y + 61, 140, 28, "HSET 1 field", "acc")
        return draw
    label = ("Two panels. With one JSON string, your code sends GET for the full value and then SET for the full value: two "
             "commands, and another client can write between them. With a hash, your code sends one HSET that changes one field.")
    return compare(label, 160, ("One JSON string: two commands", panel("json")), ("A hash: one command", panel("hash")), wide=wide)


FIG0 = figure(
    "A hash changes one field in one command",
    "The same status change on `payment:43`, stored two ways.",
    json_vs_hash(True), json_vs_hash(False),
    "With the JSON string, a write of another client between the GET and the SET is lost.")

TRY0 = cli("at the redis-cli prompt", """
SET card:7:status active
INCRBY auths:today 41
HSET payment:43 status approved amount 1250 currency EUR
HSET payment:43 status settled
HGETALL payment:43
RPUSH settlement:queue batch-1 batch-2 batch-3
LPOP settlement:queue
SADD fraud:flagged card:7 card:9 card:7
SISMEMBER fraud:flagged card:9
ZADD merchants:approved 42 m-17 40 m-03 12 m-88
ZRANGE merchants:approved 0 -1 REV WITHSCORES
GET payment:43
""")

# ------------------------------------------------------------------ part 2 (the video "redis-encodings" sits here)
S1 = """A small hash, set or sorted set is one block of memory, a listpack. Past a limit, Redis rebuilds the key as a hash table, and the key gets about ten times bigger.

A listpack writes the entries one after another, each with its length in front. Redis finds an entry by a read from the start. That walk is O(N), but for 128 short entries it is cheap: the bytes sit side by side, and the CPU reads them fast.

A hash table gives each entry its own piece of memory, joined by pointers of 8 bytes. On the test Mac, the hash `payment:43` with 3 fields took 80 bytes as a listpack and 218 bytes as a hash table.

A big sorted set needs two things: the score of a member, and the order by score. The Redis docs say that it keeps two structures. A hash table maps each member to its score. A skip list keeps the members in score order, so `ZADD` and `ZRANK` are O(log N).

`TYPE` still says `zset`. The layout behind the type is the encoding, and `OBJECT ENCODING` shows it. These were the limits on the test Mac (`CONFIG GET`):

| Type | Small encoding | Limit | Big encoding |
|---|---|---|---|
| hash | listpack | 512 fields, 64 bytes a value | hashtable |
| set of integers | intset | 512 members | hashtable |
| set of strings | listpack | 128 members, 64 bytes | hashtable |
| sorted set | listpack | 128 members, 64 bytes | skiplist |

One limit is enough. In the box, a sorted set with two members became a skip list, because one member had 65 bytes.

The switch goes one way. After `ZREM` took the key back to 128 members, it stayed a skip list. To get the small form back, write the key again from the start.

Next action: run the box, and write the memory before and after the 129th member."""

CURVE = [("64 members", 530, "530 B", "lilac"), ("96 members", 786, "786 B", "lilac"),
         ("128 members", 1072, "1,072 B", "lilac"), ("129 members", 10956, "10,956 B", "lilac"),
         ("192 members", 14892, "14,892 B", "lilac"), ("256 members", 18388, "18,388 B", "lilac")]
L1 = ("Bars of MEMORY USAGE of one sorted set with short members: 64 members 530 bytes, 96 members 786, 128 members 1,072, "
      "129 members 10,956, 192 members 14,892, 256 members 18,388. The jump is at the 129th member.")
FIG1 = figure(
    "The 129th member makes the key ten times bigger",
    "`MEMORY USAGE` of one sorted set as it grows, in bytes. The members are `m-1`, `m-2`, up to the size.",
    bars(CURVE, 19000, L1, 3), bars(CURVE, 19000, L1, 3, wide=False),
    "Measured on the test Mac, Redis 8.10.3. At 129 members, three runs gave 10,720 to 11,096 bytes: the allocator varies.")

TRY1 = cli("at the redis-cli prompt", """
OBJECT ENCODING auths:today
OBJECT ENCODING card:7:status
OBJECT ENCODING payment:43
EVAL "for i = 1, 128 do redis.call('ZADD', KEYS[1], i, 'm-' .. i) end" 1 board
OBJECT ENCODING board
MEMORY USAGE board
ZADD board 129 m-129
OBJECT ENCODING board
MEMORY USAGE board
ZREM board m-129
OBJECT ENCODING board
ZADD small 1 m-1 2 xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
OBJECT ENCODING small
CONFIG GET zset-max-listpack-*
""")

# ------------------------------------------------------------------ part 3
S2 = """Each key costs about 55 bytes before it holds anything useful. On the test Mac, 100,000 tiny keys with the value `done` cost 55 bytes each in Redis 8.10.3. The key name and the value were about 14 of them.

Redis spends the rest on bookkeeping. All keys of a server live in one big hash table, the keyspace. Each key has an entry in it, an object for the value, pointers between them, and a header on each piece of memory.

Two more numbers from the box, three runs each:

- A key with a TTL cost 78 bytes. Redis keeps a second table of the keys that have a deadline.
- The same 100,000 values as fields of 1,000 small hashes cost 9 bytes each. Each hash had 100 fields, so it stayed a listpack.

Why does this matter? A store in memory must fit its data in RAM. 40 million session keys at 55 bytes is about 2.2 GB of bookkeeping alone. Caches mostly hold small values, so the fixed cost per key decides how many fit.

The hash trick has a price. A TTL belongs to the full hash, so you cannot give one field its own deadline with `EXPIRE`. Use it for many small values that live and die together.

Valkey, a fork of Redis, rebuilt its keyspace in release 8.1. Its blog says that the table now has buckets of 64 bytes, one cache line, with up to seven entries each. A lookup reads memory two times in place of four, and a key saves about 20 bytes. Not measured here: the source is the Valkey blog.

Next action: run the script of the box, and compare the first and the last line."""

COST = [("key with a TTL", 78, "78 B", "lilac"), ("plain key", 55, "55 B", "lilac"),
        ("field of a small hash", 9, "9 B", "lilac")]
L2 = ("Bars of the memory for one tiny value in Redis 8.10.3: a key with a TTL 78 bytes, a plain key 55 bytes, a field of a "
      "small hash 9 bytes.")
FIG2 = figure(
    "A tiny key costs 55 bytes, a hash field 9",
    "Bytes of `used_memory` for each of 100,000 values of 4 bytes.",
    bars(COST, 90, L2, 2), bars(COST, 90, L2, 2, wide=False),
    "Measured on the test Mac, three runs of the box, the same result each time. Your numbers can differ by a few bytes.")

TRY2 = {"lang": "bash", "title": "terminal", "src": """# a throwaway Redis 8.10.3, and 100,000 tiny values stored three ways
docker run --rm -d --name sfz-redis-mem -m 256m redis:8.10.3 > /dev/null
sleep 2
cli() { docker exec sfz-redis-mem redis-cli "$@"; }
used() { cli INFO memory | grep '^used_memory:' | tr -dc '0-9'; }
for way in key key-with-ttl hash-field; do
  case $way in
    key)          cmd="'SET', 'idem:' .. i, 'done'" ;;
    key-with-ttl) cmd="'SET', 'idem:' .. i, 'done', 'EX', 3600" ;;
    hash-field)   cmd="'HSET', 'idem:' .. math.floor(i / 100), i % 100, 'done'" ;;
  esac
  cli FLUSHALL > /dev/null
  before=$(used)
  cli EVAL "for i = 1, 100000 do redis.call($cmd) end return 1" 0 > /dev/null
  echo "$way: $(( ($(used) - before) / 100000 )) bytes per value"
done
docker rm -f sfz-redis-mem > /dev/null
"""}

# ------------------------------------------------------------------ part 4
S3 = """A sorted set keeps the ranking sorted on each write, so the top ten is a read of the first ten entries. Three details cause most ranking bugs.

`ZINCRBY merchants:approved 1 m-17` adds one approval, and creates the member if it is new. `ZRANGE merchants:approved 0 9 REV WITHSCORES` gives the top ten, highest first. `ZREVRANK merchants:approved m-17` gives the place of the shop, counted from the top.

The three details:

1. Ranks start at 0. In the box, `m-anna` was third, and `ZREVRANK` answered 2. Add one before a person sees it.
2. Equal scores sort by member, byte by byte. Low to high, `m-anna` comes before `m-bert`. `REV` flips the full order, ties too. The Redis docs give this rule.
3. Scores are doubles. In the box, `ZADD` of 9007199254740993 stored 9007199254740992, and 0.1 plus 0.2 gave `0.30000000000000004`. Store cents as whole numbers below 2^53.

To break a tie by time, fold the time into the score. Go deeper shows how.

In Jedis, a `Tuple` holds a member and its score, and `zrevrankWithScore` returns the rank and the score in one round trip:

```java
List<Tuple> top = redis.zrangeWithScores("merchants:approved", ZRangeParams.zrangeParams(0, 9).rev());
KeyValue<Long, Double> me = redis.zrevrankWithScore("merchants:approved", "m-17");   // null if absent
```

```kotlin
val top: List<Tuple> = redis.zrangeWithScores("merchants:approved", ZRangeParams.zrangeParams(0, 9).rev())
val me: KeyValue<Long, Double>? = redis.zrevrankWithScore("merchants:approved", "m-17")   // null if absent
```

On the test Mac, `zrevrankWithScore` for a shop with no entry returned null. In Kotlin, declare the type with `?`, so that the compiler makes you handle it.

Next action: run the box, and predict the order of the two ZRANGE lines first."""


def rank_rows(wide):
    def panel(rows, accent):
        def draw(s, x, y):
            for i, t in enumerate(rows):
                s.card(x + 50, y + i * 34, 220, 28, t, "acc" if t == accent else "lilac")
        return draw
    asc = ["rank 0: m-dave, 3", "rank 1: m-anna, 5", "rank 2: m-bert, 5", "rank 3: m-cora, 7"]
    rev = ["rank 0: m-cora, 7", "rank 1: m-bert, 5", "rank 2: m-anna, 5", "rank 3: m-dave, 3"]
    label = ("Two panels with the rank, the member and the score. Low to high: m-dave 3, m-anna 5, m-bert 5, m-cora 7. With "
             "REV: m-cora 7, m-bert 5, m-anna 5, m-dave 3. The tie between m-anna and m-bert flips, and m-anna has rank 2.")
    return compare(label, 132, ("ZRANGE, low to high", panel(asc, None)), ("ZRANGE ... REV", panel(rev, rev[2])), wide=wide)


FIG3 = figure(
    "REV flips the tie, and the third place is rank 2",
    "Rank, member and score of `merchants:today` from the box.",
    rank_rows(True), rank_rows(False),
    "Run of the box on the test Mac. `ZREVRANK merchants:today m-anna WITHSCORE` answered 2 and 5.")

TRY3 = cli("at the redis-cli prompt", """
ZADD merchants:today 5 m-anna 5 m-bert 7 m-cora 3 m-dave
ZRANGE merchants:today 0 -1 WITHSCORES
ZRANGE merchants:today 0 -1 REV WITHSCORES
ZREVRANK merchants:today m-anna WITHSCORE
ZINCRBY merchants:today 1 m-anna
ZRANGE merchants:today 0 2 REV WITHSCORES
ZREVRANK merchants:today m-zed
""")

# ------------------------------------------------------------------ part 5
S4 = """An O(N) command on a big key holds the one thread, and each other client waits. Read big keys in pages, delete them with `UNLINK`, and split them before they grow.

Nobody writes a slow `SMEMBERS` on purpose. A set of flagged cards starts with 50 members and, two years later, holds a million. The code that reads it in one call never changed.

The box builds that set. On the test Mac, in three runs:

- `MEMORY USAGE` said 37,277,592 bytes, about 37 MB.
- `SMEMBERS` ran 50 to 62 ms, by the slow log.
- `DEL` ran 42 to 50 ms.
- `UNLINK` of a copy was not in the slow log, so it ran under 10 ms.

During one `SMEMBERS`, a second client sent `PING`. It waited 48 to 56 ms, against 0.3 ms with nothing else to do. A checkout that calls Redis five times per request pays that wait each time it meets the read.

The Redis docs explain `UNLINK`: it removes the key at once, and another thread frees the memory. `DEL` frees the memory on the main thread.

Four habits:

1. Read big collections in pages: `SSCAN`, `HSCAN`, `ZSCAN`, and `SCAN` for the keyspace. Each call returns a batch and a cursor.
2. Delete big keys with `UNLINK`.
3. Split by something natural: one set per day, one hash per shop.
4. Find big keys with `MEMORY USAGE key` and `redis-cli --bigkeys`.

The encodings of part 2 give a second reason: under the limits, the same data takes a fraction of the memory.

Next action: build the big set of the box, and read the slow log."""


def fig4(wide):
    return sequence(
        "Sequence with three parties: the report job sends SMEMBERS flagged:cards to Redis. The one thread of Redis is busy "
        "for about 50 ms. The checkout pod sends PING. Redis sends the 1,000,000 members, and only then PONG, after 51 ms.",
        [(("Report job", "Report"), "sky"), (("Redis", "Redis"), "lilac"), (("Checkout pod", "Checkout"), "sky")],
        [("call", 0, 1, ("SMEMBERS flagged:cards", "SMEMBERS")),
         ("note", 1, ("one thread, busy", "busy"), "butter"),
         ("call", 2, 1, "PING"),
         ("reply", 1, 0, ("1,000,000 members", "1M members")),
         ("reply*", 1, 2, ("PONG after 51 ms", "PONG, 51 ms"))], wide=wide)


FIG4 = figure(
    "A PING waited 51 ms behind one SMEMBERS",
    "Two clients of one Redis, from the top to the bottom.",
    fig4(True), fig4(False),
    "Measured on the test Mac with a script that sent PING 3 ms after SMEMBERS: 47.6, 51.0 and 55.5 ms in three runs.")

TRY4 = cli("at the redis-cli prompt", """
SLOWLOG RESET
EVAL "for i = 1, 1000000 do redis.call('SADD', KEYS[1], 'card:' .. i) end return redis.call('SCARD', KEYS[1])" 1 flagged:cards
MEMORY USAGE flagged:cards
EVAL "for i = 1, 1000000 do redis.call('SADD', KEYS[1], 'card:' .. i) end return 1" 1 flagged:copy
DEL flagged:cards
UNLINK flagged:copy
SLOWLOG GET 5
""")

# ------------------------------------------------------------------ the record
COMPARE_J = """public record Standing(String merchant, long approvals, long rank) {}

public List<Standing> top(int n) {
    List<Tuple> rows = redis.zrangeWithScores(key, ZRangeParams.zrangeParams(0, n - 1).rev());
    List<Standing> out = new ArrayList<>(rows.size());
    for (int i = 0; i < rows.size(); i++) {
        Tuple t = rows.get(i);
        out.add(new Standing(t.getElement(), (long) t.getScore(), i + 1));   // ranks start at 1 for people
    }
    return out;
}"""
COMPARE_K = """data class Standing(val merchant: String, val approvals: Long, val rank: Long)

fun top(n: Int): List<Standing> =
    redis.zrangeWithScores(key, ZRangeParams.zrangeParams(0, n - 1).rev())
        .mapIndexed { i, t -> Standing(t.element, t.score.toLong(), i + 1L) }   // ranks start at 1 for people"""

DRILL_J = """List<Tuple> top5 = redis.zrangeWithScores("merchants:approved", ZRangeParams.zrangeParams(0, 4).rev());
for (int i = 0; i < top5.size(); i++) {
    System.out.printf("%d. %s %d%n", i + 1, top5.get(i).getElement(), (long) top5.get(i).getScore());
}
Long rank = redis.zrevrank("merchants:approved", "m-17");      // counted from 0, null if absent
Long shown = rank == null ? null : rank + 1;
"""
DRILL_K = """val top5 = redis.zrangeWithScores("merchants:approved", ZRangeParams.zrangeParams(0, 4).rev())
top5.forEachIndexed { i, t -> println("${i + 1}. ${t.element} ${t.score.toLong()}") }
val rank: Long? = redis.zrevrank("merchants:approved", "m-17")   // counted from 0, null if absent
val shown = rank?.plus(1)
"""

L = {
 "id": "cache-03",
 "format": 2,
 "title": "Core data types and their encodings",
 "minutes": 60,
 "goal": "By the end, you can pick the Redis type for a job and predict when a key switches to a bigger encoding. You can also estimate what a key costs, and rank shops with a sorted set.",
 "before": [
  {"id": "cache-02", "idea": "Redis runs each command on one thread, so a slow command makes each other client wait."},
  {"id": "cache-01", "idea": "A cache in memory holds many small values, and the RAM decides how many fit."}
 ],
 "warmup": {
  "q": "A Redis sorted set holds 128 shops with short names, and `MEMORY USAGE` says about 1 KB. You add one more shop. What happens to its memory?",
  "options": ["It grows by a few bytes, the size of one entry",
              "It grows about ten times, to near 11 KB",
              "Nothing changes until the set has 512 members",
              "Redis refuses the add until you raise a limit"],
  "answer": 1,
  "why": "On the test Mac, the key went from 1,076 to between 10,720 and 11,096 bytes. Up to 128 members, Redis packs a sorted set into one block, a listpack. The 129th member passes `zset-max-listpack-entries` (128). Redis then rebuilds the key as a hash table and a skip list. 512 is the limit for hashes and for sets of integers."
 },
 "sections": [
  {"h": "Pick the type by the operation", "body": S0, "figure": FIG0,
   "refs": [{"title": "Redis data types (Redis docs)", "url": TYPES, "kind": "docs"}],
   "try": {"title": "Use each type one time", "minutes": 4,
    "steps": [f"From the `labs` folder, start Redis with `docker compose -f env/redis.yml up -d --wait`. Open the prompt: `{CLI}`.",
              "Type the lines of the box one at a time. Before each line, say what it prints.",
              "Before the last line, predict what a GET on a hash does."],
    "code": TRY0,
    "expect": "On the test Mac:\n\n```text\nOK\n(integer) 41\n(integer) 3\n(integer) 0\n1) \"status\"\n2) \"settled\"\n3) \"amount\"\n4) \"1250\"\n5) \"currency\"\n6) \"EUR\"\n(integer) 3\n\"batch-1\"\n(integer) 2\n(integer) 1\n(integer) 3\n1) \"m-17\"\n2) \"42\"\n3) \"m-03\"\n4) \"40\"\n5) \"m-88\"\n6) \"12\"\n(error) WRONGTYPE Operation against a key holding the wrong kind of value\n```\n\nThe second HSET answers 0: it added no new field, and it changed `status`. SADD answers 2, because the second `card:7` was already there."}},
  {"h": "Small keys pack into one block", "body": S1, "figure": FIG1,
   "refs": [{"title": "redis.conf for Redis 8.10 (ADVANCED CONFIG)", "url": CONF, "kind": "docs"},
            {"title": "Sorted sets (Redis docs)", "url": ZSETS, "kind": "docs"}],
   "try": {"title": "Watch a sorted set change shape", "minutes": 5,
    "steps": ["At the redis-cli prompt, run the first three lines. They show the encodings of the keys of part 1.",
              "Run the EVAL. It adds 128 members in one call. Read the encoding and the memory.",
              "Before `ZADD board 129 m-129`, predict the encoding and the memory after it.",
              "Run the rest. The long member has 65 bytes."],
    "code": TRY1,
    "expect": "On the test Mac:\n\n```text\n\"int\"\n\"embstr\"\n\"listpack\"\n(nil)\n\"listpack\"\n(integer) 1076\n(integer) 1\n\"skiplist\"\n(integer) 10872\n(integer) 1\n\"skiplist\"\n(integer) 2\n\"skiplist\"\n1) \"zset-max-listpack-entries\"\n2) \"128\"\n3) \"zset-max-listpack-value\"\n4) \"64\"\n```\n\nIn three more runs, the memory after the 129th member was 10,720 to 11,096 bytes. Your byte counts can be different."}},
  {"h": "Each key pays a fixed cost", "body": S2, "figure": FIG2,
   "refs": [{"title": "Valkey blog: A new hash table", "url": VALKEY, "kind": "read"}],
   "try": {"title": "Weigh 100,000 tiny values", "minutes": 4,
    "steps": ["Save the box as `keycost.sh`, and run `bash keycost.sh`. It starts a throwaway Redis and removes it at the end.",
              "Before it prints, predict how much a TTL adds to a key.",
              "Compare the line of the plain key with the line of the hash field."],
    "code": TRY2,
    "expect": "On the test Mac, the same in three runs:\n\n```text\nkey: 55 bytes per value\nkey-with-ttl: 78 bytes per value\nhash-field: 9 bytes per value\n```\n\nEach value is the 4 bytes `done`, and each key name has about 10 bytes. Your numbers can differ by a few bytes."}},
  {"h": "Ranks start at 0, ties sort by name", "body": S3, "figure": FIG3,
   "refs": [{"title": "Sorted sets (Redis docs)", "url": ZSETS, "kind": "docs"}],
   "try": {"title": "Rank four shops, two of them tied", "minutes": 4,
    "steps": ["At the redis-cli prompt, run the ZADD. `m-anna` and `m-bert` both have 5.",
              "Predict the order of the two ZRANGE lines, ties too. Then run them.",
              "Run the rest. Write the rank of `m-anna`, and say if it counts from 0 or 1."],
    "code": TRY3,
    "expect": "On the test Mac:\n\n```text\n(integer) 4\n1) \"m-dave\"\n2) \"3\"\n3) \"m-anna\"\n4) \"5\"\n5) \"m-bert\"\n6) \"5\"\n7) \"m-cora\"\n8) \"7\"\n1) \"m-cora\"\n2) \"7\"\n3) \"m-bert\"\n4) \"5\"\n5) \"m-anna\"\n6) \"5\"\n7) \"m-dave\"\n8) \"3\"\n1) (integer) 2\n2) \"5\"\n\"6\"\n1) \"m-cora\"\n2) \"7\"\n3) \"m-anna\"\n4) \"6\"\n5) \"m-bert\"\n6) \"5\"\n(nil)\n```\n\n`m-anna` is third and has rank 2. A shop with no entry gets `(nil)`."}},
  {"h": "One big key makes each client wait", "body": S4, "figure": FIG4,
   "refs": [{"title": "UNLINK (Redis docs)", "url": UNLINK, "kind": "docs"},
            {"title": "SCAN and its cursor (Redis docs)", "url": SCAN, "kind": "docs"}],
   "try": {"title": "Build a big key and time it", "minutes": 5,
    "steps": ["At the redis-cli prompt, run the first four lines. Each EVAL adds a million members and blocks the server for under a second.",
              f"In a second terminal in `labs`, read the full set one time: `{CLI} SMEMBERS flagged:cards > /dev/null`.",
              "Back at the prompt, run the last three lines. Predict which commands the slow log lists.",
              "When you are done, run `FLUSHALL` to delete each key of your lab server."],
    "code": TRY4,
    "expect": "The slow log lists commands over 10 ms: an id, a Unix time, the time in microseconds, and the command. One run on the test Mac:\n\n```text\nDEL flagged:cards                 49963\nSMEMBERS flagged:cards            57374\nEVAL ... flagged:copy            716573\nEVAL ... flagged:cards           834474\n```\n\nThe lines are cut here. `UNLINK` is not in the list. `MEMORY USAGE` printed 37277592. It samples some members and multiplies, so read it as a rough size. Your times depend on your CPU."}}
 ],
 "analogy": "Picture the cloakroom of a small party. With a few coats, the clerk lays them on one chair and looks through the pile from the top: that is a listpack. At the 129th coat, the clerk moves each coat to the rail sorted by the last digit of the ticket. That rail is the hash table of the lesson on joins. The hangers and tickets take more room than the coats, and the coats stay on the rail when most guests leave. The picture breaks for a sorted set: Redis also keeps a list in score order, the skip list, and a cloakroom has no such list.",
 "in_your_world": "You meet this when a Redis bill or an out-of-memory alert surprises you. Run `redis-cli --bigkeys` and `MEMORY USAGE` on the biggest keys. Look for keys that grow without a limit, such as a set per merchant with no TTL. Look for millions of tiny keys that can be fields of small hashes. In a leaderboard, check that the code adds one to each rank.",
 "mistake": "The usual mistake is a read of a full collection in one call: `SMEMBERS`, `HGETALL` or `LRANGE 0 -1` on a key that grows. It is fast in the test with 50 members and holds each client in production with a million. Read big keys with `SSCAN`, `HSCAN` or `ZSCAN`, delete them with `UNLINK`, and split them by day or by shop.",
 "compare": {
  "title": "The top N of the ranking in Java and Kotlin",
  "java": {"title": "Leaderboard.java", "src": COMPARE_J},
  "kotlin": {"title": "Leaderboard.kt", "src": COMPARE_K},
  "note": "Both send one `ZRANGE ... REV WITHSCORES`. On the test Mac, both printed `m-cora` 7, `m-bert` 5 and `m-anna` 5 for the four shops of part 4. Kotlin reads the Jedis getters as properties (`t.element`, `t.score`), and a data class replaces the Java record. `zrevrank` returns a Java `Long` that is null for a shop with no entry, so declare it `Long?` in Kotlin."
 },
 "worked": {
  "title": "Keep a sorted set per shop small on purpose",
  "steps": [
   {"say": "The fraud team wants, for each shop, the card BINs with the most declined payments this hour. A BIN is the first six digits of a card number. Use one sorted set per shop and hour: the member is the BIN, and the score counts declines.",
    "lang": "java",
    "code": "String key = \"declines:\" + merchant + \":h\" + hour;    // declines:m-17:h14\nredis.zincrby(key, 1, bin);",
    "alt_lang": "kotlin",
    "alt_code": "val key = \"declines:$merchant:h$hour\"                  // declines:m-17:h14\nredis.zincrby(key, 1.0, bin)"},
   {"say": "Size it before you ship it. On the test Mac, a set of 300 BINs was a skip list of 25,844 bytes. A set of 100 BINs was a listpack of 727 bytes. Across 20,000 shops, that is about 517 MB against about 15 MB.",
    "lang": "", "code": ""},
   {"say": "The screen shows the top 20. So keep the 100 highest, and drop the rest after each increment. On the test Mac, 300 different BINs went in, and the key ended with 100 members, still a listpack of 727 bytes.",
    "lang": "java",
    "code": "redis.zincrby(key, 1, bin);\nredis.zremrangeByRank(key, 0, -101);      // keep the 100 highest",
    "alt_lang": "kotlin",
    "alt_code": "redis.zincrby(key, 1.0, bin)\nredis.zremrangeByRank(key, 0, -101)       // keep the 100 highest"},
   {"say": "Read the top 20 with one ZRANGE, and give the key a TTL, so that old hours delete themselves. These are two commands for each decline, so another client can run between them. Here that only makes the trim run a little late.",
    "lang": "java",
    "code": "List<Tuple> top20 = redis.zrangeWithScores(key, ZRangeParams.zrangeParams(0, 19).rev());\nredis.expire(key, 7_200);                 // two hours, then Redis deletes the key",
    "alt_lang": "kotlin",
    "alt_code": "val top20 = redis.zrangeWithScores(key, ZRangeParams.zrangeParams(0, 19).rev())\nredis.expire(key, 7_200)                  // two hours, then Redis deletes the key"}
  ]
 },
 "lab": {
  "title": "Catch the encoding switch, then build a ranking of shops",
  "minutes": 15,
  "needs": ["Docker"],
  "files": ["labs/redis/src/main/java/sfz/cache/l03/EncodingProbe.java",
            "labs/redis/src/main/kotlin/sfz/cache/l03/Leaderboard.kt"],
  "run": "./gradlew :redis:test --tests 'sfz.cache.l03.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 14 failed: 8 in `EncodingProbeTest` and 6 in `LeaderboardTest`. Testcontainers starts Redis 8.10 for them.",
   "In `EncodingProbe.java`, write `describe` with `objectEncoding` and `memoryUsage`.",
   "Write `growUntilConverted`: add one element at a time, describe the key, and return a `Transition` when the encoding changes.",
   "In `Leaderboard.kt`, write `record` with `zincrby` and `top` with one `zrangeWithScores` call. Turn positions from 0 into ranks from 1.",
   "Write `standingOf` with `zrevrankWithScore`, and `around` with `zrevrank` and one range. Run all 14 tests."
  ],
  "hints": [
   "`OBJECT ENCODING` comes back as a lowercase `String`. Compare encodings with `equals`, not `==`.",
   "`zrevrankWithScore` returns a `KeyValue<Long, Double>`: `key` is the rank from 0, and `value` is the score. It is null for a shop with no entry.",
   "In `around`, the range starts at `max(0, rank - radius)`. ZRANGE stops at the last member, so the end needs no limit."
  ],
  "done_when": "All 14 tests in `sfz.cache.l03` pass."
 },
 "drill": {
  "title": "Top five and a rank, from memory",
  "minutes": 4,
  "prompt": "Without a look at the lab, write the Jedis calls for `merchants:approved`. First, print the top 5 shops with their totals, highest first, numbered from 1. Second, get the rank of `m-17` counted from 1, or null. Then compare. Did you add one to the rank?",
  "answer": {"lang": "java", "src": DRILL_J, "alt": {"lang": "kotlin", "src": DRILL_K}}
 },
 "recap": [
  "Choose the type by the operation: a hash changes one field in one command, where a JSON string needs a read and a write.",
  "A small hash, set or sorted set is a listpack. Past 128 or 512 entries, or one value over 64 bytes, it becomes about ten times bigger, and it never goes back.",
  "Each key costs about 55 bytes of bookkeeping in Redis 8.10. Many small values as fields of small hashes cost about 9 bytes each.",
  "Sorted sets order by score, then by member bytes, and REV flips both. Ranks start at 0. Scores are doubles.",
  "An O(N) command on a big key makes each client wait: read in pages, delete with UNLINK, and split keys by day or shop."
 ],
 "quiz": [
  {"q": "A session store keeps 40 million tiny keys in Redis 8.10, each with a name of about 10 bytes and a value of 4. About how much memory do the keys take?",
   "options": ["About 560 MB: 14 bytes of data for each key",
               "About 2.2 GB: about 55 bytes for each key, mostly bookkeeping",
               "About 40 GB: each key gets its own 1 KB page",
               "It depends only on the eviction policy"],
   "answer": 1,
   "why": "On the test Mac, 100,000 such keys cost 55 bytes each, and the data was about 14 of them. The rest is the entry in the keyspace, the pointers and the headers. Redis has no pages: that is a layout of databases built for disks."},
  {"q": "A sorted set grew to 200 BINs and was then trimmed to 50 with `ZREMRANGEBYRANK`. What does `OBJECT ENCODING` say now?",
   "options": ["`listpack`, because it is under 128 members",
               "`intset`, because the BINs are numbers",
               "`skiplist`",
               "It depends on the scores"],
   "answer": 2,
   "why": "The switch goes one way. In the box of part 2, `ZREM` took the key back to 128 members, and it stayed a skip list. Intset is for sets only, never for sorted sets."},
  {"q": "Shops `m-a`, `m-b` and `m-c` all have score 10 in `board`. What does `ZRANGE board 0 -1 REV` return?",
   "options": ["`m-c`, `m-b`, `m-a`",
               "`m-a`, `m-b`, `m-c`",
               "The order in which they were added",
               "A different order on each call"],
   "answer": 0,
   "why": "Equal scores sort by member, byte by byte, so low to high is `m-a`, `m-b`, `m-c`. REV reverses the full order, ties too. In the box of part 4, `m-bert` came before `m-anna` with REV."},
  {"q": "A nightly report runs `SMEMBERS fraud:flagged` on a set of 2 million members. What is the risk?",
   "options": ["None: a read never holds up other clients",
               "Redis cuts the reply at 1 million members",
               "Each other client waits while Redis builds the reply",
               "The set changes back to a listpack"],
   "answer": 2,
   "why": "SMEMBERS is O(N) and runs on the one thread. On the test Mac, a set of one million took 50 to 62 ms, and a PING from another client waited 48 to 56 ms. Read with SSCAN in pages."},
  {"q": "A thousand pods run `ZINCRBY merchants:approved 1 m-17` at the same moment. Why is no approval lost?",
   "options": ["Redis locks the key for each pod",
               "Each pod retries until its write sticks",
               "Jedis groups the calls into one transaction",
               "One thread runs each ZINCRBY to its end before the next"],
   "answer": 3,
   "why": "The read, the add and the write are inside one command, and the one thread runs one command at a time. A GET and a SET from your code are two commands, and an update can be lost between them.",
   "from": "cache-02"}
 ],
 "terms": [
  {"term": "Encoding", "plain": "How Redis lays out a value in memory, apart from its type. `OBJECT ENCODING` shows it."},
  {"term": "Listpack", "plain": "One block of memory with the entries back to back, each with its length in front. Used for small hashes, sets, sorted sets and lists."},
  {"term": "Intset", "plain": "A sorted array of integers, used for small sets that hold only integers."},
  {"term": "Skip list", "plain": "A sorted linked list where some items have extra links that jump ahead, so a search or a rank takes O(log N)."},
  {"term": "Keyspace", "plain": "The one big hash table that holds each key of a Redis server, from the name to the value."},
  {"term": "Big key", "plain": "A key so large that an O(N) command on it takes milliseconds and makes each other client wait."},
  {"term": "Big-O", "plain": "How the work of a command grows with the size of the key. O(1) stays the same, O(N) grows with it, O(log N) grows slowly."}
 ],
 "explain_back": {
  "prompt": "A teammate asks why `MEMORY USAGE` of a sorted set jumped from about 1 KB to about 11 KB at 129 members. Will a delete of members bring it back down? Explain.",
  "answer": "Up to 128 members, Redis keeps a sorted set as a listpack: one block with the entries back to back and no pointers. The 129th member makes Redis rebuild the key as a hash table and a skip list, with a piece of memory and pointers for each member. That costs about ten times the memory, and gives O(log N) adds and ranks. The switch goes one way, so a delete of members does not bring it back. To keep the small form, keep the key under 128 members from the start, for example with a trim after each add."
 },
 "deeper": {
  "minutes": 10,
  "body": "To break ties by time, fold the time into the score. Use `score = approvals × 100000 + (99999 − second of the day)`. A day has 86,400 seconds, so the time fits in five digits, and a higher total always wins. Between equal totals, the earlier second gives the bigger score. Each new approval must also rewrite the time part. That is a read and a write, so do it in a Lua script (the lesson \"Serial execution: Redis MULTI, WATCH and Lua\").\n\nThe value limits count bytes, not characters. In UTF-8, a letter such as é takes two bytes, so a name of 40 such letters passes the 64 bytes of `zset-max-listpack-value`.\n\nYou can raise the limits: `CONFIG SET zset-max-listpack-entries 256` keeps bigger sets compact, at the cost of O(N) adds on longer blocks. Measure before you change them.\n\nThe Valkey blog explains why Valkey did not take a ready-made hash table. Its keyspace needs incremental rehashing, a `SCAN` cursor that survives a resize, and random keys for eviction."
 },
 "sources": [
  {"title": "Redis data types (Redis docs)", "url": TYPES},
  {"title": "Sorted sets (Redis docs)", "url": ZSETS},
  {"title": "redis.conf for Redis 8.10", "url": CONF},
  {"title": "UNLINK (Redis docs)", "url": UNLINK},
  {"title": "Valkey blog: A new hash table", "url": VALKEY}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/cache03_stage.py), added by another agent
from cache03_stage import STAGE
L["stage"] = STAGE

out = ROOT / "content/lessons/cache-03.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
