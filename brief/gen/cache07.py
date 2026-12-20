"""Lesson cache-07, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/cache07.py

The running example: the shop `m-17` changes its name from `Fietsen Utrecht` (version 1) to `Velo Utrecht` (version 2),
and Redis keeps a copy under `merchant:{m-17}`, the data of the lab (labs/redis/src/main/kotlin/sfz/cache/l07/). Each
number and each output in the text comes from a run on the test Mac (Apple M2 Max, Redis 8.10.3 in Docker) or from a
source that the text names. The runs are listed in brief/retrofit/cache-07.md. This lesson is a pairs lesson: each Java
sample has its Kotlin twin. No stage: another agent adds it later.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, compare, figure

read = lambda p: (ROOT / p).read_text()
DEMO_J = "labs/redis/src/demo/java/sfz/cache/l07/demo/StaleSetDemo.java"
DEMO_K = "labs/redis/src/demo/kotlin/sfz/cache/l07/demo/StaleSetDemo.kt"
MEMCACHE = "https://www.usenix.org/system/files/conference/nsdi13/nsdi13-final170_update.pdf"
META = "https://engineering.fb.com/2022/06/08/core-infra/cache-made-consistent/"
UBER = "https://www.uber.com/blog/how-uber-serves-over-40-million-reads-per-second-using-an-integrated-cache/"
EVAL = "https://redis.io/docs/latest/develop/programmability/eval-intro/"


def cli(title, src):
    """The redis-cli lines of a try box: the learner types them, so they live here and not in the lab."""
    return {"lang": "text", "title": title, "src": src.strip() + "\n"}



# ------------------------------------------------------------------ part 1
S0 = """After a save, delete the cached copy with `DEL`. Do not write the new value with `SET`. Two `SET`s from two servers can arrive in the wrong order, and two `DEL`s cannot do harm in any order.

The example of this lesson is one shop, `m-17`. Its row in the database has a name and a version. The owner renames the shop from `Fietsen Utrecht` (version 1) to `Velo Utrecht` (version 2). Redis keeps a copy of the name under `merchant:{m-17}`. As in the lesson "Caching patterns and stampedes", a miss reads the row and stores it with `EX 3600`.

Why not `SET` the new name after each save? Two servers rename the shop at almost the same moment:

1. Writer A commits `Fietsen Utrecht`. Writer B commits `Velo Utrecht` 1 ms later, so the database keeps B's name.
2. Each writer sends `SET` with its own name. Server A stalls, so its `SET` arrives second.
3. Redis keeps the last `SET` that arrived: A's old name.

Redis sees the order in which commands arrive. It does not see the order of the commits. Nobody gets an error. This is a dual write: one change, written separately to two systems, with nothing that keeps them in step.

A `DEL` carries no value. Two deletes in any order leave the same empty key, and the next reader loads the row that the database committed last. The memcache paper of Facebook (Nishtala and others, NSDI 2013) gives this reason: deletes are idempotent.

On the test Mac, the box replays the two writers. After the two `SET`s, `GET` returned `"Fietsen Utrecht"`, the name of the writer that committed first. After two `DEL`s, `GET` returned `(nil)`.

A delete closes this gap. Two gaps stay open: a slow reader, and a server that crashes before its delete. The next parts close them.

Next action: start Redis, and run the first three lines of the box."""


def panel(update):
    def draw(s, x, y):
        if update:
            s.card(x + 10, y, 140, 46, "SET Velo", "sky", sub="B, lands first")
            s.card(x + 170, y, 140, 46, "SET Fietsen", "sky", sub="A, lands second")
            s.card(x + 70, y + 90, 180, 46, "Fietsen Utrecht", "acc", sub="Redis keeps the last")
        else:
            s.card(x + 10, y, 140, 46, "DEL", "sky", sub="B, lands first")
            s.card(x + 170, y, 140, 46, "DEL", "sky", sub="A, lands second")
            s.card(x + 70, y + 90, 180, 46, "(empty)", "butter", sub="next read loads Velo")
        s.line(x + 80, y + 50, x + 125, y + 84, "ln", True)
        s.line(x + 240, y + 50, x + 195, y + 84, "ln", True)
    return draw


L0 = ("Two versions of one race between two writers. With SET on each save, B's SET of Velo arrives first and A's SET "
      "of Fietsen arrives second, so Redis keeps Fietsen Utrecht, the older name. With DEL on each save, the two DELs "
      "leave the key empty in any order, and the next read loads Velo Utrecht from the database.")
V0 = [("SET on each save", panel(True)), ("DEL on each save", panel(False))]
FIG0 = figure(
    "Two SETs can land out of order; two DELs cannot",
    "The commands of two writers as they reach Redis. Writer B committed last, so the database holds `Velo Utrecht`.",
    compare(L0, 140, *V0), compare(L0, 140, *V0, wide=False),
    "Box 1 on the test Mac: `GET` returned `\"Fietsen Utrecht\"` after the two SETs, and `(nil)` after the two DELs.")

TRY0 = cli("at the redis-cli prompt", """
SET merchant:{m-17} "Velo Utrecht"
SET merchant:{m-17} "Fietsen Utrecht"
GET merchant:{m-17}
DEL merchant:{m-17}
DEL merchant:{m-17}
GET merchant:{m-17}
""")

# ------------------------------------------------------------------ part 2 (the video "stale-set" sits here)
S1 = """A reader that reads the row before the commit, and stores it after the delete, puts the old name back for the full TTL. The memcache paper calls this race a stale set.

