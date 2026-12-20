#!/usr/bin/env python3
"""The story video of cache-10, "Redis Cluster and production operations": writes content/story/cache-10.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/cache10_stage.py): the same cloakroom, the same
people and the same objects, and it plays alone.

The plan:
- The place: your cloakroom, with the coat rail of the lesson on joins (coat rail = hash table), now with 16,384 hooks.
- The people: Mia, a guest with tickets (the program, a client of the cluster), and three clerks at three desks (the three primaries, nodes 7001, 7002 and 7003). Only Mia has a name.
- The stake: one clerk alone is too slow, and the plain split (ticket mod 3) moves 75% of the coats when a fourth clerk comes. Later, every guest waits behind one long search.
- Steps 1 to 3 (part 1): one Redis has a top speed; CRC16(key) mod 16384 picks the hook; the board is the slot table (0-5460, 5461-10922, 10923-16383); a fourth node takes 4,098 slots and 25.0% of the keys move; the cluster bus.
- Steps 4 to 6 (part 2): the wrong clerk only points (MOVED 9055 127.0.0.1:7002); redis-cli -c follows; a sequence diagram of the redirect and of the cluster client that loads the table; ClusterRouter refresh and the MOVED branch; the address in MOVED must work for the client.
- Steps 7 to 11 (part 3): two coats on two hooks are refused (CROSSSLOT); the clients split an MSET, so the pair is not atomic; a hash tag puts a family on one hook (slot 10890, hashTag of the lab); a tag too wide makes one hot node; ASK and ASKING while a slot moves (a sequence diagram); CLUSTER MIGRATION IMPORT moved 1,002 keys in 2 to 4 ms.
- Steps 12 to 14 (part 4): KEYS walks 1,000,000 keys in 91 to 102 ms and a GET waits 89 to 98 ms; SCAN with a cursor (a bookmark), 1,000 calls, 547 to 609 ms, a GET waits 1 to 3 ms; HSCAN and UNLINK; the slow log, the latency monitor and the intrinsic latency.
- Steps 15 to 17 (part 5): a big key (200,000 fields, 9,634,717 bytes, --bigkeys, --memkeys); a hot key (HOTKEYS, 4,080 of 5,198 us, 78%); used_memory and RSS (81 and 110 MB, then 44 and 110 MB), active defrag; which Redis (licenses, Valkey 9.2.2).
- The first fix that fails: hand the ticket to any clerk. The wrong clerk only points, and two coats on the hooks of two clerks cannot change in one move.
- The turn: Mia copies the board and goes straight to the owner; a family asks for one hook; the clerk searches in steps with a bookmark.
- The real thing: CLUSTER KEYSLOT, MOVED, ClusterRouter.kt (crc16, hashTag, refresh, the MOVED branch), ClusterDemo, the MSET boxes, LatencyDemo, Diagnostics.slowest, MEMORY USAGE and HOTKEYS, in code panels.
- The cost or the limit: one clerk does one job at a time, so one long search, one huge coat or one hot coat stays with one clerk however many clerks there are; SCAN can return a key twice; the room keeps its size after a delete.
- Step 18: how to do it on your own computer (the cluster, the 17 tests, the two demos). Step 19: the return.
- The return: the three clerks serve the queue again. In your code, look for keys used together in one MULTI, one script or one MSET without one hash tag, for KEYS and HGETALL on keys that grow, and read SLOWLOG GET 10.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from cache10_stage import STAGE        # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/redis/src"
LESSON = json.loads((ROOT / "content/lessons/cache-10.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try") or {}
    c = t.get("code", {}) or {}
    return c.get("src", "") + "\n" + c.get("run", "") + "\n" + ((c.get("alt") or {}).get("src", "")) + "\n" + t.get("expect", "") + "\n" + "\n".join(t.get("steps", []))


SRC = {
    "router": (LAB / "solution/kotlin/sfz/cache/l10/ClusterRouter.kt").read_text(),
    "model": (LAB / "main/kotlin/sfz/cache/l10/ModelCluster.kt").read_text(),
    "diag": (LAB / "solution/java/sfz/cache/l10/Diagnostics.java").read_text(),
    "cdemo": (LAB / "demo/java/sfz/cache/l10/demo/ClusterDemo.java").read_text(),
    "ldemo": (LAB / "demo/java/sfz/cache/l10/demo/LatencyDemo.java").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "text": ("\n".join(s["body"] for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    "note": (ROOT / "brief/retrofit/cache-10.md").read_text(),     # the measured results of the test Mac
    "task": "cd labs",
}


def cut(where, *lines):
    """A panel: each line, without its indent and without a "..." at either end, is in one of the sources `where`."""
    keys = where.split()
    for l in lines:
        core = l.strip()
        core = core[3:].strip() if core.startswith("...") else core
        core = core[:-3].strip() if core.endswith("...") else core
        if core and not any(core in SRC.get(k, "") for k in keys):
            raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


M_1, M_2 = "m1", "m2"
M_3, M_C = "m3", "mc"
COATS = ["navy", "red", "camel", "grey"]
BASE = ["rail", "c1", "c2", "c3", "mia", "board"]
RAIL = lambda coats=COATS: {"rail": {"coats": coats, "signs": ["1", "2", "3"]}}
RED = ["navy", ["red", "mark"], "camel", "grey"]
TWO = ["navy", ["red", "mark"], "camel", ["grey", "mark"]]
FAMILY = ["navy", ["red", "mark"], ["grey", "mark"], "camel"]
HIDE = {M_3: "hide", M_C: "hide"}

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: Mia's own copy of the board (the slot table in the cluster client)
things["card"] = {"kind": "NoteCard", "at": [14, -2], "phone": None, "name": "Mia's copy",
                  "opts": {"title": "hooks", "rows": ["0-5460: 1", "5461-: 2", "10923-: 3"]}}
links = dict(STAGE["links"])
links[M_3] = ["mia", "c3", {"heads": "both"}]
links[M_C] = ["mia", "card", {"heads": "end"}]

SEQ_MOVED = seq(["Mia", "Clerk 1", "Clerk 2", "Clerk 3"], [
    {"from": "Mia", "to": "Clerk 1", "label": "GET payment:42"},
    {"from": "Clerk 1", "to": "Mia", "label": "MOVED 9055 :7002", "kind": "reply"},
    {"from": "Mia", "to": "Clerk 2", "label": "GET payment:42"},
    {"from": "Clerk 2", "to": "Mia", "label": "the value", "kind": "reply"},
    {"from": "Mia", "to": "Clerk 1", "label": "CLUSTER SHARDS"},
    {"from": "Clerk 1", "to": "Mia", "label": "the slot table", "kind": "reply"},
    {"from": "Mia", "to": "Clerk 3", "label": "GET payment:43"},
], label="A redirect costs a second trip; a cluster client loads the slot table once and goes straight to the owner")

SEQ_ASK = seq(["Mia", "Clerk 2", "Clerk 3"], [
    {"from": "Clerk 2", "to": "Clerk 3", "label": "slot 9055 moves", "kind": "async"},
    {"from": "Mia", "to": "Clerk 2", "label": "GET {payment:42}:refund"},
    {"from": "Clerk 2", "to": "Mia", "label": "ASK 9055 :7003", "kind": "reply"},
    {"from": "Mia", "to": "Clerk 3", "label": "GET, no ASKING"},
    {"from": "Clerk 3", "to": "Mia", "label": "MOVED 9055 :7002", "kind": "reply"},
    {"from": "Mia", "to": "Clerk 3", "label": "ASKING, then GET"},
    {"from": "Clerk 3", "to": "Mia", "label": "the answer", "kind": "reply"},
], label="While a slot moves, the old node answers ASK, and the new node serves one command after ASKING")

STORY = {
    "slug": "cache-10", "lesson": "cache-10", "section": 0,
    "title": "Three clerks, 16,384 hooks, one board: Redis Cluster",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": STAGE["slots"],
    "things": things,
    "links": links,
    "steps": [
        # ================= part 1: 16,384 hash slots
        {"part": 0, "title": "One clerk is too slow for the queue",
         "chips": ["One Redis, one thread", "A replica splits no work", "`hash mod N` moves 75%"],
         "show": BASE, "set": RAIL(), "links": HIDE,
         "beats": [
             {"say": "Your cloakroom is busy tonight. One clerk takes each coat and gives each coat back, and the queue grows.",
              "mark": ["c1"], "notes": [["top", "one clerk, a long queue", "sand"]]},
             {"say": "In the code, the cloakroom is one Redis. One thread runs each command, so one server has a top speed.",
              "mark": ["rail"], "notes": [["top", "one thread, one top speed", "plain"]]},
             {"say": "A replica copies each key and each write. So it splits neither the memory nor the work.",
              "mark": ["c3"], "notes": [["left", "a copy splits nothing", "danger"]]},
             {"say": "Then you hire three clerks, and each clerk is one primary with part of the keys. Mia, a guest, brings her tickets.",
              "mark": ["c1", "c2"], "notes": [["left", "clerk: a primary", "sand"], ["right", "Mia: your program", "sand"]]},
             {"say": "The plain split is the ticket number mod 3. Make a guess: how many coats move when a fourth clerk comes?",
              "voice": "The plain split is the ticket number modulo three. Make a guess: how many coats move when a fourth clerk comes?",
              "mark": ["rail"]},
             {"say": "A script hashed 1,000,000 payment keys. From 3 servers to 4, 75% of the keys changed server.",
              "voice": "A script hashed one million payment keys. From three servers to four, seventy-five percent of the keys changed server.",
              "mark": ["rail"], "notes": [["top", "3 to 4: 75% move", "danger"]]},
         ]},
        {"part": 0, "title": "A ticket always picks the same hook",
         "chips": ["`CRC16(key) mod 16384`", "`123456789` gives 12739", "The same key, the same slot"],
         "show": BASE, "set": RAIL(RED), "links": HIDE,
         "code": {"title": "ClusterRouter.kt", "lines": cut("router",
             "fun crc16(bytes: ByteArray): Int {",
             "  var crc = 0",
             "  for (b in bytes) {",
             "  crc = crc xor ((b.toInt() and 0xFF) shl 8)",
             "    ...",
             "fun slot(key: String): Int =",
             "  crc16(hashTag(key).toByteArray(",
             "    Charsets.UTF_8)) % COUNT")},
         "beats": [
             {"say": "So the rail gets 16,384 hooks. The ticket of a coat always picks the same hook.",
              "voice": "So the rail gets sixteen thousand three hundred eighty-four hooks. The ticket of a coat always picks the same hook.",
              "mark": ["rail"], "notes": [["top", "16,384 hooks", "sand"]]},
             {"say": "In the code, a hook is a hash slot. The slot of a key is CRC16 of the key, mod 16384.",
              "voice": "In the code, a hook is a hash slot. The slot of a key is C R C sixteen of the key, modulo sixteen thousand three hundred eighty-four.",
              "mark": ["rail"], "line": [5, 6, 7], "notes": [["top", "hook: a hash slot", "sand"]]},
             {"say": "CRC16 mixes each byte of the key into a single sixteen-bit number. The lab writes it in a few lines.",
              "voice": "C R C sixteen mixes each byte of the key into a single sixteen-bit number. The lab writes it in a few lines.",
              "mark": ["rail"], "line": [0, 1, 2, 3]},
             {"say": "The cluster specification gives a test. The key `123456789` gives 0x31C3, which is slot 12,739.",
              "voice": "The cluster specification gives a test. The key one two three four five six seven eight nine gives slot twelve thousand seven hundred thirty-nine.",
              "mark": ["rail"], "notes": [["top", "123456789: slot 12739", "plain"]]},
             {"say": "The same key gives the same slot on each computer. But who looks after slot 12,739?",
              "voice": "The same key gives the same slot on each computer. But who looks after slot twelve thousand seven hundred thirty-nine?",
              "mark": ["board"]},
         ]},
        {"part": 0, "title": "A board says which clerk owns which hooks",
         "chips": ["The slot table", "A fourth node takes 4,098 slots", "Only 25.0% of the keys move"],
         "show": BASE, "set": RAIL(), "links": HIDE,
         "code": {"title": "redis-cli on node 1", "lines": cut("box1",
             "CLUSTER INFO",
             "cluster_state:ok",
             "cluster_slots_assigned:16384",
             "cluster_size:3",
             "CLUSTER KEYSLOT payment:42",
             "(integer) 9055",
             "CLUSTER SHARDS")},
         "beats": [
             {"say": "A board on the wall says which clerk looks after which hooks. In the code, the board is the slot table.",
              "mark": ["board"], "notes": [["left", "board: the slot table", "sand"]]},
             {"say": "Clerk 1 owns slots 0 to 5460. Clerk 2 owns the slots up to 10922, and clerk 3 owns the rest.",
              "voice": "Clerk one owns slots zero to five thousand four hundred sixty. Clerk two owns the slots up to ten thousand nine hundred twenty-two, and clerk three owns the rest.",
              "mark": ["board"], "line": [6]},
             {"say": "The lab starts a real cluster of three nodes. `CLUSTER INFO` shows all 16384 slots assigned, on three nodes.",
              "voice": "The lab starts a real cluster of three nodes. Cluster info shows all sixteen thousand three hundred eighty-four slots assigned, on three nodes.",
              "mark": ["c1"], "line": [0, 1, 2, 3]},
             {"say": "The key `payment:42` is in slot 9055. Which clerk owns it?",
              "voice": "The key payment forty-two is in slot nine thousand fifty-five. Which clerk owns it?",
              "mark": ["rail"], "line": [4, 5], "set": RAIL(RED)},
             {"say": "A fourth node took 4,098 slots in the same script, and only 25.0% of the keys moved. No other key moves.",
              "voice": "A fourth node took four thousand ninety-eight slots in the same script, and only twenty-five percent of the keys moved. No other key moves.",
              "mark": ["board"], "notes": [["top", "a fourth node: 25.0% move", "mint"]]},
             {"say": "Each node knows the whole table. The nodes talk on the cluster bus, at the data port plus 10,000.",
              "voice": "Each node knows the whole table. The nodes talk on the cluster bus, at the data port plus ten thousand.",
              "mark": ["c3"], "notes": [["top", "cluster bus: port + 10,000", "plain"]]},
         ]},
        # ================= part 2: MOVED, and the client keeps the table
        {"part": 1, "title": "The wrong clerk only points at the owner",
         "chips": ["`MOVED 9055 127.0.0.1:7002`", "`redis-cli -c` follows it", "A node never fetches for you"],
         "show": BASE, "set": RAIL(RED), "links": HIDE,
         "code": {"title": "redis-cli, plain, then with -c", "lines": cut("box2",
             "GET payment:42",
             "(error) MOVED 9055 127.0.0.1:7002",
             "redis-cli -c -p 7001",
             "SET payment:42 approved",
             "-> Redirected to slot [9055] located ...",
             "OK")},
         "beats": [
             {"say": "Mia hands the ticket `payment:42` to clerk 1, the nearest desk.",
              "voice": "Mia hands the ticket payment forty-two to clerk one, the nearest desk.",
              "mark": ["mia"], "line": [0], "move": [[M_1, "req", 0]]},
             {"say": "Slot 9055 belongs to clerk 2. Clerk 1 does not fetch the coat, and only points.",
              "voice": "Slot nine thousand fifty-five belongs to clerk two. Clerk one does not fetch the coat, and only points.",
              "mark": ["c1"], "move": [[M_1, "back", 0, "back"]], "notes": [["left", "clerk 1 only points", "danger"]]},
             {"say": "In the code, the answer is an error: `MOVED`, the slot, and the address of node 2.",
              "voice": "In the code, the answer is an error: moved, the slot, and the address of node two.",
              "mark": ["c1"], "line": [1], "notes": [["left", "MOVED 9055 :7002", "danger"]]},
             {"say": "With the option `-c`, redis-cli follows the redirect and asks node 2 for the key.",
              "voice": "With the option dash C, redis C L I follows the redirect and asks node two for the key.",
              "mark": ["c2"], "line": [2, 3, 4, 5], "move": [[M_2, "req", 0], [M_2, "back", 1200, "back"]],
              "notes": [["right", "the second trip", "plain"]]},
             {"say": "That works, but each wrong guess costs one more round trip. Can Mia guess right the first time?",
              "mark": ["mia"]},
         ]},
        {"part": 1, "title": "Mia copies the board and goes straight there",
         "chips": ["A redirect: two trips", "The client loads the slot table", "One trip to the owner"],
         "flat": {"svg": SEQ_MOVED},
         "beats": [
             {"say": "Here is the order, from top to bottom. Mia asks clerk 1, and clerk 1 answers with a redirect.",
              "voice": "Here is the order, from top to bottom. Mia asks clerk one, and clerk one answers with a redirect.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Mia then asks clerk 2 and gets the value. That is two round trips for one coat.",
              "voice": "Mia then asks clerk two and gets the value. That is two round trips for one coat.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "A cluster client does better. At start, it asks one node, the seed, for the slot table.",
              "n": 6, "hi": ["m4", "m5"]},
             {"say": "Then it computes the slot of each key itself. The ticket `payment:43` goes straight to clerk 3, in one trip.",
              "voice": "Then it computes the slot of each key itself. The ticket payment forty-three goes straight to clerk three, in one trip.",
              "n": 7, "hi": ["m6"]},
         ]},
        {"part": 1, "title": "A MOVED now means the table changed",
         "chips": ["Jedis and Lettuce cluster clients", "The client fixes its table", "The address must work for you"],
         "show": BASE + ["card"], "set": RAIL(RED), "links": {M_3: "hide"},
         "code": {"title": "ClusterRouter.kt", "lines": cut("router",
             "fun refresh() {",
             "  for ((slots, node) in cluster.shards())",
             "    for (slot in slots)",
             "      slotOwner[slot] = node",
             "}",
             "is NodeReply.Moved -> {",
             "  slotOwner[reply.slot] = reply.node",
             "  node = reply.node")},
         "beats": [
             {"say": "Mia keeps her own copy of the board on a card. In the code, the card is the slot table of the client.",
              "mark": ["card"], "move": [[M_C, "req", 0]], "notes": [["left", "card: the client table", "sand"]]},
             {"say": "In the lab, `refresh` fills the table with the owner of each slot, from the shards of the cluster.",
              "voice": "In the lab, refresh fills the table with the owner of each slot, from the shards of the cluster.",
              "mark": ["card"], "line": [0, 1, 2, 3, 4]},
             {"say": "Now a MOVED is rare. It means that a slot moved, or a replica took over a dead primary.",
              "voice": "Now a moved error is rare. It means that a slot moved, or a replica took over a dead primary.",
              "mark": ["board"], "notes": [["top", "MOVED: the table changed", "plain"]]},
             {"say": "Then the client writes the new owner into its table, and sends the command there.",
              "mark": ["card"], "line": [5, 6, 7], "move": [[M_2, "req", 0]]},
             {"say": "The `ClusterDemo` of the lab got only node 1. Jedis in Java and Lettuce in Kotlin printed the same owners.",
              "voice": "The cluster demo of the lab got only node one. Jedis in Java and Lettuce in Kotlin printed the same owners.",
              "mark": ["c2", "c3"], "notes": [["left", "payment:42 on 7002", "plain"], ["left", "payment:43 on 7003", "plain"]]},
             {"say": "One trap: the address in the redirect must work where the client runs. A cluster in Docker can announce addresses that exist only inside Docker.",
              "mark": ["mia"], "notes": [["top", "an address only Docker knows", "danger"]]},
         ]},
        # ================= part 3: keys that change together share a slot
        {"part": 2, "title": "Two coats on two hooks cannot change together",
         "chips": ["`MSET` across two slots", "`CROSSSLOT`, also for MULTI and Lua", "A client split is not atomic"],
         "show": BASE, "set": RAIL(TWO), "links": dict(HIDE, **{M_1: "hide"}),
         "code": {"title": "redis-cli -c, then ClusterDemo", "lines": cut("box3 box2",
             "MSET payment:42 a payment:43 b",
             "(error) CROSSSLOT Keys in request ...",
             "MSET payment:42 payment:43 -> OK",
             "raw MSET on one node    -> CROSSSLOT ...")},
         "beats": [
             {"say": "Mia wants to change payments 42 and 43 in one move. They are in slots 9055 and 13182.",
              "voice": "Mia wants to change payments forty-two and forty-three in one move. They are in slots nine thousand fifty-five and thirteen thousand one hundred eighty-two.",
              "mark": ["rail"], "line": [0], "move": [[M_2, "req", 0]]},
             {"say": "Clerk 2 holds one coat, and clerk 3 holds the other. No clerk holds both, so no clerk can change both in one step.",
              "voice": "Clerk two holds one coat, and clerk three holds the other. No clerk holds both, so no clerk can change both in one step.",
              "mark": ["c2", "c3"], "line": [1], "move": [[M_2, "back", 0, "back"]],
              "notes": [["right", "CROSSSLOT: refused", "danger"]]},
             {"say": "The rule covers each command with several keys, each MULTI and EXEC, and each Lua script.",
              "voice": "The rule covers each command with several keys, each multi and exec, and each Lua script.",
              "mark": ["c2"], "notes": [["top", "MSET, MULTI, EVAL", "plain"]]},
             {"say": "The cluster clients hide part of this. In the demo, Jedis and Lettuce accepted the same MSET.",
              "voice": "The cluster clients hide part of this. In the demo, Jedis and Lettuce accepted the same M SET.",
              "mark": ["mia"], "line": [2]},
             {"say": "Each client split it into one MSET for each slot. Each half is atomic, and the pair is not.",
              "voice": "Each client split it into one M SET for each slot. Each half is atomic, and the pair is not.",
              "mark": ["mia"], "line": [2, 3], "notes": [["top", "two halves, not one step", "danger"]]},
         ]},
        {"part": 2, "title": "A family asks for one hook",
         "chips": ["A hash tag: `{merchant:7}`", "Only the part in braces is hashed", "Both keys in slot 10890"],
         "show": BASE, "set": RAIL(FAMILY), "links": dict(HIDE, **{M_1: "hide"}),
         "code": {"title": "ClusterRouter.kt", "lines": cut("router",
             "fun hashTag(key: String): String {",
             "  val open = key.indexOf('{')",
             "  if (open < 0) return key",
             "  val close = key.indexOf('}', open + 1)",
             "  if (close < 0 || close == open + 1)",
             "    return key",
             "  return key.substring(open + 1, close)",
             "}")},
         "beats": [
             {"say": "A family with two coats asks for one hook, so one clerk keeps both coats.",
              "mark": ["rail"], "notes": [["top", "one hook for a family", "sand"]]},
             {"say": "In the code, that is a hash tag. If a key has an open brace, a later end brace, and text between them, only that text is hashed.",
              "mark": ["rail"], "line": [0, 1, 3, 6], "notes": [["top", "family: a hash tag", "sand"]]},
             {"say": "With no end brace, or with empty braces, the full key is hashed.",
              "mark": ["rail"], "line": [2, 4, 5]},
             {"say": "So `{merchant:7}:payments` and `{merchant:7}:refunds` both hash `merchant:7`. Both are in slot 10890.",
              "voice": "So merchant seven payments and merchant seven refunds both hash merchant seven, in braces. Both are in slot ten thousand eight hundred ninety.",
              "mark": ["c2"], "notes": [["right", "both in slot 10890", "mint"]]},
         ]},
        {"part": 2, "title": "Tag the smallest unit, not the whole shop",
         "chips": ["`MSET` with one tag: OK", "One payment, or one customer", "A shop tag: one hot node"],
         "show": BASE, "set": RAIL(FAMILY), "links": dict(HIDE, **{M_1: "hide"}),
         "code": {"title": "redis-cli -c", "lines": cut("box3",
             "CLUSTER KEYSLOT {merchant:7}:payments",
             "(integer) 10890",
             "MSET {merchant:7}:payments 10",
             "  {merchant:7}:refunds 2",
             "-> Redirected to slot [10890] located ...",
             "OK")},
         "beats": [
             {"say": "The lab asks for the slot of the tagged key, and gets 10890.",
              "voice": "The lab asks for the slot of the tagged key, and gets ten thousand eight hundred ninety.",
              "mark": ["rail"], "line": [0, 1]},
             {"say": "Then the MSET of both keys goes to node 2, and it answers OK.",
              "voice": "Then the M SET of both keys goes to node two, and it answers OK.",
              "mark": ["c2"], "line": [2, 3, 4, 5], "move": [[M_2, "req", 0], [M_2, "back", 1200, "back"]],
              "notes": [["right", "tagged MSET: OK", "mint"]]},
             {"say": "Now a trap. One tag for each shop puts each key of the biggest shop on one slot and one clerk.",
              "mark": ["c2"], "notes": [["right", "one tag per shop", "danger"]]},
             {"say": "More clerks do not help that shop. So tag by the smallest unit that must change in one step: one payment, or one customer.",
              "mark": ["rail"], "notes": [["top", "tag a payment, not shops", "mint"]]},
             {"say": "But hooks do not stay with one clerk for ever. What happens while a hook moves?",
              "mark": ["c3"]},
         ]},
        {"part": 2, "title": "A moving hook gets ASK, for one command",
         "chips": ["`ASK 9055 127.0.0.1:7003`", "`ASKING` before the command", "The table stays as it is"],
         "flat": {"svg": SEQ_ASK},
         "beats": [
             {"say": "Clerk 2 starts to give slot 9055 to clerk 3, coat by coat. That is the classic migration.",
              "voice": "Clerk two starts to give slot nine thousand fifty-five to clerk three, coat by coat. That is the classic migration.",
              "n": 1, "hi": ["m0"]},
             {"say": "Mia asks clerk 2 for a key that already moved. Clerk 2 answers `ASK`, with the address of clerk 3.",
              "voice": "Mia asks clerk two for a key that already moved. Clerk two answers ask, with the address of clerk three.",
              "n": 3, "hi": ["m1", "m2"]},
             {"say": "In the lab, node 3 got the command with no `ASKING` first. It sent Mia back with a MOVED.",
              "voice": "In the lab, node three got the command with no ask flag first. It sent Mia back with a moved error.",
              "n": 5, "hi": ["m3", "m4"]},
             {"say": "So the client sends `ASKING`, then the command, to the new node. It does not change its table for one ASK.",
              "voice": "So the client sends the ask flag, then the command, to the new node. It does not change its table for one ask.",
              "n": 7, "hi": ["m5", "m6"]},
         ]},
        {"part": 2, "title": "Redis 8.4 moves a whole hook at once",
         "chips": ["`CLUSTER MIGRATION IMPORT`", "1,002 keys in 2 to 4 ms", "Each client must fix its table"],
         "show": BASE, "set": RAIL(FAMILY), "links": dict(HIDE, **{M_1: "hide"}),
         "code": {"title": "from the labs folder", "lines": cut("box3",
             "... CLUSTER MIGRATION IMPORT 10890 10890",
             "... CLUSTER MIGRATION STATUS ALL",
             "slots 10890-10890",
             "operation import",
             "state completed",
             "write_pause_ms 0",
             "MOVED 10890 127.0.0.1:7003")},
         "beats": [
             {"say": "Redis 8.4 added `CLUSTER MIGRATION IMPORT`. It moves a whole slot and switches the owner in one step.",
              "voice": "Redis eight point four added cluster migration import. It moves a whole slot and switches the owner in one step.",
              "mark": ["c3"], "line": [0], "notes": [["left", "move one slot at once", "plain"]]},
             {"say": "In the lab, clerk 3 imports slot 10890, the hook of the family.",
              "voice": "In the lab, clerk three imports slot ten thousand eight hundred ninety, the hook of the family.",
              "mark": ["c3"], "line": [0, 1, 2, 3]},
             {"say": "The status said completed, with a write pause of 0 ms. The slot of 1,002 keys moved in 2 to 4 ms, in three runs.",
              "voice": "The status said completed, with a write pause of zero milliseconds. The slot of one thousand two keys moved in two to four milliseconds, in three runs.",
              "mark": ["c3"], "line": [4, 5], "notes": [["left", "1,002 keys in 2-4 ms", "mint"]]},
             {"say": "After that, clerk 1 points the family to clerk 3. The board changed, and a client fixes its card.",
              "voice": "After that, clerk one points the family to clerk three. The board changed, and a client fixes its card.",
              "mark": ["board"], "line": [6]},
             {"say": "The coats are in the right place. Then why does every guest wait at once, one night?",
              "mark": ["mia"]},
         ]},
        # ================= part 4: one slow command
        {"part": 3, "title": "One long search makes every guest wait",
         "chips": ["`KEYS` on 1,000,000 keys", "91 to 102 ms, no match", "A GET waits 89 to 98 ms"],
         "show": BASE + ["watch"], "set": dict(RAIL(), watch={"value": 0.3}), "links": dict(HIDE, **{M_1: "hide"}),
         "code": {"title": "Output of LatencyDemo", "lines": cut("ldemo box4",
             "redis.keys(\"demo:l10:refund:*\")",
             "loaded 1,000,000 payments; ...",
             "KEYS: 1 command,    91 ms in all; ...",
             "...the slowest GET meanwhile waited   89 ms")},
         "beats": [
             {"say": "A guest asks clerk 2 for each refund coat. The clerk walks past each coat on the rail.",
              "voice": "A guest asks clerk two for each refund coat. The clerk walks past each coat on the rail.",
              "mark": ["c2"], "notes": [["right", "a search of every hook", "sand"]]},
             {"say": "In the code, that search is `KEYS`. The demo loaded 1,000,000 keys, and a second thread sent GETs.",
              "voice": "In the code, that search is the keys command. The demo loaded one million keys, and a second thread sent gets.",
              "mark": ["c2"], "line": [0, 1]},
             {"say": "The pattern matched nothing. Make a guess: how long did Mia wait for her one coat?",
              "mark": ["watch"]},
             {"say": "`KEYS` took 91 to 102 ms in six runs. One GET waited 89 to 98 ms, as long as the search.",
              "voice": "Keys took ninety-one to one hundred two milliseconds in six runs. One get waited eighty-nine to ninety-eight milliseconds, as long as the search.",
              "mark": ["watch"], "line": [2, 3], "set": {"watch": {"value": 0.9}}, "move": [[M_2, "req", 0]],
              "notes": [["top", "a GET waited 89 ms", "danger"]]},
             {"say": "One thread runs each command. So one slow command delays each command behind it, on any key.",
              "mark": ["c2"], "notes": [["right", "one command at a time", "plain"]]},
         ]},
        {"part": 3, "title": "Search in steps, with a bookmark",
         "chips": ["`SCAN` and a cursor", "1,000 calls, a GET waits 1 to 3 ms", "A key can come twice"],
         "show": BASE + ["watch"], "set": dict(RAIL(), watch={"value": 0.1}), "links": dict(HIDE, **{M_1: "hide"}),
         "code": {"title": "LatencyDemo.java", "lines": cut("ldemo box4",
             "do {",
             "  ScanResult<String> page =",
             "    redis.scan(cursor, match);",
             "  cursor = page.getCursor();",
             "} while (!cursor.equals(",
             "  ScanParams.SCAN_POINTER_START));",
             "SCAN: 1,000 commands,   547 ms in all; ...",
             "...the slowest GET meanwhile waited    1 ms")},
         "beats": [
             {"say": "So the clerk searches a few hooks, puts a bookmark there, and serves other guests between the steps.",
              "mark": ["c2"], "move": [[M_2, "req", 0], [M_2, "back", 900, "back"]], "notes": [["right", "a few hooks, a bookmark", "sand"]]},
             {"say": "In the code, that is `SCAN`. Each call returns a few keys and a cursor, a bookmark for the next call.",
              "voice": "In the code, that is scan. Each call returns a few keys and a cursor, a bookmark for the next call.",
              "mark": ["c2"], "line": [0, 1, 2, 3, 4, 5]},
             {"say": "The demo took 1,000 calls and 547 to 609 ms in all. The slowest GET waited only 1 to 3 ms.",
              "voice": "The demo took one thousand calls and five hundred forty-seven to six hundred nine milliseconds in all. The slowest get waited only one to three milliseconds.",
              "mark": ["watch"], "line": [6, 7], "notes": [["top", "a GET waited 1-3 ms", "mint"]]},
             {"say": "The price: SCAN can return a key twice, and it can miss a key that comes in while it walks.",
              "voice": "The price: scan can return a key twice, and it can miss a key that comes in while it walks.",
              "mark": ["rail"], "notes": [["top", "twice, or missed", "danger"]]},
             {"say": "The same is true of each command that reads a whole big key. Read it in pages with `HSCAN`, and delete it with `UNLINK`.",
              "voice": "The same is true of each command that reads a whole big key. Read it in pages with H scan, and delete it with unlink.",
              "mark": ["c2"], "notes": [["right", "HSCAN, SSCAN, UNLINK", "plain"]]},
         ]},
        {"part": 3, "title": "Redis keeps the evidence of the slow command",
         "chips": ["`SLOWLOG GET`", "Over 10,000 µs by default", "A clean-up can be slow too"],
         "show": BASE + ["watch"], "set": dict(RAIL(), watch={"value": 0.9}), "links": dict(HIDE, **{M_1: "hide"}),
         "code": {"title": "Diagnostics.java and the output", "lines": cut("diag ldemo box4",
             "public List<SlowCommand> slowest(int n) {",
             "  ...SLOWLOG).add(\"GET\").add(128)));",
             "  return log.stream()",
             "    .sorted(Comparator.comparingLong(",
             "      Slowlog::getExecutionTime).reversed())",
             "    .limit(n)",
             "... [KEYS, demo:l10:refund:*], 88,925 ...")},
         "beats": [
             {"say": "Clerk 2 writes each long job in a notebook. In the code, that notebook is the slow log.",
              "voice": "Clerk two writes each long job in a notebook. In the code, that notebook is the slow log.",
              "mark": ["c2"], "notes": [["right", "notebook: the slow log", "sand"]]},
             {"say": "It keeps the last 128 commands over 10,000 microseconds, the defaults that `CONFIG GET` printed.",
              "voice": "It keeps the last one hundred twenty-eight commands over ten thousand microseconds, the defaults that config get printed.",
              "mark": ["c2"], "line": [1]},
             {"say": "The lab sorts the log by time on the thread. The top entry was the `KEYS`, at 88,925 to 97,766 microseconds.",
              "voice": "The lab sorts the log by time on the thread. The top entry was the keys search, at about eighty-nine to ninety-eight thousand microseconds.",
              "mark": ["watch"], "line": [0, 2, 3, 4, 5, 6], "notes": [["top", "top entry: the KEYS", "plain"]]},
             {"say": "Next in the log came the clean-up of the demo: two scripts of 63,796 and 75,713 microseconds.",
              "voice": "Next in the log came the clean-up of the demo: two scripts of about sixty-four and seventy-six thousand microseconds.",
              "mark": ["c2"], "notes": [["right", "a clean-up is slow too", "danger"]]},
             {"say": "The latency monitor is off by default: its threshold printed 0. `--intrinsic-latency` showed stalls of the machine of 0.05 to 0.61 ms.",
              "voice": "The latency monitor is off by default: its threshold printed zero. The intrinsic latency test showed stalls of the machine under one millisecond.",
              "mark": ["watch"], "notes": [["top", "machine stalls: under 1 ms", "plain"]]},
             {"say": "But what if one coat itself grows huge?",
              "mark": ["rail"]},
         ]},
        # ================= part 5: big keys, hot keys, memory
        {"part": 4, "title": "A huge coat stays on one hook",
         "chips": ["One hash, 200,000 fields", "`MEMORY USAGE`: 9,634,717 bytes", "More nodes do not split it"],
         "show": BASE, "set": RAIL(["navy", "red", ["camel", "mark"], "grey"]), "links": dict(HIDE, **{M_1: "hide"}),
         "code": {"title": "redis-cli", "lines": cut("box5 text",
             "EVAL \"for i=1,200000 do redis.call(...",
             "(integer) 200000",
             "MEMORY USAGE merchant:7:payments",
             "(integer) 9634717",
             "redis-cli --bigkeys",
             "... \"merchant:7:payments\" has 200000 fields")},
         "beats": [
             {"say": "One ticket now covers a bag of 200,000 payments of one shop. In the code, that is one hash with 200,000 fields.",
              "voice": "One ticket now covers a bag of two hundred thousand payments of one shop. In the code, that is one hash with two hundred thousand fields.",
              "mark": ["rail"], "line": [0, 1], "notes": [["top", "one bag: a big key", "sand"]]},
             {"say": "`MEMORY USAGE` printed 9,634,717 bytes, almost ten megabytes in one key.",
              "voice": "Memory usage printed about nine point six million bytes, almost ten megabytes in one key.",
              "mark": ["rail"], "line": [2, 3], "notes": [["top", "9,634,717 bytes", "danger"]]},
             {"say": "Each command that reads all of it is slow, and a move of its slot copies it whole. More clerks do not split one bag.",
              "mark": ["c1"], "notes": [["left", "one bag, one clerk", "danger"]]},
             {"say": "`redis-cli --bigkeys` walks the keys with SCAN and names the biggest key of each type. `--memkeys` names it by bytes.",
              "voice": "Redis C L I with big keys walks the keys with scan and names the biggest key of each type. Mem keys names it by bytes.",
              "mark": ["rail"], "line": [4, 5]},
             {"say": "So split the bag: by day, or by a hash of the payment id.",
              "voice": "So split the bag: by day, or by a hash of the payment I D.",
              "mark": ["rail"], "set": RAIL(["navy", ["red", "mark"], ["camel", "mark"], ["grey", "mark"]]),
              "notes": [["top", "split by day, or id", "mint"]]},
         ]},
        {"part": 4, "title": "One hot coat keeps one clerk busy",
         "chips": ["`HOTKEYS` since Redis 8.6", "One key: 78% of the time", "One slot, one thread"],
         "show": BASE, "set": RAIL(["navy", ["red", "mark"], "camel", "grey"]), "links": dict(HIDE, **{M_1: "hide"}),
         "code": {"title": "redis-cli and redis-benchmark", "lines": cut("box5",
             "SET merchant:7:profile ...",
             "HOTKEYS START METRICS 2 CPU NET",
             "redis-benchmark -q -n 50000 ...",
             "  GET merchant:7:profile",
             "HOTKEYS STOP",
             "HOTKEYS GET")},
         "beats": [
             {"say": "Another coat is small but hot: the profile of the busiest shop. Every guest asks for it.",
              "mark": ["c2"], "move": [[M_2, "req", 0], [M_2, "req", 400], [M_2, "req", 800]],
              "notes": [["right", "one hot coat", "sand"]]},
             {"say": "One slot holds it, so one thread serves it. In the code, that is a hot key.",
              "mark": ["c2"], "line": [0]},
             {"say": "`HOTKEYS` records the command time and the network bytes of each key. The lab sent 50,000 GETs of the profile.",
              "voice": "The hot keys command records the command time and the network bytes of each key. The lab sent fifty thousand gets of the profile.",
              "mark": ["c2"], "line": [1, 2, 3]},
             {"say": "The profile took 4,080 of 5,198 microseconds of command time: 78%. The next key took 9.",
              "voice": "The profile took four thousand eighty of five thousand one hundred ninety-eight microseconds of command time, seventy-eight percent. The next key took nine.",
              "mark": ["c2"], "line": [4, 5], "notes": [["right", "one key: 78% of time", "danger"]]},
             {"say": "Keep a copy in each program, read it from replicas, or split a hot counter into several keys.",
              "mark": ["mia"], "notes": [["top", "copy it, or split it", "mint"]]},
         ]},
        {"part": 4, "title": "Half the coats leave, and the room stays big",
         "chips": ["`used_memory` against the RSS", "44 MB used, RSS 110", "Default defrag did nothing"],
         "show": BASE, "set": RAIL(["navy", ["red", "gap"], "camel", ["grey", "gap"]]), "links": dict(HIDE, **{M_1: "hide"}),
         "beats": [
             {"say": "Memory has its own trap: `used_memory` counts what the allocator gave out. The RSS counts what the kernel gave the process.",
              "voice": "Memory has its own trap: used memory counts what the allocator gave out. The R S S counts what the kernel gave the process.",
              "mark": ["rail"], "notes": [["top", "used_memory and RSS", "plain"]]},
             {"say": "In the lab, 500,000 values of 100 bytes used 81 MB. The RSS was 110 MB.",
              "voice": "In the lab, five hundred thousand small values used eighty-one megabytes. The R S S was one hundred ten megabytes.",
              "mark": ["rail"], "notes": [["left", "81 MB used, RSS 110", "plain"]]},
             {"say": "Then half the coats left. Used memory fell to 44 MB, and the RSS stayed at 110 MB. The room keeps its size.",
              "voice": "Then half the coats left. Used memory fell to forty-four megabytes, and the R S S stayed at one hundred ten megabytes.",
              "mark": ["rail"], "notes": [["left", "44 MB used, RSS 110", "danger"]]},
             {"say": "Active defrag did nothing, because its default lower limit is 100 MB. With 10 MB, the ratio fell from 2.04 to 1.30.",
              "voice": "Active defrag did nothing, because its default lower limit is one hundred megabytes. With ten megabytes, the ratio fell from two point zero four to one point three.",
              "mark": ["c1"], "notes": [["top", "defrag: ratio 2.04 to 1.30", "plain"]]},
             {"say": "Last, which Redis? Version 7.2 and earlier use the BSD license.",
              "voice": "Last, which Redis? Version seven point two and earlier use the B S D license.",
              "mark": ["c2"]},
             {"say": "Version 8.0 and later add the AGPL as a choice.",
              "voice": "Version eight point zero and later add the A G P L as a choice.",
              "mark": ["c2"], "notes": [["right", "7.2: BSD; 8.0: adds AGPL", "plain"]]},
             {"say": "Valkey, a fork backed by the Linux Foundation, is BSD. The commands for hot keys and slot moves here are Redis 8.",
              "voice": "Valkey, a fork backed by the Linux Foundation, is B S D. The commands for hot keys and slot moves here are Redis eight.",
              "mark": ["c3"]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker and Gradle", "17 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box1 box2 box3 box4 note",
             "cd labs",
             "docker compose -f env/redis-cluster.yml up -d --wait",
             "... exec node-1 redis-cli -p 7001",
             "./gradlew :redis:test --tests 'sfz.cache.l10.*'",
             "17 tests completed, 17 failed",
             "redis/src/main/kotlin/sfz/cache/l10/ClusterRouter.kt",
             "redis/src/main/java/sfz/cache/l10/Diagnostics.java",
             "./gradlew :redis:test --tests 'sfz.cache.l10.*'",
             "ClusterRouterTest 11/11, DiagnosticsTest 6/6",
             "./gradlew :redis:demo -Pmain=sfz.cache.l10.demo.ClusterDemo",
             "docker compose -f env/redis-cluster.yml down -v",
             "docker compose -f env/redis.yml up -d --wait",
             "./gradlew :redis:demo -Pmain=sfz.cache.l10.demo.LatencyDemo")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start the cluster of three nodes with Docker, and open a prompt on node 1.",
              "voice": "Now do it on your own computer. From the labs folder, start the cluster of three nodes with Docker, and open a prompt on node one.",
              "line": [0, 1, 2]},
             {"say": "Run the lab tests with Gradle. On the test Mac, all 17 tests failed at first.",
              "voice": "Run the lab tests with Gradle. On the test Mac, all seventeen tests failed at first.",
              "line": [3, 4]},
             {"say": "In `ClusterRouter.kt`, write the slot, the hash tag and the loop that follows MOVED and ASK. In `Diagnostics.java`, write the slow log and the big keys.",
              "voice": "In cluster router dot K T, write the slot, the hash tag and the loop that follows moved and ask. In diagnostics dot java, write the slow log and the big keys.",
              "line": [5, 6]},
             {"say": "Run the tests again. With the reference answer, all 11 router tests and all 6 diagnostics tests passed.",
              "voice": "Run the tests again. With the reference answer, all eleven router tests and all six diagnostics tests passed.",
              "line": [7, 8]},
             {"say": "Then run the cluster demo, and stop the cluster.",
              "line": [9, 10]},
             {"say": "For the latency demo, start the single Redis, and run the demo against it.",
              "line": [11, 12]},
         ]},
        {"part": 4, "title": "Back in the cloakroom, the queue moves",
         "chips": ["Slots, tags, SCAN", "Split big and hot keys", "A tag for a whole shop"],
         "callout": ["insight", "Rule", "More clerks do not split a big key or a hot key, so split the key."],
         "show": BASE + ["card"], "set": RAIL(), "links": {M_3: "hide"},
         "code": {"title": "on a Redis that you own", "lines": cut("text",
             "SCAN",
             "HSCAN",
             "SLOWLOG GET 10",
             "--memkeys")},
         "beats": [
             {"say": "The next evening, Mia reads her card and goes straight to the right clerk. The three clerks serve the queue again.",
              "mark": ["mia"], "move": [[M_2, "req", 0], [M_2, "back", 1300, "back"]],
              "notes": [["top", "the queue moves again", "mint"]]},
             {"say": "Each family has one hook, and no clerk searches the whole rail.",
              "mark": ["rail"], "set": RAIL(FAMILY)},
             {"say": "In your code, look for keys used together in one MULTI, one script or one MSET. Do they share one hash tag?",
              "voice": "In your code, look for keys used together in one multi, one script or one M SET. Do they share one hash tag?",
              "mark": ["card"], "notes": [["top", "one hash tag?", "sand"]]},
             {"say": "Look for `KEYS`, and for `HGETALL` on keys that grow. Change them to `SCAN` and `HSCAN`.",
              "voice": "Look for keys, and for H get all on keys that grow. Change them to scan and H scan.",
              "mark": ["c2"], "line": [0, 1]},
             {"say": "On a Redis that you own, read `SLOWLOG GET 10` and the top lines of `--memkeys`. Which key in your code holds a whole shop?",
              "voice": "On a Redis that you own, read slow log get ten and the top lines of mem keys. Which key in your code holds a whole shop?",
              "mark": ["rail"], "line": [2, 3], "notes": [["top", "which key holds a shop?", "mint"]]},
         ]},
    ],
}

OK_ING = {"morning", "nothing", "thing", "string", "pending", "setting", "blocking", "evening"}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    for s, st in enumerate(STORY["steps"]):
        if len(st["title"].split()) > 9:
            bad.append(f"step {s + 1}: title of {len(st['title'].split())} words")
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            if re.search(r"[^\x00-\x7f]", t):
                bad.append(f"step {s + 1} beat {b + 1}: a letter that is not ASCII in the voice")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in OK_ING:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5:
                    bad.append(f"step {s + 1} beat {b + 1}: a note of {len(n[1].split())} words: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/cache-10.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
