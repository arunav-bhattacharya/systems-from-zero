#!/usr/bin/env python3
"""The story video of cache-06, "Caching patterns and stampedes": writes content/story/cache-06.json (rules:
brief/STORY.md). It continues the stage of the lesson (brief/gen/cache06_stage.py): the same coffee shop, the same
notebook and sticky note by the till, the same clerks and hourglass, and it plays alone.

The plan:
- The place: your coffee shop on a sale day. The fraud check reads the details of shop m-17 at each payment. The notebook in the back office is the database, and the sticky note by the till is the cache entry in Redis. The hourglass is the TTL.
- The people: Ben, the clerk who reads the note first and walks to the notebook on a miss (cache-aside), and Anna, who changes the notebook (the writer). The other clerks are the other requests, and later the other copies of the app.
- The stake: a walk to the notebook took about 133 ms, a look at the note about 0.6 ms. When the note of the busiest shop comes down, 100 requests walk to the notebook at once, and the database gets 100 calls.
- Steps 1 to 3 (part 1): the sale day and the stake; the read path of cache-aside (GET, load, SET EX 3600) in CacheAsideDemo; one miss of 132.57 ms and hits of 0.49 to 0.67 ms, the hit ratio (95% gives 7.2 ms, 99% gives 1.9 ms), and the TTL as the life of a wrong answer.
- Steps 4 to 6 (part 2): five patterns by two questions (who loads, who writes): read-through, write-through, write-behind (keep it away from money), refresh-ahead; a sequence diagram of two SETs that swap and leave v1; the fix: commit, then DEL (MerchantCache.invalidate), and not DEL before the commit.
- Steps 7 and 8 (part 3): 10,000 notes with one hour all come down in minute 60, and jitter of 10% spreads them over minutes 54 to 65 (794 to 879 a minute); a scraper asks for shops that do not exist (cache penetration), and the marker <missing> for 60 seconds.
- Steps 9 to 12 (part 4): the busiest note comes down, the reload takes 200 ms, 100 misses make 100 database calls (a stampede); single-flight in one program (putIfAbsent, join, finally remove): 1 call; four copies of the app make 4 calls; a sequence diagram of the Redis lock SET NX PX 2000 and the waits of 10 ms; the output of StampedeDemo, and the limit: the lock only saves work.
- Steps 13 to 15 (part 5): a key read 10 times a second with a recompute of 3 seconds gets about 30 recomputes; a fixed window has a stampede of its own; XFetch: now - delta * beta * ln(rand()) >= expiry; XFetchDemo: 30.8 recomputes per refresh with a plain TTL, 2.7 with beta 1, 1.6 with beta 2.
- Steps 16 and 17: how to do it on your computer (the lab, 15 tests); the return.
- The first fix that fails: after a save, each writer puts its new row on the note (SET). Two SETs arrive in the wrong order, and the old name stays until the TTL ends. Later: single-flight alone, which stops at the edge of one program.
- The turn: commit, then take the note down; spread the dates and note the missing shops; one clerk loads and the others wait (single-flight in a program, a Redis lock across copies); one reader refreshes early, at random (XFetch).
- The real thing: CacheAsideDemo, MerchantCache, SingleFlight.kt, StampedeDemo, XFetchDemo and the redis-cli box, in code panels, with their real output on the test Mac.
- The cost or the limit: the TTL is how long a wrong answer can live; write-behind makes the cache the system of record; the Redis lock costs a little time and saves only work; no tool makes a cached copy correct.
- The return: on the next sale day, one clerk refreshes the busiest note a little before its date, and the others read the old note. In your code, look for the code that reloads your hottest key when it expires, and for a SET after a save.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from cache06_stage import STAGE, N      # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/redis/src"
LESSON = json.loads((ROOT / "content/lessons/cache-06.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    c = t.get("code", {}) or {}
    return c.get("src", "") + "\n" + c.get("run", "") + "\n" + t.get("expect", "") + "\n" + "\n".join(t.get("steps", []))


SRC = {
    "cad": (LAB / "demo/java/sfz/cache/l06/demo/CacheAsideDemo.java").read_text(),
    "st": (LAB / "demo/java/sfz/cache/l06/demo/StampedeDemo.java").read_text(),
    "xf": (LAB / "demo/java/sfz/cache/l06/demo/XFetchDemo.java").read_text(),
    "sf": (LAB / "solution/kotlin/sfz/cache/l06/SingleFlight.kt").read_text(),
    "mc": (LAB / "solution/java/sfz/cache/l06/MerchantCache.java").read_text(),
    "box1": _try_text(0), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "task": "cd labs && " + LESSON["lab"]["run"],
    "text": ("\n".join(s["body"] for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake", "analogy"))
             + "\n" + "\n".join(LESSON["lab"]["steps"] + LESSON["lab"]["files"] + LESSON["lab"]["hints"])
             + "\n" + LESSON["lab"]["done_when"]).replace("`", ""),
}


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


B_B, B_N, A_B, A_N, C_N, T_N = "bb", "bn", "ab", "an", "cn", "tn"
BASE = ["book", "note", "ben", "anna", "clerks", "till", "glass"]
NO_ANNA = {A_B: "hide", A_N: "hide"}
NO_AC = {A_B: "hide", A_N: "hide", C_N: "hide"}

things = json.loads(json.dumps(STAGE["things"]))

SEQ_SWAP = seq(["Save 1", "Save 2", "Note", "Notebook"], [
    {"from": "Save 1", "to": "Notebook", "label": "COMMIT v1"},
    {"from": "Save 2", "to": "Notebook", "label": "COMMIT v2"},
    {"from": "Save 2", "to": "Note", "label": "SET v2"},
    {"from": "Save 1", "to": "Note", "label": "SET v1"},
    {"from": "Note", "to": "Note", "label": "v1 stays"},
], label="Two saves commit v1 then v2, and their SETs reach Redis as v2 then v1")

SEQ_LOCK = seq(["Pod 1", "Pod 2", "Redis", "Database"], [
    {"from": "Pod 1", "to": "Redis", "label": "SET lock NX PX 2000"},
    {"from": "Redis", "to": "Pod 1", "label": "OK", "kind": "reply"},
    {"from": "Pod 2", "to": "Redis", "label": "SET lock NX PX 2000"},
    {"from": "Redis", "to": "Pod 2", "label": "nil", "kind": "reply"},
    {"from": "Pod 1", "to": "Database", "label": "load m-17"},
    {"from": "Pod 1", "to": "Redis", "label": "SET merchant:m-17"},
    {"from": "Pod 2", "to": "Redis", "label": "GET, each 10 ms"},
    {"from": "Redis", "to": "Pod 2", "label": "the row", "kind": "reply"},
], label="A Redis lock across two pods: one wins NX and loads, the other waits for the cache")

STORY = {
    "slug": "cache-06", "lesson": "cache-06", "section": 0,
    "title": "One note by the till, and one clerk who reloads it",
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
        # ================= part 1: cache-aside
        {"part": 0, "title": "A sale day, and a slow notebook",
         "chips": ["The fraud check reads `m-17`", "One shared copy in Redis", "Each miss walks to the database"],
         "show": BASE, "set": {"note": N({"text": "m-17"})}, "links": NO_AC,
         "beats": [
             {"say": "It is a sale day at your coffee shop. At each payment, the fraud check reads the details of shop `m-17`.",
              "voice": "It is a sale day at your coffee shop. At each payment, the fraud check reads the details of shop M seventeen.",
              "mark": ["till"], "move": [[T_N, "req", 0]], "notes": [["top", "each payment reads m-17", "sand"]]},
             {"say": "The details live in a notebook in the back office. In the code, the notebook is the database.",
              "mark": ["book"], "notes": [["top", "the notebook: the database", "sand"]]},
             {"say": "Ben, the clerk, copies one line onto a sticky note by the till. The note is a cache entry in Redis.",
              "mark": ["note"], "notes": [["top", "the note: a cache entry", "sand"]]},
             {"say": "A walk to the notebook takes about 133 ms. A look at the note takes about 0.6 ms.",
              "voice": "A walk to the notebook takes about one hundred thirty-three milliseconds. A look at the note takes about zero point six.",
              "mark": ["ben"], "move": [[B_B, "heavy", 0], [B_B, "back", 1400, "back"]],
              "notes": [["left", "notebook 133 ms, note 0.6", "plain"]]},
             {"say": "Twenty copies of the app share one Redis, so they share one note. What happens when a busy note comes down?",
              "mark": ["clerks"], "notes": [["top", "20 copies, one shared note", "plain"]]},
         ]},
        {"part": 0, "title": "Read the note first, walk only on a miss",
         "chips": ["`GET`, then `SET ... EX 3600`", "Redis never calls the database", "Your code does all the work"],
         "show": BASE, "set": {"note": N({"empty": True})}, "links": NO_AC,
         "code": {"title": "CacheAsideDemo.java", "lines": cut("cad",
             "String key = \"merchant:\" + id;",
             "String cached = redis.get(key);",
             "if (cached != null) return cached;",
             "String row = loadFromDatabase(id);",
             "redis.set(key, row,",
             "    SetParams.setParams().ex(3_600));",
             "return row;")},
         "beats": [
             {"say": "Ben looks at the note first. The place is empty, so this is a miss.",
              "mark": ["note"], "line": [0, 1], "move": [[B_N, "req", 0]], "notes": [["left", "GET: a miss", "plain"]]},
             {"say": "He walks to the notebook and puts up a note with a date, one hour ahead. The date is the TTL, the time to live.",
              "voice": "He walks to the notebook and puts up a note with a date, one hour ahead. The date is the T T L, the time to live.",
              "mark": ["ben"], "line": [3, 4, 5], "set": {"note": N({"text": "m-17", "fresh": True})},
              "move": [[B_B, "heavy", 0], [B_B, "back", 1300, "back"], [B_N, "write", 2300]],
              "notes": [["left", "SET with EX 3600", "plain"]]},
             {"say": "The next read finds the note and returns at once. This read path is cache-aside.",
              "mark": ["note"], "line": [2], "set": {"note": N({"text": "m-17"})},
              "move": [[T_N, "req", 0], [T_N, "back", 700, "back"]], "notes": [["top", "cache-aside", "sand"]]},
             {"say": "In the code: `GET` the key. On a miss, load the row and `SET` it with a TTL of 3,600 seconds.",
              "voice": "In the code: get the key. On a miss, load the row and set it with a time to live of three thousand six hundred seconds.",
              "mark": ["glass"], "line": [1, 3, 4, 5]},
             {"say": "Redis never talks to the database. It holds only what your code put there, until the TTL ends.",
              "voice": "Redis never talks to the database. It holds only what your code put there, until the time to live ends.",
              "mark": ["note"], "line": [6]},
         ]},
        {"part": 0, "title": "The hit ratio decides the average read time",
         "chips": ["One miss, then three hits", "Miss 132.57 ms, hits under 1 ms", "The TTL limits a stale name"],
         "show": BASE, "set": {"note": N({"text": "m-17"})}, "links": NO_AC,
         "code": {"title": "Output of CacheAsideDemo", "lines": cut("box1",
             "...|NL|5940    132.57 ms",
             "...|NL|5940      0.67 ms",
             "...|NL|5940      0.53 ms",
             "...|NL|5940      0.49 ms",
             "(database calls so far: 1)",
             "TTL merchant:m-17 = 3600 s")},
         "beats": [
             {"say": "The demo uses a pretend database that sleeps 120 ms. Make a guess: how long do the four reads take?",
              "voice": "The demo uses a pretend database that sleeps one hundred twenty milliseconds. Make a guess: how long do the four reads take?",
              "mark": ["book"]},
             {"say": "The miss took 132.57 ms on the test Mac. The three hits took 0.49 to 0.67 ms.",
              "voice": "The miss took about one hundred thirty-three milliseconds on the test Mac. The three hits took about half a millisecond each.",
              "mark": ["note"], "line": [0, 1, 2, 3], "notes": [["left", "miss 132.57, hits 0.49 ms", "plain"]]},
             {"say": "So the share of reads that hit decides the average. That share is the hit ratio.",
              "mark": ["note"], "line": [4]},
             {"say": "With 95% hits, a read takes 7.2 ms on average. With 99% hits, it takes 1.9 ms.",
              "voice": "With ninety-five percent hits, a read takes seven point two milliseconds on average. With ninety-nine percent hits, it takes one point nine.",
              "mark": ["note"], "notes": [["left", "95% hits: 7.2 ms", "mint"]]},
             {"say": "The TTL is also a limit on stale data. A renamed shop keeps its old name on the note for up to an hour.",
              "voice": "The time to live is also a limit on stale data. A renamed shop keeps its old name on the note for up to an hour.",
              "mark": ["glass"], "line": [5], "notes": [["right", "TTL: the limit on stale", "danger"]]},
         ]},
        # ================= part 2: five patterns, and the write path
        {"part": 1, "title": "Five patterns: who loads, and who writes",
         "chips": ["Read-through, write-through, write-behind", "Refresh-ahead reloads early",
                   "Write-behind: the cache holds the truth"],
         "show": BASE, "set": {"note": N({"text": "m-17"})}, "links": {C_N: "hide"},
         "beats": [
             {"say": "Two questions tell the caching patterns apart. On a miss, who loads the row, and on a write, who writes?",
              "mark": ["note"], "notes": [["top", "who loads? who writes?", "plain"]]},
             {"say": "In cache-aside, Ben does both. In read-through, the cache itself asks a loader for the row.",
              "mark": ["ben"], "move": [[B_B, "heavy", 0], [B_B, "back", 1200, "back"]],
              "notes": [["left", "read-through: the cache loads", "plain"]]},
             {"say": "In write-through, the cache writes the notebook first, and only then returns. Each write is as slow as the database.",
              "mark": ["anna"], "move": [[A_N, "write", 0], [A_B, "write", 700]],
              "notes": [["right", "write-through: slow writes", "plain"]]},
             {"say": "Write-behind writes the notebook later. Until then, the cache is the only record, and changes can arrive out of order.",
              "mark": ["book"], "notes": [["right", "write-behind: away from money", "danger"]]},
             {"say": "Refresh-ahead reloads an entry before it expires. For payments, use cache-aside, and keep the notebook the one source of truth.",
              "mark": ["note"], "notes": [["top", "payments: cache-aside", "mint"]]},
         ]},
        {"part": 1, "title": "Two SETs swap, and the old name stays",
         "chips": ["`SET` the new row after a save", "Commits v1, v2; SETs v2, v1", "v1 stays until the TTL"],
         "flat": {"svg": SEQ_SWAP},
         "beats": [
             {"say": "Now Anna changes the name of the shop. A first fix looks correct: after each save, put the new row on the note.",
              "n": 0},
             {"say": "Two saves run close together. The first commits v1, and the second commits v2.",
              "voice": "Two saves run close together. The first commits version one, and the second commits version two.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Their two SETs race to Redis. The SET of v2 arrives first.",
              "voice": "Their two sets race to Redis. The set of version two arrives first.",
              "n": 3, "hi": ["m2"]},
             {"say": "Then the SET of v1 arrives and replaces it. The note shows the old row, and no error comes.",
              "voice": "Then the set of version one arrives and replaces it. The note shows the old row, and no error comes.",
              "n": 5, "hi": ["m3", "m4"]},
             {"say": "The wrong name stays until the TTL ends, up to one hour.",
              "voice": "The wrong name stays until the time to live ends, up to one hour.",
              "n": 5, "hi": ["m4"]},
         ]},
        {"part": 1, "title": "Commit, then take the note down",
         "chips": ["Commit, then `DEL merchant:m-17`", "Two deletes in any order: one empty place",
                   "A delete before the commit fails"],
         "callout": ["insight", "Rule", "Commit, then delete the cached copy. Never write the new row into it."],
         "show": BASE, "set": {"note": N({"text": "m-17", "ver": "v1", "bad": True})}, "links": {C_N: "hide"},
         "code": {"title": "MerchantCache.java", "lines": cut("mc",
             "public void invalidate(String id) {",
             "  redis.del(key(id));",
             "  // delete, don't overwrite",
             "}")},
         "beats": [
             {"say": "So Anna changes the rule. She commits to the notebook first, and then she takes the note down.",
              "mark": ["anna"], "set": {"note": N({"empty": True})}, "move": [[A_B, "write", 0], [A_N, "kill", 900]],
              "line": [0, 1], "notes": [["right", "commit, then DEL", "mint"]]},
             {"say": "Two deletes in any order leave the same empty place. Nothing old can win.",
              "mark": ["note"], "set": {"note": N({"empty": True})}, "move": [[A_N, "kill", 0], [A_N, "kill", 500]]},
             {"say": "The next read misses, and Ben loads v2 from the notebook.",
              "voice": "The next read misses, and Ben loads version two from the notebook.",
              "mark": ["ben"], "line": [2], "set": {"note": N({"text": "m-17", "ver": "v2", "fresh": True})},
              "move": [[B_B, "heavy", 0], [B_B, "back", 1100, "back"], [B_N, "write", 1900]]},
             {"say": "Do not delete before the commit. A reader that misses in between puts the old row back.",
              "mark": ["note"], "set": {"note": N({"text": "m-17", "ver": "v1", "bad": True})},
              "notes": [["right", "DEL first: old row back", "danger"]]},
             {"say": "The write path is safe now. But the dates on the notes hide a second trap.",
              "mark": ["glass"], "set": {"note": N({"text": "m-17", "ver": "v2"})}},
         ]},
        # ================= part 3: jitter, and negative caching
        {"part": 2, "title": "Notes dated together come down together",
         "chips": ["`EX 3600` on 10,000 keys", "All expire in minute 60", "Jitter: 794 to 879 a minute"],
         "show": BASE, "set": {"note": N({"text": "m-17"})}, "links": NO_ANNA,
         "code": {"title": "at the redis-cli prompt", "lines": cut("box3",
             "...'flat:' .. i, 'x', 'EX', 3600)...",
             "...3600 * (0.9 + 0.2 * math.random())...",
             "1) \"minute 60: 10000\"",
             " 1) \"minute 54: 879\"",
             " 2) \"minute 55: 800\"",
             " 6) \"minute 59: 794\"",
             "12) \"minute 65: 859\"")},
         "beats": [
             {"say": "After a restart, the clerks put up 50,000 notes in one minute. Each note has the same date, one hour ahead.",
              "voice": "After a restart, the clerks put up fifty thousand notes in one minute. Each note has the same date, one hour ahead.",
              "mark": ["clerks"], "move": [[C_N, "write", 0], [B_N, "write", 300]]},
             {"say": "Make a guess: when do they come down? In the box, 10,000 keys with one hour all expired in minute 60.",
              "voice": "Make a guess: when do they come down? In the box, ten thousand keys with one hour all expired in minute sixty.",
              "mark": ["glass"], "line": [0, 2], "set": {"note": N({"empty": True})},
              "move": [[B_B, "heavy", 0], [B_B, "heavy", 400]], "notes": [["right", "minute 60: 10,000 keys", "danger"]]},
             {"say": "Each read in that minute misses. The reloads then repeat the spike each hour.",
              "mark": ["book"], "set": {"note": N({"empty": True})}, "move": [[B_B, "heavy", 0], [B_B, "heavy", 300], [B_B, "heavy", 600]]},
             {"say": "So each date is one hour, plus or minus 10%. This random spread is jitter.",
              "voice": "So each date is one hour, plus or minus ten percent. This random spread is jitter.",
              "mark": ["glass"], "line": [1], "set": {"note": N({"text": "m-17"})}, "notes": [["right", "jitter: one hour ± 10%", "sand"]]},
             {"say": "The same 10,000 keys spread over minutes 54 to 65. The busiest minute got 879 keys.",
              "voice": "The same ten thousand keys spread over minutes fifty-four to sixty-five. The busiest minute got eight hundred seventy-nine keys.",
              "mark": ["glass"], "line": [3, 4, 5, 6], "set": {"note": N({"text": "m-17"})},
              "notes": [["right", "busiest minute: 879 keys", "mint"]]},
         ]},
        {"part": 2, "title": "A note for a shop that does not exist",
         "chips": ["A `<missing>` marker, `EX 60`", "`nil`, the marker, or a row", "Each unknown id hits the database"],
         "show": BASE, "set": {"note": N({"empty": True})}, "links": NO_ANNA,
         "code": {"title": "MerchantCache.java, redis-cli", "lines": cut("mc box3",
             "if (m == null) {",
             "  redis.set(key(id), MISSING, SetParams",
             "    .setParams().ex(missingTtlSeconds));",
             "}",
             "GET merchant:m-404",
             "\"<missing>\"",
             "GET merchant:m-405",
             "(nil)")},
         "beats": [
             {"say": "Now a scraper asks for shop after shop that does not exist.",
              "mark": ["clerks"], "move": [[C_N, "req", 0]]},
             {"say": "Each lookup misses the note, finds nothing in the notebook, and puts up nothing. So each one walks to the database.",
              "mark": ["book"], "move": [[B_N, "req", 0], [B_B, "heavy", 500], [B_B, "heavy", 1000]],
              "notes": [["left", "cache penetration", "danger"]]},
             {"say": "This is cache penetration. The fix: Ben puts up a note that says missing, for 60 seconds.",
              "voice": "This is cache penetration. The fix: Ben puts up a note that says missing, for sixty seconds.",
              "mark": ["note"], "line": [0, 1, 2], "set": {"note": N({"text": "missing"})},
              "move": [[B_N, "write", 0]], "notes": [["left", "<missing> for 60 seconds", "mint"]]},
             {"say": "Now the read path has three cases. The marker means known missing, so return nothing.",
              "mark": ["note"], "line": [4, 5], "set": {"note": N({"text": "missing"})}},
             {"say": "A nil means not cached, so ask the database. Any other value is a row.",
              "mark": ["note"], "line": [6, 7], "set": {"note": N({"empty": True})}},
         ]},
        # ================= part 4: the stampede, single-flight, the Redis lock
        {"part": 3, "title": "A hundred misses make a hundred database calls",
         "chips": ["`StampedeDemo`, no protection", "The reload takes 200 ms", "100 misses, 100 queries"],
         "show": BASE, "set": {"note": N({"empty": True})}, "links": NO_ANNA,
         "code": {"title": "StampedeDemo.java", "lines": cut("st box4",
             "sleep(200);",
             "String plain() {",
             "  String v = redis.get(KEY);",
             "  if (v != null) return v;",
             "  v = loadFromDatabase();",
             "  redis.set(KEY, v, SetParams.setParams()",
             "no protection, 1 pod",
             "...database calls: 100    225 ms")},
         "beats": [
             {"say": "The note of `m-17`, the busiest shop, comes down. Its reload takes 200 ms.",
              "voice": "The note of M seventeen, the busiest shop, comes down. Its reload takes two hundred milliseconds.",
              "mark": ["note"], "line": [0], "move": [[C_N, "req", 0], [B_N, "req", 200]]},
             {"say": "A hundred requests miss in that time, and no request knows about the others. Make a guess: how many database calls?",
              "mark": ["clerks"], "line": [1, 2, 3], "move": [[C_N, "req", 0], [C_N, "req", 300]]},
             {"say": "In the demo, 100 misses made 100 database calls. Each clerk walks to the notebook for the same line.",
              "voice": "In the demo, one hundred misses made one hundred database calls. Each clerk walks to the notebook for the same line.",
              "mark": ["book"], "line": [4, 7],
              "move": [[B_B, "heavy", 0], [B_B, "heavy", 250], [B_B, "heavy", 500], [B_B, "heavy", 750]],
              "notes": [["left", "100 misses, 100 queries", "danger"]]},
             {"say": "This is a cache stampede. With a pool of 20 connections, 80 queries wait, and the rest of the app waits behind them.",
              "voice": "This is a cache stampede. With a pool of twenty connections, eighty queries wait, and the rest of the app waits behind them.",
              "mark": ["book"], "notes": [["top", "a cache stampede", "sand"]]},
         ]},
        {"part": 3, "title": "The first clerk says: I am on it",
         "chips": ["`putIfAbsent`, then `join()`", "100 calls down to 1", "Only inside one program"],
         "show": BASE, "set": {"note": N({"empty": True})}, "links": NO_ANNA,
         "code": {"title": "SingleFlight.kt", "lines": cut("sf",
             "fun load(key: String, loader: () -> V): V {",
             "  val mine = CompletableFuture<V>()",
             "val running = flights.putIfAbsent(key, mine)",
             "    ?: return lead(key, mine, loader)",
             "  running.join() // a follower",
             "  mine.complete(value)",
             "  flights.remove(key, mine)")},
         "beats": [
             {"say": "So Ben makes a new rule. The first clerk who misses says: I am on it, wait.",
              "mark": ["ben"], "move": [[B_B, "heavy", 0]], "notes": [["left", "I am on it, wait", "sand"]]},
             {"say": "In the code, each clerk is a thread. Each thread that misses calls `putIfAbsent` with an empty future.",
              "voice": "In the code, each clerk is a thread. Each thread that misses calls put if absent with an empty future.",
              "mark": ["clerks"], "line": [1, 2]},
             {"say": "Exactly one thread wins and becomes the leader. It queries the database.",
              "mark": ["ben"], "line": [3], "move": [[B_B, "heavy", 0], [B_B, "back", 1100, "back"]]},
             {"say": "The others find its future and `join` it. The leader completes the future, and removes it in `finally`.",
              "voice": "The others find its future and join it. The leader completes the future, and removes it in finally.",
              "mark": ["clerks"], "line": [4, 5, 6], "set": {"note": N({"text": "m-17", "fresh": True})},
              "move": [[B_N, "write", 0], [C_N, "back", 600, "back"]]},
             {"say": "This is single-flight. It took 100 database calls down to 1, in 212 to 224 ms.",
              "voice": "This is single-flight. It took one hundred database calls down to one, in about two hundred twenty milliseconds.",
              "mark": ["book"], "notes": [["left", "single-flight: 1 call", "mint"]]},
         ]},
        {"part": 3, "title": "Across copies, one pod wins the lock",
         "chips": ["`SET lock:... NX PX 2000`", "One pod loads, the others poll", "The lock expires after 2 s"],
         "flat": {"svg": SEQ_LOCK},
         "code": {"title": "StampedeDemo.java", "lines": cut("st",
             "if (redis.set(\"lock:\" + KEY, token,",
             "    SetParams.setParams().nx().px(2_000))",
             "  v = loadFromDatabase();",
             "  redis.delex(\"lock:\" + KEY,",
             "    CompareCondition.valueEq(token));",
             "for (int i = 0; i < 100; i++) {",
             "  sleep(10);",
             "  v = redis.get(KEY);")},
         "beats": [
             {"say": "But single-flight stops at the edge of one program. With four copies of the app, it made four calls.",
              "n": 0},
             {"say": "The copies cannot see each other, so they need a shared sign. Pod one wins `SET NX` on a lock key.",
              "voice": "The copies cannot see each other, so they need a shared sign. Pod one wins set N X on a lock key.",
              "n": 2, "hi": ["m0", "m1"], "line": [0, 1]},
             {"say": "`NX` means only if the key is not there. `PX 2000` deletes the lock after 2,000 ms.",
              "voice": "N X means only if the key is not there. P X two thousand deletes the lock after two thousand milliseconds.",
              "n": 2, "hi": ["m0"], "line": [1]},
             {"say": "Pod two gets nil, so it waits. It does not load the row.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "Pod one loads the row, fills the cache, and deletes only its own lock with `DELEX`.",
              "voice": "Pod one loads the row, fills the cache, and deletes only its own lock with del ex.",
              "n": 6, "hi": ["m4", "m5"], "line": [2, 3, 4]},
             {"say": "Pod two checks the cache every 10 ms, for up to one second, and finds the row.",
              "voice": "Pod two checks the cache every ten milliseconds, for up to one second, and finds the row.",
              "n": 8, "hi": ["m6", "m7"], "line": [5, 6, 7]},
         ]},
        {"part": 3, "title": "The lock made one call across four pods",
         "chips": ["`StampedeDemo`, four lines", "100, 1, 4, then 1 call", "The lock only saves work"],
         "show": BASE, "set": {"note": N({"empty": True, "initials": "BEN"})}, "links": NO_ANNA,
         "code": {"title": "Output of StampedeDemo", "lines": cut("box4",
             "no protection, 1 pod",
             "...database calls: 100    225 ms",
             "single-flight, 1 pod",
             "...database calls:   1    224 ms",
             "single-flight, 4 pods",
             "...database calls:   4    224 ms",
             "Redis lock (SET NX PX), 4 pods",
             "...database calls:   1    232 ms")},
         "beats": [
             {"say": "In the shop, the lock is Ben's initials on the empty place. The other clerks see them, and they wait.",
              "mark": ["note"], "move": [[B_N, "write", 0]], "notes": [["right", "initials: a Redis lock", "sand"]]},
             {"say": "Here is the full run. No protection made 100 calls, and single-flight in one pod made 1.",
              "voice": "Here is the full run. No protection made one hundred calls, and single-flight in one pod made one.",
              "mark": ["clerks"], "line": [0, 1, 2, 3]},
             {"say": "Single-flight in four pods made 4. So twenty copies make twenty calls.",
              "voice": "Single-flight in four pods made four. So twenty copies make twenty calls.",
              "mark": ["clerks"], "line": [4, 5], "notes": [["left", "4 pods: 4 calls", "danger"]]},
             {"say": "The Redis lock made 1 call across four pods. It costs a little time, because the losers check every 10 ms.",
              "voice": "The Redis lock made one call across four pods. It costs a little time, because the losers check every ten milliseconds.",
              "mark": ["note"], "line": [6, 7], "set": {"note": N({"text": "m-17", "fresh": True})},
              "move": [[B_B, "heavy", 0], [B_B, "back", 900, "back"], [B_N, "write", 1600]],
              "notes": [["right", "Redis lock: 1 call", "mint"]]},
             {"say": "This lock only saves work. If it fails, two copies load the same row, and nothing is wrong.",
              "mark": ["note"], "notes": [["top", "this lock only saves work", "plain"]]},
         ]},
        # ================= part 5: XFetch
        {"part": 4, "title": "A slow recompute brings thirty clerks",
         "chips": ["10 reads a second, 3 s to rebuild", "About 30 recomputes on expiry", "A fixed window stampedes too"],
         "show": BASE, "set": {"note": N({"text": "m-17"})}, "links": NO_ANNA,
         "beats": [
             {"say": "A lock waits until the note is gone. Can a clerk refresh it before it comes down?",
              "mark": ["note"]},
             {"say": "Take a key that is read 10 times a second, and takes 3 seconds to recompute.",
              "voice": "Take a key that is read ten times a second, and takes three seconds to recompute.",
              "mark": ["glass"], "move": [[C_N, "req", 0], [C_N, "req", 400]]},
             {"say": "Make a guess: how many recomputes start when it expires? About 30, one for each read before the first ends.",
              "voice": "Make a guess: how many recomputes start when it expires? About thirty, one for each read before the first ends.",
              "mark": ["book"], "set": {"note": N({"empty": True})},
              "move": [[B_B, "heavy", 0], [B_B, "heavy", 300], [B_B, "heavy", 600]],
              "notes": [["left", "about 30 recomputes", "danger"]]},
             {"say": "A fixed rule, such as reload in the last 10 seconds, has a stampede of its own.",
              "voice": "A fixed rule, such as reload in the last ten seconds, has a stampede of its own.",
              "mark": ["clerks"], "set": {"note": N({"text": "m-17"})}, "notes": [["left", "a fixed window: a stampede", "danger"]]},
         ]},
        {"part": 4, "title": "Each reader rolls a die near the date",
         "chips": ["`now - delta * beta * ln(rand())`", "Odds climb near the expiry", "Store `delta` with the value"],
         "show": BASE, "set": {"note": N({"text": "m-17"})}, "links": NO_ANNA,
         "code": {"title": "XFetchDemo.java", "lines": cut("text xf",
             "now - delta * beta * ln(rand()) >= expiry",
             "TTL = 60, DELTA = 3, RATE = 10",
             "double u = 1 - random.nextDouble();",
             "recompute = t - DELTA * beta * Math.log(u)",
             "    >= expiry;")},
         "beats": [
             {"say": "The rule is XFetch, from a paper in V L D B, in two thousand fifteen.",
              "voice": "The rule is X fetch, from a paper in V L D B, in two thousand fifteen.",
              "mark": ["note"], "notes": [["right", "XFetch: early, at random", "sand"]]},
             {"say": "Next to the value, Ben keeps `delta`, the time of the last recompute, and the expiry.",
              "voice": "Next to the value, Ben keeps delta, the time of the last recompute, and the expiry.",
              "mark": ["note"], "line": [1]},
             {"say": "At each read, a clerk takes a random number and moves the clock forward by `delta` times that number.",
              "voice": "At each read, a clerk takes a random number and moves the clock forward by delta times that number.",
              "mark": ["ben"], "line": [0, 2]},
             {"say": "If that clock passes the expiry, the clerk recomputes now. Far from the date, almost nobody does.",
              "mark": ["ben"], "line": [3, 4], "move": [[B_B, "heavy", 0], [B_B, "back", 1100, "back"], [B_N, "write", 1800]],
              "set": {"note": N({"text": "m-17", "fresh": True})}},
             {"say": "Close to the date, the odds climb fast. One clerk refreshes, and the others read the old note.",
              "mark": ["clerks"], "set": {"note": N({"text": "m-17", "fresh": True})},
              "move": [[C_N, "req", 0], [C_N, "back", 700, "back"]], "notes": [["right", "one refresh, the rest read", "mint"]]},
         ]},
        {"part": 4, "title": "XFetch cut 30.8 recomputes to 2.7",
         "chips": ["`XFetchDemo`, 10 hours, no Redis", "30.8, then 2.7, then 1.6", "No tool makes a copy correct"],
         "show": BASE, "set": {"note": N({"text": "m-17"})}, "links": NO_ANNA,
         "code": {"title": "Output of XFetchDemo", "lines": cut("box5",
             "plain TTL",
             "...per refresh: 30.8 recomputes",
             "...reads that missed: 16790",
             "XFetch, beta 1",
             "...per refresh:  2.7 recomputes",
             "...reads that missed:     0",
             "XFetch, beta 2",
             "...per refresh:  1.6 recomputes")},
         "beats": [
             {"say": "The demo plays 10 hours of one key on a pretend clock. Make a guess for the plain TTL first.",
              "voice": "The demo plays ten hours of one key on a pretend clock. Make a guess for the plain time to live first.",
              "mark": ["glass"]},
             {"say": "With a plain TTL, each refresh cost 30.8 recomputes. In all, 16,790 reads found nothing.",
              "voice": "With a plain time to live, each refresh cost thirty point eight recomputes. In all, sixteen thousand seven hundred ninety reads found nothing.",
              "mark": ["book"], "line": [0, 1, 2], "notes": [["left", "plain TTL: 30.8 a refresh", "danger"]]},
             {"say": "XFetch with `beta` 1 cost 2.7 recomputes a refresh, and each read found a value. It started 9 seconds early on average.",
              "voice": "X fetch with beta one cost two point seven recomputes a refresh, and each read found a value. It started nine seconds early on average.",
              "mark": ["note"], "line": [3, 4, 5], "set": {"note": N({"text": "m-17", "fresh": True})},
              "notes": [["right", "XFetch: 2.7 a refresh", "mint"]]},
             {"say": "A `beta` of 2 refreshes earlier: 1.6 recomputes a refresh.",
              "voice": "A beta of two refreshes earlier: one point six recomputes a refresh.",
              "mark": ["note"], "line": [6, 7]},
             {"say": "But none of these tools makes a cached copy correct. They only decide who walks, and when.",
              "mark": ["note"], "notes": [["top", "no tool makes it correct", "plain"]]},
         ]},
        # ================= how to do it, and the return
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker, Gradle and redis-cli", "15 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box1 box3 box4 box5",
             "cd labs",
             "docker compose -f env/redis.yml up -d --wait",
             "./gradlew :redis:demo -Pmain=sfz.cache.l06.demo.StampedeDemo",
             "./gradlew :redis:demo -Pmain=sfz.cache.l06.demo.XFetchDemo",
             "./gradlew :redis:test --tests 'sfz.cache.l06.*'",
             "all 15 failed: 6 single-flight, 2 jitter, 7 cache",
             "labs/redis/src/main/kotlin/sfz/cache/l06/SingleFlight.kt",
             "labs/redis/src/main/java/sfz/cache/l06/MerchantCache.java",
             "All 15 tests in sfz.cache.l06 pass.")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start Redis with Docker.",
              "voice": "Now do it on your own computer. From the labs folder, start Redis with Docker.",
              "line": [0, 1]},
             {"say": "Run `StampedeDemo` and `XFetchDemo` with Gradle. Guess each number before it prints.",
              "voice": "Run stampede demo and X fetch demo with Gradle. Guess each number before it prints.",
              "line": [2, 3]},
             {"say": "Then run the lab tests. On the test Mac, all 15 failed at first.",
              "voice": "Then run the lab tests. On the test Mac, all fifteen failed at first.",
              "line": [4, 5]},
             {"say": "Write `load` in `SingleFlight.kt`. Then write `get`, `invalidate` and the jittered TTL in `MerchantCache.java`.",
              "voice": "Write load in single flight dot K T. Then write get, invalidate and the jittered time to live in merchant cache dot java.",
              "line": [6, 7]},
             {"say": "Run the tests again, until all 15 pass.",
              "voice": "Run the tests again, until all fifteen pass.",
              "line": [8]},
         ]},
        {"part": 4, "title": "Next sale day, one clerk refreshes early",
         "chips": ["Cache-aside, DEL, jitter, one loader", "One refresh before the date", "Who reloads your hottest key?"],
         "show": BASE, "set": {"note": N({"text": "m-17"})}, "links": NO_ANNA,
         "code": {"title": "MerchantCache.java", "lines": cut("mc",
             "String cached = redis.get(key(id));",
             "if (cached != null) return decode(cached);",
             "return flights.load(id, () -> {",
             "  String again = redis.get(key(id));",
             "  Merchant m = repository.find(id);",
             "  ...jitteredTtl(ttlSeconds, jitter, random)",
             "redis.del(key(id));")},
         "beats": [
             {"say": "The next sale day comes. A little before the date, one clerk refreshes the note of `m-17`.",
              "voice": "The next sale day comes. A little before the date, one clerk refreshes the note of M seventeen.",
              "mark": ["ben"], "set": {"note": N({"text": "m-17", "fresh": True})},
              "move": [[B_B, "heavy", 0], [B_B, "back", 1100, "back"], [B_N, "write", 1800]],
              "notes": [["top", "one refresh, before the date", "mint"]]},
             {"say": "The other clerks read the old note, and the notebook gets one call.",
              "mark": ["clerks"], "move": [[C_N, "req", 0], [C_N, "back", 700, "back"]]},
             {"say": "In the lab, `MerchantCache.get` does it all. A hit returns, and a miss goes through single-flight.",
              "voice": "In the lab, the get method of merchant cache does it all. A hit returns, and a miss goes through single-flight.",
              "mark": ["note"], "line": [0, 1, 2, 3, 4]},
             {"say": "Each row gets a TTL with jitter, and a save deletes the key.",
              "voice": "Each row gets a time to live with jitter, and a save deletes the key.",
              "mark": ["glass"], "line": [5, 6]},
             {"say": "In your code, look for a `SET` after a save. And who reloads your hottest key when it expires?",
              "voice": "In your code, look for a set after a save. And who reloads your hottest key when it expires?",
              "mark": ["note"], "notes": [["top", "who reloads your hottest key?", "sand"]]},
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
                if w.lower() not in {"nothing", "thing", "missing", "caching"}:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5 or len(n[1]) > 44:
                    bad.append(f"step {s + 1} beat {b + 1}: a note too long: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/cache-06.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
