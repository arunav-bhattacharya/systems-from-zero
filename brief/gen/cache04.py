"""Lesson cache-04, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/cache04.py

The running example: the payments app counts cards (active cards per day, different cards per shop), finds card
terminals near a point, and checks a list of stolen card fingerprints. Each number and each output in the text comes from
a run on the test Mac (Apple M2 Max, Redis 8.10.3 in Docker, compose project cache-04) or from a source that the text
names. The runs are listed in brief/retrofit/cache-04.md. The cache track is a pairs track.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, figure

read = lambda p: (ROOT / p).read_text()
DOCS = "https://redis.io/docs/latest/"
SETBIT = DOCS + "commands/setbit/"
HLL = DOCS + "develop/data-types/probabilistic/hyperloglogs/"
ANTIREZ = "https://antirez.com/news/75"
GEOADD = DOCS + "commands/geoadd/"
BLOOM = DOCS + "develop/data-types/probabilistic/bloom-filter/"
R80 = "https://github.com/redis/redis/releases/tag/8.0.0"
CLI = "docker compose -f env/redis.yml exec redis redis-cli"
LAB = "labs/redis/src"


def cli(title, src):
    return {"lang": "text", "title": title, "src": src.strip() + "\n"}


# ------------------------------------------------------------------ part 1
S0 = """Give each card a small number, and keep one bit per card per day. A million cards then fit in 125,000 bytes, and `BITCOUNT` counts the active ones.

The plain answer is a set: `SADD cards:active:day1 card:417` on each payment. On the test Mac, a set of a million card ids took 37,277,582 bytes. A bitmap of a million bits took 131,094 bytes, about 280 times less.

A bitmap is a string that Redis reads bit by bit. `TYPE` says `string`. The commands:

- `SETBIT key 417 1` sets bit 417. It answers the old value of the bit.
- `GETBIT key 417` reads one bit.
- `BITCOUNT key` counts the 1 bits: the active cards.
- `BITOP AND dest day1 day2` keeps the cards active on both days. `OR` keeps the cards of either day, and `DIFF` keeps the cards of day 1 only.

A card that pays three times sets the same bit three times, so the count is cards, not payments.

The price is the numbering. The position of a bit is the number of the card. So the numbers must be small and dense: 0, 1, 2, with no big gaps. A random 64-bit card id does not fit. On the test Mac, `SETBIT big 4294967296 1` failed with `ERR bit offset is not an integer or out of range`. Positions stop at 2^32 minus 1, so one bitmap stops at 512 MB.

One more trap: a bit near the end of an empty key makes Redis create each byte before it, in one command. On the test Mac, `SETBIT big 800000000 1` made a string of 100,000,001 bytes and held the one thread for 16.6 to 18.4 ms.

Next action: run the box, and predict each BITCOUNT first."""


def bitmap_bytes(wide):
    label = ("The string cards:active:day1 has 6 bytes. Byte 0 holds bits 0 to 7, and bit 7 is on for card 7. Bytes 1 to 4 are "
             "all zero. Byte 5 holds bits 40 to 47, and bit 42 is on for card 42.")
    cells = [("byte 0", "bit 7 on", "lilac"), ("byte 1", "all 0", "stone"), ("byte 2", "all 0", "stone"),
             ("byte 3", "all 0", "stone"), ("byte 4", "all 0", "stone"), ("byte 5", "bit 42 on", "acc")]
    if wide:
        s = Svg(700, 112, label)
        s.text(350, 18, "cards:active:day1, 6 bytes", "cap mute")
        for i, (t, sub, hue) in enumerate(cells):
            s.card(14 + i * 113, 32, 103, 50, t, hue, sub=sub)
        s.text(350, 104, "card number = bit position; 8 bits per byte", "cap sm mute")
        return s.svg()
    s = Svg(340, 176, label)
    s.text(170, 16, "cards:active:day1, 6 bytes", "cap mute")
    for i, (t, sub, hue) in enumerate(cells):
        x, y = 14 + (i % 3) * 107, 30 + (i // 3) * 62
        s.card(x, y, 99, 50, t, hue, sub=sub)
    s.text(170, 166, "card number = bit position", "cap sm mute")
    return s.svg()


FIG0 = figure(
    "Card 42 is bit 42, in the sixth byte",
    "The bitmap of day 1 from the box, byte by byte.",
    bitmap_bytes(True), bitmap_bytes(False),
    "Cards 7 and 42 paid on day 1. On the test Mac, `STRLEN cards:active:day1` answered 6.")

TRY0 = cli("at the redis-cli prompt", """
SETBIT cards:active:day1 7 1
SETBIT cards:active:day1 42 1
SETBIT cards:active:day1 42 1
BITCOUNT cards:active:day1
SETBIT cards:active:day2 42 1
SETBIT cards:active:day2 99 1
BITOP AND cards:active:both cards:active:day1 cards:active:day2
BITCOUNT cards:active:both
BITOP OR cards:active:either cards:active:day1 cards:active:day2
BITCOUNT cards:active:either
BITOP DIFF cards:active:only1 cards:active:day1 cards:active:day2
BITCOUNT cards:active:only1
STRLEN cards:active:day1
SETBIT cards:active:day3 999999 1
STRLEN cards:active:day3
TYPE cards:active:day3
""")

# ------------------------------------------------------------------ part 2 (the video "hyperloglog" sits here)
S1 = """A HyperLogLog counts different items in at most 12 KB, and the Redis docs give its standard error as 0.81%. On the test Mac, 100,000 cards came out as 101,058.

