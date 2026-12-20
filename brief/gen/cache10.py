"""Lesson cache-10, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/cache10.py

The running example: the payment keys of the cache track (`payment:42`, `{merchant:7}:payments`) on the three-node
cluster of env/redis-cluster.yml, then one slow command, one big key and one hot key on the single lab Redis. Each
number and each output in the text comes from a run on the test Mac (Apple M2 Max, Redis 8.10.3 in Docker) or from a
source that the text names. The runs are listed in brief/retrofit/cache-10.md. Pairs lesson: each Java sample has its
Kotlin twin. No stage.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import sequence, compare, bars, figure

read = lambda p: (ROOT / p).read_text()
D = "labs/redis/src/demo/"
CL_J, CL_K = D + "java/sfz/cache/l10/demo/ClusterDemo.java", D + "kotlin/sfz/cache/l10/demo/ClusterDemo.kt"
LAT_J, LAT_K = D + "java/sfz/cache/l10/demo/LatencyDemo.java", D + "kotlin/sfz/cache/l10/demo/LatencyDemo.kt"
SOL_K = "labs/redis/src/solution/kotlin/sfz/cache/l10/ClusterRouter.kt"
SPEC = "https://redis.io/docs/latest/operate/oss_and_stack/reference/cluster-spec/"
LATENCY = "https://redis.io/docs/latest/operate/oss_and_stack/management/optimization/latency/"
HOTKEYS = "https://redis.io/docs/latest/commands/hotkeys/"
LICENSE = "https://redis.io/legal/licenses/"
VALKEY = "https://valkey.io/"


def cli(title, src):
    return {"lang": "text", "title": title, "src": src.strip() + "\n"}


def span(path, start, stop):
    """The lines of a lab file from the first line that contains `start` to the next line that contains `stop`."""
    lines = read(path).splitlines()
    i = next(k for k, l in enumerate(lines) if start in l)
    j = next(k for k in range(i, len(lines)) if stop in lines[k])
    out = lines[i:j + 1]
    pad = min(len(l) - len(l.lstrip()) for l in out if l.strip())
    return "\n".join(l[pad:] for l in out) + "\n"


def demo(pj, pk, main):
    return {"lang": "java", "title": pj.rsplit("/", 1)[1], "src": read(pj), "file": pj,
            "run": f"./gradlew :redis:demo -Pmain=sfz.cache.l10.demo.{main}",
            "alt": {"lang": "kotlin", "title": pk.rsplit("/", 1)[1], "src": read(pk), "file": pk,
                    "run": f"./gradlew :redis:demo -Pmain=sfz.cache.l10.demo.{main}Kt"}}


# ------------------------------------------------------------------ part 1
S0 = """Split the keys over several primaries by hash slot. A key hashes to one of 16,384 slots, and each slot belongs to one primary.

One Redis has limits. One thread runs each command, so one server has a top speed. A replica copies each key and each write, so it splits neither the memory nor the work. To grow, you need several primaries, each with part of the keys.

The plain split is `hash(key) mod N`, with N servers. It breaks when N changes. On the test Mac, a Python script hashed `payment:1` to `payment:1000000` with CRC16. From 3 servers to 4, 75% of the keys changed server.

Redis Cluster puts a fixed table between the key and the server:

1. The slot of a key is `CRC16(key) mod 16384`. The cluster specification names the variant, XMODEM, and gives a test: `123456789` gives 0x31C3, which is 12,739.
2. The slot table says which primary owns each slot. Three primaries own 0 to 5460, 5461 to 10922 and 10923 to 16383.
3. A fourth primary takes slots from the others. The keys of those slots move, and no other key moves. In the same script, a fourth node that took 4,098 slots moved 25.0% of the keys.

Picture the coat rail of the lesson on joins, with a coat on the hook of its ticket. Now the rail has 16,384 hooks and three clerks. A board says which clerk looks after which hooks. A new clerk takes some hooks, and no coat moves to another hook.

Each server is a node, and each node knows the whole table. The nodes talk on the cluster bus, which the spec puts at the data port plus 10,000 unless `cluster-port` sets it.

Next action: start the cluster, and run `CLUSTER KEYSLOT` for the three keys of the box."""


def fig0(wide):
    return bars([("hash mod N, 3 to 4", 75.0, "75.0%", "rose"), ("slots, a 4th node", 25.0, "25.0%", "mint")], 100,
                "Bars of the share of 1,000,000 keys that changed server when a fourth server came. With hash mod N, "
                "75.0 percent. With hash slots, where the fourth node takes 4,098 slots, 25.0 percent.", 0, wide=wide)


FIG0 = figure(
    "A fourth server moved 75% of keys, or only 25%",
    "Keys `payment:1` to `payment:1000000`, hashed with CRC16. The share that changed server from 3 to 4 servers.",
    fig0(True), fig0(False),
    "A Python script on the test Mac, with `binascii.crc_hqx`, the CRC16 that Redis uses.")

TRY0 = cli("at the redis-cli prompt of node 1", """
CLUSTER INFO
CLUSTER KEYSLOT payment:42
CLUSTER KEYSLOT payment:43
CLUSTER KEYSLOT 123456789
CLUSTER SHARDS
""")

# ------------------------------------------------------------------ part 2 (the video "cluster-slots" sits here)
S1 = """A node that does not own the slot answers `MOVED <slot> <address>`. It never fetches the key for you. A cluster client keeps the slot table and sends each key to its owner.

