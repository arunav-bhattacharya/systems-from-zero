#!/usr/bin/env python3
"""The story video of cache-07, "Keeping a cache honest: invalidation, leases and consistency": writes
content/story/cache-07.json (rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/cache07_stage.py):
the same coffee shop, the same notebook and sticky note by the till, the same people, and it plays alone.

The plan:
- The place: your coffee shop, at the till. The notebook holds the details of each partner shop (the database), and a sticky note by the till holds the name of shop m-17 (the cache entry in Redis), so the till does not open the notebook.
- The people: Anna and Nina change the notebook (the writers); Ben copies a line to the note after a miss (the reader that fills the cache). Later Nina reads each new line of the notebook (change data capture).
- The stake: the note says Fietsen Utrecht and the notebook says Velo Utrecht for a full hour, and nobody gets an error. For a shop on a fraud list, that is an hour of payments that the system must refuse and accepts.
- Steps 1 to 3 (part 1): a miss reads the row and stores it with EX 3600; two writers SET their names, the late SET of Anna wins (the box: "Fietsen Utrecht"); Redis sees arrival order, not commit order (a dual write); two DELs in any order leave the same empty key (deletes are idempotent).
- Steps 4 to 6 (part 2): Ben reads version 1, his phone rings, Anna commits version 2 and her DEL removes nothing, Ben fills: the stale set; a sequence diagram of the order; two things must both occur, Meta's 42 and 43 and the quadrillion queries of TAO, race 1 of StaleSetDemo.
- Steps 7 to 9 (part 2 of the fix, part 3): Ben's initials on the empty place (SET NX PX 10000), the DEL rubs them out, his fill is refused; the Lua script runs as one command on the one thread of Redis (a large code step); race 2, and a lease also stops a stampede (17,000 to 1,300 queries a second, from the paper).
- Steps 10 to 12 (part 4): some writes start with no miss, so each note carries its version and a script refuses an older one (Uber CacheFront, 40 million requests a second); a plain DEL or an eviction leaves nothing to compare (race 3); the tombstone {ver: 2} for 10 seconds (race 4), with the two scripts in a large code step.
- Steps 13 to 15 (part 5): Anna faints between COMMIT and DEL; Nina reads the log of the database and sends each delete (CDC: mcsqueal with 4% of deletes that found data, Flux at Uber with 99.99%), a sequence diagram; Polaris measures how often the cache is wrong (six nines to ten nines), the TTL limits the damage (Uber: five minutes), and the fraud flag reads the database.
- Step 16: how to do it on your own computer: Redis in Docker, the boxes, the 11 lab tests that fail and pass, the demo.
- Step 17: the return.
- The first fix that fails: write the new name at each save (SET), then delete in its place (DEL). The delete leaves the stale set and the crash between commit and delete.
- The turn: Redis can refuse a late fill: a lease that each delete takes away, or a version with a tombstone; and the log of the database sends each delete.
- The real thing: the redis-cli boxes, the FILL script and get of LeasedMerchantCache, the scripts of StaleSetDemo, its four races and the lab tests, in code panels.
- The cost or the limit: a wrong copy becomes rare and short, not impossible; CDC deletes still race with fills; the TTL is the backstop, not the fix.
- The return: the next morning the note agrees with the notebook. In your code, look for a set of a cached value after a save, and ask who deletes the copy when the server dies after its commit.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from cache07_stage import STAGE, N, B_B, B_N, N_B, N_N, A_N, T_N   # noqa: E402
from flat import seq                                               # noqa: E402

LAB = ROOT / "labs/redis/src"
RUN = Path(__file__).parent / "runs" / "cache-07"
LESSON = json.loads((ROOT / "content/lessons/cache-07.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try") or {}
    c = t.get("code", {}) or {}
    return (c.get("src", "") + "\n" + c.get("run", "") + "\n" + (c.get("alt") or {}).get("src", "") + "\n"
            + (c.get("alt") or {}).get("run", "") + "\n" + t.get("expect", ""))


SRC = {
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3),
    "lease": (LAB / "solution/java/sfz/cache/l07/LeasedMerchantCache.java").read_text(),
    "race": (LAB / "solution/kotlin/sfz/cache/l07/StaleSetRace.kt").read_text(),
    "tests": (LAB / "test/kotlin/sfz/cache/l07/StaleSetRaceTest.kt").read_text()
             + (LAB / "test/kotlin/sfz/cache/l07/LeasedMerchantCacheTest.kt").read_text(),
    "text": ("\n".join(s["body"] + "\n" + "\n".join((s.get("try") or {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]).replace("`", ""),
    "task": "cd labs && ./gradlew :redis:test --tests 'sfz.cache.l07.*'\n./gradlew :redis:solutionTest --tests 'sfz.cache.l07.*'",
}
MISSING = set()
for k in ("stubTest", "solutionTest", "demo"):   # the raw output measured on the test Mac, when this computer still has it
    f = RUN / f"{k}.txt"
    if f.exists():
        SRC["run_" + k] = f.read_text()
    else:
        MISSING.add("run_" + k)


def cut(where, *lines):
    """A panel: each line, without its indent and without a "..." at either end, is in one of the sources `where`."""
    keys = where.split()
    if any(k in MISSING for k in keys):
        return list(lines)            # the raw run is gone from this computer: the lines were checked when it was there
    for l in lines:
        core = l.strip()
        core = core[3:].strip() if core.startswith("...") else core
        core = core[:-3].strip() if core.endswith("...") else core
        if core and not any(core in SRC.get(k, "") for k in keys):
            raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


BASE = ["book", "note", "ben", "nina", "anna", "till"]
B1 = {"book": {"rows": 6, "fresh": False}}

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: a magnifying glass for the program that checks the cache against the database (Polaris)
things["lens"] = {"kind": "Lens", "at": [-9, -9], "phone": None, "name": "Checker"}

SEQ_STALE = seq(["Ben", "Notebook", "Anna", "Note"], [
    {"from": "Ben", "to": "Note", "label": "GET: miss"},
    {"from": "Ben", "to": "Notebook", "label": "SELECT"},
    {"from": "Notebook", "to": "Ben", "label": "Fietsen, v1", "kind": "reply"},
    {"from": "Anna", "to": "Notebook", "label": "UPDATE v2, COMMIT"},
    {"from": "Anna", "to": "Note", "label": "DEL: 0 keys"},
    {"from": "Ben", "to": "Note", "label": "SET Fietsen EX 3600"},
    {"from": "Note", "to": "Ben", "label": "OK", "kind": "reply"},
], label="The stale set: Ben reads version 1, Anna commits and deletes, then Ben fills the old name")

SEQ_CDC = seq(["Anna", "Notebook", "Nina", "Note"], [
    {"from": "Anna", "to": "Notebook", "label": "UPDATE v2, COMMIT"},
    {"from": "Anna", "to": "Anna", "label": "crash: no DEL"},
    {"from": "Notebook", "to": "Notebook", "label": "log record of v2"},
    {"from": "Nina", "to": "Notebook", "label": "read the log"},
    {"from": "Notebook", "to": "Nina", "label": "m-17 changed", "kind": "reply"},
    {"from": "Nina", "to": "Note", "label": "DEL merchant:{m-17}"},
], label="Change data capture: the commit stays after the crash, and the log reader sends the delete")

STORY = {
    "slug": "cache-07", "lesson": "cache-07", "section": 0,
    "title": "One note by the till, honest again: invalidation, leases and versions",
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
        # ================= part 1: delete, do not update
        {"part": 0, "title": "A note by the till saves a trip",
         "chips": ["Cache-aside: `GET`, on a miss read the row", "`SET ... EX 3600`", "Two copies of one name"],
         "show": BASE, "set": dict(B1, note=N({"text": "Fietsen"})),
         "links": {N_B: "hide", N_N: "hide", A_N: "hide"},
         "code": {"title": "StaleSetDemo.java", "lines": cut("box2",
             "String hit = redis.get(KEY);",
             "if (hit != null) return hit;",
             "Row row = table.get(\"m-17\");",
             "redis.set(KEY, row.name(),",
             "  SetParams.setParams().ex(3_600));",
             "return row.name();")},
         "beats": [
             {"say": "It is a busy morning at your coffee shop. A notebook by the back wall holds the details of each partner shop.",
              "mark": ["book"], "notes": [["top", "notebook: the database", "sand"]]},
             {"say": "A sticky note by the till holds the name of shop `m-17`. So the till does not open the notebook.",
              "voice": "A sticky note by the till holds the name of shop M seventeen. So the till does not open the notebook.",
              "mark": ["note"], "move": [[T_N, "back", 0, "back"]], "notes": [["top", "note: the cache entry", "sand"]]},
             {"say": "In the code, the notebook is the database. The note is a copy in Redis under the key `merchant:{m-17}`.",
              "voice": "In the code, the notebook is the database. The note is a copy in Redis under the key merchant M seventeen.",
              "mark": ["note"], "line": [0, 1]},
             {"say": "When no note is there, Ben reads the line in the notebook. Then he puts up a note that lives for one hour.",
              "mark": ["ben"], "line": [2, 3, 4], "move": [[B_B, "back", 0, "back"], [B_N, "write", 1500]],
              "notes": [["left", "a miss: read, then SET", "plain"]]},
             {"say": "If the note and the notebook disagree, nobody sees an error. For a shop on a fraud list, the till then accepts payments that it must refuse.",
              "mark": ["till"], "notes": [["top", "two copies of one name", "danger"]]},
         ]},
        {"part": 0, "title": "Two new notes arrive in the wrong order",
         "chips": ["A `SET` of the new name after each save", "Redis keeps the last `SET` that arrives",
                   "The old name stays, with no error"],
         "show": BASE, "set": dict(B1, note=N({"text": "Fietsen"})),
         "links": {B_B: "hide", B_N: "hide", N_B: "hide"},
         "code": {"title": "at the redis-cli prompt", "lines": cut("box1",
             "SET merchant:{m-17} \"Velo Utrecht\"",
             "SET merchant:{m-17} \"Fietsen Utrecht\"",
             "GET merchant:{m-17}",
             "OK",
             "OK",
             "\"Fietsen Utrecht\"")},
         "beats": [
             {"say": "The owner renames the shop. Anna writes `Fietsen Utrecht`, version 1, in the notebook.",
              "voice": "The owner renames the shop. Anna writes Fietsen Utrecht, version one, in the notebook.",
              "mark": ["anna"], "notes": [["left", "Anna: Fietsen, v1", "plain"]]},
             {"say": "1 ms later, Nina writes `Velo Utrecht`, version 2. The notebook keeps the name of Nina.",
              "voice": "One millisecond later, Nina writes Velo Utrecht, version two. The notebook keeps the name of Nina.",
              "mark": ["nina"], "set": {"book": {"rows": 8, "fresh": True}}, "notes": [["right", "Nina: Velo, v2", "plain"]]},
             {"say": "Each of them now puts up a new note. In the code, that is a `SET` after each save.",
              "voice": "Each of them now puts up a new note. In the code, that is a set command after each save.",
              "mark": ["note"], "line": [0], "set": {"note": N({"text": "Velo"})}, "move": [[N_N, "write", 0]]},
             {"say": "But Anna stalls, so her note arrives last. Make a guess: which name does the till read?",
              "mark": ["anna"], "line": [1], "set": {"note": N({"text": "Fietsen", "bad": True})},
              "move": [[A_N, "write", 0]]},
             {"say": "On the test Mac, the last `GET` returned `Fietsen Utrecht`, the name that the notebook replaced.",
              "voice": "On the test Mac, the last get returned Fietsen Utrecht, the name that the notebook replaced.",
              "mark": ["note"], "line": [2, 5], "notes": [["top", "note: Fietsen; notebook: Velo", "danger"]]},
         ]},
        {"part": 0, "title": "Two deletes in any order leave one empty place",
         "chips": ["`DEL` after each save", "A delete carries no value", "Two gaps stay open"],
         "show": BASE, "set": {"book": {"rows": 8, "fresh": True}, "note": N({"text": "Fietsen", "bad": True})},
         "links": {B_B: "hide", B_N: "hide", N_B: "hide"},
         "code": {"title": "at the redis-cli prompt", "lines": cut("box1",
             "DEL merchant:{m-17}",
             "DEL merchant:{m-17}",
             "GET merchant:{m-17}",
             "(integer) 1",
             "(integer) 0",
             "(nil)")},
         "beats": [
             {"say": "Redis sees the order in which commands arrive. It does not see the order of the commits.",
              "mark": ["note"]},
             {"say": "This is a dual write: one change, written separately to two systems, with nothing that keeps them in step.",
              "mark": ["book", "note"], "notes": [["top", "a dual write", "sand"]]},
             {"say": "So Anna and Nina only take the note down. In the code, that is `DEL`, and a delete carries no value.",
              "voice": "So Anna and Nina only take the note down. In the code, that is the del command, and a delete carries no value.",
              "mark": ["note"], "line": [0, 1], "set": {"note": N({"empty": True})},
              "move": [[A_N, "kill", 0], [N_N, "kill", 300]]},
             {"say": "The first delete removed one key, and the second removed zero. In any order, the place stays empty.",
              "mark": ["note"], "line": [3, 4, 5], "notes": [["top", "two DELs: one empty place", "mint"]]},
             {"say": "The next reader loads the line that the notebook committed last. A paper by Facebook gives the reason: deletes are idempotent.",
              "mark": ["book"], "notes": [["top", "deletes are idempotent", "mint"]]},
         ]},
        # ================= part 2: the stale set
        {"part": 1, "title": "A late copy puts the old name back",
         "chips": ["A fill after a miss: `SET ... EX 3600`", "The read before the commit, the fill after the `DEL`",
                   "The old name stays for one hour"],
         "show": BASE, "set": dict(B1, note=N({"empty": True})),
         "links": {N_B: "hide", N_N: "hide"},
         "beats": [
             {"say": "Now replay the rename with one writer, Anna. The note is empty, so Ben copies the old name from the notebook.",
              "mark": ["ben"], "move": [[B_B, "back", 0, "back"]],
              "notes": [["left", "Ben reads Fietsen, v1", "plain"]]},
             {"say": "Then his phone rings, and he stops before he puts up his note.",
              "mark": ["ben"], "notes": [["left", "Ben stops before his note", "plain"]]},
             {"say": "Anna writes `Velo Utrecht` and takes down the note. The place is already empty, so her delete removes nothing.",
              "voice": "Anna writes Velo Utrecht and takes down the note. The place is already empty, so her delete removes nothing.",
              "mark": ["anna"], "set": {"book": {"rows": 7, "fresh": True}}, "move": [[A_N, "kill", 0]],
              "notes": [["right", "DEL: 0 keys deleted", "plain"]]},
             {"say": "Ben hangs up and puts up his old note. Its time to live, or TTL, is one hour.",
              "voice": "Ben hangs up and puts up his old note. Its time to live, or T T L, is one hour.",
              "mark": ["note"], "add": ["glass"], "set": {"note": N({"text": "Fietsen", "bad": True})},
              "move": [[B_N, "write", 0]], "notes": [["top", "stale for 3600 s", "danger"]]},
             {"say": "In the code, a copy stored after a miss is a fill. No later save takes it down, and this race is a stale set.",
              "mark": ["note"], "move": [[T_N, "back", 0, "back"]], "notes": [["top", "a stale set", "sand"]]},
         ]},
        {"part": 1, "title": "The read comes first, the fill comes last",
         "chips": ["Read, commit, delete, fill", "The delete finds an empty key", "The fill outlives the save"],
         "flat": {"svg": SEQ_STALE},
         "beats": [
             {"say": "Here is the order, from top to bottom. Ben misses on the note and reads version 1 from the notebook.",
              "voice": "Here is the order, from top to bottom. Ben misses on the note and reads version one from the notebook.",
              "n": 3, "hi": ["m0", "m1", "m2"]},
             {"say": "Anna commits version 2. Her delete finds an empty key, so it removes zero keys.",
              "voice": "Anna commits version two. Her delete finds an empty key, so it removes zero keys.",
              "n": 5, "hi": ["m3", "m4"]},
             {"say": "Then the fill of Ben arrives with version 1. Redis says OK.",
              "voice": "Then the fill of Ben arrives with version one. Redis says O K.",
              "n": 7, "hi": ["m5", "m6"]},
             {"say": "Two things must both occur. The read of Ben comes before the commit, and his fill comes after the delete.",
              "n": 7, "hi": ["m1", "m5"]},
             {"say": "A garbage-collection pause, or a wait for a database connection, stretches that gap.",
              "n": 7, "hi": ["p:Ben"]},
         ]},
        {"part": 1, "title": "Rare for one request, frequent across millions",
         "chips": ["Two latches fix the order", "Race 1: `DEL: 0 keys deleted`", "A fraud flag wrong for one hour"],
         "show": BASE + ["glass"], "set": {"book": {"rows": 7, "fresh": True}, "note": N({"text": "Fietsen", "bad": True})},
         "links": {N_B: "hide", N_N: "hide"},
         "code": {"title": "Output of StaleSetDemo", "lines": cut("box2 run_demo",
             "1. cache-aside, DEL after the commit",
             "A  GET: miss. SELECT: Fietsen Utrecht (v1)",
             "W  UPDATE: Velo Utrecht (v2). COMMIT",
             "W  DEL: 0 keys deleted",
             "A  SET Fietsen Utrecht EX 3600: OK",
             "B  reads: Fietsen Utrecht  (STALE: ...")},
         "beats": [
             {"say": "So the race is rare for one request, and frequent across many millions.",
              "mark": ["note"]},
             {"say": "Meta describes a fill of 42 that arrived after the value became 43. The cache then kept 42, with no end.",
              "voice": "Meta describes a fill of forty-two that arrived after the value became forty-three. The cache then kept forty-two, with no end.",
              "mark": ["note"], "notes": [["top", "42 kept, 43 lost", "danger"]]},
             {"say": "Its cache TAO serves more than one quadrillion queries a day. So a rare race occurs there many times a day.",
              "voice": "Its cache, T A O, serves more than one quadrillion queries a day. So a rare race occurs there many times a day.",
              "mark": ["till"]},
             {"say": "The lab does not wait for a lucky pause. Two latches hold reader A, the Ben of the lab, between the read and the fill.",
              "mark": ["ben"], "line": [1, 2]},
             {"say": "Race 1 printed zero keys deleted, and reader B read the old name, with three thousand six hundred seconds left.",
              "voice": "Race one printed zero keys deleted, and reader B read the old name, with three thousand six hundred seconds left.",
              "mark": ["glass"], "line": [3, 4, 5], "notes": [["top", "stale for 3600 s", "danger"]]},
         ]},
        # ================= part 3: the lease
        {"part": 2, "title": "The delete rubs out the initials of Ben",
         "chips": ["`SET lease:{m-17} <token> NX PX 10000`", "The `DEL` removes the value and the lease",
                   "A crashed reader holds the lease 10 s"],
         "show": BASE, "set": dict(B1, note=N({"empty": True})),
         "links": {N_B: "hide", N_N: "hide"},
         "code": {"title": "at the redis-cli prompt", "lines": cut("box3",
             "SET lease:{m-17} t-A NX PX 10000",
             "SET lease:{m-17} t-B NX PX 10000",
             "DEL merchant:{m-17} lease:{m-17}",
             "OK",
             "(nil)",
             "(integer) 1")},
         "beats": [
             {"say": "Can a note go up only next to the initials of Ben? Now, on a miss, Ben first writes his initials on the empty place.",
              "mark": ["note"], "set": {"note": N({"empty": True, "initials": "B"})}, "move": [[B_N, "mine", 0]],
              "notes": [["top", "initials: the lease", "sand"]]},
             {"say": "In the code, the initials are a lease: a token that the reader must show to fill.",
              "mark": ["note"], "line": [0, 3]},
             {"say": "`NX` stores the token only if no lease exists, so a second reader gets nothing. `PX 10000` frees a lost lease after 10 seconds.",
              "voice": "N X stores the token only if no lease exists, so a second reader gets nothing. P X ten thousand frees a lost lease after ten seconds.",
              "mark": ["note"], "line": [1, 4]},
             {"say": "Then Ben reads the notebook, and his phone rings again.",
              "mark": ["ben"], "move": [[B_B, "back", 0, "back"]], "notes": [["left", "Ben reads v1", "plain"]]},
             {"say": "Anna writes `Velo Utrecht` and takes down the value and the lease in one command. Her delete rubs out his initials.",
              "voice": "Anna writes Velo Utrecht and takes down the value and the lease in one command. Her delete rubs out his initials.",
              "mark": ["anna"], "line": [2, 5], "set": {"book": {"rows": 7, "fresh": True}, "note": N({"empty": True})},
              "move": [[A_N, "kill", 0]], "notes": [["right", "1 key deleted: the lease", "plain"]]},
         ]},
        {"part": 2, "title": "One script checks the lease and fills",
         "chips": ["The fill is a Lua script, sent with `EVAL`", "One command on one thread", "A gap lets a delete in"],
         "flat": {"code": {"title": "LeasedMerchantCache.java", "lines": cut("lease",
             "String took = redis.set(leaseKey(id), token,",
             "    SetParams.setParams().nx().px(lease.toMillis()));",
             "if (took != null) {",
             "    MerchantTable.Row row = table.read(id);",
             "    redis.eval(FILL, List.of(valueKey(id), leaseKey(id)),",
             "        List.of(token, row.getName(), ...",
             "",
             "if redis.call('GET', KEYS[2]) ~= ARGV[1] then return 0 end",
             "redis.call('SET', KEYS[1], ARGV[2], 'EX', ARGV[3])",
             "redis.call('DEL', KEYS[2])",
             "return 1",
             "",
             "redis.del(valueKey(id), leaseKey(id));")}},
         "beats": [
             {"say": "When Ben comes back, he checks his initials and then puts up the note. Those two moves must have no gap.",
              "line": [0, 1, 2]},
             {"say": "If a delete lands between the check and the set, the old name goes up again.",
              "line": [3, 4, 5]},
             {"say": "So the fill is a Lua script, sent with the eval command. Redis runs each command on one thread.",
              "line": [4, 5]},
             {"say": "It runs a full script as one command. The first line returns zero when the lease does not hold the token of the reader.",
              "line": [7]},
             {"say": "Else the script sets the value with its time to live, and gives the lease back.",
              "line": [8, 9, 10]},
             {"say": "After the commit, the writer deletes the value and the lease in one command.",
              "line": [12]},
         ]},
        {"part": 2, "title": "The late fill is refused, and stampedes stop",
         "chips": ["Race 2: `refused, the lease is gone`", "One lease for each key", "17,000 to 1,300 queries a second"],
         "show": BASE, "set": {"book": {"rows": 7, "fresh": True}, "note": N({"empty": True})},
         "links": {N_B: "hide", N_N: "hide"},
         "code": {"title": "Output of StaleSetDemo", "lines": cut("run_demo",
             "2. a lease that the DEL revokes",
             "W  DEL value and lease: 1 keys deleted",
             "A  fill with lease t-A: refused, ...",
             "B  GET: miss. SET lease t-B NX PX ...",
             "B  fill with lease t-B: stored",
             "B  reads: Velo Utrecht  (fresh)")},
         "beats": [
             {"say": "Ben comes back to no initials, so his old note stays down.",
              "mark": ["ben"], "line": [1, 2], "notes": [["left", "refused, the lease is gone", "mint"]]},
             {"say": "The next reader takes a new lease, reads version 2, and puts up `Velo Utrecht`.",
              "voice": "The next reader takes a new lease, reads version two, and puts up Velo Utrecht.",
              "mark": ["note"], "line": [3, 4, 5], "set": {"note": N({"text": "Velo", "fresh": True})},
              "move": [[T_N, "write", 0]], "notes": [["top", "B reads Velo Utrecht", "mint"]]},
             {"say": "A lease also stops a stampede. One reader for each key holds the lease, and the others wait some milliseconds for its value.",
              "mark": ["note"]},
             {"say": "In the paper by Facebook, memcache gives one token for each key every ten seconds.",
              "mark": ["note"]},
             {"say": "The peak rate of the database fell from 17,000 to 1,300 queries a second. That number is from the paper, not from a run.",
              "voice": "The peak rate of the database fell from seventeen thousand to one thousand three hundred queries a second. That number is from the paper, not from a run.",
              "mark": ["book"], "notes": [["top", "17,000 to 1,300 a second", "plain"]]},
         ]},
        # ================= part 4: versions and the tombstone
        {"part": 3, "title": "Each note carries the version of its line",
         "chips": ["A hash `{ver, name}`", "A write wins only if nothing newer is there", "Some writes start with no miss"],
         "show": BASE, "set": {"book": {"rows": 7, "fresh": False}, "note": N({"text": "Velo", "ver": "v2"})},
         "links": {B_B: "hide", B_N: "hide", N_B: "hide"},
         "code": {"title": "StaleSetDemo.kt", "lines": cut("box2",
             "redis.hget(KEY, \"name\")?.let { return it }",
             "val row = table.getValue(\"m-17\")",
             "beforeFill()",
             "val ok = redis.eval(FILL_IF_NEWER,",
             "  listOf(KEY), listOf(...",
             "if (ok == 1L) \"stored\" else ...")},
         "beats": [
             {"say": "A lease protects fills that start with a miss. But some writes into the cache start with no miss.",
              "mark": ["note"]},
             {"say": "Examples are a writer that puts up the new value, or a program that copies each change from the log.",
              "mark": ["nina"]},
             {"say": "So each note now carries the version of its line: `Velo Utrecht`, version 2.",
              "voice": "So each note now carries the version of its line: Velo Utrecht, version two.",
              "mark": ["note"], "line": [0], "notes": [["top", "the note holds the version", "sand"]]},
             {"say": "In the code, the copy is a Redis hash with a version and a name. A script writes only if the cache holds nothing newer.",
              "mark": ["note"], "line": [3, 4, 5]},
             {"say": "Now the late note of Anna, version 1, arrives. The script refuses it, so a set after each save is safe again.",
              "voice": "Now the late note of Anna, version one, arrives. The script refuses it, so a set after each save is safe again.",
              "mark": ["anna"], "move": [[A_N, "write", 0]], "notes": [["left", "v1 refused: v2 is there", "mint"]]},
             {"say": "Uber does this in front of its database Docstore, with more than forty million requests a second.",
              "mark": ["book"], "notes": [["top", "Uber CacheFront: 40M a second", "plain"]]},
         ]},
        {"part": 3, "title": "A plain delete leaves nothing to compare",
         "chips": ["Race 3: `DEL`, then the old fill", "An eviction opens the same hole", "The old name is back"],
         "show": BASE, "set": {"book": {"rows": 7, "fresh": True}, "note": N({"text": "Velo", "ver": "v2"})},
         "links": {N_B: "hide", N_N: "hide"},
         "code": {"title": "Output of StaleSetDemo", "lines": cut("run_demo",
             "3. a version check, DEL after the commit",
             "W  DEL: 0 keys deleted",
             "A  fill v1 if newer: stored",
             "B  reads: Fietsen Utrecht  (STALE: ...",
             "4. a version check, a tombstone after...",
             "W  tombstone: ver 2, no name, for 10 s",
             "A  fill v1 if newer: refused, ...",
             "B  reads: Velo Utrecht  (fresh)")},
         "beats": [
             {"say": "The check has a hole. It refuses an old fill only while the cache still holds the newer version.",
              "mark": ["note"]},
             {"say": "Ben reads version 1 and stops. Anna commits and takes the note down, so nothing is left to compare.",
              "voice": "Ben reads version one and stops. Anna commits and takes the note down, so nothing is left to compare.",
              "mark": ["anna"], "line": [0, 1], "set": {"note": N({"empty": True})},
              "move": [[B_B, "back", 0, "back"], [A_N, "kill", 1300]]},
             {"say": "The old note of Ben goes up again. Race 3 printed stored, and reader B read the old name.",
              "voice": "The old note of Ben goes up again. Race three printed stored, and reader B read the old name.",
              "mark": ["note"], "line": [2, 3], "set": {"note": N({"text": "Fietsen", "ver": "v1", "bad": True})},
              "move": [[B_N, "write", 0]], "notes": [["left", "fill v1 if newer: stored", "danger"]]},
             {"say": "So Anna puts up a blank note with only version 2, for ten seconds. That is longer than the slowest fill.",
              "voice": "So Anna puts up a blank note with only version two, for ten seconds. That is longer than the slowest fill.",
              "mark": ["note"], "line": [4, 5], "set": {"note": N({"tomb": True, "ver": "v2"})},
              "move": [[A_N, "write", 0]]},
             {"say": "In the code, the blank note is a tombstone. In race 4, the old fill was refused, and reader B stored version 2.",
              "voice": "In the code, the blank note is a tombstone. In race four, the old fill was refused, and reader B stored version two.",
              "mark": ["note"], "line": [6, 7], "move": [[B_N, "write", 0]],
              "notes": [["left", "refused: the cache has v2", "mint"]]},
         ]},
        {"part": 3, "title": "Two short scripts compare versions before each write",
         "chips": ["`FILL_IF_NEWER` and `TOMBSTONE`", "A tombstone has no name: a miss", "Each write goes through the check"],
         "flat": {"code": {"title": "StaleSetDemo.java", "lines": cut("box2",
             "static final String FILL_IF_NEWER = \"\"\"",
             "local seen = tonumber(redis.call('HGET', KEYS[1], 'ver'))",
             "if seen and seen > tonumber(ARGV[1]) then return 0 end",
             "redis.call('HSET', KEYS[1], 'ver', ARGV[1], 'name', ARGV[2])",
             "redis.call('EXPIRE', KEYS[1], 3600)",
             "",
             "static final String TOMBSTONE = \"\"\"",
             "local seen = tonumber(redis.call('HGET', KEYS[1], 'ver'))",
             "if seen and seen > tonumber(ARGV[1]) then return 0 end",
             "redis.call('DEL', KEYS[1])",
             "redis.call('HSET', KEYS[1], 'ver', ARGV[1])",
             "redis.call('PEXPIRE', KEYS[1], ARGV[2])")}},
         "beats": [
             {"say": "Here are the two scripts. The fill reads the version that the cache has seen.",
              "line": [0, 1]},
             {"say": "If that version is newer than the version of the fill, the script returns zero and writes nothing.",
              "line": [2]},
             {"say": "Else it writes the version and the name, with a time to live of one hour.",
              "line": [3, 4]},
             {"say": "The tombstone makes the same check. Then it replaces the entry with the version only, for a short time.",
              "line": [6, 7, 8, 9, 10, 11]},
             {"say": "A reader treats a tombstone as a miss, because it has no name. But what if the writer dies before its delete?",
              "line": [10]},
         ]},
        # ================= part 5: a crash before the delete, CDC, the TTL
        {"part": 4, "title": "Anna falls ill between the notebook and the note",
         "chips": ["`COMMIT`, then a crash, then no `DEL`", "One change reached one system", "Stale until the TTL ends"],
         "show": BASE + ["glass"], "set": {"book": {"rows": 7, "fresh": True}, "note": N({"text": "Fietsen", "bad": True})},
         "links": {B_B: "hide", B_N: "hide", N_B: "hide", N_N: "hide"},
         "beats": [
             {"say": "Anna writes the new name in the notebook. Then she falls ill before she takes the note down.",
              "mark": ["anna"], "dim": ["anna"], "notes": [["top", "COMMIT, crash, no DEL", "danger"]]},
             {"say": "In the code, a server dies between commit and delete. The kernel kills it for its memory, or a deploy restarts it.",
              "mark": ["anna"], "dim": ["anna"]},
             {"say": "The commit stays, and the delete never runs. The old note lives until its time to live ends.",
              "mark": ["glass"], "dim": ["anna"], "notes": [["top", "one change, one system", "danger"]]},
             {"say": "A second delete some milliseconds later only makes the gap smaller. Who else knows about each change?",
              "mark": ["book"], "dim": ["anna"]},
         ]},
        {"part": 4, "title": "The log of the notebook sends each delete",
         "chips": ["CDC reads the write-ahead log or the binlog", "A crash of the writer does not matter",
                   "Its deletes still race with fills"],
         "flat": {"svg": SEQ_CDC},
         "beats": [
             {"say": "The database already writes each committed change, in commit order, to its own log.",
              "n": 3, "hi": ["m0", "m1", "m2"]},
             {"say": "PostgreSQL calls it the write-ahead log, and MySQL calls it the binlog.",
              "voice": "Postgres calls it the write-ahead log, and My S Q L calls it the bin log.",
              "n": 3, "hi": ["m2"]},
             {"say": "So Nina reads each new line of the notebook and takes down the note of that shop. A crash of Anna does not matter.",
              "n": 6, "hi": ["m3", "m4", "m5"]},
             {"say": "In the code, Nina is change data capture, or CDC. It reads the log and sends a delete for each change.",
              "voice": "In the code, Nina is change data capture, or C D C. It reads the log and sends a delete for each change.",
              "n": 6, "hi": ["p:Nina"]},
             {"say": "At Facebook, a program called mcsqueal does this. Only 4% of its deletes found data, so a spare delete costs little.",
              "voice": "At Facebook, a program called M C squeal does this. Only four percent of its deletes found data, so a spare delete costs little.",
              "n": 6, "hi": ["m5"]},
             {"say": "At Uber, a program called Flux reads the binlog, and the cache was 99.99% consistent.",
              "voice": "At Uber, a program called Flux reads the bin log, and the cache was ninety-nine point nine nine percent consistent.",
              "n": 6, "hi": ["m3", "m5"]},
             {"say": "But CDC deletes also arrive after the commit, and late fills still land between them. So each write keeps the version check.",
              "voice": "But C D C deletes also arrive after the commit, and late fills still land between them. So each write keeps the version check.",
              "n": 6, "hi": ["m5"]},
         ]},
        {"part": 4, "title": "Measure the errors, and keep a TTL",
         "chips": ["Polaris checks the cache like a client", "A TTL limits how long a wrong copy lives",
                   "Rare and short, not impossible"],
         "callout": ["warn", "Rule", "Keep a TTL, and read the database for an answer that must be right."],
         "show": BASE + ["glass"], "set": {"book": {"rows": 7, "fresh": True}, "note": N({"text": "Velo", "ver": "v2"})},
         "links": {B_B: "hide", B_N: "hide", N_B: "hide", N_N: "hide"},
         "code": {"title": "LeasedMerchantCache.java", "lines": cut("lease",
             "/** How long a filled value lives:",
             "    the backstop, not the fix. */",
             "public static final long TTL_SECONDS ...",
             "    ... = 3_600;")},
         "beats": [
             {"say": "Now measure how often the note is wrong. Meta has a program called Polaris that acts as a client.",
              "mark": ["lens"], "add": ["lens"], "notes": [["top", "Polaris: a checker", "plain"]]},
             {"say": "It finds a cache that disagrees with the database, and checks it again after one, five or ten minutes.",
              "mark": ["lens"], "move": [[T_N, "back", 0, "back"]]},
             {"say": "With the bugs that it found, the share of cache writes that agree went from six nines to ten nines.",
              "mark": ["lens"], "notes": [["top", "six nines to ten nines", "mint"]]},
             {"say": "The TTL fixes none of these races, but it limits how long a wrong copy lives. Uber uses five minutes by default.",
              "voice": "The time to live fixes none of these races, but it limits how long a wrong copy lives. Uber uses five minutes by default.",
              "mark": ["glass"], "line": [0, 1, 2], "notes": [["top", "the backstop, not the fix", "plain"]]},
             {"say": "Leases, versions and CDC make a wrong copy rare and short. For the flag that suspends a shop, the payment check reads the database.",
              "voice": "Leases, versions and C D C make a wrong copy rare and short. For the flag that suspends a shop, the payment check reads the database.",
              "mark": ["book"], "notes": [["top", "money checks read the database", "mint"]]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker, redis-cli and Gradle", "11 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("box1 box2 task text run_stubTest run_solutionTest",
             "cd labs",
             "docker compose -f env/redis.yml up -d --wait",
             "docker compose -f env/redis.yml exec redis redis-cli",
             "./gradlew :redis:test --tests 'sfz.cache.l07.*'",
             "11 tests completed, 11 failed",
             "redis/src/main/kotlin/sfz/cache/l07/StaleSetRace.kt",
             "redis/src/main/java/sfz/cache/l07/LeasedMerchantCache.java",
             "./gradlew :redis:solutionTest --tests 'sfz.cache.l07.*'",
             "... the same timeline against the lease cache ends ...",
             "BUILD SUCCESSFUL in 3s",
             "./gradlew :redis:demo -Pmain=sfz.cache.l07.demo.StaleSetDemo")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start Redis with Docker, and open its prompt for the boxes.",
              "voice": "Now do it on your own computer. From the labs folder, start Redis with Docker, and open its prompt for the boxes.",
              "line": [0, 1, 2]},
             {"say": "Run the lab tests with Gradle. On the test Mac, all 11 tests failed at first.",
              "voice": "Run the lab tests with Gradle. On the test Mac, all eleven tests failed at first.",
              "line": [3, 4]},
             {"say": "Write the race in `StaleSetRace.kt`, with two latches. Then write the fill script, the delete and the get of the lease cache.",
              "voice": "Write the race in stale set race dot K T, with two latches. Then write the fill script, the delete and the get of the lease cache.",
              "line": [5, 6]},
             {"say": "With the reference answer, all 11 tests passed in 3 seconds.",
              "voice": "With the reference answer, all eleven tests passed in three seconds.",
              "line": [7, 8, 9]},
             {"say": "Last, run the demo, and write stale or fresh for each of its four races before you read the end.",
              "line": [10]},
         ]},
        {"part": 4, "title": "Back at the till, the note agrees",
         "chips": ["`DEL` after a save, never `SET`", "A lease or a version, with a TTL", "Who deletes after a crash?"],
         "show": BASE + ["glass"], "set": {"book": {"rows": 7, "fresh": True}, "note": N({"text": "Velo", "ver": "v2", "fresh": True})},
         "links": {B_B: "hide", A_N: "hide"},
         "code": {"title": "LeasedMerchantCache.java", "lines": cut("lease",
             "public void afterWrite(String id) {",
             "    redis.del(valueKey(id), leaseKey(id));",
             "}")},
         "beats": [
             {"say": "The next morning, Nina reads the new line and takes the note down. Ben puts up `Velo Utrecht`, and the note agrees with the notebook.",
              "voice": "The next morning, Nina reads the new line and takes the note down. Ben puts up Velo Utrecht, and the note agrees with the notebook.",
              "mark": ["note"], "move": [[N_B, "back", 0, "back"], [N_N, "kill", 1200], [B_N, "write", 2400]],
              "notes": [["top", "the note agrees", "mint"]]},
             {"say": "A note goes up only with a lease or a newer version, and each note has a time to live.",
              "mark": ["note"], "line": [1]},
             {"say": "In your code, look for a set of a cached value after a save, and change it to a delete.",
              "mark": ["note"], "line": [0, 1, 2], "notes": [["top", "a SET after a save?", "sand"]]},
             {"say": "Then ask who deletes the copy after a crash that follows the commit. If nobody does, the time to live is your only fix.",
              "mark": ["glass"], "notes": [["top", "who deletes after a crash?", "sand"]]},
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
            if re.search(r"[^\x00-\x7f]", t):
                bad.append(f"step {s + 1} beat {b + 1}: a letter that is not plain ASCII")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in {"morning", "nothing", "thing", "string"}:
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
    if MISSING:
        print("note: no raw run on this computer for", ", ".join(sorted(MISSING)), "(those panels were not checked)")
    out = ROOT / "content/story/cache-07.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