Why not a set per shop and hour? It is exact, and it grows with each new card. On the test Mac, 100,000 card ids took 4,361,843 bytes as a set. The HyperLogLog of the same cards took 14,364 bytes.

The idea is the coin of the analogy. Redis hashes each card to a 64-bit number:

1. The lowest 14 bits pick one of 16,384 registers.
2. In the other bits, Redis counts the zeros before the first 1, and adds one. That is the rank.
3. The register keeps the highest rank that it saw.

A rank of r turns up about once in 2^r different cards. A card that pays again has the same hash and the same rank, so repeats change nothing. Redis combines the 16,384 registers into one estimate, so one lucky card cannot pull the count far. A rank fits in 6 bits, so the registers take 12,288 bytes.

Three commands do the work. `PFADD key card` adds a card and answers 1 if a register changed. `PFCOUNT key` gives the estimate. `PFMERGE dest key1 key2` keeps the larger value of each register, so 24 hourly keys merge into one day, and a card of two hours counts once.

The error goes both ways. On the test Mac, 1,000 cards gave 1,005, a million gave 992,165, and ten million gave 10,073,827. A HyperLogLog cannot list the cards, and it cannot say if one card is in it.

Next action: run the box, and compare the two MEMORY USAGE lines."""


def hll_hash(wide):
    label = ("One 64-bit hash of a card, from the high bits to the low bits: the higher bits, which are not used for this card; "
             "a 1 that ends the run; three zeros, which give rank 4; and the lowest 14 bits, which pick the register.")
    parts = [("higher bits", "not used here", "stone"), ("1", "ends the run", "stone"),
             ("0 0 0", "rank 3 + 1 = 4", "acc"), ("lowest 14 bits", "pick the register", "butter")]
    if wide:
        s = Svg(700, 120, label)
        s.text(350, 18, "one 64-bit hash of a card", "cap mute")
        widths = [200, 120, 150, 178]
        x = 14
        for (t, sub, hue), w in zip(parts, widths):
            s.card(x, 32, w, 52, t, hue, sub=sub)
            x += w + 12
        s.text(350, 110, "16,384 registers of 6 bits = 12,288 bytes", "cap sm mute")
        return s.svg()
    s = Svg(340, 270, label)
    s.text(170, 16, "one 64-bit hash of a card", "cap mute")
    for i, (t, sub, hue) in enumerate(parts):
        s.card(20, 28 + i * 54, 300, 46, t, hue, sub=sub)
    s.text(170, 260, "16,384 registers = 12,288 bytes", "cap sm mute")
    return s.svg()


FIG1 = figure(
    "14 bits pick a register, zeros give the rank",
    "The parts of one hash, from the high bits on the left to the low bits on the right.",
    hll_hash(True), hll_hash(False),
    "Example bits. The rank counts the zeros above the 14 register bits, as the lab's `TinyHyperLogLog` does.")

TRY1 = cli("at the redis-cli prompt", """
PFADD visitors:today card:1 card:2 card:3
PFADD visitors:today card:1
PFCOUNT visitors:today
STRLEN visitors:today
EVAL "for i = 1, 100000 do redis.call('PFADD', KEYS[1], 'card:' .. i) redis.call('SADD', KEYS[2], 'card:' .. i) end return 1" 2 hll:cards set:cards
PFCOUNT hll:cards
SCARD set:cards
STRLEN hll:cards
MEMORY USAGE hll:cards
MEMORY USAGE set:cards
GETRANGE hll:cards 0 3
TYPE hll:cards
""")

# ------------------------------------------------------------------ part 3
S2 = """A geo index is a sorted set whose score is a 52-bit geohash. Nearby points get nearby scores, so a search near a point reads a few short ranges.