Storing a copy after a miss is a fill. The race needs three actors and one empty key:

1. Reader A misses on `merchant:{m-17}`, and reads version 1, `Fietsen Utrecht`, from the database. Then it stalls before its fill.
2. The writer commits version 2, `Velo Utrecht`, and sends `DEL`. The key is still empty, so the delete removes nothing.
3. Reader A wakes up and sends `SET ... EX 3600` with version 1.
4. Reader B, and each reader after it, gets `Fietsen Utrecht`.

No save comes later to delete it. The save that had to delete it is already over. So the old name stays until the TTL ends, one hour here.

Two things must both occur: the read of A comes before the commit, and the fill of A comes after the delete. A garbage-collection pause or a wait for a database connection can stretch that gap. So the race is rare for one request, and frequent across many millions.

Meta describes the same race in the post "Cache made consistent" (2022). A fill of `x=42` was on its way when `x` changed to 43. The post says that the cache then kept 42 "indefinitely". Meta's cache TAO serves more than one quadrillion queries a day, so a rare race occurs many times a day there.

Here the TTL limits the damage to one hour. For a name on a receipt, that is a nuisance. For a flag that suspends a shop for fraud, it is one hour of payments that the system must refuse and accepts.

The lab does not wait for a lucky pause. A hook runs between the read and the fill, and two `CountDownLatch`es hold reader A there until the writer is done. On the test Mac, `StaleSetDemo` gave the same order in three runs. Race 1 printed `DEL: 0 keys deleted`, and then reader B read `Fietsen Utrecht` from an entry with 3600 s left.

Next action: before you run the demo, write which of its four races end stale."""


def fig1(wide):
    return sequence(
        "Sequence with four parties. Reader A sends GET to Redis and gets nil, reads version 1 from the database, and "
        "pauses. The writer commits version 2 in the database and sends DEL to Redis, which answers 0 keys. Then reader "
        "A sends SET of version 1 with EX 3600, and Redis keeps version 1 for one hour.",
        [(("Reader A", "Reader A"), "sky"), ("Writer", "sky"), ("Redis", "butter"), (("Database", "DB"), "lilac")],
        [("call", 0, 2, "GET"), ("reply", 2, 0, "nil"), ("call", 0, 3, ("SELECT", "read")),
         ("reply", 3, 0, ("v1 Fietsen", "v1")), ("note", 0, "pause", "stone"),
         ("call", 1, 3, ("UPDATE v2, COMMIT", "COMMIT v2")), ("call", 1, 2, "DEL"), ("reply", 2, 1, ("0 keys", "0")),
         ("call*", 0, 2, ("SET v1 EX 3600", "SET v1")), ("note", 2, ("v1 for one hour", "v1, 1 h"), "butter")],
        wide=wide)


FIG1 = figure(
    "The fill of reader A lands after the DEL",
    "The messages of the stale set, from the top to the bottom. The pause can be a GC pause or a wait for a connection.",
    fig1(True), fig1(False),
    "The order of race 1 of `StaleSetDemo` on the test Mac: `DEL: 0 keys deleted`, then `SET Fietsen Utrecht EX 3600: OK`.")

TRY1 = {"lang": "java", "title": "StaleSetDemo.java", "src": read(DEMO_J), "file": DEMO_J,
        "run": "./gradlew :redis:demo -Pmain=sfz.cache.l07.demo.StaleSetDemo",
        "alt": {"lang": "kotlin", "title": "StaleSetDemo.kt", "src": read(DEMO_K), "file": DEMO_K,
                "run": "./gradlew :redis:demo -Pmain=sfz.cache.l07.demo.StaleSetDemoKt"}}

# ------------------------------------------------------------------ part 3
S2 = """Give each miss a lease: a token that the reader must show to fill, and that the writer's delete takes away. Then the late fill of reader A is refused.

The lease is the fix of the memcache paper. On a miss, memcache gives the reader a 64-bit token for that key. The fill must carry the token, and a delete of the key cancels it. So a fill that started before the save fails.

Redis has no lease command, but it has the parts:

1. On a miss, the reader runs `SET lease:{m-17} <token> NX PX 10000`. `NX` stores the token only if the key does not exist, so one reader gets the lease. `PX 10000` frees the lease of a crashed reader after 10 seconds.
2. After its commit, the writer runs `DEL merchant:{m-17} lease:{m-17}`: one command for both keys.
3. To fill, the reader checks that the lease still holds its token, and then sets the value.

Step 3 needs the check and the `SET` without a gap, or a delete can land between them. So the fill is a Lua script, sent with `EVAL`. Redis runs each command on one thread, and it runs a full script as one command, as the docs on scripting say. The script has four lines:

```text
if redis.call('GET', KEYS[2]) ~= ARGV[1] then return 0 end
redis.call('SET', KEYS[1], ARGV[2], 'EX', ARGV[3])
redis.call('DEL', KEYS[2])
return 1
```

`KEYS[1]` is the copy, `KEYS[2]` is the lease, and `ARGV[1]` is the token. `~=` means "not equal".

On the test Mac, race 2 of `StaleSetDemo` printed `DEL value and lease: 1 keys deleted`. The one key was the lease, because the copy did not exist yet. Then the fill of A printed `refused, the lease is gone`, and reader B stored `Velo Utrecht`.

A lease also stops a stampede. One reader for each key holds the lease, and the others wait some milliseconds for its value. Memcache gives one token for each key every 10 seconds. In the paper, the peak database rate for keys with many misses fell from 17,000 to 1,300 queries a second. That is a number from the paper, not from a run here.

Next action: run the first three lines of the box, and read which reader holds the lease."""


def fig2(wide):
    return sequence(
        "Sequence with three parties. Reader A sends SET lease t-A NX to Redis and gets OK, then reads version 1 and "
        "pauses. The writer commits and sends DEL of the value and the lease, and Redis answers 1 key. Reader A sends "
        "its fill with t-A, and Redis answers 0: refused.",
        [("Reader A", "sky"), ("Writer", "sky"), ("Redis", "butter")],
        [("call", 0, 2, ("SET lease t-A NX PX 10000", "SET lease t-A NX")), ("reply", 2, 0, "OK"),
         ("note", 0, ("reads v1, pauses", "reads v1"), "stone"),
         ("call", 1, 2, ("DEL value, lease", "DEL both")), ("reply", 2, 1, ("1 key: the lease", "1 key")),
         ("call", 0, 2, ("EVAL fill with t-A", "fill, t-A")), ("reply*", 2, 0, ("0: refused", "0: refused"))],
        wide=wide)


FIG2 = figure(
    "The DEL takes the lease, so the late fill fails",
    "The same race with a lease, from the top to the bottom. The database is not shown: reader A reads version 1 there.",
    fig2(True), fig2(False),
    "Race 2 of `StaleSetDemo` on the test Mac. After the refusal, reader B took lease `t-B` and stored `Velo Utrecht`.")

FILL = "\"if redis.call('GET', KEYS[2]) ~= ARGV[1] then return 0 end redis.call('SET', KEYS[1], ARGV[2], 'EX', 3600) redis.call('DEL', KEYS[2]) return 1\""
TRY2 = cli("at the redis-cli prompt", f"""
DEL merchant:{{m-17}} lease:{{m-17}}
SET lease:{{m-17}} t-A NX PX 10000
SET lease:{{m-17}} t-B NX PX 10000
DEL merchant:{{m-17}} lease:{{m-17}}
EVAL {FILL} 2 merchant:{{m-17}} lease:{{m-17}} t-A "Fietsen Utrecht"
GET merchant:{{m-17}}
SET lease:{{m-17}} t-B NX PX 10000
EVAL {FILL} 2 merchant:{{m-17}} lease:{{m-17}} t-B "Velo Utrecht"
GET merchant:{{m-17}}
EXISTS lease:{{m-17}}
""")

# ------------------------------------------------------------------ part 4
S3 = """Store the version of the row with the copy, and let a write into the cache succeed only if the cache holds nothing newer. When you delete, leave a tombstone: the version with no name.

A lease protects fills that start with a miss. Other writes into the cache do not start with a miss. Examples: a writer that stores the new value, or a program that copies each change from the log. For these, compare versions.

The database already orders the changes of a row. The lab table adds 1 to the version at each save. Uber uses the time of the last update of the row. Keep the copy as a Redis hash, `{ver: 1, name: Fietsen Utrecht}`, and fill through a script:

```text
local seen = tonumber(redis.call('HGET', KEYS[1], 'ver'))
if seen and seen > tonumber(ARGV[1]) then return 0 end
redis.call('HSET', KEYS[1], 'ver', ARGV[1], 'name', ARGV[2])
redis.call('EXPIRE', KEYS[1], 3600)
return 1
```

With versions, a `SET` on each save is safe again: the late `SET` of writer A carries an older version, and the script refuses it. Uber's CacheFront does this in front of its database Docstore. A Lua script writes a row into Redis only if its timestamp is newer. The post reports more than 40 million requests a second.

The check has a hole. It refuses an old fill only while the cache still holds the newer version. A plain `DEL` removes version 2, so the fill of version 1 finds nothing to compare with. An eviction opens the same hole. On the test Mac, race 3 of `StaleSetDemo` showed it: `fill v1 if newer: stored`, and reader B read the old name.

So the writer replaces the entry with a tombstone, `{ver: 2}`, with a TTL of 10 seconds. That is longer than the slowest fill can take. A reader treats a tombstone as a miss, because it has no name. In race 4, the fill of version 1 printed `refused, the cache has seen v2`, and reader B then stored version 2.

