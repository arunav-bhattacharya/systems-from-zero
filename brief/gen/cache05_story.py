#!/usr/bin/env python3
"""The story video of cache-05, "Expiry, eviction and memory": writes content/story/cache-05.json (rules:
brief/STORY.md). It continues the stage of the lesson (brief/gen/cache05_stage.py): the same office, the same Ivy and
Leo, the same two desks, the shelf and the memory gauge, and it plays alone.

The plan:
- The place: the payments office. Ivy's small desk is the memory of Redis, a book on it is a key, and the shelf across the room is the database. A use-by stamp in a book is its TTL.
- The people: Ivy keeps the desks (Redis). Leo's card reader sends each payment, and each retry, with a ticket number (the client).
- The stake: a payment note that vanishes lets a retry charge a card twice. A note that never leaves fills the desk: at 35 payments a second, about 3 million notes a day.
- Steps 1 to 4 (part 1): the note and its stamp, SET with EX 86400, TTL and PTTL, the deadline as an absolute time; a plain SET drops the stamp (TTL -1), KEEPTTL keeps it, INCR keeps it; EXPIRE replaces a TTL, GT and NX add a condition, PERSIST, -2, HEXPIRE for one field.
- Steps 5 to 7 (part 2): lazy expiry on each read; the active cleanup round, 10 times a second, 20 keys, 10%, 25 ms; ExpiryDemo: 500,000 notes with one deadline, the first check (GET null, DBSIZE 500,001, expired 1), the last key gone 1.7 to 2.1 s late, 198 rounds at the cap.
- Steps 8 to 10 (part 3): maxmemory 0 is no limit; a 4 MB desk with noeviction stops in batch 3 after 604 keys; a sequence diagram of the check before each write (reads and deletes still work); the limit is passed (4,218,880 against 4,194,304), used_memory 4.01M against RSS 29.62M, buffers outside the count.
- Steps 11 to 13 (part 4): the copies desk must make room: FIFO, LRU and LFU; a nightly scan pushes out the popular copies; one-hit wonders (6,594 traces, 26% and 72%); SIEVE tabs and the hand; PolicyDemo: 29.8%, 26.1%, 21.6%, and 29.0% for LRU with scans.
- Steps 14 to 16 (part 5): Redis samples 5 keys into a pool of 16, 24 bits a key in place of 800 MB of list; EvictionDemo: allkeys-lru kept 200 of 200 hot keys, random 127 to 133, LFU 200 with counts 7 and 5, volatile-lru failed like noeviction; the mistake: allkeys-lru on the notes charges a card twice; size the notes desk (166 bytes, about 502 MB, maxmemory 1gb, an alert at 80%).
- Step 17: how to do it on your computer (13 tests fail, then pass). Step 18: the return.
- The first fix that fails: a desk with no limit grows with no end; and the quick fix for the OOM error, allkeys-lru on the notes desk, sends old notes away, so a retry charges twice.
- The turn: two desks with two rules. The notes desk says no when it is full (noeviction and an alert); the copies desk sends one copy back to the shelf (allkeys-lru, a sample of 5).
- The real thing: the redis-cli box (SET EX, TTL, KEEPTTL, EXPIRE GT), ExpiryDemo and its output, the redis-small box and the OOM error, PolicyDemo and Sieve.evict, SampledLru.chooseVictim, EvictionProbe.fill and the EvictionDemo output, in code panels and one sequence diagram.
- The cost or the limit: an expired key stays in memory until a read or a cleanup round finds it; a wave of deadlines holds the one thread in slices of 25 ms; the limit counts only used_memory; exact LRU costs 800 MB for 50 million keys, so Redis guesses from a sample; noeviction turns a full desk into errors.
- The return: the next morning each retry of Leo finds its note, and the copies desk makes its own room. In your code, look for a plain SET on a key with a TTL, and for a Redis that holds data that nobody can rebuild with an eviction policy.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from cache05_stage import STAGE        # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/redis/src"
RUN = Path(__file__).parent / "runs" / "cache-05"
LESSON = json.loads((ROOT / "content/lessons/cache-05.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "expiry": (LAB / "demo/java/sfz/cache/l05/demo/ExpiryDemo.java").read_text(),
    "evict": (LAB / "demo/java/sfz/cache/l05/demo/EvictionDemo.java").read_text(),
    "policy": (LAB / "demo/java/sfz/cache/l05/demo/PolicyDemo.java").read_text(),
    "lru": (LAB / "solution/java/sfz/cache/l05/SampledLru.java").read_text(),
    "probe": (LAB / "solution/kotlin/sfz/cache/l05/EvictionProbe.kt").read_text(),
    "worked": json.dumps(LESSON["worked"]) + "\n" + "\n".join(s.get("code", "") for s in LESSON["worked"]["steps"]),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake", "analogy"))
             + "\n" + "\n".join(LESSON["lab"]["steps"] + LESSON["lab"]["files"] + LESSON["lab"]["hints"])
             + "\n" + LESSON["lab"]["done_when"]).replace("`", ""),
    "task": "cd labs && " + LESSON["lab"]["run"] + "\n" + "\n".join(
        (sec.get("try", {}).get("code", {}) or {}).get("run", "") or "" for sec in LESSON["sections"]),
}
# the commands that made the run files below (the reference answers run with the task solutionTest)
SRC["ran"] = "./gradlew :redis:test --tests 'sfz.cache.l05.*'\n./gradlew :redis:solutionTest --tests 'sfz.cache.l05.*'"
if RUN.exists():   # the raw measured output of the lab tests, when this computer still has it
    for f in RUN.glob("*.txt"):
        SRC["run_" + f.stem] = f.read_text()


def cut(where, *lines):
    """A panel: each line, without its indent, without a "..." at either end and with runs of spaces made one, is in
    one of the sources `where`."""
    keys = where.split()
    sq = lambda t: re.sub(r"\s+", " ", t)
    for l in lines:
        core = l.strip()
        core = core[3:].strip() if core.startswith("...") else core
        core = core[:-3].strip() if core.endswith("...") else core
        if core and not any(sq(core) in sq(SRC.get(k, "")) for k in keys):
            raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


LI, IN, IC, CS = "li", "in", "ic", "cs"
NOTES = ["navy", "red", "camel", "green"]
STAMPS = [["navy", "slip"], ["red", "slip"], ["camel", "slip"], ["green", "slip"]]
COPIES = ["plum", "grey", "camel", "navy"]
NOCOPY = [None, None, None, None]
BASE = ["ivy", "notes", "copies", "shelf", "leo", "gauge"]
NO_C = {IC: "hide", CS: "hide"}
S_NOTES = {"notes": {"books": STAMPS, "sign": "notes", "bad": False}, "copies": {"books": NOCOPY}, "gauge": {"value": .3}}
S_BOTH = {"notes": {"books": STAMPS, "sign": "notes", "bad": False}, "copies": {"books": COPIES}, "gauge": {"value": .9}}

things = json.loads(json.dumps(STAGE["things"]))

SEQ_FULL = seq(["Leo", "Ivy", "Memory"], [
    {"from": "Leo", "to": "Ivy", "label": "SET cold:2:603"},
    {"from": "Ivy", "to": "Memory", "label": "under 4 MB?"},
    {"from": "Ivy", "to": "Leo", "label": "OK", "kind": "reply"},
    {"from": "Leo", "to": "Ivy", "label": "SET cold:2:604"},
    {"from": "Ivy", "to": "Memory", "label": "under 4 MB? no"},
    {"from": "Ivy", "to": "Leo", "label": "OOM command not allowed", "kind": "reply"},
    {"from": "Leo", "to": "Ivy", "label": "STRLEN hot:7"},
    {"from": "Ivy", "to": "Leo", "label": "1000", "kind": "reply"},
], label="noeviction: Redis checks its memory before each write, refuses the write when full, and still serves reads")

STORY = {
    "slug": "cache-05", "lesson": "cache-05", "section": 0,
    "title": "Two desks, two rules: expiry, eviction and memory",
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
        # ================= part 1: a TTL, and the plain SET that drops it
        {"part": 0, "title": "Each payment note needs a use-by stamp",
         "chips": ["One note for each ticket", "A retry gets the first answer", "A lost note: a double charge"],
         "show": BASE, "links": NO_C,
         "set": {"notes": {"books": [["navy", "slip"], ["red", "slip"], None, None]}, "copies": {"books": NOCOPY}, "gauge": {"value": .2}},
         "beats": [
             {"say": "It is a busy day in your payments office. Leo's card reader sends each payment with a ticket number.",
              "mark": ["leo"], "move": [[LI, "req", 0]]},
             {"say": "Ivy keeps a small desk, and she writes a note for each payment. The shelf across the room holds the rest.",
              "mark": ["ivy"], "move": [[IN, "write", 0]], "notes": [["left", "a note for each payment", "sand"]]},
             {"say": "In the code, the desk is the memory of Redis, and a note is a key. The shelf is the database.",
              "mark": ["notes"], "notes": [["top", "desk: the memory of Redis", "sand"]]},
             {"say": "When the reader loses its line, it sends the same payment again. Ivy finds the note and gives back the first answer.",
              "mark": ["notes"], "move": [[LI, "req", 0], [LI, "back", 1400, "back"]],
              "notes": [["left", "a retry: the first answer", "mint"]]},
             {"say": "If the note is gone, the card is charged twice. If notes never leave, the desk fills up.",
              "mark": ["gauge"], "notes": [["top", "lost note: a double charge", "danger"]]},
         ]},
        {"part": 0, "title": "The stamp says when the note goes",
         "chips": ["`SET idem:7f3a pending EX 86400`", "`TTL` 86400, `PTTL` in ms", "A lost stamp: the note stays"],
         "show": BASE, "links": NO_C,
         "set": {"notes": {"books": [["navy", "slip"], ["red", "slip"], None, None]}, "copies": {"books": NOCOPY}, "gauge": {"value": .2}},
         "code": {"title": "at the redis-cli prompt", "lines": cut("box1",
             "SET idem:7f3a pending EX 86400",
             "TTL idem:7f3a",
             "(integer) 86400",
             "PTTL idem:7f3a",
             "(integer) 86399999")},
         "beats": [
             {"say": "After one day, no retry comes, so the note is garbage. So each note gets a use-by stamp.",
              "mark": ["notes"], "notes": [["left", "a stamp: one day", "sand"]]},
             {"say": "In the code, the stamp is a TTL, a time to live. `EX 86400` gives the key 86,400 seconds, one day.",
              "voice": "In the code, the stamp is a T T L, a time to live. E X eighty-six thousand four hundred gives the key one day, in seconds.",
              "mark": ["notes"], "line": [0], "move": [[IN, "write", 0]]},
             {"say": "`TTL` answers the seconds that are left, and `PTTL` the milliseconds.",
              "voice": "T T L answers the seconds that are left, and P T T L the milliseconds.",
              "mark": ["notes"], "line": [1, 2, 3, 4]},
             {"say": "Redis stores the deadline as an absolute Unix time in milliseconds. Then Redis deletes the key, and no cleanup job of yours runs.",
              "mark": ["ivy"], "notes": [["top", "an absolute deadline", "plain"]]},
             {"say": "At 35 payments a second, that is about 3 million notes a day. What can drop a stamp?",
              "voice": "At thirty-five payments a second, that is about three million notes a day. What can drop a stamp?",
              "mark": ["notes"], "set": {"notes": {"books": STAMPS}}, "notes": [["left", "about 3 million a day", "plain"]]},
         ]},
        {"part": 0, "title": "A plain SET drops the stamp for good",
         "chips": ["`SET idem:7f3a done`", "`TTL` answers -1", "The note lives forever"],
         "callout": ["warn", "Rule", "A plain SET makes a key permanent. Add KEEPTTL to keep the deadline."],
         "show": BASE, "links": NO_C, "set": S_NOTES,
         "code": {"title": "at the redis-cli prompt", "lines": cut("box1",
             "SET idem:7f3a done",
             "TTL idem:7f3a",
             "(integer) -1",
             "SET idem:7f3a done EX 86400",
             "SET idem:7f3a settled KEEPTTL",
             "TTL idem:7f3a",
             "(integer) 86400")},
         "beats": [
             {"say": "Now a refactor writes the answer with a plain `SET`. Make a guess: what does `TTL` say now?",
              "voice": "Now a refactor writes the answer with a plain set. Make a guess: what does T T L say now?",
              "mark": ["notes"], "line": [0, 1], "move": [[IN, "write", 0]]},
             {"say": "It answers -1. A plain `SET` replaces the value and drops the stamp, so the note lives forever.",
              "voice": "It answers minus one. A plain set replaces the value and drops the stamp, so the note lives forever.",
              "mark": ["notes"], "line": [2], "set": {"notes": {"books": [["navy", "slip"], ["red", "slip"], ["camel", "mark"], ["green", "slip"]]}},
              "notes": [["left", "TTL -1: no deadline", "danger"]]},
             {"say": "The option `KEEPTTL` keeps the deadline. `TTL` still answers 86400 after the change.",
              "voice": "The option keep T T L keeps the deadline. T T L still answers eighty-six thousand four hundred after the change.",
              "mark": ["notes"], "line": [3, 4, 5, 6], "set": {"notes": {"books": STAMPS}},
              "notes": [["left", "KEEPTTL: the stamp stays", "mint"]]},
             {"say": "`COMMAND DOCS SET` says that this option came in Redis 6.",
              "voice": "The command docs say that this option came in Redis six.",
              "mark": ["ivy"]},
         ]},
        {"part": 0, "title": "INCR keeps the stamp, EXPIRE replaces it",
         "chips": ["`EXPIRE ... GT`, `NX`, `PERSIST`", "`TTL` -2: no key", "A TTL covers the whole key"],
         "show": BASE, "links": NO_C, "set": S_NOTES,
         "code": {"title": "at the redis-cli prompt", "lines": cut("box1",
             "INCR auths:card:7",
             "EXPIRE auths:card:7 60",
             "EXPIRE auths:card:7 30 GT",
             "(integer) 0",
             "PERSIST auths:card:7",
             "TTL no:such:key",
             "(integer) -2")},
         "beats": [
             {"say": "A counter of card checks gets a stamp of 60 seconds. `INCR` changes the value in place and keeps the stamp.",
              "voice": "A counter of card checks gets a stamp of sixty seconds. Increment changes the value in place and keeps the stamp.",
              "mark": ["notes"], "line": [0, 1]},
             {"say": "`EXPIRE` on a key with a stamp replaces the stamp. `GT` changes it only to a later time, so 30 answers 0.",
              "voice": "Expire on a key with a stamp replaces the stamp. The option G T changes it only to a later time, so thirty answers zero.",
              "mark": ["notes"], "line": [2, 3], "notes": [["left", "GT: only a later deadline", "plain"]]},
             {"say": "`PERSIST` removes the stamp. For a key that does not exist, `TTL` answers -2.",
              "voice": "Persist removes the stamp. For a key that does not exist, T T L answers minus two.",
              "mark": ["notes"], "line": [4, 5, 6]},
             {"say": "A stamp belongs to the whole key. For one field of a hash, use `HEXPIRE`, since Redis 7.4.",
              "voice": "A stamp belongs to the whole key. For one field of a hash, use H expire, since Redis seven point four.",
              "mark": ["notes"], "notes": [["left", "HEXPIRE: one field", "plain"]]},
             {"say": "So the stamp is in place. But when does an old note really leave the desk?",
              "mark": ["ivy"]},
         ]},
        # ================= part 2: lazy and active expiry
        {"part": 1, "title": "An expired note vanishes when somebody reads it",
         "chips": ["Each command checks the deadline", "The reader sees no old value", "An unread note stays"],
         "show": BASE, "links": NO_C, "set": S_NOTES,
         "code": {"title": "ExpiryDemo.java", "lines": cut("expiry",
             "redis.call('SET', 'idem:' .. i,",
             "  'done', 'PX', ARGV[2])",
             "redis.eval(CREATE, 0, \"500000\", \"3000\");",
             "String get = redis.get(\"idem:250000\");")},
         "beats": [
             {"say": "Redis has no timer for each key. An expired key is invisible at once, and it leaves memory later.",
              "mark": ["notes"], "set": {"notes": {"books": [["navy", "slip"], ["red", "late"], ["camel", "slip"], ["green", "slip"]]}},
              "notes": [["left", "invisible now, gone later", "plain"]]},
             {"say": "When Leo asks for a note past its stamp, Ivy throws it away. She answers as if it never existed.",
              "mark": ["notes"], "move": [[LI, "req", 0], [IN, "req", 500], [IN, "empty", 1300, "back"], [LI, "back", 1900, "back"]],
              "set": {"notes": {"books": [["navy", "slip"], None, ["camel", "slip"], ["green", "slip"]]}}},
             {"say": "This is lazy expiry: each command that touches a key checks the deadline first. So no client reads an old value.",
              "mark": ["ivy"], "set": {"notes": {"books": [["navy", "slip"], None, ["camel", "slip"], ["green", "slip"]]}},
              "notes": [["left", "lazy expiry: on each read", "sand"]]},
             {"say": "But most payment notes get no second read. The demo writes 500,000 notes with one Lua script, so all share one deadline.",
              "voice": "But most payment notes get no second read. The demo writes five hundred thousand notes with one Lua script, so all share one deadline.",
              "mark": ["notes"], "line": [0, 1, 2], "set": {"notes": {"books": [["navy", "late"], ["red", "late"], ["camel", "late"], ["green", "late"]]}, "gauge": {"value": .6}},
              "move": [[IN, "write", 0]]},
             {"say": "Then it reads one key after the deadline. Who throws away the other notes?",
              "mark": ["notes"], "line": [3], "set": {"notes": {"books": [["navy", "late"], ["red", "late"], ["camel", "late"], ["green", "late"]]}, "gauge": {"value": .6}}},
         ]},
        {"part": 1, "title": "A cleanup round checks twenty notes at a time",
         "chips": ["`CONFIG GET hz` answers 10", "20 keys, again over 10%", "25 ms at most a round"],
         "show": BASE, "links": NO_C,
         "set": {"notes": {"books": [["navy", "late"], ["red", "late"], ["camel", "late"], ["green", "late"]]}, "copies": {"books": NOCOPY}, "gauge": {"value": .6}},
         "code": {"title": "expire.c, Redis 8.10.3", "lines": cut("text",
             "Take 20 keys that have a TTL,",
             "  and delete the expired ones.",
             "If more than 10% of them were expired,",
             "  take 20 more.",
             "Stop when a batch is mostly clean,",
             "  or after 25% of the round: 25 ms.")},
         "beats": [
             {"say": "So Ivy also walks the desk. `CONFIG GET hz` answered 10, so this cleanup round runs ten times a second.",
              "voice": "So Ivy also walks the desk. Config get H Z answered ten, so this cleanup round runs ten times a second.",
              "mark": ["ivy"], "notes": [["top", "active expiry: 10 a second", "sand"]]},
             {"say": "Each round, she takes 20 notes that have a stamp, and she throws away the old ones.",
              "voice": "Each round, she takes twenty notes that have a stamp, and she throws away the old ones.",
              "mark": ["notes"], "line": [0, 1], "move": [[IN, "req", 0], [IN, "empty", 900, "back"]],
              "set": {"notes": {"books": [None, ["red", "late"], None, ["green", "late"]]}}},
             {"say": "If more than 10% were old, she takes 20 more. She stops after 25 milliseconds.",
              "voice": "If more than ten percent were old, she takes twenty more. She stops after twenty-five milliseconds.",
              "mark": ["ivy"], "line": [2, 3, 4, 5], "move": [[IN, "req", 0], [IN, "empty", 900, "back"]],
              "set": {"notes": {"books": [None, None, None, ["green", "late"]]}}, "notes": [["left", "25 ms, then a pause", "plain"]]},
             {"say": "Redis has one thread, and this round runs on it. A big wave of old notes gets the thread in slices of 25 milliseconds.",
              "voice": "Redis has one thread, and this round runs on it. A big wave of old notes gets the thread in slices of twenty-five milliseconds.",
              "mark": ["ivy"], "set": {"notes": {"books": [None, None, None, ["green", "late"]]}}},
             {"say": "Leo's payments get turns between the slices.",
              "mark": ["leo"], "move": [[LI, "req", 0], [LI, "back", 900, "back"]],
              "set": {"notes": {"books": [None, None, None, ["green", "late"]]}}},
         ]},
        {"part": 1, "title": "Half a million notes left two seconds late",
         "chips": ["`ExpiryDemo`: 500,000 keys", "The last left 1.7 to 2.1 s late", "198 rounds hit the cap"],
         "show": BASE, "links": NO_C,
         "set": {"notes": {"books": [["navy", "late"], ["red", "late"], ["camel", "late"], ["green", "late"]]}, "copies": {"books": NOCOPY}, "gauge": {"value": .6}},
         "code": {"title": "Output of ExpiryDemo", "lines": cut("box2 text",
             "t= 3038 ms GET idem:250000 -> null",
             "DBSIZE 500,001 expired 1",
             "used_memory 39 MB")},
         "beats": [
             {"say": "Make a guess: three seconds after the write, how many notes are still on the desk?",
              "mark": ["notes"]},
             {"say": "In one run, the first check said `GET` null, `DBSIZE` 500,001, and expired 1. The read threw away its own note, and nothing else.",
              "voice": "In one run, the first check said get: null, D B size: five hundred thousand and one, and expired: one. The read threw away its own note, and nothing else.",
              "mark": ["notes"], "line": [0, 1], "notes": [["left", "the read removed one key", "plain"]]},
             {"say": "In two other runs, the cleanup was already at work: 19,422 and 30,528 notes were gone.",
              "voice": "In two other runs, the cleanup was already at work: about nineteen thousand and thirty thousand notes were gone.",
              "mark": ["ivy"], "set": {"notes": {"books": [None, ["red", "late"], ["camel", "late"], ["green", "late"]]}}},
             {"say": "A script watched `DBSIZE`. The last note left 1.7 to 2.1 seconds after the deadline, in three runs.",
              "voice": "A script watched D B size. The last note left one point seven to two point one seconds after the deadline, in three runs.",
              "mark": ["notes"], "set": {"notes": {"books": NOCOPY}, "gauge": {"value": .3}},
              "notes": [["left", "gone 1.7-2.1 s late", "mint"]]},
             {"say": "In that time, 198 rounds stopped at the 25 millisecond cap. Old notes leave on their own, but what stops new notes?",
              "voice": "In that time, one hundred ninety-eight rounds stopped at the twenty-five millisecond cap. Old notes leave on their own, but what stops new notes?",
              "mark": ["gauge"], "set": {"notes": {"books": STAMPS}, "gauge": {"value": .6}}},
         ]},
        # ================= part 3: noeviction
        {"part": 2, "title": "A desk with no limit grows with no end",
         "chips": ["`maxmemory 4mb`, `noeviction`", "Batch 3 stopped after 604 keys", "With `maxmemory 0`, no limit"],
         "show": BASE, "links": NO_C, "set": dict(S_NOTES, gauge={"value": .6}),
         "code": {"title": "Output of EvictionDemo", "lines": cut("box3 evict",
             "batch 3: wrote 604 cold keys, then:",
             "OOM command not allowed when",
             "used memory > 'maxmemory'.",
             "hot keys left: 200 of 200",
             "evicted_keys: 0")},
         "beats": [
             {"say": "By default, Ivy's desk has no limit. `CONFIG GET maxmemory` answered 0, and 0 means no limit.",
              "voice": "By default, Ivy's desk has no limit. Config get max memory answered zero, and zero means no limit.",
              "mark": ["gauge"], "set": {"gauge": {"value": .85}}, "notes": [["right", "maxmemory 0: no limit", "danger"]]},
             {"say": "So the lab gives a small desk a limit of 4 megabytes, and the policy `noeviction`. Empty, it used about 1.5 megabytes.",
              "voice": "So the lab gives a small desk a limit of four megabytes, and the policy no eviction. Empty, it used about one point five megabytes.",
              "mark": ["notes"], "set": {"notes": {"books": STAMPS, "sign": "4 MB"}, "gauge": {"value": .35}}},
             {"say": "The demo writes 200 hot keys, then batches of 800 cold keys of one kilobyte. Make a guess: which batch fails?",
              "voice": "The demo writes two hundred hot keys, then batches of eight hundred cold keys of one kilobyte. Make a guess: which batch fails?",
              "mark": ["leo"], "set": {"notes": {"books": STAMPS, "sign": "4 MB"}, "gauge": {"value": .7}},
              "move": [[LI, "req", 0], [IN, "write", 700]]},
             {"say": "Batch 3 stopped after 604 keys, with an out-of-memory error. No key went away.",
              "voice": "Batch three stopped after six hundred four keys, with an out-of-memory error. No key went away.",
              "mark": ["notes"], "line": [0, 1, 2, 3, 4], "set": {"notes": {"books": STAMPS, "sign": "4 MB", "bad": True}, "gauge": {"value": .97}},
              "move": [[LI, "req", 0], [LI, "back", 900, "back"]], "notes": [["left", "OOM: the write fails", "danger"]]},
             {"say": "For payment notes, that error is right. A lost note charges a card twice and nobody sees it, but an error gets seen.",
              "mark": ["notes"], "set": {"notes": {"books": STAMPS, "sign": "4 MB", "bad": True}, "gauge": {"value": .97}},
              "notes": [["left", "an error gets seen", "mint"]]},
         ]},
        {"part": 2, "title": "The check comes before each write",
         "chips": ["Compare memory with the limit", "Over it: refuse the write", "A full Redis fails each write"],
         "flat": {"svg": SEQ_FULL},
         "beats": [
             {"say": "Here is the order, from top to bottom. Leo sends a write, and Ivy first compares her memory with the limit.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Under the limit, the write goes in, and Leo gets OK.",
              "n": 3, "hi": ["m2"]},
             {"say": "The next write finds the memory over the limit. The policy decides, and `noeviction` refuses the write.",
              "voice": "The next write finds the memory over the limit. The policy decides, and no eviction refuses the write.",
              "n": 5, "hi": ["m3", "m4"]},
             {"say": "Leo gets the error: OOM command not allowed. Each key stays on the desk.",
              "voice": "Leo gets the error: out of memory, command not allowed. Each key stays on the desk.",
              "n": 6, "hi": ["m5"]},
             {"say": "A read still works: `STRLEN hot:7` answers 1000. `DEL` and `UNLINK` work too, and they make room.",
              "voice": "A read still works: the length of hot seven is one thousand. Delete and unlink work too, and they make room.",
              "n": 8, "hi": ["m6", "m7"]},
         ]},
        {"part": 2, "title": "The limit counts less than Linux sees",
         "chips": ["Stop at 4,218,880 of 4,194,304 B", "`used_memory` 4.01M, RSS 29.62M", "Buffers are outside the count"],
         "show": BASE, "links": NO_C, "set": {"notes": {"books": STAMPS, "sign": "4 MB", "bad": True}, "copies": {"books": NOCOPY}, "gauge": {"value": .97}},
         "code": {"title": "at the redis-small prompt", "lines": cut("box3",
             "INFO memory",
             "used_memory_human:4.01M",
             "maxmemory_human:4.00M",
             "maxmemory_policy:noeviction",
             "CONFIG SET maxmemory 8mb",
             "SET one:more x",
             "OK")},
         "beats": [
             {"say": "The check runs before the command, so a write can pass the limit. The desk stopped at 4,218,880 bytes against 4,194,304.",
              "voice": "The check runs before the command, so a write can pass the limit. The desk stopped at about four point two two million bytes, over a limit of four point one nine million.",
              "mark": ["gauge"], "line": [0, 1, 2, 3], "notes": [["right", "a write passes the limit", "plain"]]},
             {"say": "One command that builds a big value, such as a big set intersection, can pass it by far more.",
              "mark": ["gauge"]},
             {"say": "The limit counts `used_memory`. Linux counts the resident memory: 4.01 megabytes against 29.62.",
              "voice": "The limit counts used memory. Linux counts the resident memory: four point zero one megabytes against twenty-nine point six two.",
              "mark": ["gauge"], "line": [1], "notes": [["right", "4.01M used, RSS 29.62M", "danger"]]},
             {"say": "The buffers of replication and of the append-only file are outside the count. So set `maxmemory` well below the container memory.",
              "voice": "The buffers of replication and of the append-only file are outside the count. So set max memory well below the container memory.",
              "mark": ["notes"], "line": [4, 5, 6], "set": {"notes": {"books": STAMPS, "sign": "4 MB", "bad": False}, "gauge": {"value": .5}},
              "notes": [["right", "maxmemory below the container", "mint"]]},
             {"say": "The notes desk says no. But Ivy has a second desk with copies of shelf books, and that desk must make room.",
              "mark": ["copies"], "set": {"notes": {"books": STAMPS, "sign": "4 MB", "bad": False}, "copies": {"books": COPIES}, "gauge": {"value": .5}},
              "links": {IC: "solid", CS: "solid"}},
         ]},
        # ================= part 4: LRU, LFU, SIEVE
        {"part": 3, "title": "The copies desk sends one copy back",
         "chips": ["FIFO, LRU, LFU", "Each guesses from the past", "A scan pushes out hot copies"],
         "show": BASE, "set": S_BOTH,
         "code": {"title": "PolicyDemo.java", "lines": cut("policy",
             "/** FIFO: evict the key that was inserted",
             "  first; a hit changes nothing. */",
             "/** LRU: a hit moves the key to the newest",
             "  end; evict from the oldest end. */")},
         "beats": [
             {"say": "The copies desk is a cache: Ivy can fetch each copy again from the shelf. When the desk is full, one copy goes back.",
              "mark": ["copies"], "move": [[CS, "empty", 0], [CS, "write", 1200, "back"]],
              "notes": [["right", "a copy goes back: eviction", "sand"]]},
             {"say": "Which copy goes? First in, first out sends back the oldest copy, and a read changes nothing.",
              "mark": ["copies"], "line": [0, 1]},
             {"say": "L R U, least recently used, sends back the copy that nobody read for longest. Each read moves a copy to the front.",
              "mark": ["copies"], "line": [2, 3], "move": [[IC, "req", 0], [IC, "back", 800, "back"]]},
             {"say": "L F U, least frequently used, sends back the copy with the fewest reads. Its counts must fade, or an old favourite stays forever.",
              "mark": ["copies"]},
             {"say": "Then a nightly report reads each copy one time. Each scanned copy looks recent, so L R U sends the popular copies back.",
              "mark": ["copies"], "set": {"copies": {"books": [["plum", "mark"], "grey", "camel", ["navy", "mark"]]}},
              "move": [[CS, "empty", 0]], "notes": [["right", "a scan evicts hot copies", "danger"]]},
         ]},
        {"part": 3, "title": "SIEVE tabs a read copy and moves nothing",
         "chips": ["One FIFO list, one bit a key", "A hand clears tabs, evicts", "Many keys get one read"],
         "show": BASE, "set": S_BOTH,
         "code": {"title": "PolicyDemo.java, Sieve", "lines": cut("policy",
             "node.visited = true;",
             "Node o = hand != null ? hand : tail;",
             "while (o.visited) {",
             "  o.visited = false;",
             "  o = o.newer != null ? o.newer : tail;",
             "}",
             "hand = o.newer;",
             "nodes.remove(o.key);")},
         "beats": [
             {"say": "Many keys get only one read. Over 6,594 real traces, the median share of these one-hit keys was 26%.",
              "voice": "Many keys get only one read. Over six thousand five hundred ninety-four real traces, the median share of these one-hit keys was twenty-six percent.",
              "mark": ["copies"], "notes": [["right", "one-hit keys: 26%, or 72%", "plain"]]},
             {"say": "Over a short stretch, it was 72%. So a good rule sends a new copy back fast, unless somebody reads it again.",
              "voice": "Over a short stretch, it was seventy-two percent. So a good rule sends a new copy back fast, unless somebody reads it again.",
              "mark": ["copies"]},
             {"say": "Sieve keeps the copies in arrival order. A read puts a paper tab in the copy, and nothing moves.",
              "mark": ["copies"], "line": [0], "set": {"copies": {"books": [["plum", "tab"], "grey", ["camel", "tab"], ["navy", "tab"]]}},
              "move": [[IC, "req", 0], [IC, "back", 800, "back"]]},
             {"say": "To make room, a hand walks from the oldest copy. It takes out each tab, and sends back the first copy with no tab.",
              "mark": ["copies"], "line": [1, 2, 3, 4, 5, 6, 7], "set": {"copies": {"books": ["plum", None, ["camel", "tab"], ["navy", "tab"]]}},
              "move": [[CS, "empty", 0]], "notes": [["right", "hand: first untabbed copy", "sand"]]},
             {"say": "In the code, the tab is a visited bit. A hit sets one bit, so busy threads do not take turns on one list.",
              "mark": ["copies"], "line": [0], "notes": [["right", "a tab: the visited bit", "sand"]]},
         ]},
        {"part": 3, "title": "SIEVE missed least, and scans did not hurt it",
         "chips": ["A million Zipf requests", "LRU 26.1%, SIEVE 21.6%", "Scans push LRU to 29.0%"],
         "show": BASE, "set": dict(S_BOTH, copies={"books": [["plum", "tab"], "grey", ["camel", "tab"], ["navy", "tab"]]}),
         "code": {"title": "Output of PolicyDemo", "lines": cut("box4",
             "cache   workload       FIFO   LRU  SIEVE",
             "10,000  Zipf          29.8% 26.1% 21.6%",
             "10,000  Zipf + scans  32.2% 29.0% 21.6%")},
         "beats": [
             {"say": "The demo replays a million requests over 100,000 keys, with room for 10,000. A few keys get most reads.",
              "voice": "The demo replays a million requests over one hundred thousand keys, with room for ten thousand. A few keys get most reads.",
              "mark": ["copies"], "line": [0]},
             {"say": "Make a guess: rank first in, first out, L R U and Sieve, from the most misses to the fewest.",
              "mark": ["copies"]},
             {"say": "First in, first out missed 29.8%, L R U 26.1%, and Sieve 21.6%.",
              "voice": "First in, first out missed twenty-nine point eight percent, L R U twenty-six point one, and Sieve twenty-one point six.",
              "mark": ["copies"], "line": [1], "notes": [["right", "SIEVE: 21.6% misses", "mint"]]},
             {"say": "Then the demo adds a scan of 5,000 new keys after each 50,000 requests. L R U rose to 29.0%, and Sieve stayed at 21.6%.",
              "voice": "Then the demo adds a scan of five thousand new keys after each fifty thousand requests. L R U rose to twenty-nine percent, and Sieve stayed at twenty-one point six.",
              "mark": ["copies"], "line": [2], "notes": [["right", "a scan: LRU to 29.0%", "danger"]]},
             {"say": "The scanned copies come in with no tab, so the hand sends them back first. Which rule does Redis use?",
              "mark": ["copies"], "move": [[CS, "empty", 0]]},
         ]},
        # ================= part 5: sampled eviction
        {"part": 4, "title": "Redis samples five keys and evicts the oldest",
         "chips": ["`maxmemory-samples 5`, a pool of 16", "24 bits a key, in seconds", "Exact LRU: 800 MB of list"],
         "show": BASE, "set": S_BOTH,
         "code": {"title": "SampledLru.java", "lines": cut("lru",
             "String victim = null;",
             "for (int i = 0; i < samples; i++) {",
             "  String candidate =",
             "    keys.get(random.nextInt(keys.size()));",
             "  if (victim == null || lastUsed.get(",
             "    candidate) < lastUsed.get(victim))",
             "    victim = candidate;",
             "}")},
         "beats": [
             {"say": "An exact L R U list needs two pointers for each key, rewritten at each read. With 50 million keys, that is 800 megabytes.",
              "voice": "An exact L R U list needs two pointers for each key, rewritten at each read. With fifty million keys, that is eight hundred megabytes.",
              "mark": ["copies"], "notes": [["right", "exact LRU: 800 MB", "danger"]]},
             {"say": "So Redis keeps 24 bits in each key: the time of the last use, in seconds.",
              "voice": "So Redis keeps twenty-four bits in each key: the time of the last use, in seconds.",
              "mark": ["copies"]},
             {"say": "To make room, Ivy picks 5 random copies, and keeps the best candidates in a pool of 16.",
              "voice": "To make room, Ivy picks five random copies, and keeps the best candidates in a pool of sixteen.",
              "mark": ["copies"], "line": [1, 2, 3], "set": {"copies": {"books": [["plum", "mark"], "grey", ["camel", "mark"], "navy"]}},
              "move": [[IC, "req", 0]], "notes": [["right", "5 random keys, pool 16", "plain"]]},
             {"say": "She sends back the copy that was idle longest, and she repeats until the desk is under the limit.",
              "mark": ["copies"], "line": [4, 5, 6], "set": {"copies": {"books": [None, "grey", ["camel", "mark"], "navy"]}, "gauge": {"value": .7}},
              "move": [[CS, "empty", 0]]},
             {"say": "In the code, `chooseVictim` does the same. The docs say that 10 samples come very close to true L R U.",
              "voice": "In the code, choose victim does the same. The docs say that ten samples come very close to true L R U.",
              "mark": ["ivy"], "line": [0, 1, 2, 3, 4, 5, 6, 7]},
         ]},
        {"part": 4, "title": "LRU kept all hot keys, random lost a third",
         "chips": ["`EvictionDemo` under three policies", "Random kept 127 to 133 of 200", "`volatile-*`: only keys with a TTL"],
         "show": BASE, "set": dict(S_BOTH, gauge={"value": .7}),
         "code": {"title": "Output of EvictionDemo", "lines": cut("box5",
             "allkeys-lru     hot keys left: 200 of 200",
             "allkeys-random  hot keys left: 133 of 200",
             "allkeys-lfu     hot keys left: 200 of 200")},
         "beats": [
             {"say": "The demo reads the 200 hot keys before each batch of cold keys. Make a guess: how many hot keys stay?",
              "voice": "The demo reads the two hundred hot keys before each batch of cold keys. Make a guess: how many hot keys stay?",
              "mark": ["copies"], "move": [[IC, "req", 0], [IC, "back", 800, "back"]]},
             {"say": "With `allkeys-lru`, all 200 stayed in three runs. The oldest cold batch went first.",
              "voice": "With all keys L R U, all two hundred stayed in three runs. The oldest cold batch went first.",
              "mark": ["copies"], "line": [0], "notes": [["right", "LRU: 200 of 200 hot", "mint"]]},
             {"say": "With `allkeys-random`, only 127 to 133 hot keys stayed.",
              "voice": "With all keys random, only one hundred twenty-seven to one hundred thirty-three hot keys stayed.",
              "mark": ["copies"], "line": [1], "notes": [["right", "random: 127 to 133", "danger"]]},
             {"say": "`allkeys-lfu` kept 200 too. Its counter starts at 5, and `OBJECT FREQ` answered 7 for a hot key.",
              "voice": "All keys L F U kept two hundred too. Its counter starts at five, and object freq answered seven for a hot key.",
              "mark": ["copies"], "line": [2]},
             {"say": "A `volatile` policy looks only at keys with a stamp. With no stamp anywhere, `volatile-lru` failed in batch 3, like `noeviction`.",
              "voice": "A volatile policy looks only at keys with a stamp. With no stamp anywhere, volatile L R U failed in batch three, like no eviction.",
              "mark": ["notes"], "notes": [["left", "volatile: keys with a TTL", "plain"]]},
         ]},
        {"part": 4, "title": "Data says no, a cache makes room",
         "chips": ["`allkeys-lru` on the notes", "Old notes go, a retry charges twice", "Data with an eviction policy"],
         "callout": ["insight", "Rule", "Data gets noeviction and an alert. A cache gets allkeys-lru."],
         "show": BASE, "set": dict(S_BOTH, gauge={"value": .9}),
         "code": {"title": "redis.conf of the notes", "lines": cut("worked",
             "maxmemory 1gb",
             "maxmemory-policy noeviction",
             "if (max > 0 && used / max > 0.8) {",
             "  log.warn(\"idempotency Redis at {}%...")},
         "beats": [
             {"say": "Now the usual mistake. The notes desk says no, and somebody sets `allkeys-lru` on it as a quick fix.",
              "voice": "Now the usual mistake. The notes desk says no, and somebody sets all keys L R U on it as a quick fix.",
              "mark": ["notes"], "set": {"notes": {"books": STAMPS, "sign": "notes", "bad": True}}},
             {"say": "Under pressure, Ivy sends away the notes idle longest, often notes close to one day old.",
              "mark": ["notes"], "set": {"notes": {"books": [None, ["red", "slip"], None, ["green", "slip"]], "sign": "notes", "bad": True}},
              "move": [[IN, "empty", 0, "back"]], "notes": [["left", "old notes sent away", "danger"]]},
             {"say": "The next retry of that payment finds no note, and the card is charged twice.",
              "mark": ["leo"], "move": [[LI, "req", 0], [LI, "back", 1200, "back"]], "notes": [["left", "a double charge", "danger"]]},
             {"say": "So give data its own Redis with `noeviction` and more memory. One note costs 166 bytes, so 3 million notes need about 502 megabytes.",
              "voice": "So give data its own Redis with no eviction and more memory. One note costs one hundred sixty-six bytes, so three million notes need about five hundred two megabytes.",
              "mark": ["notes"], "line": [0, 1], "set": {"notes": {"books": STAMPS, "sign": "1 GB", "bad": False}, "gauge": {"value": .5}},
              "notes": [["left", "notes: noeviction, 1 GB", "mint"]]},
             {"say": "Warn at 80% of the limit. The cache gets `allkeys-lru`, on a separate Redis server.",
              "voice": "Warn at eighty percent of the limit. The cache gets all keys L R U, on a separate Redis server.",
              "mark": ["copies"], "line": [2, 3], "notes": [["right", "copies: allkeys-lru", "mint"]]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker and Gradle", "13 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task ran text box1 box2 run_stubTest run_solution_summary",
             "cd labs",
             "docker compose -f env/redis.yml up -d --wait",
             "./gradlew :redis:test --tests 'sfz.cache.l05.*'",
             "13 tests completed, 13 failed",
             "labs/redis/src/main/java/sfz/cache/l05/SampledLru.java",
             "labs/redis/src/main/kotlin/sfz/cache/l05/EvictionProbe.kt",
             "./gradlew :redis:solutionTest --tests 'sfz.cache.l05.*'",
             "sfz.cache.l05.EvictionProbeTest\" tests=\"6\"",
             "sfz.cache.l05.SampledLruTest\" tests=\"7\"",
             "failures=\"0\"",
             "BUILD SUCCESSFUL in 17s",
             "./gradlew :redis:demo -Pmain=sfz.cache.l05.demo.ExpiryDemo")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start Redis with Docker.",
              "voice": "Now do it on your own computer. From the labs folder, start Redis with Docker.",
              "line": [0, 1]},
             {"say": "Run the lab tests with Gradle. On the test Mac, all 13 tests failed at first.",
              "voice": "Run the lab tests with Gradle. On the test Mac, all thirteen tests failed at first.",
              "line": [2, 3]},
             {"say": "In `SampledLru.java`, write `chooseVictim` and `access`. In `EvictionProbe.kt`, write `fill`, `touch` and `stat`.",
              "voice": "In sampled L R U dot java, write choose victim and access. In eviction probe dot K T, write fill, touch and stat.",
              "line": [4, 5]},
             {"say": "Run the tests again. With the reference answer, all 13 passed, and the run took 17 seconds.",
              "voice": "Run the tests again. With the reference answer, all thirteen passed, and the run took seventeen seconds.",
              "line": [6, 7, 8, 9, 10]},
             {"say": "Last, run `ExpiryDemo`, and watch half a million notes leave the desk.",
              "voice": "Last, run expiry demo, and watch half a million notes leave the desk.",
              "line": [11]},
         ]},
        {"part": 4, "title": "Back in the office, each retry finds its note",
         "chips": ["Stamps, `KEEPTTL`, two desks", "`noeviction` and an alert", "A plain SET on a key with a TTL"],
         "show": BASE, "set": dict(S_BOTH, gauge={"value": .5}),
         "code": {"title": "at the redis-cli prompt", "lines": cut("box1 box3",
             "TTL idem:7f3a",
             "CONFIG GET maxmemory*",
             "INFO keyspace")},
         "beats": [
             {"say": "The next morning, each retry of Leo finds its note, and each note leaves the day after.",
              "mark": ["leo"], "move": [[LI, "req", 0], [IN, "req", 500], [IN, "back", 1200, "back"], [LI, "back", 1700, "back"]],
              "notes": [["left", "each retry finds its note", "mint"]]},
             {"say": "The copies desk makes its own room, and the popular copies stay.",
              "mark": ["copies"], "move": [[CS, "empty", 0]], "notes": [["right", "the copies desk makes room", "mint"]]},
             {"say": "In your code, look for a plain `SET` on a key with a stamp. Check it with `TTL`: -1 means forever.",
              "voice": "In your code, look for a plain set on a key with a stamp. Check it with T T L: minus one means forever.",
              "mark": ["notes"], "line": [0], "notes": [["top", "find the plain SET", "sand"]]},
             {"say": "Then run `CONFIG GET maxmemory*` on each Redis. Which one holds data that nobody can rebuild, with an eviction policy?",
              "voice": "Then run config get max memory on each Redis. Which one holds data that nobody can rebuild, with an eviction policy?",
              "mark": ["ivy"], "line": [1, 2], "notes": [["top", "data needs noeviction", "sand"]]},
         ]},
    ],
}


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
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in {"morning", "nothing", "thing", "string", "anything"}:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5 or len(n[1]) > 44:
                    bad.append(f"step {s + 1} beat {b + 1}: a long note: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
    return bad, words


def captions():
    """The caption keeps LRU and LFU as one word, so it never breaks between the letters; the voice spells them."""
    for st in STORY["steps"]:
        for bt in st["beats"]:
            if "L R U" in bt["say"] or "L F U" in bt["say"]:
                bt.setdefault("voice", bt["say"])
                bt["say"] = bt["say"].replace("L R U", "LRU").replace("L F U", "LFU")


if __name__ == "__main__":
    captions()
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/cache-05.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