`GEOADD terminals 4.8932 52.3731 t-dam` stores a card terminal, longitude first. `GEOSEARCH terminals FROMLONLAT 4.8952 52.3702 BYRADIUS 5 km ASC WITHDIST` returns the terminals in the circle, nearest first, with their distances. `GEODIST` gives the distance between two members.

How does a number keep neighbours close? The GEOADD docs say that Redis interleaves the bits of the latitude and the longitude into one 52-bit integer. Each bit halves the cell that the point is in. Two points in the same small cell share the first bits.

On the test Mac, the five terminals of the box gave this:

| Terminal | km from `t-dam` | Leading bits shared with `t-dam` |
|---|---|---|
| `t-centraal` | 0.81 | 26 |
| `t-zuid` | 4.06 | 23 |
| `t-schiphol` | 11.24 | 19 |
| `t-utrecht` | 35.05 | 16 |

Two points just across a cell border share few bits. So the docs say that a search reads the cell of the point and its 8 neighbours, and drops the points outside the circle.

`TYPE terminals` says `zset`, and `ZREM` deletes a terminal. `GEOPOS` gave back `4.8931995034217834` for 4.8932: the 52 bits keep the point to a few centimetres.

Two limits, from the docs. Distances use the Haversine formula, which treats the Earth as a sphere, with an error of up to 0.5%. Latitudes stop at 85.05112878 degrees north and south. In the box, latitude 89 failed with `ERR invalid longitude,latitude pair`.

A fraud rule fits: a card pays at `t-dam`, and 12 minutes later at `t-utrecht`. One GEODIST gives 35.05 km, a trip at 175 km an hour.

Next action: run the box, and predict which terminals come back first."""

SHARED = [("t-centraal, 0.81 km", 26, "26 bits", "lilac"), ("t-zuid, 4.06 km", 23, "23 bits", "lilac"),
          ("t-schiphol, 11.24 km", 19, "19 bits", "lilac"), ("t-utrecht, 35.05 km", 16, "16 bits", "lilac")]
L2 = ("Bars of the leading bits that each terminal shares with t-dam in its 52-bit score: t-centraal at 0.81 km shares 26, "
      "t-zuid at 4.06 km shares 23, t-schiphol at 11.24 km shares 19, t-utrecht at 35.05 km shares 16.")
FIG2 = figure(
    "Nearer terminals share more leading bits",
    "Leading bits of the 52-bit score that each terminal shares with `t-dam`.",
    bars(SHARED, 52, L2, 0), bars(SHARED, 52, L2, 0, wide=False),
    "Scores from `ZRANGE terminals 0 -1 WITHSCORES` on the test Mac, compared in binary. Distances from `GEODIST`.")

TRY2 = cli("at the redis-cli prompt", """
GEOADD terminals 4.9003 52.3789 t-centraal 4.8932 52.3731 t-dam 4.8723 52.3389 t-zuid 4.7634 52.3105 t-schiphol 5.1214 52.0907 t-utrecht
GEOSEARCH terminals FROMLONLAT 4.8952 52.3702 BYRADIUS 5 km ASC WITHDIST
GEODIST terminals t-dam t-utrecht km
TYPE terminals
ZSCORE terminals t-dam
GEOPOS terminals t-dam
GEOADD terminals 0 89 t-pole
""")

# ------------------------------------------------------------------ part 4
S3 = """A Bloom filter gives a "no" that is always right and a "maybe" that is sometimes wrong. Put it in front of the stolen-card table, and most checks never reach the database.

On each payment, the fraud check asks: is this card on the list of stolen card fingerprints? Almost each card is not. A Bloom filter is a row of bits and several hash functions. An add sets the bit of each hash. A check answers "maybe" only if each of those bits is 1. So a 0 proves that the item was never added.

The Bloom filter docs give the size: for a false positive rate of 0.1%, about 14.4 bits an item and 10 hash functions. On the test Mac:

- `BF.RESERVE breached:cards 0.001 1000000` took 1,977,672 bytes, about 1.9 MB.
- A second filter got a million fingerprints. A million other fingerprints then gave 503 false "maybe" answers, 0.05%.
- Each of the million added fingerprints answered 1. No "no" was wrong.

You cannot remove an item: its bits can belong to other items too.

The filter is a built-in of Redis 8. The 8.0 release notes say that the Query Engine, JSON, time series, five probabilistic types and a beta vector set are now part of Redis. On the test Mac, `MODULE LIST` on the image `redis:8.10.3` showed `bf`, `search`, `timeseries`, `vectorset` and `ReJSON`. A managed Redis or Valkey can have a different set, so check before you design around one.