On the test Mac, a plain prompt on node 1 sent `GET payment:42` and got `(error) MOVED 9055 127.0.0.1:7002`. Slot 9055 is on node 2. With `redis-cli -c`, the prompt follows redirects: it printed `-> Redirected to slot [9055] located at 127.0.0.1:7002` and then the answer.

A client that follows each MOVED pays an extra round trip for most keys. A cluster client does better:

1. At start, it asks one node, the seed, for the slot table (`CLUSTER SHARDS` or `CLUSTER SLOTS`).
2. It opens a connection to each node.
3. For each command, it computes the slot itself and sends the command straight to the owner.

A MOVED is then rare. It means that the table changed: a slot moved, or a replica took over a dead primary. The client loads the table again and sends the command to the new owner.

`ClusterDemo` does this in both languages: Jedis `RedisClusterClient` in Java, Lettuce `RedisClusterClient` in Kotlin. Each was given only node 1, and each printed the same owners: `payment:42` in slot 9055 on 7002, `payment:43` in 13182 on 7003.

The address in a MOVED must work where the client runs, because the client connects to it. A cluster in Docker often announces addresses that exist only inside Docker. The lab nodes share one network and announce 127.0.0.1, so the address works from the Mac too.

Next action: run `GET payment:42` at the plain prompt, then at the `-c` prompt."""


def fig1(wide):
    return sequence(
        "Sequence with three parties. A plain client sends GET payment:42 to node 1. Node 1 answers MOVED 9055 with the "
        "address of node 2. The client sends the GET to node 2 and gets the value. A cluster client computes slot 9055 "
        "itself and sends the GET straight to node 2.",
        [("Client", "sky"), ("Node 1", "butter"), ("Node 2", "butter")],
        [("call", 0, 1, ("GET payment:42", "GET")),
         ("reply*", 1, 0, ("MOVED 9055 127.0.0.1:7002", "MOVED 9055")),
         ("call", 0, 2, ("GET payment:42", "GET")),
         ("reply", 2, 0, ("\"approved\"", "value")),
         ("note", 0, ("cluster client: slot 9055", "slot 9055"), "stone"),
         ("call", 0, 2, ("GET payment:42, one trip", "GET, one trip")),
         ("reply", 2, 0, ("\"approved\"", "value"))],
        wide=wide)


FIG1 = figure(
    "The wrong node answers MOVED and fetches nothing",
    "One GET for a key in slot 9055, from the top to the bottom: first by a plain client, then by a cluster client.",
    fig1(True), fig1(False),
    "Box 2 and `ClusterDemo` on the test Mac. Node 2 owns slots 5461 to 10922.")

# ------------------------------------------------------------------ part 3
S2 = """Give keys that change together one hash tag, so they share a slot. A command, a transaction or a script with keys in two slots is refused.

On the test Mac, `MSET payment:42 a payment:43 b` failed with `CROSSSLOT Keys in request don't hash to the same slot`. The keys are in slots 9055 and 13182. No node holds both, so no node can change both in one step. The rule covers each command with several keys, each MULTI/EXEC and each Lua script, such as the lease fill of the lesson on cache invalidation.

The cluster clients hide part of this. In `ClusterDemo`, Jedis and Lettuce both accepted the cross-slot MSET: each split it into one MSET per slot. Each half is atomic, and the pair is not.

The fix is a hash tag. The spec says: if a key has a `{` and a later `}` with at least one character between them, only that part is hashed. `{merchant:7}:payments` and `{merchant:7}:refunds` both hash `merchant:7`, so both are in slot 10890, and MSET works again. In the cloakroom, a family asks for one hook.

Tag by the smallest unit that must change in one step: one payment and its refunds, or one customer. A tag for each shop puts the traffic of the biggest shop on one slot and one node.

Slots move when a node joins or leaves. In the classic way, the old node answers `ASK` for a key that it already gave away. The client sends this one command to the new node after `ASKING`, and keeps its table. In the box, the old node answered `ASK 9055 127.0.0.1:7003`. Redis 8.4 added `CLUSTER MIGRATION IMPORT`, which moves a whole slot and switches the owner in one step. On the test Mac, it moved slot 10890 with 1,002 keys in 2 to 4 ms, three times, with `write_pause_ms` 0.