Next action: run the box, and predict the reply of the second `EVAL` before you press Enter."""


def entry(tomb):
    def draw(s, x, y):
        if tomb:
            s.card(x + 70, y, 180, 46, "ver 2, no name", "acc", sub="tombstone, 10 s")
            s.card(x + 70, y + 96, 180, 46, "refused", "mint", sub="1 is less than 2")
        else:
            s.card(x + 70, y, 180, 46, "(empty)", "butter", sub="DEL removed ver 2")
            s.card(x + 70, y + 96, 180, 46, "stored: v1", "stone", sub="nothing to compare")
        s.line(x + 160, y + 50, x + 160, y + 89, "ln", True)
        s.text(x + 168, y + 76, "fill of v1", "cap mute", "start")
    return draw


L3 = ("Two versions of the stale set with a version check. After a plain DEL the entry is empty, so the late fill of "
      "version 1 has nothing to compare with and is stored. After a tombstone, the entry holds version 2 with no name, "
      "so the fill of version 1 is refused.")
V3 = [("Version check, plain DEL", entry(False)), ("Version check, tombstone", entry(True))]
FIG3 = figure(
    "A tombstone keeps v2, so the old fill fails",
    "What Redis holds when the late fill of version 1 arrives, and what the fill script does with it.",
    compare(L3, 142, *V3), compare(L3, 142, *V3, wide=False),
    "Races 3 and 4 of `StaleSetDemo` on the test Mac, and the last lines of box 4, which also show the hole.")

V_FILL = "\"local seen = tonumber(redis.call('HGET', KEYS[1], 'ver')) if seen and seen > tonumber(ARGV[1]) then return 0 end redis.call('HSET', KEYS[1], 'ver', ARGV[1], 'name', ARGV[2]) redis.call('EXPIRE', KEYS[1], 3600) return 1\""
V_TOMB = "\"local seen = tonumber(redis.call('HGET', KEYS[1], 'ver')) if seen and seen > tonumber(ARGV[1]) then return 0 end redis.call('DEL', KEYS[1]) redis.call('HSET', KEYS[1], 'ver', ARGV[1]) redis.call('PEXPIRE', KEYS[1], ARGV[2]) return 1\""
TRY3 = cli("at the redis-cli prompt", f"""
DEL merchant:{{m-17}}
EVAL {V_TOMB} 1 merchant:{{m-17}} 2 10000
HGETALL merchant:{{m-17}}
EVAL {V_FILL} 1 merchant:{{m-17}} 1 "Fietsen Utrecht"
EVAL {V_FILL} 1 merchant:{{m-17}} 2 "Velo Utrecht"
HGETALL merchant:{{m-17}}
DEL merchant:{{m-17}}
EVAL {V_FILL} 1 merchant:{{m-17}} 1 "Fietsen Utrecht"
HGET merchant:{{m-17}} name
""")

# ------------------------------------------------------------------ part 5
S4 = """Take the deletes from the log of the database, not from the server that saved. Keep a TTL on each entry for the errors that remain, and keep the answers that must be right in the database.

A server can die between `COMMIT` and `DEL`: the kernel kills it for its memory, or a deploy restarts it. The commit stays, the delete never runs, and the old copy lives until its TTL ends. One change reached one of the two systems.

The database already writes each committed change, in commit order, to its own log. PostgreSQL calls it the write-ahead log, and MySQL calls it the binlog. A separate program that reads this log and sends a `DEL` for each change cannot skip a commit. A crash of the server that saved does not matter. This is change data capture (CDC).

Two real systems do this:

- In the memcache paper, a daemon called mcsqueal runs on each database. It reads the committed SQL statements, takes the keys to delete, and sends the deletes to the caches of the region. Only 4% of these deletes found data to remove, so a spare delete costs little.
- Uber's CacheFront reads the MySQL binlog with a program called Flux. The post says that the cache became consistent within seconds of the change, and 99.99% consistent.

CDC does not end the earlier races. Its deletes arrive after the commit, and fills of readers still land between them. That is why Uber sends each write into Redis, from either path, through the version check.

Measure how often the cache is wrong. Meta's program Polaris acts as a client, finds a cache that disagrees with the database, and checks it again after one, five or ten minutes. With the bugs that this found, TAO went from six nines to ten nines of cache writes that agree with the database.

Keep the TTL. It fixes none of these races. It limits how long a wrong copy lives when a log reader falls behind or a version check has a bug. Uber's default TTL is five minutes.

So leases, versions and CDC make a wrong copy rare and short. They do not make it impossible. For the flag that suspends a shop, the payment check reads the database.

