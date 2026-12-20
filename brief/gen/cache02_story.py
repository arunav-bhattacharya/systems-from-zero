#!/usr/bin/env python3
"""The story video of cache-02, "Inside an in-memory store: how Redis executes commands": writes
content/story/cache-02.json (rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/cache02_stage.py):
the same post office with one clerk, Rosa, the same two pods at their windows, the same cubbies and the same tally,
and it plays alone.

The plan:
- The place: the post office of your payments service, with one clerk for all windows (Redis). The pods of the service bring their questions to the windows: was this payment already charged?
- The people: Rosa, the one clerk (the main thread), and pod A and pod B, two copies of the service, at their windows.
- The stake: a retry reaches pod B, and pod B must know at once what pod A did. One slow job makes each window wait, and the nightly count of payments comes out wrong: 1,644 of 8,000.
- Steps 1 to 4 (part 1): the retry and one shared map; a disk database in RAM spends its work on bookkeeping (Shore: 640 then about 12,700 a second); typed values and commands that run on the server (the first try box); the round trip of 229 to 250 microseconds against 0.26 to 0.29 microseconds of work, epoll in INFO server.
- Steps 5 to 9 (part 2): a clerk for each window needs locks (41 and 41 both become 42); Rosa asks the kernel which windows have paper (epoll_wait), and the event loop of the lab; a sequence diagram of one pass; each command is atomic, and a script of 3 seconds made a GET wait 2.78 seconds; after 5 seconds BUSY, SCRIPT KILL, and the commands whose cost grows with a key.
- Steps 10 to 12 (part 3): six threads and only one runs commands; UNLINK and the lazy-free helper against DEL; I/O threads (off by default, fixed at the start) move paper and never run a job.
- Steps 13 and 14 (part 4): RESP gives each length first (the bytes of RespDemo); the first byte of a reply gives its type, and HELLO 3 turns *4 into %2.
- Steps 15 and 16 (part 5): Jedis lends one of 8 pooled connections, Lettuce shares one; CLIENT LIST shows resp=3; GET, add one, SET from 8 threads kept 1,644 of 8,000, and INCR kept 8000.
- Steps 17 and 18: how to do it on your computer; the return.
- The first fix that fails: more hands. A clerk for each window needs a lock for each parcel, and helpers (I/O threads) never make one job faster. Then "each command is atomic" read as "my code is atomic": GET, add one, SET loses counts.
- The turn: one clerk runs whole jobs and needs no lock; each form gives each length first; one job does the read, the add and the write (INCR).
- The real thing: the redis-cli boxes, the EVAL script and its BUSY error, the thread list from /proc, EventLoop.runUntilIdle of the lab, the bytes of RespDemo, the output of ClientsDemo and the race of the worked example, in code panels.
- The cost or the limit: one slow command stops each client; I/O threads cannot run two commands at once; atomic means one command, not three.
- The return: the next night, each run of the count prints 8000. In your code, look for a GET followed by a SET of the same key, and run SLOWLOG GET 10 on your server.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from cache02_stage import STAGE        # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/redis/src"
LESSON = json.loads((ROOT / "content/lessons/cache-02.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    c = t.get("code", {}) or {}
    return c.get("src", "") + "\n" + c.get("run", "") + "\n" + t.get("expect", "")


SRC = {
    "loop": (LAB / "solution/kotlin/sfz/cache/l02/EventLoop.kt").read_text(),
    "probe": (LAB / "solution/java/sfz/cache/l02/SlowScriptProbe.java").read_text(),
    "looptest": (LAB / "test/kotlin/sfz/cache/l02/EventLoopTest.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "worked": json.dumps(LESSON["worked"]).encode().decode("unicode_escape"),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]).replace("`", ""),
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


A, B, H, T = "a", "b", "h", "t"
ALL = ["rosa", "pa", "pb", "trays", "card"]
START = {"card": {"total": "0", "marks": 0}, "helpers": {"people": ["idle", "idle", "idle"]}}
HIDE_H = {H: "hide"}

things = json.loads(json.dumps(STAGE["things"]))
# the hourglass of a slow job stands at the front left, so that it does not hide the tally
things["glass"]["at"] = [2, -10]

SEQ_LOOP = seq(["Pod A", "Pod B", "Rosa", "Kernel"], [
    {"from": "Rosa", "to": "Kernel", "label": "epoll_wait: sleep"},
    {"from": "Pod A", "to": "Rosa", "label": "INCR auths:today"},
    {"from": "Pod B", "to": "Rosa", "label": "GET payment:42"},
    {"from": "Kernel", "to": "Rosa", "label": "A and B ready", "kind": "reply"},
    {"from": "Rosa", "to": "Rosa", "label": "run INCR, then GET"},
    {"from": "Rosa", "to": "Pod A", "label": "reply", "kind": "reply"},
    {"from": "Rosa", "to": "Pod B", "label": "reply", "kind": "reply"},
    {"from": "Rosa", "to": "Kernel", "label": "epoll_wait again"},
], label="One pass of the event loop: ask the kernel, run each ready command to its end, send the replies, ask again")

STORY = {
    "slug": "cache-02", "lesson": "cache-02", "section": 0,
    "title": "One clerk for all windows: how Redis runs commands",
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
        # ================= part 1: memory skips the machinery of disks
        {"part": 0, "title": "A retry reaches pod B: was it charged?",
         "chips": ["Several copies of one service", "One shared map on the network", "A HashMap in one pod is invisible"],
         "show": ALL, "set": START, "links": HIDE_H,
         "beats": [
             {"say": "Your payments service runs as several copies, called pods. A card reader gets no answer, and it sends the payment again.",
              "mark": ["pa"], "move": [[A, "req", 0]], "notes": [["top", "a card reader retries", "plain"]]},
             {"say": "The retry reaches pod B. Pod B must know at once if pod A already charged the payment.",
              "mark": ["pb"], "move": [[B, "req", 0]], "notes": [["top", "already charged?", "danger"]]},
             {"say": "A hash map in the memory of pod A is invisible to pod B. So the pods need one shared map in memory, on the network.",
              "mark": ["pa", "pb"]},
             {"say": "That map is a post office with one clerk, Rosa, for all windows. In the code, the post office is Redis.",
              "mark": ["rosa"], "move": [[A, "req", 0], [B, "req", 300], [A, "back", 900, "back"], [B, "back", 1200, "back"]],
              "notes": [["top", "the post office: Redis", "sand"]]},
             {"say": "But a database also keeps hot pages in memory. Why is Redis faster?",
              "mark": ["rosa"]},
         ]},
        {"part": 0, "title": "Bookkeeping, not the disk, slows a database",
         "chips": ["Shore, a disk database, all in RAM", "640 a second, then about 12,700", "Useful work: about 1/60"],
         "show": ALL, "set": START, "links": HIDE_H,
         "beats": [
             {"say": "In 2008, four researchers measured Shore, a database built for disks, with all its data in RAM.",
              "voice": "In two thousand eight, four researchers measured Shore, a database built for disks, with all its data in RAM.",
              "mark": ["trays"], "notes": [["top", "Shore, all data in RAM", "plain"]]},
             {"say": "They counted the CPU instructions of one order. The buffer manager took 34.6%, and locks on records took 16.3%.",
              "voice": "They counted the C P U instructions of one order. The buffer manager took thirty-four point six percent, and locks on records took sixteen point three percent.",
              "mark": ["trays"], "notes": [["left", "buffer manager: 34.6%", "danger"]]},
             {"say": "Latches, short locks on one page, took 14.2%, and the log took 11.9%. The useful work was about 1/60 of the total.",
              "voice": "Latches, short locks on one page, took fourteen point two percent, and the log took eleven point nine percent. The useful work was about one sixtieth of the total.",
              "mark": ["trays"], "notes": [["right", "useful work: about 1/60", "danger"]]},
             {"say": "Shore did about 640 transactions a second. With those parts taken out, one thread did about 12,700, about 20 times faster.",
              "voice": "Shore did about six hundred forty transactions a second. With those parts taken out, one thread did about twelve thousand seven hundred, about twenty times faster.",
              "mark": ["rosa"], "notes": [["top", "640, then about 12,700", "mint"]]},
             {"say": "So Rosa keeps plain structures, such as a hash table whose entries point straight at their values. Reads never come from a disk.",
              "mark": ["trays"], "move": [[T, "back", 0, "back"]], "notes": [["top", "plain structures in memory", "sand"]]},
         ]},
        {"part": 0, "title": "Each key names a value with a type",
         "chips": ["`SET`, `INCR`, `HINCRBY`, `TYPE`", "The server does the math", "`WRONGTYPE` for a wrong command"],
         "show": ALL, "set": START, "links": HIDE_H,
         "code": {"title": "at the redis-cli prompt", "lines": cut("box1",
             "SET payment:42 approved",
             "INCR auths:today",
             "HSET payment:43 status approved amount 1250",
             "HINCRBY payment:43 amount 50",
             "(integer) 1300",
             "TYPE payment:43",
             "hash",
             "(error) WRONGTYPE Operation against a key...")},
         "beats": [
             {"say": "Each cubby has a label, a key such as `payment:42`. The key names a value, and the value has a type.",
              "voice": "Each cubby has a label, a key such as payment forty-two. The key names a value, and the value has a type.",
              "mark": ["trays"], "line": [0], "notes": [["top", "a key names a value", "sand"]]},
             {"say": "The types are string, hash, list, set and sorted set. `INCR auths:today` adds one on the server.",
              "voice": "The types are string, hash, list, set and sorted set. I N C R auths today adds one on the server.",
              "mark": ["card"], "line": [1], "set": {"card": {"total": "1", "marks": 1}}},
             {"say": "`HINCRBY` changes one field of a hash. On the test Mac, the amount went from 1250 to 1300 on the server.",
              "voice": "H incr by changes one field of a hash. On the test Mac, the amount went from one thousand two hundred fifty to one thousand three hundred on the server.",
              "mark": ["trays"], "line": [2, 3, 4], "notes": [["top", "1250 + 50 = 1300", "mint"]]},
             {"say": "Make a guess: what does `GET` print for a hash?",
              "voice": "Make a guess: what does get print for a hash?",
              "mark": ["pa"], "line": [5, 6]},
             {"say": "It fails with a wrong type error. A command that does not fit the type of the value fails.",
              "mark": ["pa"], "line": [7], "notes": [["left", "WRONGTYPE error", "danger"]]},
         ]},
        {"part": 0, "title": "The trip to the window costs most",
         "chips": ["`redis_version:8.10.3`", "Round trip 229 to 250 µs", "Work on the thread: 0.26 to 0.29 µs"],
         "show": ALL, "set": START, "links": HIDE_H,
         "code": {"title": "INFO server, on the test Mac", "lines": cut("box1",
             "INFO server",
             "redis_version:8.10.3",
             "multiplexing_api:epoll")},
         "beats": [
             {"say": "On the test Mac, a `GET` from Java to Redis took 229 to 250 microseconds.",
              "voice": "On the test Mac, a get from Java to Redis took two hundred twenty-nine to two hundred fifty microseconds.",
              "mark": ["pa"], "move": [[A, "req", 0], [A, "back", 900, "back"]], "notes": [["left", "trip: 229 to 250 µs", "danger"]]},
             {"say": "Rosa spent only 0.26 to 0.29 microseconds of her time on it. The trip to the window is the expensive part.",
              "voice": "Rosa spent only zero point two six to zero point two nine microseconds of her time on it. The trip to the window is the expensive part.",
              "mark": ["rosa"], "notes": [["top", "work: about 0.3 µs", "mint"]]},
             {"say": "Redis up to 7.2 used the B S D license. Redis 8 and later come under three other licenses.",
              "voice": "Redis up to seven point two used the B S D license. Redis eight and later come under three other licenses.",
              "mark": ["rosa"]},
             {"say": "The labs pin Redis 8.10.3. `INFO server` shows that Redis watches its connections with epoll, a feature of Linux.",
              "voice": "The labs pin Redis eight point ten point three. Info server shows that Redis watches its connections with E poll, a feature of Linux.",
              "mark": ["rosa"], "line": [0, 1, 2], "notes": [["top", "epoll: a Linux feature", "plain"]]},
             {"say": "But Rosa is one person. How does one clerk serve each window?",
              "mark": ["rosa"]},
         ]},
        # ================= part 2: one thread runs each command to its end
        {"part": 1, "title": "A clerk for each window needs locks",
         "chips": ["A thread for each connection", "10,000 connections: 10,000 threads", "Two INCR both write 42"],
         "show": ALL, "set": dict(START, card={"total": "41", "marks": 3}), "links": HIDE_H,
         "beats": [
             {"say": "The obvious design gives each window its own clerk. In the code, that is a thread for each connection.",
              "mark": ["pa", "pb"], "notes": [["top", "a thread per connection", "plain"]]},
             {"say": "It breaks in two places. Ten thousand connections need ten thousand threads, each with its own memory.",
              "mark": ["rosa"], "notes": [["top", "10,000 threads", "danger"]]},
             {"say": "Worse, two clerks can touch the same key at once. Two `INCR auths:today` both read 41.",
              "voice": "Worse, two clerks can touch the same key at once. Two I N C R commands on auths today both read forty-one.",
              "mark": ["card"], "move": [[A, "req", 0], [B, "req", 0]], "notes": [["left", "both read 41", "plain"]]},
             {"say": "Both write 42, and one count is lost. To stop that, each key needs a lock, and each command pays for it.",
              "voice": "Both write forty-two, and one count is lost. To stop that, each key needs a lock, and each command pays for it.",
              "mark": ["card"], "set": {"card": {"total": "42", "marks": 3}}, "notes": [["left", "both write 42", "danger"]]},
             {"say": "So Redis does what Rosa does. She works alone.",
              "mark": ["rosa"]},
         ]},
        {"part": 1, "title": "Rosa asks which windows have paper",
         "chips": ["The event loop, `epoll_wait`", "Each ready client in turn", "A late command waits a pass"],
         "show": ALL, "set": START, "links": HIDE_H,
         "code": {"title": "EventLoopTest.kt", "lines": cut("looptest",
             "loop.send(\"A\", 0, \"SLOW\", \"10\")",
             "loop.send(\"B\", 0, \"SET\", \"payment:42\", ...",
             "loop.send(\"A\", 3, \"GET\", \"payment:42\")",
             "\"A SLOW 10\",",
             "\"B SET payment:42 approved\",",
             "\"A GET payment:42\",")},
         "beats": [
             {"say": "In the code, Rosa is the main thread, and each window is a connection. She asks the kernel which connections have bytes, and sleeps until one does.",
              "mark": ["rosa"], "notes": [["top", "epoll_wait: who has bytes?", "sand"]]},
             {"say": "For each ready window, she reads the paper and cuts it into complete commands.",
              "mark": ["pa"], "move": [[A, "req", 0], [B, "req", 300]]},
             {"say": "She runs each command to its end, and puts the reply in the out tray of that client. Before she sleeps again, she sends the replies.",
              "mark": ["rosa"], "move": [[A, "back", 0, "back"], [B, "back", 300, "back"]],
              "notes": [["top", "the event loop", "sand"]]},
             {"say": "In the lab test, A sends a slow job and B sends a set at tick zero. A sends a get at tick three.",
              "mark": ["pa"], "line": [0, 1, 2]},
             {"say": "B was already there when the pass began, so B runs before the second command of A.",
              "mark": ["pb"], "line": [3, 4, 5], "notes": [["right", "B before A's GET", "mint"]]},
         ]},
        {"part": 1, "title": "One pass: ask, run each command, reply",
         "chips": ["`runUntilIdle()`", "One snapshot for each pass", "An idle loop must sleep"],
         "flat": {"svg": SEQ_LOOP},
         "code": {"title": "EventLoop.kt", "lines": cut("loop",
             "val arrived = pending.filter {",
             "  it.arrivedAt <= clock }",
             "if (arrived.isEmpty()) {",
             "  clock = pending.minOf { it.arrivedAt }",
             "for (client in clients) {",
             "  for (sent in arrived.filter {",
             "      it.client == client }) {",
             "    val value = execute(sent.args)")},
         "beats": [
             {"say": "Here is one pass, from top to bottom. Rosa calls `epoll_wait`, and she sleeps.",
              "voice": "Here is one pass, from top to bottom. Rosa calls E poll wait, and she sleeps.",
              "n": 1, "hi": ["m0"]},
             {"say": "Pod A sends an increment, and pod B sends a get. The kernel wakes Rosa: A and B are ready.",
              "n": 4, "hi": ["m1", "m2", "m3"], "line": [0, 1]},
             {"say": "In the lab, the loop takes a snapshot of the arrived commands. If none arrived, the clock jumps to the next one.",
              "n": 4, "line": [0, 1, 2, 3]},
             {"say": "Then Rosa runs the increment to its end, and then the get. Nothing else starts while a command runs.",
              "n": 5, "hi": ["m4"], "line": [4, 5, 6, 7]},
             {"say": "She sends both replies, and she asks the kernel again. This loop is the event loop.",
              "n": 8, "hi": ["m5", "m6", "m7"]},
         ]},
        {"part": 1, "title": "Each command is atomic, and one stops all",
         "chips": ["No lock, no half-done command", "A 3-second script: GET waited 2.78 s", "Another key makes no difference"],
         "callout": ["insight", "Rule", "Each command is atomic, and a slow one makes each client wait."],
         "show": ALL + ["glass"], "set": START, "links": HIDE_H,
         "code": {"title": "terminal 1", "lines": cut("box2",
             "redis-cli EVAL",
             "  \"local stop = os.clock()",
             "  + ARGV[1] / 1000",
             "  while os.clock() < stop do end",
             "  return 1\" 0 3000")},
         "beats": [
             {"say": "Commands from different clients never overlap. While an increment runs, nothing else reads or writes.",
              "mark": ["rosa"]},
             {"say": "So each command is atomic: no client ever sees it half done, and Redis needs no lock for that.",
              "mark": ["card"], "notes": [["top", "atomic, with no lock", "mint"]]},
             {"say": "The price is the same fact. Pod A sends a Lua script that spins for 3 seconds.",
              "voice": "The price is the same fact. Pod A sends a Lua script that spins for three seconds.",
              "mark": ["glass"], "line": [0, 1, 2, 3, 4], "move": [[A, "req", 0]], "notes": [["right", "a 3-second script", "danger"]]},
             {"say": "Pod B sends a get 0.3 seconds later, on another connection, for another key. Make a guess: when does it answer?",
              "voice": "Pod B sends a get zero point three seconds later, on another connection, for another key. Make a guess: when does it answer?",
              "mark": ["pb"], "move": [[B, "req", 0]]},
             {"say": "Three runs took 2.78 and 2.79 seconds. One second of a slow command costs as much as about three million gets.",
              "voice": "Three runs took two point seven eight and two point seven nine seconds. One second of a slow command costs as much as about three million gets.",
              "mark": ["pb"], "move": [[B, "back", 0, "back"]], "notes": [["right", "GET waited 2.78 s", "danger"]]},
         ]},
        {"part": 1, "title": "After five seconds, other clients get BUSY",
         "chips": ["`busy-reply-threshold`: 5 seconds", "`SCRIPT KILL` prints OK", "`KEYS *`, a huge `HGETALL` or `DEL`"],
         "show": ALL + ["glass"], "set": START, "links": HIDE_H,
         "code": {"title": "Output on the test Mac", "lines": cut("box2 text",
             "BUSY Redis is busy running a script.",
             "  You can only call SCRIPT KILL...",
             "redis-cli SCRIPT KILL",
             "ERR Script killed by user...")},
         "beats": [
             {"say": "Now the same script spins for 7 seconds. This time the get does not wait to the end.",
              "voice": "Now the same script spins for seven seconds. This time the get does not wait to the end.",
              "mark": ["glass"], "move": [[A, "req", 0], [B, "req", 400]]},
             {"say": "At 5 seconds of script time, it fails with a busy error. Five seconds is the default busy reply threshold.",
              "voice": "At five seconds of script time, it fails with a busy error. Five seconds is the default busy reply threshold.",
              "mark": ["pb"], "line": [0, 1], "notes": [["right", "BUSY after 5 s", "danger"]]},
             {"say": "Script kill prints OK, and pod A gets an error. The kill works because the script wrote nothing.",
              "mark": ["glass"], "line": [2, 3], "notes": [["top", "SCRIPT KILL: OK", "mint"]]},
             {"say": "The usual slow jobs are commands whose cost grows with a key. Examples are keys star, H get all on a huge hash, and del of a huge key.",
              "mark": ["trays"], "notes": [["top", "cost grows with the key", "danger"]]},
             {"say": "Can helpers make Rosa faster?",
              "mark": ["rosa"], "remove": ["glass"]},
         ]},
        # ================= part 3: more threads, and one runs commands
        {"part": 2, "title": "Six threads, and only Rosa runs commands",
         "chips": ["`/proc/1/task/*/comm`", "\"mostly single threaded\"", "Five threads never run a command"],
         "show": ALL + ["helpers"], "set": START,
         "code": {"title": "threads of the lab server", "lines": cut("box3",
             "redis-server",
             "bio_close_file",
             "bio_aof",
             "bio_lazy_free",
             "jemalloc_bg_thd",
             "jemalloc_bg_thd")},
         "beats": [
             {"say": "Rosa is not alone. The configuration file of Redis 8.10 calls Redis mostly single threaded.",
              "voice": "Rosa is not alone. The configuration file of Redis eight point ten calls Redis mostly single threaded.",
              "mark": ["helpers"], "notes": [["top", "mostly single threaded", "plain"]]},
             {"say": "Make a guess: how many threads does the lab server have? On the test Mac, it had six.",
              "mark": ["helpers"], "line": [0, 1, 2, 3, 4, 5], "notes": [["top", "six threads", "plain"]]},
             {"say": "The thread called redis server is Rosa, the main thread. It is the only one that runs commands.",
              "mark": ["rosa"], "line": [0], "notes": [["right", "main thread: commands", "sand"]]},
             {"say": "Three background threads close files, write the append-only file and free memory.",
              "mark": ["helpers"], "line": [1, 2, 3], "set": {"helpers": {"people": ["chop", "idle", "idle"]}}},
             {"say": "Two more belong to jemalloc, the memory allocator inside Redis. In the code, the helpers are these threads.",
              "voice": "Two more belong to J E malloc, the memory allocator inside Redis. In the code, the helpers are these threads.",
              "mark": ["helpers"], "line": [4, 5], "notes": [["left", "helpers: background threads", "sand"]]},
         ]},
        {"part": 2, "title": "UNLINK gives a huge key to a helper",
         "chips": ["`UNLINK` returns at once", "`lazyfree-lazy-user-del`: no", "A plain `DEL` blocks each client"],
         "show": ALL + ["helpers"], "set": START,
         "code": {"title": "Measured on the lab server", "lines": cut("text",
             "UNLINK of a huge key returns at once",
             "bio_lazy_free frees the memory",
             "Plain DEL frees it on the main thread",
             "lazyfree-lazy-user-del is no")},
         "beats": [
             {"say": "A huge key costs time to free. After unlink, the key is gone at once, and a helper frees the memory.",
              "mark": ["helpers"], "line": [0, 1], "set": {"helpers": {"people": ["chop", "idle", "idle"]}},
              "move": [[H, "msg", 0]], "notes": [["left", "UNLINK: a helper frees it", "mint"]]},
             {"say": "A plain del makes Rosa free the memory herself, while each window waits.",
              "mark": ["rosa"], "line": [2], "move": [[A, "req", 0], [B, "req", 300]], "notes": [["right", "DEL: each window waits", "danger"]]},
             {"say": "On the lab server, the setting lazy free lazy user del is no. So del keeps that behaviour.",
              "mark": ["rosa"], "line": [3]},
             {"say": "To save a snapshot, Redis forks a child process that writes the file. The parent keeps its windows open.",
              "mark": ["helpers"], "move": [[H, "msg", 0]], "notes": [["left", "a child writes the snapshot", "plain"]]},
         ]},
        {"part": 2, "title": "Helpers move paper and never run a job",
         "chips": ["`io-threads` is 1 by default", "3 I/O threads on 4 cores", "No help for one slow `HGETALL`"],
         "show": ALL + ["helpers"], "set": START,
         "code": {"title": "in the labs folder", "lines": cut("box3",
             "docker run --rm -d --name sfz-io4 ...",
             "  redis-server --io-threads 4",
             "io_thd_1",
             "io_thd_2",
             "io_thd_3",
             "CONFIG SET io-threads 2",
             "...can't set immutable config")},
         "beats": [
             {"say": "For a small command, the reads and writes of paper often cost more than the job. Those are system calls and copies.",
              "mark": ["pa"], "move": [[A, "req", 0], [B, "req", 300]]},
             {"say": "Helpers can read and write the paper for many windows at once. In the code, those are the I O threads.",
              "mark": ["helpers"], "set": {"helpers": {"people": ["chop", "chop", "chop"]}}, "move": [[H, "msg", 0]],
              "notes": [["left", "I/O threads move bytes", "sand"]]},
             {"say": "They are off by default: io threads is one. A server started with four showed three I O threads, and the main thread counts as the first.",
              "mark": ["helpers"], "set": {"helpers": {"people": ["chop", "chop", "chop"]}}, "line": [0, 1, 2, 3, 4]},
             {"say": "You choose the number at the start. Config set failed: it cannot set an immutable config.",
              "mark": ["helpers"], "line": [5, 6], "notes": [["left", "fixed at the start", "danger"]]},
             {"say": "A helper never runs a job, and never makes one job faster. So first ask which step of the loop is busy.",
              "mark": ["rosa"], "notes": [["top", "which step is busy?", "mint"]]},
         ]},
        # ================= part 4: commands travel as RESP
        {"part": 3, "title": "Each form gives each length first",
         "chips": ["RESP: `*2`, `$3`, `$10`", "The server reads no content", "A value can hold any bytes"],
         "show": ["rosa", "pa", "pb", "trays", "form"], "set": START, "links": HIDE_H,
         "code": {"title": "Output of RespDemo", "lines": cut("box4",
             "> *2\\r\\n$3\\r\\nGET\\r\\n$10\\r\\npayment:42\\r\\n",
             "< $8\\r\\napproved\\r\\n",
             "> *2\\r\\n$4\\r\\nINCR\\r\\n$10\\r\\npayment:42\\r\\n",
             "< -ERR value is not an integer...")},
         "beats": [
             {"say": "Paper reaches a window as a stream of bytes with no marks. Two commands can arrive in one read, or half of one.",
              "mark": ["pa"], "move": [[A, "req", 0], [A, "req", 250]], "notes": [["left", "no marks between forms", "danger"]]},
             {"say": "Lines of text break when a value holds a space or a newline. So each form gives each length first.",
              "mark": ["form"], "notes": [["top", "each length first", "sand"]]},
             {"say": "Read the get: an array of two. First a string of three bytes, get, then a string of ten bytes, payment forty-two.",
              "mark": ["form"], "line": [0]},
             {"say": "In the code, that form is R E S P, the Redis serialization protocol. The reply here is a string of eight bytes: approved.",
              "mark": ["form"], "line": [1], "notes": [["top", "RESP: the form", "sand"]]},
             {"say": "Make a guess: what comes back for an increment of payment forty-two? An error: the value is not an integer.",
              "mark": ["pa"], "line": [2, 3], "notes": [["left", "-ERR: not an integer", "danger"]]},
         ]},
        {"part": 3, "title": "The first byte of a reply gives its type",
         "chips": ["`+`, `-`, `:`, `$`, `*`", "After `HELLO 3`: `%2` in place of `*4`", "A reply type that surprises your code"],
         "show": ["rosa", "pa", "pb", "trays", "form"], "set": START, "links": HIDE_H,
         "code": {"title": "RespDemo", "lines": cut("box4",
             "> *2\\r\\n$7\\r\\nHGETALL\\r\\n$10\\r\\n...",
             "< *4\\r\\n$6\\r\\nstatus\\r\\n$8\\r\\napproved...",
             "send(out, in, \"HELLO\", \"3\");",
             "%2\\r\\n...",
             "_\\r\\n")},
         "beats": [
             {"say": "Plus is a short status, minus an error and colon an integer. Dollar is a string with its length, and star an array.",
              "mark": ["form"], "notes": [["top", "+ - : $ *", "plain"]]},
             {"say": "That is RESP2, the standard since Redis 2.0. Its gap: a hash comes back as a flat array of four items, and the client pairs them.",
              "voice": "That is R E S P two, the standard since Redis two point zero. Its gap: a hash comes back as a flat array of four items, and the client pairs them.",
              "mark": ["pb"], "line": [0, 1], "move": [[B, "back", 0, "back"]]},
             {"say": "RESP3, from Redis 6.0, has maps, sets, a null and push messages. A connection changes when the client sends hello three.",
              "voice": "R E S P three, from Redis six point zero, has maps, sets, a null and push messages. A connection changes when the client sends hello three.",
              "mark": ["pb"], "line": [2]},
             {"say": "After that, the same hash came back as a map of two pairs. A key with no value came back as an underscore.",
              "mark": ["form"], "line": [3, 4], "notes": [["right", "%2 in place of *4", "mint"]]},
             {"say": "You rarely read these forms yourself. So who writes them for your Java code?",
              "mark": ["pa"]},
         ]},
        # ================= part 5: Jedis, Lettuce and the lost counts
        {"part": 4, "title": "Jedis lends a window; Lettuce shares one",
         "chips": ["A Jedis pool of 8, Lettuce futures", "Both send `HELLO 3`", "200 threads share 8 connections"],
         "show": ALL, "set": START, "links": HIDE_H,
         "code": {"title": "Output of ClientsDemo", "lines": cut("box5",
             "Jedis   GET payment:42 -> approved",
             "Lettuce GET payment:42 -> approved",
             "resp=3 lib-name=jedis lib-ver=8.0.2",
             "resp=3 lib-name=Lettuce lib-ver=7.9.0...")},
         "beats": [
             {"say": "A client library writes the forms for you. Jedis keeps a pool of open connections, at most 8 by default.",
              "voice": "A client library writes the forms for you. Jedis keeps a pool of open connections, at most eight by default.",
              "mark": ["pa"], "line": [0], "notes": [["left", "Jedis: a pool of 8", "plain"]]},
             {"say": "A call borrows one, sends one command, and blocks until the reply comes. So 200 threads share 8 connections in turns.",
              "voice": "A call borrows one, sends one command, and blocks until the reply comes. So two hundred threads share eight connections in turns.",
              "mark": ["pa"], "move": [[A, "req", 0], [A, "back", 800, "back"]]},
             {"say": "Lettuce lets all callers share one connection. Redis answers in order, so Lettuce hands each reply to the next caller in its queue.",
              "mark": ["pb"], "line": [1], "move": [[B, "req", 0], [B, "req", 200], [B, "back", 900, "back"], [B, "back", 1100, "back"]],
              "notes": [["right", "Lettuce: one connection", "plain"]]},
             {"say": "Client list showed both connections with resp three: both libraries sent hello three, with their name and version.",
              "mark": ["rosa"], "line": [2, 3]},
         ]},
        {"part": 4, "title": "GET, add one, SET kept 1 count in 5",
         "chips": ["8 threads, 8,000 calls", "1,644, 1,639, 1,612; INCR: 8000", "Atomic is one command, not three"],
         "callout": ["warn", "Rule", "Use one command, such as INCR, or a script."],
         "show": ALL, "set": START, "links": HIDE_H,
         "code": {"title": "the worked example", "lines": cut("worked",
             "String v = redis.get(\"auths:today\");",
             "long n = v == null ? 0 : Long.parseLong(v);",
             "redis.set(\"auths:today\",",
             "  String.valueOf(n + 1));",
             "pool.submit(() ->",
             "  redis.incr(\"auths:today\"));")},
         "beats": [
             {"say": "A nightly job counts the payments of the day. Eight threads share one Jedis client: get, add one, set.",
              "mark": ["card"], "line": [0, 1, 2, 3], "move": [[A, "req", 0], [B, "req", 200], [A, "back", 700, "back"], [B, "back", 900, "back"]]},
             {"say": "We expect 8,000. Make a guess: what does it print?",
              "voice": "We expect eight thousand. Make a guess: what does it print?",
              "mark": ["card"]},
             {"say": "Three runs printed 1,644, 1,639 and 1,612. About four counts in five were lost.",
              "voice": "Three runs printed one thousand six hundred forty-four, one thousand six hundred thirty-nine, and one thousand six hundred twelve. About four counts in five were lost.",
              "mark": ["card"], "set": {"card": {"total": "1,644", "marks": 3}}, "notes": [["top", "8,000 calls, 1,644 kept", "danger"]]},
             {"say": "Each command was atomic, but the pair was not. Between a get and its set, Rosa served other windows.",
              "mark": ["rosa"], "set": {"card": {"total": "1,644", "marks": 3}}},
             {"say": "An increment does the read, the add and the write as one job. Each of three runs printed 8000.",
              "voice": "An increment does the read, the add and the write as one job. Each of three runs printed eight thousand.",
              "mark": ["card"], "line": [4, 5], "set": {"card": {"total": "8000", "marks": 5}}, "notes": [["top", "INCR: 8000 each run", "mint"]]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker, Gradle and redis-cli", "8 tests fail, then pass", "The demos need port 6379"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box1 box4 box5",
             "cd labs",
             "docker compose -f env/redis.yml up -d --wait",
             "docker compose -f env/redis.yml exec redis redis-cli",
             "./gradlew :redis:test --tests 'sfz.cache.l02.*'",
             "On the test Mac, all 8 failed",
             "labs/redis/src/main/kotlin/sfz/cache/l02/EventLoop.kt",
             "labs/redis/src/main/java/sfz/cache/l02/SlowScriptProbe.java",
             "All 8 tests in sfz.cache.l02 pass.",
             "./gradlew :redis:demo -Pmain=sfz.cache.l02.demo.RespDemo",
             "./gradlew :redis:demo -Pmain=sfz.cache.l02.demo.ClientsDemo",
             "resp=3 lib-name=jedis lib-ver=8.0.2")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start Redis with Docker, and open the Redis prompt.",
              "voice": "Now do it on your own computer. From the labs folder, start Redis with Docker, and open the Redis prompt.",
              "line": [0, 1, 2]},
             {"say": "Run the lab tests with Gradle and Docker on. On the test Mac, all 8 tests failed at first.",
              "voice": "Run the lab tests with Gradle and Docker on. On the test Mac, all eight tests failed at first.",
              "line": [3, 4]},
             {"say": "Write `runUntilIdle` in `EventLoop.kt`, with one snapshot for each pass. Then write the two timers in `SlowScriptProbe.java`.",
              "voice": "Write run until idle in event loop dot K T, with one snapshot for each pass. Then write the two timers in slow script probe dot java.",
              "line": [5, 6]},
             {"say": "Run the tests again until all 8 pass. Testcontainers starts Redis 8.10 for the Docker tests.",
              "voice": "Run the tests again until all eight pass. Testcontainers starts Redis eight point ten for the Docker tests.",
              "line": [7]},
             {"say": "Last, run the two demos with the demo task. Read the bytes of RespDemo, and the client list of ClientsDemo.",
              "voice": "Last, run the two demos with the demo task. Read the bytes of the R E S P demo, and the client list of the clients demo.",
              "line": [8, 9, 10]},
         ]},
        {"part": 4, "title": "The next night, each run prints 8000",
         "chips": ["`INCR` in place of GET and SET", "`SLOWLOG GET 10`", "KEYS, HGETALL and DEL of big keys"],
         "show": ALL, "set": dict(START, card={"total": "8000", "marks": 5}), "links": HIDE_H,
         "code": {"title": "on a Redis that you can reach", "lines": cut("text",
             "SLOWLOG GET 10",
             "slowlog-log-slower-than",
             "SCAN, HSCAN and UNLINK")},
         "beats": [
             {"say": "The next night, pod A and pod B send increments. Rosa runs each one to its end, and each run prints 8000.",
              "voice": "The next night, pod A and pod B send increments. Rosa runs each one to its end, and each run prints eight thousand.",
              "mark": ["card"], "move": [[A, "req", 0], [B, "req", 300], [A, "back", 900, "back"], [B, "back", 1200, "back"]],
              "notes": [["top", "8000 in each run", "mint"]]},
             {"say": "And a retry on pod B finds the answer of pod A at once, in one shared map.",
              "mark": ["pb"]},
             {"say": "In your code, look for a get followed by a set of the same key. Change it to one command, such as an increment, or a script.",
              "mark": ["rosa"], "notes": [["top", "your GET, then SET?", "sand"]]},
             {"say": "On your server, run slow log get ten. Each entry held the main thread longer than ten milliseconds.",
              "mark": ["rosa"], "line": [0], "notes": [["left", "SLOWLOG: over 10 ms", "plain"]]},
             {"say": "Then change keys to scan, and del of big keys to unlink. Change H get all on large keys to H scan.",
              "mark": ["trays"], "notes": [["right", "SCAN, HSCAN, UNLINK", "mint"]]},
         ]},
    ],
}

OK_ING = {"morning", "nothing", "thing", "string", "strings", "setting", "something", "during"}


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
            for w in re.findall(r"\b[\w-]+ing\b", t):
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
    out = ROOT / "content/story/cache-02.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