Next action: try the cross-slot MSET, then the tagged MSET of the box."""


def keys(tagged):
    def draw(s, x, y):
        if tagged:
            s.card(x + 10, y, 140, 46, "{merchant:7}:", "lilac", sub="payments: 10890")
            s.card(x + 170, y, 140, 46, "{merchant:7}:", "lilac", sub="refunds: 10890")
            s.card(x + 70, y + 90, 180, 46, "MSET: OK", "mint", sub="one slot, one step")
        else:
            s.card(x + 10, y, 140, 46, "payment:42", "sky", sub="slot 9055")
            s.card(x + 170, y, 140, 46, "payment:43", "sky", sub="slot 13182")
            s.card(x + 70, y + 90, 180, 46, "CROSSSLOT", "acc", sub="refused")
        s.line(x + 80, y + 50, x + 125, y + 84, "ln", True)
        s.line(x + 240, y + 50, x + 195, y + 84, "ln", True)
    return draw


L2 = ("Two versions of one MSET with two keys. Without a tag, payment:42 is in slot 9055 and payment:43 in slot 13182, "
      "and the node refuses with CROSSSLOT. With the tag merchant:7, both keys are in slot 10890, and MSET returns OK.")
V2 = [("No tag", keys(False)), ("One tag", keys(True))]
FIG2 = figure(
    "Two slots are refused; one tag runs as one step",
    "The same MSET sent to the cluster, with two key names that hash apart, and with two that share `{merchant:7}`.",
    compare(L2, 140, *V2), compare(L2, 140, *V2, wide=False),
    "Box 3 on the test Mac. A cluster client splits the untagged MSET in two and gets OK, but the halves are two steps.")

TRY2 = cli("1: at the -c prompt; 2 and 3: from the labs folder", """
MSET payment:42 a payment:43 b
CLUSTER KEYSLOT {merchant:7}:payments
MSET {merchant:7}:payments 10 {merchant:7}:refunds 2

# 2. an ASK during a classic migration, then cancel it
docker compose -f env/redis-cluster.yml exec node-1 sh -c '
  N2=$(redis-cli -p 7002 CLUSTER MYID); N3=$(redis-cli -p 7003 CLUSTER MYID)
  redis-cli -p 7003 CLUSTER SETSLOT 9055 IMPORTING $N2
  redis-cli -p 7002 CLUSTER SETSLOT 9055 MIGRATING $N3
  redis-cli -p 7002 GET payment:42
  redis-cli -p 7002 GET {payment:42}:refund
  redis-cli -p 7003 GET {payment:42}:refund
  redis-cli -p 7002 CLUSTER SETSLOT 9055 STABLE
  redis-cli -p 7003 CLUSTER SETSLOT 9055 STABLE'

# 3. atomic slot migration (Redis 8.4): node 3 imports slot 10890
docker compose -f env/redis-cluster.yml exec node-1 redis-cli -p 7003 CLUSTER MIGRATION IMPORT 10890 10890
docker compose -f env/redis-cluster.yml exec node-1 redis-cli -p 7003 CLUSTER MIGRATION STATUS ALL
docker compose -f env/redis-cluster.yml exec node-1 redis-cli -p 7001 GET {merchant:7}:payments
""")

# ------------------------------------------------------------------ part 4
S3 = """When each client gets slow at the same time, look for one slow command first. One thread runs each command, so one slow command delays each command behind it, on any key.

`KEYS` is the classic case. It walks each key in one command. On the test Mac, `LatencyDemo` loaded 1,000,000 keys. `KEYS demo:l10:refund:*` matched nothing and still took 91 to 102 ms in six runs. A GET from another thread waited 89 to 98 ms, as long as the KEYS.

`SCAN` does the same walk in steps. Each call returns a few keys and a cursor, a bookmark for the next call, and other clients run between the calls. The demo's SCAN took 1,000 calls and 547 to 609 ms in all. The slowest GET meanwhile waited 1 to 3 ms. The price: SCAN can return a key twice, and a key added during the walk can be missed.

The same is true of each command whose cost grows with the size of a key. Examples are `HGETALL`, `SMEMBERS` or `LRANGE 0 -1` on a big key, a `DEL` of a big key, and a long Lua script. Read in pages (`HSCAN`, `SSCAN`), and use `UNLINK`, which frees the memory on another thread.

Redis keeps the evidence:

1. The slow log keeps the last 128 commands over `slowlog-log-slower-than`, 10,000 µs by default (both printed by `CONFIG GET`). The demo's top entry was the KEYS, at 88,925 to 97,766 µs, a little under the wait of the GET.
2. The latency monitor records other slow events, such as a fork. `latency-monitor-threshold` printed 0: off by default.
3. `redis-cli --intrinsic-latency 5` measures how long the machine keeps Redis from running at all. In Docker on the test Mac, the worst stall in three runs was 0.05 to 0.61 ms.