Next action: find one cached value in your own service, and write its TTL and who deletes it."""


def fig4(wide):
    return sequence(
        "Sequence with four parties. The app server sends UPDATE and COMMIT to the database, and then crashes before its "
        "DEL. The CDC reader reads the log of the database and gets the change of m-17. Then the CDC reader sends DEL "
        "merchant m-17 to Redis.",
        [(("App server", "App"), "sky"), (("Database", "DB"), "lilac"), (("CDC reader", "CDC"), "mint"), ("Redis", "butter")],
        [("call", 0, 1, ("UPDATE, COMMIT", "COMMIT")), ("note", 0, ("crash before DEL", "crash"), "stone"),
         ("call", 2, 1, ("read the log", "read log")), ("reply", 1, 2, ("m-17 changed", "m-17")),
         ("call*", 2, 3, ("DEL merchant:{m-17}", "DEL"))],
        wide=wide)


FIG4 = figure(
    "The CDC reader sends the DEL that the crash lost",
    "The messages when the app server dies between its commit and its delete, from the top to the bottom.",
    fig4(True), fig4(False),
    "Not measured. The design of mcsqueal (memcache paper, section 4.1) and of Flux in Uber's CacheFront post.")

# ------------------------------------------------------------------ code from the lab, for the compare and the drill


def block(path, start, end_marker, after, same_indent=False):
    """From the line with `start` to the first line equal to `end_marker` after it (stripped), both kept."""
    lines = read(path).splitlines()
    i = next(k for k, l in enumerate(lines) if start in l)
    ind = len(lines[i]) - len(lines[i].lstrip())
    j = next(k for k in range(i + after, len(lines)) if lines[k].strip() == end_marker and (not same_indent or len(lines[k]) - len(lines[k].lstrip()) == ind))
    out = lines[i:j + 1]
    pad = min(len(l) - len(l.lstrip()) for l in out if l.strip())
    return "\n".join(l[pad:] for l in out) + "\n"


LEASE_J = block(DEMO_J, "static final Cache LEASED", "};", 1, True)
LEASE_K = block(DEMO_K, "private object Leased", "}", 1, True)
FILL_J = block(DEMO_J, "static final String FILL_WITH_LEASE", "\"\"\";", 1)
FILL_K = block(DEMO_K, "private val FILL_WITH_LEASE", "\"\"\".trimIndent()", 1)

# ------------------------------------------------------------------ the record
L = {
 "id": "cache-07",
 "format": 2,
 "title": "Keeping a cache honest: invalidation, leases and consistency",
 "minutes": 55,
 "goal": "By the end, you can make a late fill put an old copy back into Redis, and stop it with a lease or a version. You can also say what change data capture and a TTL add.",
 "before": [
  {"id": "cache-06", "idea": "Cache-aside: a miss reads the row and stores it with a TTL, and a save commits and then deletes the copy."},
  {"id": "cache-02", "idea": "Redis runs each command on one thread, so a command never stops halfway for another client."}
 ],
 "warmup": {
  "q": "Redis holds no copy of `m-17`. Reader A misses, reads `Fietsen Utrecht` and stalls. The writer commits `Velo Utrecht` and sends `DEL`. Then A sends `SET ... EX 3600`. What does the next reader get?",
  "options": ["`Velo Utrecht`, because the DEL came after the commit",
              "`Fietsen Utrecht`, for up to one hour",
              "Nothing, because Redis refuses a SET right after a DEL",
              "`Velo Utrecht`, because Redis compares the two writes"],
  "answer": 1,
  "why": "On the test Mac, race 1 of `StaleSetDemo` printed `DEL: 0 keys deleted`, then reader B read `Fietsen Utrecht` from an entry with 3600 s left. The delete ran while the key was empty, and Redis keeps no trace of a delete. This race is the stale set."
 },
 "sections": [
  {"h": "Delete the copy, do not update it", "body": S0, "figure": FIG0,
   "refs": [{"title": "Nishtala et al.: Scaling Memcache at Facebook (NSDI 2013)", "url": MEMCACHE, "kind": "read"}],
   "try": {"title": "Two SETs out of order, then two DELs", "minutes": 2,
    "steps": ["From the `labs` folder, start Redis: `docker compose -f env/redis.yml up -d --wait`.",
              "Open its prompt: `docker compose -f env/redis.yml exec redis redis-cli`.",
              "Run the first three lines: B's SET, then the late SET of A, then GET.",
              "Write what the last GET prints. Then run the last three lines."],
    "code": TRY0,
    "expect": "```text\nOK\nOK\n\"Fietsen Utrecht\"\n(integer) 1\n(integer) 0\n(nil)\n```\n\nThe GET returns the name of writer A, although writer B committed last. The second DEL finds nothing and returns 0, and the key stays empty for the next reader."}},
  {"h": "The stale set: a late fill wins", "body": S1, "figure": FIG1,
   "refs": [{"title": "Meta engineering: Cache made consistent (2022)", "url": META, "kind": "read"}],
   "try": {"title": "Run the race four times", "minutes": 4,
    "steps": ["Keep Redis from part 1. From `labs`, run the Java or the Kotlin command of the box.",
              "The demo uses port 6379. To use another port, set `REDIS_PORT` before the command.",
              "For each race, write `stale` or `fresh` before you read its last line.",
              "In race 1, find the line where the DEL removes nothing."],
    "code": TRY1,
    "expect": "Race 1 of the Java run on the test Mac:\n\n```text\n1. cache-aside, DEL after the commit\n  A  GET: miss. SELECT: Fietsen Utrecht (v1)\n  W  UPDATE: Velo Utrecht (v2). COMMIT\n  W  DEL: 0 keys deleted\n  A  SET Fietsen Utrecht EX 3600: OK\n  B  reads: Fietsen Utrecht  (STALE: the database says Velo Utrecht, and the entry lives 3600 s more)\n```\n\nRaces 1 and 3 end stale. Races 2 and 4 end with `B  reads: Velo Utrecht  (fresh)`. Three Java runs and one Kotlin run printed the same lines, because the latches fix the order."}},
  {"h": "A lease that the delete takes away", "body": S2, "figure": FIG2,
   "refs": [{"title": "Nishtala et al.: Scaling Memcache at Facebook (NSDI 2013), section 3.2.1", "url": MEMCACHE, "kind": "read"},
            {"title": "Scripting with Lua (Redis docs)", "url": EVAL, "kind": "docs"}],
   "try": {"title": "Take a lease, lose it to a write", "minutes": 3,
    "steps": ["At the redis-cli prompt, run the first three lines. Reader A asks with `t-A`, reader B with `t-B`.",
              "Run the writer's DEL, then the fill of A. Write what the GET after it prints.",
              "Run the rest: B takes a new lease and fills version 2."],
    "code": TRY2,
    "expect": "```text\n(integer) 0\nOK\n(nil)\n(integer) 1\n(integer) 0\n(nil)\nOK\n(integer) 1\n\"Velo Utrecht\"\n(integer) 0\n```\n\nThe first DEL prints 1 if an earlier box left the key. B's first try prints `(nil)`: A holds the lease. The writer's DEL deletes 1 key, the lease. The fill of A returns 0, and GET finds nothing. B fills, and its script gives the lease back, so EXISTS prints 0."}},
  {"h": "Versions, and the tombstone", "body": S3, "figure": FIG3,
   "refs": [{"title": "Uber: How Uber serves over 40 million reads per second using an integrated cache (2024)", "url": UBER, "kind": "read"}],
   "try": {"title": "A tombstone refuses an old fill", "minutes": 3,
    "steps": ["Run the first three lines. The writer leaves a tombstone of version 2. `HGETALL` prints each field.",
              "Run the two fills: version 1 from a slow reader, then version 2.",
              "Run the last three lines: a DEL removes the entry, and version 1 arrives."],
    "code": TRY3,
    "expect": "```text\n(integer) 1\n(integer) 1\n1) \"ver\"\n2) \"2\"\n(integer) 0\n(integer) 1\n1) \"ver\"\n2) \"2\"\n3) \"name\"\n4) \"Velo Utrecht\"\n(integer) 1\n(integer) 1\n\"Fietsen Utrecht\"\n```\n\nThe first DEL prints 0 if no earlier box left the key. The tombstone refuses version 1 and accepts version 2. After the plain DEL, the fill of version 1 is stored, and the old name is back."}},
  {"h": "A crash before the delete", "body": S4, "figure": FIG4,
   "refs": [{"title": "Nishtala et al.: Scaling Memcache at Facebook (NSDI 2013), section 4.1", "url": MEMCACHE, "kind": "read"},
            {"title": "Uber: How Uber serves over 40 million reads per second using an integrated cache (2024)", "url": UBER, "kind": "read"},
            {"title": "Meta engineering: Cache made consistent (2022)", "url": META, "kind": "read"}]}
 ],
 "analogy": "Picture the café notebook with a sticky note by the till that holds the name of a shop. A colleague copies the line, takes a phone call, and sticks his note up after the manager took the old note down: the stale set. A lease is your initials on the empty place on the board. The manager who changes the notebook rubs them out, and a note goes up only next to your initials. A tombstone is a blank note with only \"line 2\" on it. The picture breaks at the board: a person remembers that a note came down a minute ago, and Redis forgets a deleted key at once.",
 "in_your_world": "You meet this in each service that caches a row of a database: a merchant profile, a feature flag, a price, a permission. Search your code for a `set` of a cached value after a save, and change it to a `del`. Ask who deletes the copy when the server dies after its commit: if nobody does, the TTL is your only fix. For a value that blocks money, such as a fraud flag, read the database in the payment path.",
 "mistake": "The usual mistake is to think that a delete after the commit keeps the cache correct. It closes the race between two writers. It leaves the stale set, and it leaves a crash between the commit and the delete. A second delete some milliseconds later only makes the gap smaller. Make Redis able to refuse a late fill, with a lease or a version and a tombstone, and keep a TTL on each entry.",
 "compare": {
  "title": "A cache with a lease, in Java and Kotlin",
  "java": {"title": "StaleSetDemo.java", "src": FILL_J + "\n" + LEASE_J},
  "kotlin": {"title": "StaleSetDemo.kt", "src": FILL_K + "\n" + LEASE_K},
  "note": "The two versions send the same commands: GET, on a miss `SET ... NX PX 10000` for the lease, and one EVAL for the fill. The writer sends one DEL with the value and the lease. Jedis returns the script result as a `Long`, so Java compares with `Long.valueOf(1)` and Kotlin with `1L`. On the test Mac, the two printed the same lines for race 2."
 },
 "worked": {
  "title": "A version check with tombstones, in two scripts",
  "steps": [
   {"say": "Keep each entry as a hash with the version and the name. A reader asks only for the name. A tombstone is the same hash with a version and no name, so it reads as a miss.", "lang": "text",
    "code": "HSET merchant:{m-17} ver 1 name \"Fietsen Utrecht\"     # a value: version 1\nHGET merchant:{m-17} name                             # \"Fietsen Utrecht\"\nDEL merchant:{m-17}\nHSET merchant:{m-17} ver 2                            # a tombstone for version 2\nHGET merchant:{m-17} name                             # (nil): a miss"},
   {"say": "The fill writes only if the cache saw no newer version. Equal versions pass, so a fill of version 2 replaces a tombstone of version 2. A fill on an empty key always passes: that is the hole.", "lang": "text",
    "code": "local seen = tonumber(redis.call('HGET', KEYS[1], 'ver'))\nif seen and seen > tonumber(ARGV[1]) then return 0 end\nredis.call('HSET', KEYS[1], 'ver', ARGV[1], 'name', ARGV[2])\nredis.call('EXPIRE', KEYS[1], 3600)\nreturn 1"},
   {"say": "The writer replaces the entry with a tombstone of the version that it committed. The TTL of the tombstone must be longer than the slowest time from a read to its fill. The demo uses 10 seconds.", "lang": "text",
    "code": "local seen = tonumber(redis.call('HGET', KEYS[1], 'ver'))\nif seen and seen > tonumber(ARGV[1]) then return 0 end\nredis.call('DEL', KEYS[1])\nredis.call('HSET', KEYS[1], 'ver', ARGV[1])        -- a version and no name\nredis.call('PEXPIRE', KEYS[1], ARGV[2])            -- longer than the slowest fill\nreturn 1"},
   {"say": "Replay the race with the two scripts. The late fill of version 1 meets the tombstone of version 2 and returns 0. Box 4 gave these replies on the test Mac.", "lang": "text",
    "code": "writer:   tombstone ver 2       -> 1   entry {ver: 2}\nreader A: fill ver 1            -> 0   refused, 2 > 1\nreader B: fill ver 2            -> 1   entry {ver: 2, name: Velo Utrecht}"}
  ]
 },
 "lab": {
  "title": "Make the stale set on purpose, then close it with a lease",
  "minutes": 12,
  "needs": ["Docker"],
  "files": ["labs/redis/src/main/kotlin/sfz/cache/l07/StaleSetRace.kt", "labs/redis/src/main/java/sfz/cache/l07/LeasedMerchantCache.java"],
  "run": "./gradlew :redis:test --tests 'sfz.cache.l07.*'",
  "steps": [
   "Run the tests from the `labs` folder. Testcontainers starts Redis 8.10. On the test Mac, all 11 failed: 3 in `StaleSetRaceTest` and 8 in `LeasedMerchantCacheTest`.",
   "In `StaleSetRace.kt`, write `run` from its KDoc: two `CountDownLatch`es, reader A on its own thread, and the writer in between.",
   "In `LeasedMerchantCache.java`, write the `FILL` script, then `afterWrite` with one DEL of the two keys, then `get`.",
   "Run all 11 tests. The test of the third race of `StaleSetRaceTest` needs the lease cache too."
  ],
  "hints": [
   "Reader A's cache is `pods.cache { atFill.countDown(); writerDone.await(5, SECONDS) }`. The second cache is `pods.cache {}`.",
   "`redis.set(leaseKey(id), token, SetParams.setParams().nx().px(lease.toMillis()))` returns null when another reader holds the lease.",
   "From Java, read a Kotlin property through its getter: `row.getName()`."
  ],
  "done_when": "All 11 tests in `sfz.cache.l07` pass."
 },
 "drill": {
  "title": "The lease fill from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write the fill script that stores a value only while the lease holds the token of the caller. Then write the read path that takes the lease on a miss and calls the script, and the write path. Compare with the answer.",
  "answer": {"lang": "java", "src": FILL_J + "\n" + LEASE_J, "alt": {"lang": "kotlin", "src": FILL_K + "\n" + LEASE_K}}
 },
 "recap": [
  "After a save, delete the copy: two SETs from two servers can land out of commit order, and two DELs leave the same empty key.",
  "The stale set: a reader that reads before the commit and fills after the delete puts the old value back for the full TTL.",
  "A lease refuses the late fill: `SET ... NX PX` on a miss, one DEL of both keys on a save, a Lua fill that checks the token.",
  "A version check refuses a fill older than a version that the cache holds, so the writer leaves a tombstone, not an empty key.",
  "Change data capture takes the deletes from the database log, a TTL limits each error, and answers that must be right come from the database."
 ],
 "quiz": [
  {"q": "Two servers rename `m-17` some milliseconds apart. Each commits, and then sends `SET merchant:{m-17} <its name>`. The database keeps the second rename. What can Redis keep?",
   "options": ["Always the second rename, in the order of the commits", "Either name, because the last SET to arrive stays",
               "No name, because Redis refuses two quick SETs", "Always the first rename, until its TTL ends"],
   "answer": 1,
   "why": "Redis sees the order in which commands arrive, not the order of the commits. In box 1, the late SET of writer A left `Fietsen Utrecht`. A DEL on each save, or a version check, removes this race."},
  {"q": "A cache uses leases. Reader A takes the lease and stalls. The writer commits and runs `DEL merchant:{m-17} lease:{m-17}`. Reader B then misses. What occurs next?",
   "options": ["B waits for the fill of A, and both get the old row", "A's fill succeeds, because A took its lease first",
               "B takes a new lease and fills the new row; A's fill is refused", "B reads the database, but cannot fill for 10 seconds"],
   "answer": 2,
   "why": "The DEL removed the lease of A, so the `SET ... NX` of B succeeds. When the fill of A runs, the lease key holds the token of B or nothing, so the script returns 0. Race 2 of the demo printed this order."},
  {"q": "A cache stores `{ver, name}` and fills only if the cache holds no newer version. The writer commits version 2 and runs a plain `DEL`. A late fill of version 1 arrives. What does the cache hold?",
   "options": ["Version 1, because nothing newer is left to compare with", "Nothing, because the check refuses version 1",
               "Version 2, because the script reloads the row", "An error, because the key was deleted"],
   "answer": 0,
   "why": "The check refuses only versions older than one that the cache still holds. The DEL removed version 2, so race 3 of the demo printed `fill v1 if newer: stored`. A tombstone keeps the version and closes the hole."},
  {"q": "A team sets a TTL of 24 hours on cached prices, and deletes the copy after each commit. Pods are often killed during deploys. What is the risk?",
   "options": ["None, because the delete runs after each commit", "A price is wrong for 24 hours at most, then Redis corrects it",
               "Redis refuses writes for keys with a long TTL", "A pod killed between commit and DEL leaves an old price for up to a day"],
   "answer": 3,
   "why": "A crash after the commit skips the delete, so only the TTL ends the old copy. Change data capture takes the delete from the database log, and a shorter TTL limits the damage. Uber uses five minutes by default.",
   "from": "cache-06"},
  {"q": "A payment service caches a flag that suspends a shop for fraud. It uses leases, versions and CDC. Where must the payment check read the flag?",
   "options": ["From Redis, because the three fixes make it exact", "From the database, because a wrong copy is rare, not impossible",
               "From Redis, but only with a TTL under one second", "From the CDC stream, because it has each change"],
   "answer": 1,
   "why": "Leases, versions and CDC make a wrong copy rare and short. Meta's own numbers count wrong cache writes in nines. For an answer that moves money, read the system of record."}
 ],
 "terms": [
  {"term": "Fill", "plain": "Storing a copy in the cache after a miss, so the next reader finds it."},
  {"term": "Stale set", "plain": "A fill that stores a row read before a save, after the delete of that save."},
  {"term": "Dual write", "plain": "One change, written separately to two systems, such as a database and Redis, with nothing that keeps them in step."},
  {"term": "Lease", "plain": "A short-lived token that a reader gets on a miss and must show to fill. A save deletes it."},
  {"term": "Version check", "plain": "A write into the cache that succeeds only if the cache holds no newer version."},
  {"term": "Tombstone", "plain": "An entry with a version and no value, so an older fill can be refused."},
  {"term": "Change data capture (CDC)", "plain": "A program that reads the log of committed changes of a database and passes each change on."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"Our merchant cache deletes the key after each commit, so it never shows an old name for more than some milliseconds.\" Explain the two ways it still can, and what you add.",
  "answer": "A reader can miss, read the old row, and stall. The writer commits and deletes the key while it is still empty, and then the reader stores the old row with a full TTL. The server can also crash between its commit and its DEL, so no delete runs. For the first case, I add a lease or a version with a tombstone, so Redis refuses the late fill. For the second, I take the deletes from the database log with CDC, and I keep a TTL on each entry."
 },
 "deeper": {
  "minutes": 10,
  "body": "Where the lease comes from: the memcache paper compares a lease with load-link and store-conditional, two processor instructions. The second writes an address only if nobody wrote it since the first read it.\n\nMeta's version bug: \"Cache made consistent\" tells how its tracing found a real error. The cache held `metadata=0 @version 4`, and the database held `metadata=1 @version 4`. An error handler dropped an entry only if its version was older, so it dropped nothing. The on-call engineers found the bug in less than 30 minutes. A version protects you only if the code reads it together with the data that it labels.\n\nStale values on purpose: in the memcache paper, a reader can also take a value that a delete marked as stale. That is for an application that can use an old value."
 },
 "sources": [
  {"title": "Nishtala et al.: Scaling Memcache at Facebook (NSDI 2013)", "url": MEMCACHE},
  {"title": "Meta engineering: Cache made consistent (2022)", "url": META},
  {"title": "Uber: How Uber serves over 40 million reads per second using an integrated cache (2024)", "url": UBER},
  {"title": "Scripting with Lua (Redis docs)", "url": EVAL}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/cache07_stage.py), added by another agent
from cache07_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/cache-07.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
