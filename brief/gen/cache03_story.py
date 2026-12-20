#!/usr/bin/env python3
"""The story video of cache-03, "Core data types and their encodings": writes content/story/cache-03.json (rules:
brief/STORY.md). It continues the stage of the lesson (brief/gen/cache03_stage.py): the same cloakroom, the same clerk
Ben, the same guest Mia and the same chair, rail, stopwatch and ranking board, and it plays alone.

The plan:
- The place: the cloakroom at the party of your card company. The cloakroom is Redis, a ticket is a key, a coat is a value.
- The people: Ben, the one clerk (the one thread of Redis), and Mia, a guest who comes back to the counter again and again (a client of the payments app).
- The stake: Mia keeps payment 43 as one closed bag; she takes the full bag out to change one status, and a change by another guest in between is lost. Later, one big pile makes each guest wait.
- Steps 1 to 3 (part 1): the cloakroom and the stake; GET, change, SET loses a change, and HSET changes one field (the second HSET answers 0); five types by the main operation, the cost in Big-O on one thread, WRONGTYPE.
- Steps 4 to 6 (part 2): a few coats on one chair are a listpack (OBJECT ENCODING: int, embstr, listpack); at coat 129 Ben moves each coat to the rail: 1076 to 10872 bytes, a skip list; one limit is enough (a member of 65 bytes), and the switch goes one way.
- Steps 7 and 8 (part 3): each ticket costs 55 bytes, 78 with a TTL; 40 million keys are about 2.2 GB of bookkeeping; 100 small values in one bag cost 9 bytes each, but the bag has one deadline; Valkey rebuilt its keyspace.
- Steps 9 to 11 (part 4): the ranking board is a sorted set; m-anna is third and ZREVRANK answers 2; ties sort by name and REV flips them; scores are doubles; Leaderboard.kt adds one to the rank and returns null for a shop with no entry.
- Steps 12 to 14 (part 5): the flagged cards grow from 50 to a million; a sequence diagram: a PING waits 48 to 56 ms behind one SMEMBERS of 50 to 62 ms; the slow log (DEL 42 to 50 ms, no UNLINK, about 37 MB); four habits.
- Steps 15 and 16: how to do it on your computer (the lab, 14 tests); the return.
- The first fix that fails: give each tiny value its own ticket. Each ticket costs 55 bytes of bookkeeping before the coat.
- The turn: pick the type by the operation, keep small values in one bag on a chair (a small hash), keep a ranking on a board (a sorted set), and hand out a big pile in pages (SSCAN) and free it with UNLINK.
- The real thing: the redis-cli boxes (HSET, OBJECT ENCODING, MEMORY USAGE, ZREVRANK, the slow log), keycost.sh and its output, Leaderboard.kt and EncodingProbe.java of the lab, in code panels and one sequence diagram.
- The cost or the limit: the switch to the big encoding goes one way and costs about ten times the memory; a bag has one TTL for all its values; an O(N) read of a big key holds the one clerk.
- The return: at the next party, Mia's change is one HSET, and nobody waits. In your code, look for a key that grows with no limit, and run redis-cli --bigkeys.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from cache03_stage import STAGE        # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/redis/src"
LESSON = json.loads((ROOT / "content/lessons/cache-03.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "probe": (LAB / "solution/java/sfz/cache/l03/EncodingProbe.java").read_text(),
    "board": (LAB / "solution/kotlin/sfz/cache/l03/Leaderboard.kt").read_text(),
    "note": (ROOT / "brief/retrofit/cache-03.md").read_text(),
    "task": "cd labs && " + LESSON["lab"]["run"],
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake", "analogy"))
             + "\n" + "\n".join(LESSON["lab"]["steps"] + LESSON["lab"]["files"] + LESSON["lab"]["hints"])
             + "\n" + LESSON["lab"]["done_when"]).replace("`", ""),
}


def cut(where, *lines):
    """A panel: each line, without its indent, without a "# " in front, without a "..." at either end and with runs of
    spaces made one, is in one of the sources `where`."""
    keys = where.split()
    sq = lambda t: re.sub(r"\s+", " ", t)
    for l in lines:
        core = l.strip()
        core = core[2:] if core.startswith("# ") else core
        core = core[3:].strip() if core.startswith("...") else core
        core = core[:-3].strip() if core.endswith("...") else core
        if core and not any(sq(core) in sq(SRC.get(k, "")) for k in keys):
            raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


MB, BC, BR = "mb", "bc", "br"
BASE = ["ben", "chair", "rail", "mia", "watch"]
RAIL0 = {"coats": [["navy", "gap"], ["red", "gap"], ["camel", "gap"], ["green", "gap"]]}
RAIL1 = {"coats": ["navy", "red", "camel", "green"]}
START = {"chair": {"coats": 3}, "rail": RAIL0, "watch": {"value": .05}}
FULL = {"chair": {"coats": 0}, "rail": RAIL1, "watch": {"value": .05}}
BAG = {"chair": {"coats": 4}, "rail": RAIL1, "watch": {"value": .05}}
BOARD0 = {"lines": ["line", "line", "line", "line"]}

things = json.loads(json.dumps(STAGE["things"]))

SEQ_WAIT = seq(["Report", "Ben", "Mia"], [
    {"from": "Report", "to": "Ben", "label": "SMEMBERS flagged:cards"},
    {"from": "Mia", "to": "Ben", "label": "PING"},
    {"from": "Ben", "to": "Ben", "label": "50 to 62 ms of work"},
    {"from": "Ben", "to": "Report", "label": "1,000,000 members", "kind": "reply"},
    {"from": "Ben", "to": "Mia", "label": "PONG after 48 to 56 ms", "kind": "reply"},
], label="One thread: a PING waits behind one SMEMBERS of a big set")

STORY = {
    "slug": "cache-03", "lesson": "cache-03", "section": 0,
    "title": "One clerk, many coats: the types and encodings of Redis",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": STAGE["slots"],
    "things": things,
    "links": STAGE["links"],
    "steps": [
        # ================= part 1: pick the type by the operation
        {"part": 0, "title": "One clerk keeps the things of your payments app",
         "chips": ["Redis: keys and values", "One thread for each command", "A full bag loses a change"],
         "show": BASE, "set": START,
         "beats": [
             {"say": "It is the party of your card company. Ben runs the cloakroom, and he is the only clerk.",
              "mark": ["ben"], "notes": [["top", "one clerk, one counter", "sand"]]},
             {"say": "In the code, the cloakroom is Redis. A ticket is a key, and a coat is a value.",
              "mark": ["ben"], "notes": [["top", "the cloakroom: Redis", "sand"]]},
             {"say": "Ben does one job at a time. Redis also runs each command on one thread, one after another.",
              "mark": ["ben"], "notes": [["left", "one thread", "sand"]]},
             {"say": "Mia is a guest who comes back to the counter again and again. In the code, she is a client.",
              "mark": ["mia"], "move": [[MB, "req", 0], [MB, "back", 1000, "back"]],
              "notes": [["left", "Mia: a client", "sand"]]},
             {"say": "Tonight, two things go wrong: a change disappears, and later every guest waits. Make a guess: why?",
              "mark": ["mia"]},
         ]},
        {"part": 0, "title": "A hash keeps the change that a bag loses",
         "chips": ["`HSET payment:43 status settled`", "One field in one command", "GET, change, SET loses a write"],
         "show": BASE, "set": START,
         "code": {"title": "at the redis-cli prompt", "lines": cut("box1",
             "HSET payment:43 status approved ...",
             "(integer) 3",
             "HSET payment:43 status settled",
             "(integer) 0",
             "HGETALL payment:43",
             "1) \"status\"",
             "2) \"settled\"")},
         "beats": [
             {"say": "Mia keeps payment 43 as one closed bag, a JSON string. To change its status, she takes out the full bag.",
              "voice": "Mia keeps payment forty-three as one closed bag, a J S O N string. To change its status, she takes out the full bag.",
              "mark": ["mia"], "move": [[MB, "req", 0], [MB, "back", 1000, "back"]]},
             {"say": "Before she hands it back, another guest writes into the same bag. Mia's old copy then wipes out that change.",
              "mark": ["ben"], "move": [[MB, "req", 0]], "notes": [["left", "a change is lost", "danger"]]},
             {"say": "That is a GET, a change in your code, and a SET. Another client can write between the two commands.",
              "mark": ["mia"], "notes": [["left", "GET, change, SET", "danger"]]},
             {"say": "A hash is a bag with pockets. `HSET` changes one pocket in one command, and the other pockets stay.",
              "voice": "A hash is a bag with pockets. H set changes one pocket in one command, and the other pockets stay.",
              "mark": ["mia"], "line": [2, 4, 5, 6], "move": [[MB, "req", 0], [MB, "back", 900, "back"]],
              "notes": [["left", "HSET: one field", "mint"]]},
             {"say": "The second `HSET` answered 0. It added no new field, and it changed only the status.",
              "voice": "The second H set answered zero. It added no new field, and it changed only the status.",
              "mark": ["ben"], "line": [3]},
         ]},
        {"part": 0, "title": "Pick the type by the operation you do most",
         "chips": ["Five core types", "`HGET` O(1), `SMEMBERS` O(N)", "`WRONGTYPE` on the wrong command"],
         "show": BASE, "set": START,
         "code": {"title": "at the redis-cli prompt", "lines": cut("box1",
             "INCRBY auths:today 41",
             "RPUSH settlement:queue batch-1 ...",
             "LPOP settlement:queue",
             "SADD fraud:flagged card:7 card:9 card:7",
             "ZADD merchants:approved 42 m-17 ...",
             "GET payment:43",
             "(error) WRONGTYPE Operation against ...")},
         "beats": [
             {"say": "Redis has five core types. A string holds a counter, such as the approvals of today, with `INCRBY`.",
              "voice": "Redis has five core types. A string holds a counter, such as the approvals of today, with incr by.",
              "mark": ["ben"], "line": [0]},
             {"say": "A list keeps settlement batches in order. A set keeps flagged cards, and a sorted set ranks shops.",
              "mark": ["ben"], "line": [1, 2, 3, 4]},
             {"say": "Each command has a cost in Big-O, where N is the number of items in the key.",
              "voice": "Each command has a cost in big O, where N is the number of items in the key.",
              "mark": ["ben"], "notes": [["top", "cost: Big-O of N", "plain"]]},
             {"say": "`HGET` and `SADD` are O(1): the work does not grow. `SMEMBERS` and `HGETALL` are O(N).",
              "voice": "H get and S add are order one: the work does not grow. S members and H get all are order N.",
              "mark": ["watch"], "notes": [["right", "SMEMBERS: O(N)", "danger"]]},
             {"say": "Each command works on one type only. A `GET` on the hash failed with a wrong-type error.",
              "voice": "Each command works on one type only. A get on the hash failed with a wrong type error.",
              "mark": ["ben"], "line": [5, 6], "notes": [["top", "WRONGTYPE", "danger"]]},
         ]},
        # ================= part 2: small keys pack into one block
        {"part": 1, "title": "A few coats lie on one chair",
         "chips": ["`OBJECT ENCODING payment:43`", "listpack: entries side by side", "A walk from the top, O(N)"],
         "show": BASE, "set": START,
         "code": {"title": "at the redis-cli prompt", "lines": cut("box2",
             "OBJECT ENCODING auths:today",
             "\"int\"",
             "OBJECT ENCODING card:7:status",
             "\"embstr\"",
             "OBJECT ENCODING payment:43",
             "\"listpack\"")},
         "beats": [
             {"say": "How much room does a coat take? With a few coats, Ben lays them on one chair.",
              "mark": ["chair"], "move": [[BC, "req", 0]]},
             {"say": "To find a coat, he looks through the pile from the top. With a few coats, that walk is cheap.",
              "mark": ["chair"], "move": [[BC, "back", 0, "back"]], "notes": [["left", "a pile on a chair", "sand"]]},
             {"say": "In the code, the chair is a listpack: one block of memory, with the entries one after another.",
              "mark": ["chair"], "notes": [["left", "chair: a listpack", "sand"]]},
             {"say": "The type stays the same, but the layout behind it changes. That layout is the encoding.",
              "mark": ["ben"]},
             {"say": "`OBJECT ENCODING` shows it. The counter is an int, the status is an embstr, and the payment is a listpack.",
              "voice": "Object encoding shows it. The counter is an int, the status is an embedded string, and the payment is a listpack.",
              "mark": ["chair"], "line": [0, 1, 2, 3, 4, 5]},
         ]},
        {"part": 1, "title": "Coat 129 sends every coat to the rail",
         "chips": ["`ZADD board 129 m-129`", "listpack to skiplist", "1,076 to 10,872 bytes"],
         "show": BASE, "set": START,
         "code": {"title": "at the redis-cli prompt", "lines": cut("box2",
             "EVAL \"for i = 1, 128 do ...",
             "MEMORY USAGE board",
             "(integer) 1076",
             "ZADD board 129 m-129",
             "OBJECT ENCODING board",
             "\"skiplist\"",
             "MEMORY USAGE board",
             "(integer) 10872")},
         "beats": [
             {"say": "Ben puts 128 coats of a ranking on the chair. The sorted set takes 1,076 bytes.",
              "voice": "Ben puts one hundred twenty-eight coats of a ranking on the chair. The sorted set takes one thousand seventy-six bytes.",
              "mark": ["chair"], "set": {"chair": {"coats": 5}}, "line": [0, 1, 2]},
             {"say": "Now one more coat comes. Make a guess: how much room does coat 129 cost?",
              "voice": "Now one more coat comes. Make a guess: how much room does coat one hundred twenty-nine cost?",
              "mark": ["chair"], "set": {"chair": {"coats": 5}}, "move": [[MB, "req", 0]], "line": [3]},
             {"say": "At coat 129, Ben moves each coat to the rail, sorted by the last digit of the ticket.",
              "voice": "At coat one hundred twenty-nine, Ben moves each coat to the rail, sorted by the last digit of the ticket.",
              "mark": ["rail"], "set": FULL, "move": [[BC, "back", 0, "back"], [BR, "write", 900]]},
             {"say": "Hangers and tickets take more room than coats. The key grew from 1,076 to 10,872 bytes, about ten times.",
              "voice": "Hangers and tickets take more room than coats. The key grew from one thousand seventy-six to ten thousand eight hundred seventy-two bytes, about ten times.",
              "mark": ["rail"], "set": FULL, "line": [6, 7], "notes": [["right", "about ten times bigger", "danger"]]},
             {"say": "In the code, the rail is a hash table. Each entry has its own piece of memory, with pointers of 8 bytes.",
              "voice": "In the code, the rail is a hash table. Each entry has its own piece of memory, with pointers of eight bytes.",
              "mark": ["rail"], "set": FULL, "line": [4, 5], "notes": [["right", "rail: a hash table", "sand"]]},
         ]},
        {"part": 1, "title": "One long coat is enough, and coats never return",
         "chips": ["`zset-max-listpack-value 64`", "65 bytes: skiplist at once", "`ZREM` does not go back"],
         "callout": ["insight", "Rule", "One limit is enough: 129 members or one value of 65 bytes."],
         "show": BASE, "set": FULL,
         "code": {"title": "at the redis-cli prompt", "lines": cut("box2",
             "ZREM board m-129",
             "OBJECT ENCODING board",
             "\"skiplist\"",
             "ZADD small 1 m-1 2 xxxxxxxxxxxxxxxxxx...",
             "OBJECT ENCODING small",
             "\"skiplist\"",
             "2) \"128\"",
             "4) \"64\"")},
         "beats": [
             {"say": "A big sorted set keeps two things. A hash table maps each member to its score.",
              "mark": ["rail"]},
             {"say": "A skip list keeps the members in score order. So an add and a rank cost O(log N).",
              "voice": "A skip list keeps the members in score order. So an add and a rank cost order log N.",
              "mark": ["rail"], "notes": [["right", "a skip list: score order", "plain"]]},
             {"say": "One limit is enough. A set with two members became a skip list, because one member had 65 bytes.",
              "voice": "One limit is enough. A set with two members became a skip list, because one member had sixty-five bytes.",
              "mark": ["rail"], "line": [3, 4, 5, 6, 7], "notes": [["right", "one value of 65 bytes", "danger"]]},
             {"say": "Then a guest leaves, and `ZREM` takes the key back to 128 members. The coats stay on the rail.",
              "voice": "Then a guest leaves, and Z rem takes the key back to one hundred twenty-eight members. The coats stay on the rail.",
              "mark": ["rail"], "line": [0, 1, 2], "move": [[MB, "req", 0]], "notes": [["right", "the switch goes one way", "danger"]]},
             {"say": "To get the small form back, write the key again from the start. And what does each ticket cost?",
              "mark": ["chair"]},
         ]},
        # ================= part 3: each key pays a fixed cost
        {"part": 2, "title": "Each ticket costs 55 bytes before the coat",
         "chips": ["100,000 keys with the value `done`", "55 bytes a key, 78 with a TTL", "Bookkeeping fills the RAM"],
         "show": BASE, "set": FULL,
         "code": {"title": "keycost.sh, on the test Mac", "lines": cut("box3",
             "for way in key key-with-ttl hash-field; do",
             "  cmd=\"'SET', 'idem:' .. i, 'done'\" ;;",
             "  ...'done', 'EX', 3600\" ;;",
             "key: 55 bytes per value",
             "key-with-ttl: 78 bytes per value")},
         "beats": [
             {"say": "The first fix for many tiny values: give each value its own ticket. Ben weighs 100,000 tiny keys.",
              "voice": "The first fix for many tiny values: give each value its own ticket. Ben weighs one hundred thousand tiny keys.",
              "mark": ["rail"], "line": [0, 1]},
             {"say": "Each key cost 55 bytes. The key name and the value were only about 14 of them.",
              "voice": "Each key cost fifty-five bytes. The key name and the value were only about fourteen of them.",
              "mark": ["rail"], "line": [3], "notes": [["right", "a tiny key: 55 bytes", "danger"]]},
             {"say": "The rest is the hanger and the ticket. All keys live in one big hash table, the keyspace.",
              "mark": ["rail"], "notes": [["right", "the keyspace", "plain"]]},
             {"say": "Make a guess: what does a deadline add? A key with a TTL, a time to live, cost 78 bytes.",
              "voice": "Make a guess: what does a deadline add? A key with a T T L, a time to live, cost seventy-eight bytes.",
              "mark": ["rail"], "line": [2, 4], "notes": [["right", "with a TTL: 78 bytes", "danger"]]},
             {"say": "Redis keeps a second table of the keys with a deadline. So 40 million session keys are about 2.2 GB of bookkeeping alone.",
              "voice": "Redis keeps a second table of the keys with a deadline. So forty million session keys are about two point two gigabytes of bookkeeping alone.",
              "mark": ["ben"], "notes": [["top", "40 million keys: 2.2 GB", "danger"]]},
         ]},
        {"part": 2, "title": "One bag of small values costs 9 bytes each",
         "chips": ["1,000 hashes of 100 fields", "9 bytes a value, still a listpack", "One TTL for the full bag"],
         "show": BASE, "set": FULL,
         "code": {"title": "keycost.sh, on the test Mac", "lines": cut("box3",
             "hash-field)",
             "  cmd=\"'HSET', 'idem:' ..",
             "    math.floor(i / 100),",
             "    i % 100, 'done'\" ;;",
             "key: 55 bytes per value",
             "hash-field: 9 bytes per value")},
         "beats": [
             {"say": "So Ben changes the rule. He puts 100 small values in one bag on a chair.",
              "voice": "So Ben changes the rule. He puts one hundred small values in one bag on a chair.",
              "mark": ["chair"], "set": BAG, "move": [[BC, "write", 0]], "line": [0, 1, 2, 3]},
             {"say": "In the code, that is 1,000 small hashes with 100 fields each. Each hash stays a listpack.",
              "voice": "In the code, that is one thousand small hashes with one hundred fields each. Each hash stays a listpack.",
              "mark": ["chair"], "set": BAG, "line": [1, 2, 3]},
             {"say": "Each value now cost 9 bytes, against 55 for a key of its own.",
              "voice": "Each value now cost nine bytes, against fifty-five for a key of its own.",
              "mark": ["chair"], "set": BAG, "line": [4, 5], "notes": [["left", "a field: 9 bytes", "mint"]]},
             {"say": "The bag has a price. A TTL belongs to the full hash, so one field cannot have its own deadline.",
              "voice": "The bag has a price. A T T L belongs to the full hash, so one field cannot have its own deadline.",
              "mark": ["chair"], "set": BAG, "notes": [["left", "one deadline per bag", "danger"]]},
             {"say": "Use a bag for small values that live and die together. Valkey, a fork of Redis, rebuilt its keyspace to save about 20 bytes a key.",
              "voice": "Use a bag for small values that live and die together. Valkey, a fork of Redis, rebuilt its keyspace to save about twenty bytes a key.",
              "mark": ["ben"], "set": BAG},
         ]},
        # ================= part 4: ranks start at 0, ties sort by name
        {"part": 3, "title": "The third place is rank 2",
         "chips": ["`ZREVRANK merchants:today m-anna`", "Ranks start at 0", "A rank on screen is off by one"],
         "callout": ["warn", "Rule", "Add one to a rank before a person sees it."],
         "show": BASE + ["board"], "set": dict(BAG, board=BOARD0),
         "code": {"title": "at the redis-cli prompt", "lines": cut("box4",
             "ZADD merchants:today 5 m-anna 5 m-bert ...",
             "ZREVRANK merchants:today m-anna WITHSCORE",
             "1) (integer) 2",
             "2) \"5\"",
             "ZREVRANK merchants:today m-zed",
             "(nil)")},
         "beats": [
             {"say": "Now the guests want a ranking of the shops. A cloakroom has no list in score order, so Ben adds a board.",
              "mark": ["board"]},
             {"say": "In the code, the board is a sorted set. It stays sorted on each write, so the top ten is one short read.",
              "mark": ["board"], "notes": [["top", "board: a sorted set", "sand"]]},
             {"say": "Four shops go on the board. The shop `m-anna` has 5 approvals, and it is third.",
              "voice": "Four shops go on the board. The shop M Anna has five approvals, and it is third.",
              "mark": ["board"], "line": [0], "move": [[MB, "req", 0], [MB, "back", 800, "back"]]},
             {"say": "Mia asks for its place with `ZREVRANK`. Make a guess: what number comes back?",
              "voice": "Mia asks for its place with Z rev rank. Make a guess: what number comes back?",
              "mark": ["mia"], "line": [1], "move": [[MB, "req", 0]]},
             {"say": "The answer is 2, because ranks start at 0. A shop with no entry gets nil.",
              "voice": "The answer is two, because ranks start at zero. A shop with no entry gets nil.",
              "mark": ["board"], "line": [2, 3, 4, 5], "set": {"board": {"lines": ["line", "line", ["line", True], "line"]}},
              "move": [[MB, "back", 0, "back"]], "notes": [["top", "third place: rank 2", "danger"]]},
         ]},
        {"part": 3, "title": "Ties sort by name, and scores are doubles",
         "chips": ["`ZRANGE ... REV WITHSCORES`", "REV flips the ties too", "Large scores lose a digit"],
         "show": BASE + ["board"], "set": dict(BAG, board=BOARD0),
         "code": {"title": "at the redis-cli prompt", "lines": cut("box4",
             "ZRANGE merchants:today 0 -1 WITHSCORES",
             "3) \"m-anna\"",
             "5) \"m-bert\"",
             "ZRANGE merchants:today 0 -1 REV WITHSCORES",
             "3) \"m-bert\"",
             "5) \"m-anna\"")},
         "beats": [
             {"say": "The shops `m-anna` and `m-bert` both have 5. Equal scores sort by name, byte by byte.",
              "voice": "The shops M Anna and M Bert both have five. Equal scores sort by name, byte by byte.",
              "mark": ["board"], "line": [0, 1, 2], "notes": [["top", "a tie sorts by name", "plain"]]},
             {"say": "Low to high, `m-anna` comes first. With `REV`, the full order flips, and the tie flips too.",
              "voice": "Low to high, M Anna comes first. With reverse, the full order flips, and the tie flips too.",
              "mark": ["board"], "line": [3, 4, 5], "set": {"board": {"lines": ["line", ["line", True], ["line", True], "line"]}}},
             {"say": "Scores are doubles. A whole number of sixteen digits came back one lower than the number that went in.",
              "mark": ["board"], "notes": [["top", "a score is a double", "danger"]]},
             {"say": "And 0.1 plus 0.2 gave 0.30000000000000004. So store cents as whole numbers below 2^53.",
              "voice": "And zero point one plus zero point two gave a little more than zero point three. So store cents as whole numbers below two to the fifty-third.",
              "mark": ["board"], "notes": [["top", "cents, below 2^53", "mint"]]},
         ]},
        {"part": 3, "title": "The lab code adds one to each rank",
         "chips": ["`zrevrankWithScore` in Jedis", "Rank and score in one round trip", "`null` for a missing shop"],
         "show": BASE + ["board"], "set": dict(BAG, board=BOARD0),
         "code": {"title": "Leaderboard.kt", "lines": cut("board",
             "fun record(merchant: String, n: Long = 1)...",
             "val hit: KeyValue<Long, Double>? =",
             "  redis.zrevrankWithScore(key, merchant)",
             "return hit?.let {",
             "  Standing(merchant, it.value.toLong(),",
             "    it.key + 1) }")},
         "beats": [
             {"say": "In the lab, `record` adds one approval with `zincrby`. It creates the member if it is new.",
              "voice": "In the lab, record adds one approval with Z incr by. It creates the member if it is new.",
              "mark": ["board"], "line": [0]},
             {"say": "`zrevrankWithScore` gives the rank and the score in one round trip.",
              "voice": "Z rev rank with score gives the rank and the score in one round trip.",
              "mark": ["mia"], "line": [1, 2], "move": [[MB, "req", 0], [MB, "back", 900, "back"]]},
             {"say": "The rank comes from 0, so the code adds one before a person sees it.",
              "voice": "The rank comes from zero, so the code adds one before a person sees it.",
              "mark": ["board"], "line": [5], "notes": [["top", "it.key + 1", "mint"]]},
             {"say": "For a shop with no entry, the call returns null. The question mark in Kotlin makes you handle it.",
              "mark": ["board"], "line": [1, 3]},
             {"say": "The board stays small. But one set of flagged cards grows for two years.",
              "mark": ["rail"]},
         ]},
        # ================= part 5: one big key makes each client wait
        {"part": 4, "title": "One pile of a million coats",
         "chips": ["`SMEMBERS flagged:cards`", "From 50 to 1,000,000 members", "The code never changed"],
         "show": BASE, "set": BAG,
         "code": {"title": "at the redis-cli prompt", "lines": cut("box5 text",
             "EVAL \"for i = 1, 1000000 do ...",
             "MEMORY USAGE flagged:cards",
             "# MEMORY USAGE said 37,277,592 bytes")},
         "beats": [
             {"say": "The fraud team keeps a set of flagged cards. It started with 50 members.",
              "voice": "The fraud team keeps a set of flagged cards. It started with fifty members.",
              "mark": ["rail"]},
             {"say": "Two years later, it holds a million. The code that reads it in one call never changed.",
              "mark": ["rail"], "line": [0], "notes": [["right", "1,000,000 members", "danger"]]},
             {"say": "`MEMORY USAGE` said about 37 MB for that one key.",
              "voice": "Memory usage said about thirty-seven megabytes for that one key.",
              "mark": ["rail"], "line": [1, 2], "notes": [["right", "one key: about 37 MB", "danger"]]},
             {"say": "A report reads all of it with one `SMEMBERS`, an O(N) read. Ben carries the full pile to the counter.",
              "voice": "A report reads all of it with one S members, an order N read. Ben carries the full pile to the counter.",
              "mark": ["ben"], "move": [[BR, "heavy", 0, "back"]]},
             {"say": "At that moment, Mia sends a short ping. Make a guess: how long does she wait?",
              "mark": ["mia"], "move": [[MB, "req", 0]]},
         ]},
        {"part": 4, "title": "A ping waits behind one big read",
         "chips": ["SMEMBERS: 50 to 62 ms", "PING: 48 to 56 ms", "Each client waits its turn"],
         "flat": {"svg": SEQ_WAIT},
         "beats": [
             {"say": "Here is the order, from top to bottom. The report asks for the full set first.",
              "n": 1, "hi": ["m0"]},
             {"say": "Then Mia sends `PING`. Ben does one job at a time, so the ping waits.",
              "voice": "Then Mia sends ping. Ben does one job at a time, so the ping waits.",
              "n": 2, "hi": ["m1"]},
             {"say": "The big read took 50 to 62 milliseconds, by the slow log.",
              "voice": "The big read took fifty to sixty-two milliseconds, by the slow log.",
              "n": 3, "hi": ["m2"]},
             {"say": "Only after the million members go out does Mia get her answer. She waited 48 to 56 milliseconds.",
              "voice": "Only after the million members go out does Mia get her answer. She waited forty-eight to fifty-six milliseconds.",
              "n": 5, "hi": ["m3", "m4"]},
             {"say": "Alone, a ping took 0.3 milliseconds. A checkout that calls Redis five times pays that wait each time.",
              "voice": "Alone, a ping took zero point three milliseconds. A checkout that calls Redis five times pays that wait each time.",
              "n": 5, "hi": ["m4"]},
         ]},
        {"part": 4, "title": "Hand out the pile in pages, free it elsewhere",
         "chips": ["`SSCAN`, `UNLINK`", "DEL: 42 to 50 ms", "A full read holds the clerk"],
         "show": BASE, "set": dict(BAG, watch={"value": .75}),
         "code": {"title": "SLOWLOG GET 5, one run", "lines": cut("box5",
             "DEL flagged:cards                 49963",
             "SMEMBERS flagged:cards            57374",
             "EVAL ... flagged:copy            716573",
             "UNLINK flagged:copy",
             "SLOWLOG GET 5")},
         "beats": [
             {"say": "The slow log lists each command over 10 milliseconds. A `DEL` of the big set took 42 to 50 milliseconds.",
              "voice": "The slow log lists each command over ten milliseconds. A delete of the big set took forty-two to fifty milliseconds.",
              "mark": ["watch"], "line": [0, 1, 4], "notes": [["left", "DEL: 42 to 50 ms", "danger"]]},
             {"say": "`UNLINK` is not in the list. It removes the key at once, and another thread frees the memory.",
              "voice": "Unlink is not in the list. It removes the key at once, and another thread frees the memory.",
              "mark": ["ben"], "line": [3], "set": {"watch": {"value": .05}}, "notes": [["left", "UNLINK: under 10 ms", "mint"]]},
             {"say": "So Ben hands out the pile in pages. `SSCAN` returns one batch and a cursor for the next call.",
              "voice": "So Ben hands out the pile in pages. S scan returns one batch and a cursor for the next call.",
              "mark": ["ben"], "set": {"watch": {"value": .05}},
              "move": [[BR, "back", 0, "back"], [BR, "back", 900, "back"], [MB, "req", 400], [MB, "back", 1300, "back"]]},
             {"say": "Between two pages, Mia gets her answer at once.",
              "mark": ["mia"], "set": {"watch": {"value": .05}}, "move": [[MB, "req", 0], [MB, "back", 600, "back"]]},
         ]},
        {"part": 4, "title": "Four habits keep the clerk free",
         "chips": ["`SSCAN`, `UNLINK`, `--bigkeys`", "One set per day", "A full read of a big key"],
         "show": BASE, "set": BAG,
         "code": {"title": "Four habits", "lines": cut("text",
             "1. Read big collections in pages:",
             "   SSCAN, HSCAN, ZSCAN, and SCAN",
             "2. Delete big keys with UNLINK.",
             "3. Split by something natural:",
             "   one set per day, one hash per shop.",
             "4. Find big keys with MEMORY USAGE key",
             "   and redis-cli --bigkeys.")},
         "beats": [
             {"say": "Four habits come from this. Read big collections in pages, and delete big keys with `UNLINK`.",
              "voice": "Four habits come from this. Read big collections in pages, and delete big keys with unlink.",
              "mark": ["ben"], "line": [0, 1, 2]},
             {"say": "Split a key by something natural: one set per day, or one hash per shop.",
              "mark": ["rail"], "line": [3, 4]},
             {"say": "Find big keys with `MEMORY USAGE` and `redis-cli --bigkeys`.",
              "voice": "Find big keys with memory usage, and with redis C L I, big keys.",
              "mark": ["rail"], "line": [5, 6]},
             {"say": "Small keys also stay on the chair. Under the limits, the same data takes a fraction of the memory.",
              "mark": ["chair"], "notes": [["left", "small keys: small memory", "mint"]]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker, Gradle and redis-cli", "14 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text probe board note",
             "cd labs",
             "docker compose -f env/redis.yml up -d --wait",
             "./gradlew :redis:test --tests 'sfz.cache.l03.*'",
             "# On the test Mac, all 14 failed",
             "labs/redis/src/main/java/sfz/cache/l03/EncodingProbe.java",
             "  return new Snapshot(redis.objectEncoding(key),",
             "      redis.memoryUsage(key));",
             "labs/redis/src/main/kotlin/sfz/cache/l03/Leaderboard.kt",
             "  fun record(merchant: String, n: Long = 1): Long =",
             "      redis.zincrby(key, n.toDouble(), merchant).toLong()",
             "./gradlew :redis:test --tests 'sfz.cache.l03.*'",
             "# 14 tests, 0 failures (8 + 6)")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start Redis with Docker.",
              "voice": "Now do it on your own computer. From the labs folder, start Redis with Docker.",
              "line": [0, 1]},
             {"say": "Run the lab tests with Gradle. On the test Mac, all 14 tests failed at first.",
              "voice": "Run the lab tests with Gradle. On the test Mac, all fourteen tests failed at first.",
              "line": [2, 3]},
             {"say": "In `EncodingProbe.java`, write `describe` with the encoding and the memory of a key.",
              "voice": "In encoding probe dot java, write describe with the encoding and the memory of a key.",
              "line": [4, 5, 6]},
             {"say": "In `Leaderboard.kt`, write `record`, `top`, `standingOf` and `around`. Turn positions from 0 into ranks from 1.",
              "voice": "In leaderboard dot K T, write record, top, standing of, and around. Turn positions from zero into ranks from one.",
              "line": [7, 8, 9]},
             {"say": "Run the tests again. With the reference answer, all 14 tests passed.",
              "voice": "Run the tests again. With the reference answer, all fourteen tests passed.",
              "line": [10, 11]},
         ]},
        {"part": 4, "title": "At the next party, nobody waits",
         "chips": ["`HSET`, a small hash, `SSCAN`", "Pick the type by the operation", "A key with no limit"],
         "show": BASE + ["board"], "set": dict(BAG, board=BOARD0),
         "code": {"title": "on your servers", "lines": cut("text box5",
             "redis-cli --bigkeys",
             "MEMORY USAGE flagged:cards",
             "UNLINK flagged:copy")},
         "beats": [
             {"say": "At the next party, Mia changes the status of payment 43 with one `HSET`. No change is lost.",
              "voice": "At the next party, Mia changes the status of payment forty-three with one H set. No change is lost.",
              "mark": ["mia"], "move": [[MB, "req", 0], [MB, "back", 900, "back"]], "notes": [["left", "one HSET, no loss", "mint"]]},
             {"say": "Small values share bags on the chair, and the ranking board adds one to each rank.",
              "mark": ["chair"]},
             {"say": "The big pile goes out in pages, so nobody waits at the counter.",
              "mark": ["ben"], "move": [[BR, "back", 0, "back"], [BR, "back", 900, "back"]],
              "notes": [["top", "nobody waits", "mint"]]},
             {"say": "In your code, look for a key that grows with no limit. One example is a set per shop with no TTL.",
              "voice": "In your code, look for a key that grows with no limit. One example is a set per shop with no T T L.",
              "mark": ["rail"], "notes": [["right", "a key with no limit?", "sand"]]},
             {"say": "Run `redis-cli --bigkeys` and `MEMORY USAGE` on your biggest keys. Which one holds your clerk?",
              "voice": "Run redis C L I, big keys, and memory usage on your biggest keys. Which one holds your clerk?",
              "mark": ["ben"], "line": [0, 1]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    ok_ing = {"morning", "nothing", "thing", "string", "something", "bookkeeping", "ranking", "setting", "during", "encoding", "ping", "standing"}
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
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in ok_ing:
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
    out = ROOT / "content/story/cache-03.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