Next action: run `LatencyDemo`, then `SLOWLOG GET 2`, and name the top command."""


def fig3(wide):
    return bars([("during KEYS", 98, "89 to 98 ms", "rose"), ("during SCAN", 3, "1 to 3 ms", "mint")], 100,
                "Bars of the slowest GET from a second thread. During KEYS over 1,000,000 keys it waited 89 to 98 ms. "
                "During a SCAN loop of 1,000 calls it waited 1 to 3 ms.", 0, wide=wide)


FIG3 = figure(
    "A GET waited behind KEYS, not behind SCAN",
    "The slowest GET of a second thread while each search walked 1,000,000 keys. Each bar is the worst of six runs.",
    fig3(True), fig3(False),
    "`LatencyDemo` on the test Mac, three Java and three Kotlin runs. SCAN took 547 to 609 ms in all.")

# ------------------------------------------------------------------ part 5
S4 = """A big key or a hot key stays on one node however many nodes you add. Find them with `--bigkeys`, `--memkeys` and `HOTKEYS`, and split them.

A big key is one key that grew. In the box, a hash with 200,000 payments used 9,634,717 bytes (`MEMORY USAGE`). Each command that reads all of it is slow, and a move of its slot copies it whole. `redis-cli --bigkeys` walks the keys with SCAN and names the biggest key of each type by elements; `--memkeys` names it by bytes. Split it, by day or by a hash of the payment id.

A hot key gets a large share of the traffic, such as the profile of the busiest shop. One slot, so one thread, serves it. `HOTKEYS` (since Redis 8.6, the docs say) records the command time and network bytes of each key. In the box, `merchant:7:profile` used 4,080 of 5,198 µs of command time, 78%, and 4,250,000 of 5,150,000 bytes. Keep a copy in each program, read it from replicas, or split a hot counter into several keys.

Memory has its own trap. `used_memory` counts what the allocator gave out, and `used_memory_rss` what the kernel gave the process. On the test Mac, 500,000 values of 100 bytes used 81 MB with an RSS of 110 MB. After a delete of each second key, `used_memory` was 44 MB and the RSS still 110 MB. `CONFIG SET activedefrag yes` did nothing: the default `active-defrag-ignore-bytes` is 100 MB. With 10 MB, `allocator_frag_ratio` fell from 2.04 to 1.30 in 20 seconds, and the RSS stayed at 110 MB.

Last, which Redis? The Redis license page says: 7.2 and earlier are BSD-3-Clause, 7.4 is RSALv2 or SSPLv1, and 8.0 and later add AGPLv3 as a third choice. Valkey, backed by the Linux Foundation, is BSD and shows release 9.2.2. Commands of this track such as `INCREX`, `HOTKEYS` and `CLUSTER MIGRATION` are Redis 8.

Next action: build the big hash of the box, then read `--bigkeys` and `HOTKEYS GET`."""


def fig4(wide):
    return bars([("merchant:7:profile", 4080, "4,080 µs", "rose"), ("next key", 9, "9 µs", "sky"),
                 ("all keys", 5198, "5,198 µs", "stone")], 5500,
                "Bars of command time during HOTKEYS tracking. The key merchant:7:profile used 4,080 microseconds, the "
                "next key 9, and all keys together 5,198.", 0, wide=wide)


FIG4 = figure(
    "One key used 78% of the command time",
    "Command time by key while `redis-benchmark` sent 50,000 GETs of one profile and 20,000 GETs of 300 payments.",
    fig4(True), fig4(False),
    "`HOTKEYS GET` on the test Mac. The same key used 4,250,000 of 5,150,000 network bytes.")

TRY4 = cli("at the redis-cli prompt; the benchmarks in a second terminal", """
EVAL "for i=1,200000 do redis.call('HSET', KEYS[1], 'p'..i, '1250') end return redis.call('HLEN', KEYS[1])" 1 merchant:7:payments
MEMORY USAGE merchant:7:payments
SET merchant:7:profile '{"name":"Blue Fern Coffee","mcc":"5814"}'
HOTKEYS START METRICS 2 CPU NET
# second terminal, from labs:
#   docker compose -f env/redis.yml exec redis redis-benchmark -q -n 50000 GET merchant:7:profile
#   docker compose -f env/redis.yml exec redis redis-benchmark -q -n 20000 -r 300 GET payment:__rand_int__
HOTKEYS STOP
HOTKEYS GET
""")

# ------------------------------------------------------------------ code from the lab
CMP_J = span(CL_J, "for (String key : List.of(", "            }")
CMP_K = span(CL_K, "for (key in listOf(", "                }")
DRILL_K = span(SOL_K, "fun hashTag(", "fun slot(")
# The lab has no Java twin of these two functions: this one was compiled and run, and gave the slots of the drill.
DRILL_J = """static String hashTag(String key) {
    int open = key.indexOf('{');
    if (open < 0) return key;
    int close = key.indexOf('}', open + 1);
    if (close < 0 || close == open + 1) return key;      // no }, or {} with nothing inside
    return key.substring(open + 1, close);
}