JSON keeps a nested record under one key. `JSON.NUMINCRBY payment:44 $.amount 50` changed only the amount and answered `[1300]`. A flat record stays a hash.

Each structure of this lesson answers one narrow question, some only roughly. A HyperLogLog is wrong on a bill: 0.81% of a million cards is about 8,100 cards. A Bloom filter is wrong as the only check, because a false "maybe" blocks an honest customer. Decide first if the answer must be exact.

Next action: run the box, and predict the two BF.EXISTS answers."""


def fig3(wide):
    return sequence(
        "Sequence with three parties. The fraud check sends BF.EXISTS for an unknown fingerprint to the Bloom filter in Redis "
        "and gets 0: never added, so it skips the database. For a listed fingerprint it gets 1, maybe, and asks the database, "
        "which finds the card.",
        [(("Fraud check", "Fraud"), "sky"), (("Bloom filter", "Filter"), "butter"), (("Database", "DB"), "lilac")],
        [("call", 0, 1, ("BF.EXISTS fp:0b77e310", "EXISTS 0b77")),
         ("reply*", 1, 0, ("0: never added, done", "0: done")),
         ("call", 0, 1, ("BF.EXISTS fp:9f2c41d7", "EXISTS 9f2c")),
         ("reply", 1, 0, ("1: maybe", "1: maybe")),
         ("call", 0, 2, ("SELECT the fingerprint", "SELECT")),
         ("reply", 2, 0, ("found: block the card", "found"))], wide=wide)


FIG3 = figure(
    "A 0 from the filter skips the database",
    "Two checks of the fraud rule, from the top to the bottom.",
    fig3(True), fig3(False),
    "On the test Mac, a filter of one million fingerprints at 0.1% gave 503 false answers of 1 for a million other fingerprints.")

TRY3 = cli("at the redis-cli prompt", """
MODULE LIST
BF.RESERVE breached:cards 0.001 1000000
BF.ADD breached:cards fp:9f2c41d7
BF.EXISTS breached:cards fp:9f2c41d7
BF.EXISTS breached:cards fp:0b77e310
MEMORY USAGE breached:cards
BF.RESERVE breached:cards 0.001 1000000
JSON.SET payment:44 $ '{"status":"approved","amount":1250,"card":{"bin":"411111","last4":"4242"}}'
JSON.GET payment:44 $.card.bin
JSON.NUMINCRBY payment:44 $.amount 50
JSON.GET payment:44
""")

# ------------------------------------------------------------------ the record
DRILL_J = """boolean add(String element) {
    long h = hash64(element);
    int index = (int) (h & ((1 << p) - 1));              // low p bits pick the register
    long rest = (h >>> p) | (1L << (64 - p));           // the other bits, with a stop bit on top
    int rank = Long.numberOfTrailingZeros(rest) + 1;    // zeros before the first 1, plus one
    if (rank <= registers[index]) return false;         // a run this long was seen already
    registers[index] = (byte) rank;
    return true;
}
"""
DRILL_K = """fun add(element: String): Boolean {
    val h = hash64(element)
    val index = (h and ((1L shl p) - 1)).toInt()          // low p bits pick the register
    val rest = (h ushr p) or (1L shl (64 - p))           // the other bits, with a stop bit on top
    val rank = rest.countTrailingZeroBits() + 1          // zeros before the first 1, plus one
    if (rank <= registers[index]) return false           // a run this long was seen already
    registers[index] = rank.toByte()
    return true
}
"""

L = {
 "id": "cache-04",
 "format": 2,
 "title": "Bitmaps, HyperLogLog, geo and the Redis 8 built-ins",
 "minutes": 55,
 "goal": "By the end, you can count active cards with a bitmap and count different cards in 12 KB with a HyperLogLog. You can also find nearby terminals with a geo index, and say when a Bloom filter's answer is safe to trust.",
 "before": [
  {"id": "cache-03", "idea": "A sorted set keeps its members in score order, and a string is a run of bytes under one key."},
  {"id": "cache-02", "idea": "One thread runs each command, so a command that creates 100 MB makes each other client wait."}
 ],
 "warmup": {
  "q": "On the test Mac, 100,000 card ids went into a set and into a HyperLogLog. The set took about 4.4 MB. How much did the HyperLogLog take, and what did it count?",
  "options": ["About 4.4 MB too, and exactly 100,000",
              "About 14 KB, and 101,058",
              "About 400 KB, and exactly 100,000",
              "About 14 KB, and exactly 100,000"],
  "answer": 1,
  "why": "`MEMORY USAGE` gave 14,364 bytes for the HyperLogLog and 4,361,843 for the set. `PFCOUNT` said 101,058, 1.06% too high, and `SCARD` said 100,000. A HyperLogLog never takes more than about 12 KB of registers, and its standard error is 0.81%."
 },
 "sections": [
  {"h": "One bit per card: a bitmap", "body": S0, "figure": FIG0,
   "refs": [{"title": "SETBIT (Redis docs)", "url": SETBIT, "kind": "docs"}],
   "try": {"title": "Track active cards for two days", "minutes": 4,
    "steps": [f"From the `labs` folder, start Redis: `docker compose -f env/redis.yml up -d --wait`. Open the prompt: `{CLI}`.",
              "Type the lines one at a time. Card 42 pays two times on day 1. Before each BITCOUNT, predict the number.",
              "Before the last STRLEN, predict the size of a bitmap whose highest bit is 999,999."],
    "code": TRY0,
    "expect": "On the test Mac:\n\n```text\n(integer) 0\n(integer) 0\n(integer) 1\n(integer) 2\n(integer) 0\n(integer) 0\n(integer) 13\n(integer) 1\n(integer) 13\n(integer) 3\n(integer) 13\n(integer) 1\n(integer) 6\n(integer) 0\n(integer) 125000\nstring\n```\n\nThe second SETBIT of card 42 answers 1, the old value. BITOP answers the length of the string that it wrote: bit 99 is in byte 12, so 13 bytes."}},
  {"h": "Count different cards in 12 KB", "body": S1, "figure": FIG1,
   "refs": [{"title": "HyperLogLog (Redis docs)", "url": HLL, "kind": "docs"},
            {"title": "antirez: Redis new data structure, the HyperLogLog", "url": ANTIREZ, "kind": "read"}],
   "try": {"title": "Count 100,000 cards two ways", "minutes": 5,
    "steps": ["At the redis-cli prompt, run the first four lines. Predict what the second PFADD answers.",
              "Run the EVAL. It adds the same 100,000 card ids to a HyperLogLog and to a set.",
              "Predict how far PFCOUNT is from 100,000. Then run the rest, and compare the two MEMORY USAGE lines."],
    "code": TRY1,
    "expect": "On the test Mac:\n\n```text\n(integer) 1\n(integer) 0\n(integer) 3\n(integer) 27\n(integer) 1\n(integer) 101058\n(integer) 100000\n(integer) 12304\n(integer) 14364\n(integer) 4361843\n\"HYLL\"\nstring\n```\n\nThe small HyperLogLog is 27 bytes: Redis starts with a sparse form. The full form is 12,304 bytes: 12,288 of registers and a header of 16. Redis hashes the same way each time, so you get the same estimate for the same cards."}},
  {"h": "A geo index is a sorted set", "body": S2, "figure": FIG2,
   "refs": [{"title": "GEOADD: how it works, and the Earth model (Redis docs)", "url": GEOADD, "kind": "docs"}],
   "try": {"title": "Find card terminals near the Dam", "minutes": 4,
    "steps": ["At the redis-cli prompt, add five terminals with the GEOADD: four in Amsterdam and one in Utrecht.",
              "Before the GEOSEARCH, predict which terminals are within 5 km, and in which order.",
              "Run the rest. Read the type and the score of `t-dam`, and the error for latitude 89."],
    "code": TRY2,
    "expect": "On the test Mac:\n\n```text\n(integer) 5\n1) 1) \"t-dam\"\n   2) \"0.3499\"\n2) 1) \"t-centraal\"\n   2) \"1.0277\"\n3) 1) \"t-zuid\"\n   2) \"3.8131\"\n\"35.0466\"\nzset\n\"3665667493069480\"\n1) 1) \"4.8931995034217834\"\n   2) \"52.37309930577733\"\n(error) ERR invalid longitude,latitude pair 0.000000,89.000000\n```\n\nThe distances in the search are from the point of the search, not from `t-dam`."}},
  {"h": "Bloom filters, and Redis 8 built-ins", "body": S3, "figure": FIG3,
   "refs": [{"title": "Bloom filter: sizing (Redis docs)", "url": BLOOM, "kind": "docs"},
            {"title": "Redis 8.0.0 release notes", "url": R80, "kind": "read"}],
   "try": {"title": "Check a stolen-card list", "minutes": 4,
    "steps": ["At the redis-cli prompt, run `MODULE LIST`, and find the five modules.",
              "Run the Bloom filter lines. Predict the two BF.EXISTS answers, and the second BF.RESERVE.",
              "Run the JSON lines. Each answer to a `$` path is a JSON list."],
    "code": TRY3,
    "expect": "`MODULE LIST` names `bf`, `search`, `timeseries`, `vectorset` and `ReJSON`, with their versions. Then, on the test Mac:\n\n```text\nOK\n(integer) 1\n(integer) 1\n(integer) 0\n(integer) 1977672\n(error) ERR item exists\nOK\n\"[\\\"411111\\\"]\"\n\"[1300]\"\n\"{\\\"status\\\":\\\"approved\\\",\\\"amount\\\":1300,\\\"card\\\":{\\\"bin\\\":\\\"411111\\\",\\\"last4\\\":\\\"4242\\\"}}\"\n```\n\nCreate a filter one time, in a setup step: a second BF.RESERVE fails."}}
 ],
 "analogy": "Picture a fair where you want to know how many people came, with no list of names. Each visitor flips a coin until it lands heads, and tells you how many tails came first. You keep one number: the longest run. A run of 10 tails turns up about once in 1,024 tries, so about a thousand people came. A HyperLogLog does this with the zeros of a hash, in 16,384 groups. The picture breaks in your favour: a visitor who flips again gets a new run, but a card that pays again has the same hash.",
 "in_your_world": "You meet these when a dashboard needs a count over millions of ids. Daily active users with dense user numbers is a bitmap. Unique visitors per page and per hour is a HyperLogLog, merged into days with PFMERGE. Nearby stores or drivers is a geo index. A check that a username, a coupon or a card is on a big list is a Bloom filter in front of the database.",
 "mistake": "The usual mistake is to add up hourly HyperLogLog counts to get a day. A card that paid in three hours counts three times. Merge the hourly keys with PFMERGE, or pass all of them to one PFCOUNT, and each card counts once. The second mistake is SETBIT with a random id as the position: the id sets the size of the string.",
 "compare": {
  "title": "A Bloom filter in front of the stolen-card table, in Java and Kotlin",
  "java": {"title": "BreachCheck.java", "src": """// once, in a setup step: 1,000,000 fingerprints at a 0.1% false positive rate