static int slot(String key) {
    return crc16(hashTag(key).getBytes(StandardCharsets.UTF_8)) % 16_384;
}
"""

# ------------------------------------------------------------------ the record
L = {
 "id": "cache-10",
 "format": 2,
 "title": "Redis Cluster and production operations",
 "minutes": 60,
 "goal": "By the end, you can find the node of a key in a Redis Cluster and keep related keys in one slot. You can also find the command, the key or the memory behind a slowdown.",
 "before": [
  {"id": "cache-02", "idea": "One thread runs each command of Redis, so one slow command delays each client."},
  {"id": "cache-07", "idea": "The lease fill is one Lua script that reads one key and writes another."},
  {"id": "cache-09", "idea": "A replica copies each key and each write of its primary, so it splits neither memory nor work."}
 ],
 "warmup": {
  "q": "A Redis Cluster has three nodes. A program connected to node 1 sends `MSET payment:42 approved payment:43 approved`. `payment:42` is on node 2 and `payment:43` on node 3. What comes back?",
  "options": ["OK: node 1 passes each key to its node", "MOVED to node 2, which owns the first key",
              "CROSSSLOT: the keys are in two slots", "OK, but only payment:42 is stored"],
  "answer": 2,
  "why": "A node first checks that all the keys of a command are in one slot. These two are in slots 9055 and 13182, so the node refused with CROSSSLOT on the test Mac. A GET of one key on node 2 gets MOVED. Nodes never pass commands on."
 },
 "sections": [
  {"h": "Split the keys into 16,384 slots", "body": S0, "figure": FIG0,
   "refs": [{"title": "Redis cluster specification", "url": SPEC, "kind": "docs"}],
   "try": {"title": "Ask a real cluster where keys live", "minutes": 3,
    "steps": ["From `labs`, start the cluster: `docker compose -f env/redis-cluster.yml up -d --wait`.",
              "Open a prompt on node 1: `docker compose -f env/redis-cluster.yml exec node-1 redis-cli -p 7001`.",
              "Before each `CLUSTER KEYSLOT`, say which node owns that slot. Then read `CLUSTER SHARDS`."],
    "code": TRY0,
    "expect": "```text\ncluster_state:ok\ncluster_slots_assigned:16384\n...\ncluster_known_nodes:3\ncluster_size:3\n...\n(integer) 9055\n(integer) 13182\n(integer) 12739\n```\n\n`CLUSTER SHARDS` gives one entry for each primary: its `slots` pair, such as 10923 and 16383, its `port`, `ip 127.0.0.1` and `role master`. The node ids are random and change on each run. Keep the cluster for parts 2 and 3."}},
  {"h": "Ask the wrong node, get MOVED", "body": S1, "figure": FIG1,
   "refs": [{"title": "Redis cluster specification: MOVED redirection", "url": SPEC, "kind": "docs"}],
   "try": {"title": "Follow MOVED by hand, then in code", "minutes": 4,
    "steps": ["At the node 1 prompt, run `GET payment:42`.",
              "Open a prompt with `-c`: `docker compose -f env/redis-cluster.yml exec node-1 redis-cli -c -p 7001`. Run `SET payment:42 approved`, then `GET payment:43`.",
              "From `labs`, run the Java or the Kotlin command of the box. The demo uses ports 7001 and 7002; set `CLUSTER_PORT` to move them.",
              "Read which node holds the two `{merchant:7}` keys, and why it is the same node."],
    "code": demo(CL_J, CL_K, "ClusterDemo"),
    "expect": "```text\n(error) MOVED 9055 127.0.0.1:7002\n-> Redirected to slot [9055] located at 127.0.0.1:7002\nOK\n-> Redirected to slot [13182] located at 127.0.0.1:7003\n(nil)\n```\n\nBoth demos print the same lines:\n\n```text\nplain client on 7001, GET payment:42 -> MOVED 9055 127.0.0.1:7002\npayment:42             slot  9055  on 127.0.0.1:7002\npayment:43             slot 13182  on 127.0.0.1:7003\n{merchant:7}:payments  slot 10890  on 127.0.0.1:7002\n{merchant:7}:refunds   slot 10890  on 127.0.0.1:7002\nMSET payment:42 payment:43 -> OK\nraw MSET on one node    -> CROSSSLOT Keys in request don't hash to the same slot\nMSET with one hash tag  -> OK\n```"}},
  {"h": "Keys that change together share a slot", "body": S2, "figure": FIG2,
   "refs": [{"title": "Redis cluster specification: hash tags", "url": SPEC, "kind": "docs"}],
   "try": {"title": "Refuse, tag, and move a slot", "minutes": 4,
    "steps": ["At the `-c` prompt, run the three lines of part 1 of the box.",
              "In a second terminal in `labs`, run part 2. Write the three GET answers that you expect first.",
              "Run part 3. Then stop the cluster: `docker compose -f env/redis-cluster.yml down -v`."],
    "code": TRY2,
    "expect": "```text\n(error) CROSSSLOT Keys in request don't hash to the same slot\n(integer) 10890\n-> Redirected to slot [10890] located at 127.0.0.1:7002\nOK\n```\n\nPart 2 prints `OK` two times, then `settled` (the value that the demo wrote), then `ASK 9055 127.0.0.1:7003` and `MOVED 9055 127.0.0.1:7002`: node 3 got no ASKING. Then `OK` two times. Part 3 prints a task id, and the status shows `slots 10890-10890`, `operation import`, `state completed` and `write_pause_ms 0`. Node 1 then answers `MOVED 10890 127.0.0.1:7003`. The redis-cli output in part 2 has no `(error)` prefix, because it does not talk to a terminal."}},
  {"h": "Find the one slow command", "body": S3, "figure": FIG3,
   "refs": [{"title": "Diagnosing latency issues (Redis docs)", "url": LATENCY, "kind": "docs"}],
   "try": {"title": "Race KEYS and SCAN against GETs", "minutes": 4,
    "steps": ["Start the single Redis: `docker compose -f env/redis.yml up -d --wait`. The demo uses port 6379, or `REDIS_PORT`.",
              "Write which search takes longer in all, and which one makes the GETs wait. Then run the demo.",
              "At a prompt (`docker compose -f env/redis.yml exec redis redis-cli`), run `SLOWLOG GET 2`.",
              "Run `docker compose -f env/redis.yml exec redis redis-cli --intrinsic-latency 5`."],
    "code": demo(LAT_J, LAT_K, "LatencyDemo"),
    "expect": "One Java run on the test Mac:\n\n```text\nloaded 1,000,000 payments; 1,000,000 keys in the database\nKEYS: 1 command,    91 ms in all; the slowest GET meanwhile waited   89 ms\nSCAN: 1,000 commands,   547 ms in all; the slowest GET meanwhile waited    1 ms\nentries in the slow log: 1; the slowest: [KEYS, demo:l10:refund:*], 88,925 microseconds\n```\n\n`SLOWLOG GET 2` then shows the clean-up of the demo: two `EVAL` entries of 63,796 and 75,713 µs, each deleting 100,000 keys in one script. A clean-up can be the slow command too. `--intrinsic-latency 5` ends with a line like `Worst run took 4121x longer than the average latency.`"}},
  {"h": "Big keys, hot keys, and memory", "body": S4, "figure": FIG4,
   "refs": [{"title": "HOTKEYS (Redis docs)", "url": HOTKEYS, "kind": "docs"},
            {"title": "Licenses (Redis)", "url": LICENSE, "kind": "read"}],
   "try": {"title": "Find a big key and a hot key", "minutes": 4,
    "steps": ["At a prompt on the single Redis, run the first four lines of the box.",
              "In a second terminal in `labs`, run the two `redis-benchmark` commands.",
              "Back at the prompt, stop HOTKEYS and read the report.",
              "Quit, run `docker compose -f env/redis.yml exec redis redis-cli --bigkeys`, then the same with `--memkeys`."],
    "code": TRY4,
    "expect": "```text\n(integer) 200000\n(integer) 9634717\nOK\nOK\n```\n\n`HOTKEYS GET` shows `all-commands-all-slots-us` (5198 on the test Mac). Under `by-cpu-time-us` comes first `\"merchant:7:profile\"` (4080), far ahead of keys like `\"payment:000000000134\"` (9). Under `by-net-bytes` `\"merchant:7:profile\"` with 4250000. Your numbers differ; the order does not. `--bigkeys` ends with `Biggest   hash found \"merchant:7:payments\" has 200000 fields`, and `--memkeys` with `... has 9634717 bytes`. Delete both keys when you are done."}}
 ],
 "analogy": "Picture the coat rail of the lesson on joins, now with 16,384 hooks and three clerks. The ticket of a coat always picks the same hook, and a board says which clerk looks after which hooks. A clerk who gets your ticket for a hook of another clerk points at that clerk: MOVED. A family asks for one hook for all its coats: a hash tag.\n\nThe picture breaks at the counter. A real clerk can walk over and fetch the coat. A Redis node never fetches for you.",
 "in_your_world": "Search your code for key names used together in one MULTI, one script or one MSET, and check that they share a hash tag. Search for `KEYS` and for `HGETALL` on keys that grow, and replace them with `SCAN` and `HSCAN`. On a Redis that you own, read `SLOWLOG GET 10` and the top lines of `--memkeys`.",
 "mistake": "The usual mistake is a hash tag that is too wide, such as one tag for each shop. Each key of the biggest shop then lands on one slot and one node, and more nodes do not help. Tag by the smallest unit that must change in one step: one payment, or one customer.",
 "compare": {
  "title": "The routing loop of ClusterDemo, in Java and Kotlin",
  "java": {"title": "ClusterDemo.java (Jedis)", "src": CMP_J},
  "kotlin": {"title": "ClusterDemo.kt (Lettuce coroutines)", "src": CMP_K},
  "note": "Both clients got one seed node and loaded the slot table. Jedis computes the slot with `JedisClusterCRC16.getSlot` and lends a connection of the owner's pool. Lettuce computes it with `SlotHash.getSlot` and finds the owner in `client.partitions`. On the test Mac, both printed the same slots and owners. The Kotlin version suspends the coroutine in place of a blocked thread."
 },
 "worked": {
  "title": "Move a two-key Lua script onto a cluster",
  "steps": [
   {"say": "A script takes money from one account and adds it to another. On the lab cluster, with the old key names, it fails before it runs.", "lang": "text",
    "code": "127.0.0.1:7001> EVAL \"<transfer script>\" 2 acct:a acct:b 3000\n(error) CROSSSLOT Keys in request don't hash to the same slot"},
   {"say": "Tag by the unit that must change in one step. A transfer between the accounts of one customer touches only that customer, so `{customer:991}` goes in both names. Check the slots.", "lang": "text",
    "code": "127.0.0.1:7001> CLUSTER KEYSLOT {customer:991}:main\n(integer) 5094\n127.0.0.1:7001> CLUSTER KEYSLOT {customer:991}:savings\n(integer) 5094"},
   {"say": "Run the same script on the tagged keys. It moves 3,000 of 10,000.", "lang": "text",
    "code": "127.0.0.1:7001> SET {customer:991}:main 10000\nOK\n127.0.0.1:7001> EVAL \"<transfer script>\" 2 {customer:991}:main {customer:991}:savings 3000\n(integer) 1\n127.0.0.1:7001> MGET {customer:991}:main {customer:991}:savings\n1) \"7000\"\n2) \"3000\""},
   {"say": "A transfer between two customers has no narrow shared tag. Make it two steps in two slots, each safe to repeat. The transfer id is the idempotency key of each step.", "lang": "text",
    "code": "step 1, slot of {customer:991}: take 3000, record t-77\nstep 2, slot of {customer:412}: add 3000, record t-77\na retry of a step finds t-77 and does nothing"}
  ]
 },
 "lab": {
  "title": "Route like a cluster client, find the slow command",
  "minutes": 15,
  "needs": ["Docker"],
  "files": ["labs/redis/src/main/kotlin/sfz/cache/l10/ClusterRouter.kt", "labs/redis/src/main/java/sfz/cache/l10/Diagnostics.java"],
  "run": "./gradlew :redis:test --tests 'sfz.cache.l10.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 17 failed: 11 in `ClusterRouterTest` and 6 in `DiagnosticsTest`.",
   "In `ClusterRouter.kt`, write `HashSlots.crc16`, `hashTag` and `slot`. The four slot tests pass.",
   "Read `ModelCluster.send`: how a node chooses between a value, MOVED, ASK, CROSSSLOT and TRYAGAIN. Then write `execute`.",
   "In `Diagnostics.java`, write `slowest` (the slow log by time) and `biggestKeys` (SCAN, then MEMORY USAGE).",
   "Run all 17 tests."
  ],
  "hints": [
   "CRC16, byte by byte: `crc = crc xor ((b.toInt() and 0xFF) shl 8)`, then 8 times shift left and `xor 0x1021` when bit 15 was set, then `crc and 0xFFFF`.",
   "In `execute`, keep `node` and `asking` in two `var`s and loop `maxRedirects + 1` times.",
   "In `biggestKeys`, keep a `Set` of the keys that you saw: SCAN can return a key twice."
  ],
  "done_when": "All 17 tests in `sfz.cache.l10` pass."
 },
 "drill": {
  "title": "Slot math from memory",
  "minutes": 4,
  "prompt": "Close the lab. Write `hashTag(key)` and `slot(key)`; you may call a `crc16(bytes)` that you do not write. Then say which of these share a slot: `{merchant:7}:payments`, `merchant:7`, `{merchant:7`, `x{merchant:7}y`.",
  "answer": {"lang": "java", "src": DRILL_J + "\n// {merchant:7}:payments, merchant:7 and x{merchant:7}y hash \"merchant:7\": slot 10890.\n// {merchant:7 has no }, so the whole key is hashed: slot 2924.\n",
             "alt": {"lang": "kotlin", "src": DRILL_K + "\n// {merchant:7}:payments, merchant:7 and x{merchant:7}y hash \"merchant:7\": slot 10890.\n// {merchant:7 has no }, so the whole key is hashed: slot 2924.\n"}}
 },
 "recap": [
  "A key hashes to one of 16,384 slots, and each slot belongs to one primary. A fourth node moved 25% of the keys, against 75% with hash mod N.",
  "A node that does not own the slot answers MOVED and fetches nothing. A cluster client keeps the slot table and loads it again after a MOVED.",
  "A command, a transaction or a script needs all its keys in one slot. A hash tag hashes only the part in braces; make it as narrow as the change.",
  "When each client gets slow at once, look for one slow command: the slow log, the latency monitor, `--intrinsic-latency`. Use SCAN, not KEYS.",
  "A big key or a hot key stays on one node: find them with `--bigkeys`, `--memkeys` and `HOTKEYS`, and split them."
 ],
 "quiz": [
  {"q": "A cluster of 3 primaries holds 30 million keys. A fourth primary takes a quarter of the slots. About how many keys move?",
   "options": ["None: each key keeps its slot", "About 22.5 million, as with hash mod N", "About 7.5 million: the keys of the slots that move", "All 30 million"],
   "answer": 2,
   "why": "The slot of a key never changes; the owner of some slots does. In the script on the test Mac, the fourth node moved 25.0% of the keys, and hash mod N moved 75.0%."},
  {"q": "The lease fill script reads a lease key and writes a value key. A teammate names them `merchant:m-17` and `lease:m-17`. What occurs on a three-node cluster?",
   "options": ["CROSSSLOT: without a shared tag the names hash to different slots", "It works: a script may use keys on any node",
               "The node passes the lease check to the other node", "It fails only when the slots are on different nodes"],
   "answer": 0,
   "why": "Without braces the whole name is hashed, so the two keys are almost always in two slots. A node refuses a script over two slots, even two slots on the same node. `merchant:{m-17}` and `lease:{m-17}` share the slot of `m-17`.",
   "from": "cache-07"},
  {"q": "Slot 9055 moves the classic way from node 2 to node 3. A GET to node 2 gets `ASK 9055 127.0.0.1:7003`. What does the client do?",
   "options": ["Map slot 9055 to node 3 for each later command", "Retry on node 2",
               "Send the GET to node 3 without ASKING", "Send ASKING and the GET to node 3, once, and keep the table"],
   "answer": 3,
   "why": "ASK means that this key is on its way, while other keys of the slot are still on node 2. Without ASKING, node 3 answered MOVED back to node 2 in the box."},
  {"q": "Each client of one Redis gets slow at the same moment, and the CPU graph of the machine stays calm. What do you check first?",
   "options": ["The network between the servers", "`SLOWLOG GET`, for one slow command on the command thread",
               "The disk of the machine", "The number of client connections"],
   "answer": 1,
   "why": "One thread runs each command, so one slow command delays each client. One busy core hardly moves the graph of a machine with many cores. In the demo, a GET waited 89 to 98 ms behind one KEYS."},
  {"q": "After a delete of half the keys, `used_memory` fell from 81 MB to 44 MB, and `used_memory_rss` stayed at 110 MB. What is true?",
   "options": ["Redis leaks memory", "The deleted keys are still in Redis",
               "The allocator keeps freed pieces in pages that still hold live values", "The kernel did not see the delete yet"],
   "answer": 2,
   "why": "The allocator can return a page only when all of it is free. Active defrag moves live values into fuller pages; on the test Mac it worked only after `active-defrag-ignore-bytes` was lowered below the 100 MB default."}
 ],
 "terms": [
  {"term": "Hash slot", "plain": "One of 16,384 groups of keys; the slot of a key is CRC16 of the key, or of its hash tag, mod 16384."},
  {"term": "MOVED", "plain": "The reply of a node that does not own the slot: it names the owner, and the client updates its table."},
  {"term": "ASK", "plain": "The reply during a classic slot move: send only this command to the new node, after ASKING."},
  {"term": "Hash tag", "plain": "The part of a key between `{` and `}`. Only it is hashed, so related keys share a slot."},
  {"term": "Slow log", "plain": "The last 128 commands that took longer than a threshold on the command thread, with their arguments."},
  {"term": "Hot key", "plain": "One key with a large share of the traffic, so one node's thread does most of the work."}
 ],
 "explain_back": {
  "prompt": "Explain how a cluster client finds the node for `GET {payment:p-981}:status`. Say what occurs when the slot moved, and why the braces are there.",
  "answer": "The client computes the slot itself. The name has braces with text inside, so only `payment:p-981` is hashed, with CRC16 mod 16,384. The client loaded the slot table at start, finds the owner of that slot, and sends the GET straight there. If the slot moved since then, the old owner answers MOVED with the new address; the client sends the GET there and loads the table again. During a classic move, it can get ASK: then only this command goes to the new node, after ASKING. The braces put each key of this payment in one slot, so one script or one MULTI can change them together."
 },
 "deeper": {
  "minutes": 10,
  "body": "Write safety: the cluster specification says that acknowledged writes can be lost in small windows, because replication is asynchronous and the last failover wins. A primary on the minority side of a split keeps taking writes until `NODE_TIMEOUT`, and those writes are lost.\n\nOne database: the spec says that a cluster supports only database 0, and `SELECT` is not allowed. Separate data with key prefixes or with separate clusters.\n\nThe general picture: Redis Cluster has a fixed number of slots, and clients route by a cached table. The Partitioning track compares it with key ranges, consistent hashing and routing tiers."
 },
 "sources": [
  {"title": "Redis cluster specification", "url": SPEC},
  {"title": "Diagnosing latency issues (Redis docs)", "url": LATENCY},
  {"title": "HOTKEYS (Redis docs)", "url": HOTKEYS},
  {"title": "Licenses (Redis)", "url": LICENSE},
  {"title": "Valkey", "url": VALKEY}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/cache10_stage.py), added by another agent
from cache10_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/cache-10.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