redis.bfReserve("breached:cards", 0.001, 1_000_000);

boolean maybeBreached(String fingerprint) {
    if (!redis.bfExists("breached:cards", fingerprint)) return false;   // "no" is always right
    return breachDb.contains(fingerprint);                             // "yes" needs the exact check
}"""},
  "kotlin": {"title": "BreachCheck.kt", "src": """// once, in a setup step: 1,000,000 fingerprints at a 0.1% false positive rate
redis.bfReserve("breached:cards", 0.001, 1_000_000)

fun maybeBreached(fingerprint: String): Boolean =
    redis.bfExists("breached:cards", fingerprint) &&   // "no" is always right
        breachDb.contains(fingerprint)                 // "yes" needs the exact check"""},
  "note": "Both use the Jedis 8 calls `bfReserve` and `bfExists`. On the test Mac, both returned true for the added fingerprint and false for another one. The Kotlin `&&` stops early, as the Java `return false` does: the database runs only after a 1. `bfReserve` fails with `ERR item exists` on a key that is there, so call it from a setup step."
 },
 "worked": {
  "title": "Count different cards per shop, by hour and by day",
  "steps": [
   {"say": "The shop screen shows different cards this hour and today. On each approved payment, add the fingerprint of the card to the HyperLogLog of the shop for the hour. A TTL of two days deletes old hours.",
    "lang": "java",
    "code": "String hourKey = \"cards:\" + merchant + \":h\" + hour;       // cards:m-17:h14\nredis.pfadd(hourKey, fingerprint);\nredis.expire(hourKey, 172_800);                           // two days",
    "alt_lang": "kotlin",
    "alt_code": "val hourKey = \"cards:$merchant:h$hour\"                // cards:m-17:h14\nredis.pfadd(hourKey, fingerprint)\nredis.expire(hourKey, 172_800)                        // two days"},
   {"say": "The hour is one PFCOUNT. For the day, count the 24 keys together: PFCOUNT with many keys merges them. On the test Mac, a card in hour 9 and in hour 14 counted one time in the day.",
    "lang": "java",
    "code": "long thisHour = redis.pfcount(hourKey);\nString[] hours = IntStream.range(0, 24).mapToObj(h -> \"cards:\" + merchant + \":h\" + h).toArray(String[]::new);\nlong today = redis.pfcount(hours);                        // the union of 24 keys\nredis.pfmerge(\"cards:\" + merchant + \":day\", hours);       // or keep the union",
    "alt_lang": "kotlin",
    "alt_code": "val thisHour = redis.pfcount(hourKey)\nval hours = (0 until 24).map { \"cards:$merchant:h$it\" }.toTypedArray()\nval today = redis.pfcount(*hours)                     // the union of 24 keys\nredis.pfmerge(\"cards:$merchant:day\", *hours)          // or keep the union"},
   {"say": "Check the cost. A full HyperLogLog is 12,304 bytes, so 24 full hours are under 300 KB a shop and day. A quiet shop stays sparse: 3 cards took 27 bytes on the test Mac.",
    "lang": "", "code": ""},
   {"say": "Check the error. The estimate is off by about 0.81%, both ways. That is fine on a screen and wrong on a bill, which counts from the payments table.",
    "lang": "", "code": ""}
  ]
 },
 "lab": {
  "title": "Build a HyperLogLog, then count active cards with bitmaps",
  "minutes": 15,
  "needs": ["Docker"],
  "files": [f"{LAB}/main/java/sfz/cache/l04/TinyHyperLogLog.java", f"{LAB}/main/kotlin/sfz/cache/l04/CardActivity.kt"],
  "run": "./gradlew :redis:test --tests 'sfz.cache.l04.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 13 failed: 7 in `TinyHyperLogLogTest`, with no Docker, and 6 in `CardActivityTest`, on Redis in Docker.",
   "In `TinyHyperLogLog.java`, write `add`: hash, take the low p bits as the register, rank the other bits, keep the larger value.",
   "Write `merge`: keep the larger value of each register. Run the tests of `TinyHyperLogLogTest`.",
   "In `CardActivity.kt`, write `markActive`, `wasActive` and `activeCount` with `setbit`, `getbit` and `bitcount`.",
   "Write `activeOnAllDays` and `activeOnAnyDay` with `bitop` into a temporary key, deleted in `finally`. Run all 13 tests."
  ],
  "hints": [
   "Register: `(int) (h & ((1 << p) - 1))`. Other bits: `(h >>> p) | (1L << (64 - p))`. The extra 1 stops the count when the other bits are all 0.",
   "Registers are bytes. Compare with `rank <= registers[index]`, and store `(byte) rank`.",
   "`redis.bitop(BitOP.AND, tmp, *days.map(::keyFor).toTypedArray())`. Give the temporary key a `UUID`, so that two callers do not clash."
  ],
  "done_when": "All 13 tests in `sfz.cache.l04` pass."
 },
 "drill": {
  "title": "Write the add of a HyperLogLog from memory",
  "minutes": 5,
  "prompt": "Close the lab. You have `p`, a `byte[] registers` of size 2^p and a `hash64(String)` function. Write `boolean add(String element)`. It updates the right register and returns true if it changed. Then compare. Which bits pick the register, and why is there an extra 1 bit on top?",
  "answer": {"lang": "java", "src": DRILL_J, "alt": {"lang": "kotlin", "src": DRILL_K}}
 },
 "recap": [
  "A bitmap is a string read bit by bit. With small, dense card numbers, a million cards fit in 125,000 bytes, and BITCOUNT and BITOP count and combine days.",
  "A HyperLogLog counts different items in about 12 KB with a standard error of 0.81%. PFMERGE gives the exact union of the registers of several keys.",
  "A geo index is a sorted set whose score is a 52-bit geohash, so nearby points get nearby scores. Distances can be off by up to 0.5%.",
  "A Bloom filter's 0 is always right, and its 1 needs a check. Redis 8 ships it with JSON, time series and the Query Engine."
 ],
 "quiz": [
  {"q": "Card ids in the payments app are random 64-bit numbers. Why is `SETBIT cards:active:day1 <card id> 1` a bad idea?",
   "options": ["A bitmap holds a million bits at most",
               "SETBIT gets slower with each bit that is set",
               "The id is the position, and positions stop at 2^32 minus 1",
               "Redis never saves a bitmap to disk"],
   "answer": 2,
   "why": "The position sets the size of the string, and on the test Mac an offset of 4294967296 failed with `ERR bit offset is not an integer or out of range`. Give each card a small, dense number first. A bitmap is a string, saved like each other key."},
  {"q": "The HyperLogLog of a shop says 1,000,000 different cards today. What do you expect the true count to be?",
   "options": ["Usually within about 1% of it, above or below",
               "Exactly 1,000,000",
               "Any value from 900,000 to 1,100,000, all equally likely",
               "Always above 1,000,000"],
   "answer": 0,
   "why": "The standard error is 0.81%, and the error goes both ways. On the test Mac, 100,000 cards gave 101,058, and a million gave 992,165."},
  {"q": "You keep one HyperLogLog per shop and hour. How do you get the different cards of the day?",
   "options": ["Add up the 24 PFCOUNT results",
               "PFCOUNT the 24 keys together, or PFMERGE them",
               "Take the biggest hour",
               "Keep a set of card ids as well"],
   "answer": 1,
   "why": "A merge keeps the larger value of each register, which is the HyperLogLog of all the hours together. A card of two hours counts one time. The sum counts it two times."},
  {"q": "A Bloom filter of stolen fingerprints answers 0 for a card. What do you know?",
   "options": ["The card is on the list, so block it",
               "The card is probably not on the list, about 99.9% sure",
               "Nothing, because the filter is wrong both ways",
               "The fingerprint was never added"],
   "answer": 3,
   "why": "An add sets each bit of the item, so a 0 in any of them proves that it was never added. On the test Mac, each of a million added fingerprints answered 1. Only a 1 can be wrong: 503 of a million other fingerprints."},
  {"q": "A script calls `SETBIT big 800000000 1` on an empty key. What do other clients see?",
   "options": ["Nothing: SETBIT sets one bit",
               "They wait while Redis creates 100 MB, about 17 ms on the test Mac",
               "Redis refuses the offset",
               "Redis creates the bytes on a background thread"],
   "answer": 1,
   "why": "SETBIT creates each byte before the position, inside one command. On the test Mac it made a string of 100,000,001 bytes in 16.6 to 18.4 ms. One thread runs each command, so each other client waited.",
   "from": "cache-02"}
 ],
 "terms": [
  {"term": "Bitmap", "plain": "A string read as a row of bits, one yes or no per position, with SETBIT, GETBIT, BITCOUNT and BITOP."},
  {"term": "Cardinality", "plain": "The number of different items: a card that pays three times counts once."},
  {"term": "HyperLogLog", "plain": "A summary of fixed size that estimates the cardinality from the longest runs of zeros in the hashes of the items."},
  {"term": "Register", "plain": "One small counter of a HyperLogLog that keeps the highest rank it saw. Redis has 16,384 of them."},
  {"term": "Geohash", "plain": "A number made from the bits of latitude and longitude in turn, so nearby points get nearby numbers."},
  {"term": "Bloom filter", "plain": "A row of bits and several hash functions that answers \"never added\" for sure, or \"maybe\"."},
  {"term": "False positive", "plain": "A wrong \"maybe\": the filter says that an item is there, and it was never added."}
 ],
 "explain_back": {
  "prompt": "A shop owner asks why the number of different cards on her screen does not match the exact report. Does a sum of the hourly numbers fix it? Explain.",
  "answer": "The screen uses a HyperLogLog. It keeps the longest runs of zeros of the hashes in 16,384 registers, not the cards, so it fits in about 12 KB. Its estimate has a standard error of about 0.81%, above or below. The report counts each card in the payments table, so it is exact. A sum of the hourly numbers makes it worse: a card of three hours counts three times. Merge the hourly keys to count each card once, and use the payments table when the number must be exact."
 },
 "deeper": {
  "minutes": 10,
  "body": "The sparse form: a new HyperLogLog stores runs of empty registers in a few bytes. On the test Mac, 3 cards took 27 bytes and 1,000 cards took 1,908 bytes. At 10,000 cards the key was in the full form, 12,304 bytes.\n\nThe Bloom filter formulas come from the Redis docs. For n items at a false positive rate p, a filter needs `n × −ln(p) / ln(2)²` bits and `ceil(−ln(p) / ln(2))` hash functions. For a million items at 0.1%, that is about 14.4 million bits, 1.8 MB, close to the 1,977,672 bytes on the test Mac.\n\nA filter that fills up grows: the docs say that Redis stacks a new sub-filter on top, and a check then reads each sub-filter. On the test Mac, BF.ADD created a filter with the defaults, and it held 14 sub-filters after a million adds. It gave 9,735 false answers in a million checks. Reserve the size that you expect."
 },
 "sources": [
  {"title": "SETBIT (Redis docs)", "url": SETBIT},
  {"title": "HyperLogLog (Redis docs)", "url": HLL},
  {"title": "GEOADD (Redis docs)", "url": GEOADD},
  {"title": "Bloom filter (Redis docs)", "url": BLOOM},
  {"title": "Redis 8.0.0 release notes", "url": R80}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/cache04_stage.py), added by another agent
from cache04_stage import STAGE
L["stage"] = STAGE

out = ROOT / "content/lessons/cache-04.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
