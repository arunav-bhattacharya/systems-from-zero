#!/usr/bin/env python3
"""The story video of dist-05, "Leases, locks and fencing tokens": writes content/story/dist-05.json (rules:
brief/STORY.md). It continues the stage of the lesson (brief/gen/dist05_stage.py): the same shop at night, the same
cashiers, the same manager, pen, payout file, alarm and deputy desk, and it plays alone.

The plan:
- The place: your shop at night. The payout file of batch-118 tells the bank what to pay each shop, and it must be written one time. Only the cashier with the pen may write it, and the manager in the office lends the pen for a fixed time.
- The people: Anna, Ben and Nina, three cashiers (the servers pod-a, pod-b and pod-c). The manager is Redis, the pen is the lock key, the deputy desk is the Redis replica.
- The stake: two cashiers write the payout file, so the shops get paid two times, and nobody sees an error.
- Steps 1 to 5 (part 1): the shop and the stake; SET lock:settle pod-a NX PX 10000 is a lease; a long phone call outlasts the loan (PTTL -2) and Ben gets the pen; Anna's late DEL returns 1 and frees Ben's lock, so Nina (pod-c) gets it too; a sequence diagram of the night.
- Steps 6 to 9 (part 2): a random token on each pen (UUID, 20 bytes from /dev/urandom); look then take leaves a gap (a sequence diagram); one Lua script releases in one move, and DELEX and SET IFEQ do the same on Redis 8.4; the late release returns 0, and Anna and Ben still both wrote.
- Steps 10 to 12 (part 3): a long loan blocks the payouts for 9 min 59 s; the alarm is the Redisson watchdog (lockWatchdogTimeout, 3 s in the demo); PTTL stayed between 1,981 and 2,998 ms, a fixed 2 s lease read 1494, 991, 482, -2; a pause stops the watchdog, etcd locks are leases too, Jepsen lost about 18% of updates.
- Steps 13 to 16 (part 4): each pen gets a number from INCR fence:{settle}, 33 and 34; the file keeps the highest number and refuses 33 after 34 (PayoutLedger.compute, the hash kept fence 34 and the 4,210 payouts of B); a sequence diagram; the counter is as safe as one Redis; efficiency or correctness.
- Steps 17 to 20 (part 5): a failover gives the pen to two cashiers (a sequence diagram); Redlock asks five offices for three yes votes, depends on timing and gives no number; how to do it on your computer; the return.
- The first fix that fails: a random name on each pen and a return in one move. Nina stays out, but Anna and Ben still both write. The second fix, the alarm that renews the loan, stops during the call too.
- The turn: each pen gets a larger number, and the file refuses a line with a lower number than the last one it accepted: the fencing token. The holder cannot know that its lease ended, so the store decides.
- The real thing: the redis-cli boxes (SET NX PX, PTTL, DEL, the release script, DELEX, SET IFEQ, INCR, the fenced write), RedisLock.java and PayoutLedger.kt of the lab, WatchdogDemo and its output, in code panels and three sequence diagrams.
- The cost or the limit: a short lease needs renewal, and a pause stops the renewal; the counter is only as safe as one Redis server; Redlock with five servers gives no fencing token and depends on timing.
- The return: the night of batch-118 again, and the file keeps only Ben's 4,210 payouts. In your code, look for each lock that guards a payment, and ask if the store checks a fencing token.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from dist05_stage import STAGE         # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/redis/src"
RUN = ROOT / "brief/gen/runs/dist-05"
LESSON = json.loads((ROOT / "content/lessons/dist-05.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return ((t.get("code", {}) or {}).get("src", "") + "\n" + (t.get("code", {}) or {}).get("run", "") + "\n"
            + t.get("expect", "")) + "\n" + "\n".join(t.get("steps", []))


SRC = {
    "lock": (LAB / "solution/java/sfz/dist/l05/RedisLock.java").read_text(),
    "ledger": (LAB / "solution/kotlin/sfz/dist/l05/PayoutLedger.kt").read_text(),
    "demo": (LAB / "demo/java/sfz/dist/l05/demo/WatchdogDemo.java").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3),
    "text": ("\n".join(s["body"] for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
}
for f in RUN.glob("*.txt"):   # the measured output of this lesson (box runs, WatchdogDemo, the lab tests)
    SRC["run_" + f.stem] = f.read_text()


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


AM, BM, NM, AT, BT, MD = "am", "bm", "nm", "at", "bt", "md"
ALL = ["mgr", "pen", "file", "anna", "ben", "nina", "deputy"]
OUT = {"pen": {"state": "out"}}
HIDE_D = {MD: "hide"}

things = json.loads(json.dumps(STAGE["things"]))

PARTIES = ["Anna", "Manager", "Ben", "Nina"]
SEQ_NIGHT = seq(PARTIES, [
    {"from": "Anna", "to": "Manager", "label": "SET NX PX 10000"},
    {"from": "Manager", "to": "Anna", "label": "OK", "kind": "reply"},
    {"from": "Anna", "to": "Anna", "label": "a long pause"},
    {"from": "Ben", "to": "Manager", "label": "SET NX: OK, after -2"},
    {"from": "Anna", "to": "Manager", "label": "DEL lock:settle"},
    {"from": "Manager", "to": "Anna", "label": "1: the lock of Ben", "kind": "reply"},
    {"from": "Nina", "to": "Manager", "label": "SET NX: OK"},
], label="One bad night: the lease of A ends, B takes the lock, the late DEL of A frees it, and C takes it too")

SEQ_GAP = seq(["Anna", "Manager", "Ben"], [
    {"from": "Anna", "to": "Manager", "label": "GET lock:settle"},
    {"from": "Manager", "to": "Anna", "label": "tok-a: mine", "kind": "reply"},
    {"from": "Anna", "to": "Anna", "label": "GC pause"},
    {"from": "Ben", "to": "Manager", "label": "SET tok-b NX: OK"},
    {"from": "Anna", "to": "Manager", "label": "DEL lock:settle"},
    {"from": "Manager", "to": "Anna", "label": "1: the lock of Ben", "kind": "reply"},
], label="Check, then act: between the GET and the DEL of A, the lease ends and B takes the lock")

SEQ_FENCE = seq(["Anna", "Manager", "Ben", "File"], [
    {"from": "Anna", "to": "Manager", "label": "SET NX + INCR"},
    {"from": "Manager", "to": "Anna", "label": "token 33", "kind": "reply"},
    {"from": "Anna", "to": "Anna", "label": "a long pause"},
    {"from": "Ben", "to": "Manager", "label": "SET NX + INCR"},
    {"from": "Manager", "to": "Ben", "label": "token 34", "kind": "reply"},
    {"from": "Ben", "to": "File", "label": "write, fence 34"},
    {"from": "Anna", "to": "File", "label": "write, fence 33"},
    {"from": "File", "to": "Anna", "label": "0: refused", "kind": "reply"},
], label="Fencing: the store accepted token 34, so it refuses the late write with token 33")

SEQ_FAIL = seq(["Anna", "Primary", "Replica", "Ben"], [
    {"from": "Anna", "to": "Primary", "label": "SET NX PX: OK"},
    {"from": "Primary", "to": "Replica", "label": "copy of the key", "kind": "async"},
    {"from": "Primary", "to": "Primary", "label": "crash"},
    {"from": "Replica", "to": "Replica", "label": "now the primary"},
    {"from": "Ben", "to": "Replica", "label": "SET NX PX"},
    {"from": "Replica", "to": "Ben", "label": "OK", "kind": "reply"},
], label="A failover: the primary crashes before the copy, and the new primary gives the same lock to B")

STORY = {
    "slug": "dist-05", "lesson": "dist-05", "section": 0,
    "title": "One pen, a late return, and a numbered pen: leases and fencing tokens",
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
        # ================= part 1: a Redis lock and its deadline
        {"part": 0, "title": "One payout file, written one time",
         "chips": ["The job `settle` on three servers", "Only the pen holder writes", "Two writers pay shops two times"],
         "show": ALL, "links": HIDE_D,
         "beats": [
             {"say": "It is night at your shop. The payout file of `batch-118` tells the bank what to pay each shop.",
              "voice": "It is night at your shop. The payout file of batch one one eight tells the bank what to pay each shop.",
              "mark": ["file"], "notes": [["top", "the payout file", "sand"]]},
             {"say": "Anna, Ben and Nina are three cashiers. Each one can write the file, so one sick cashier does not stop the payouts.",
              "mark": ["anna", "ben"], "notes": [["left", "Anna", "sand"], ["right", "Ben", "sand"]]},
             {"say": "But the file must be written one time. Two writers pay each shop two times, and nobody sees an error.",
              "mark": ["file"], "move": [[AT, "write", 0], [BT, "write", 400]],
              "notes": [["top", "two writers: paid two times", "danger"]]},
             {"say": "So there is one pen. Only the cashier with the pen may write, and the manager lends the pen.",
              "mark": ["pen"], "notes": [["top", "one pen: one writer", "sand"]]},
             {"say": "In the code, each cashier is a server: `pod-a`, `pod-b` and `pod-c`. They share no memory, so the manager is Redis.",
              "voice": "In the code, each cashier is a server: pod A, pod B and pod C. They share no memory, so the manager is Redis.",
              "mark": ["mgr"], "notes": [["top", "the manager: Redis", "sand"]]},
         ]},
        {"part": 0, "title": "The manager lends the pen with a deadline",
         "chips": ["`SET lock:settle pod-a NX PX 10000`", "Anna gets `OK`, Ben gets `(nil)`", "Redis deletes the key at the deadline"],
         "show": ALL, "links": HIDE_D,
         "code": {"title": "two redis-cli prompts", "lines": cut("box1",
             "# prompt A",
             "SET lock:settle pod-a NX PX 10000",
             "# prompt B",
             "SET lock:settle pod-b NX PX 10000",
             "PTTL lock:settle")},
         "beats": [
             {"say": "Anna asks first, and the manager lends her the pen. Ben asks next and gets no pen.",
              "mark": ["anna"], "set": OUT,
              "move": [[AM, "req", 0], [AM, "mine", 900, "back"], [BM, "req", 1800], [BM, "back", 2600, "back"]],
              "notes": [["left", "Anna: the pen", "plain"], ["right", "Ben: no pen", "plain"]]},
             {"say": "In the code, the pen is one Redis key. Anna sends `SET lock:settle pod-a NX PX 10000`.",
              "voice": "In the code, the pen is one Redis key. Anna sends set lock settle pod A, N X, P X ten thousand.",
              "mark": ["mgr"], "set": OUT, "line": [1]},
             {"say": "`NX` sets the key only if it does not exist. Redis runs one command at a time, so exactly one server gets OK.",
              "voice": "N X sets the key only if it does not exist. Redis runs one command at a time, so exactly one server gets OK.",
              "mark": ["mgr"], "set": OUT, "line": [1, 3], "notes": [["top", "NX: exactly one OK", "plain"]]},
             {"say": "`PX 10000` gives the key a deadline of 10 seconds. A holder that crashes cannot block the job forever.",
              "voice": "P X ten thousand gives the key a deadline of ten seconds. A holder that crashes cannot block the job forever.",
              "mark": ["pen"], "set": OUT, "line": [1, 4], "notes": [["top", "PX: a deadline", "plain"]]},
             {"say": "A lock with a deadline is a lease: the right to act until a time. But who stops a slow holder?",
              "mark": ["pen"], "set": OUT, "notes": [["top", "a lease", "sand"]]},
         ]},
        {"part": 0, "title": "A long call outlasts the loan",
         "chips": ["`PTTL` shows `-2`", "The lease ends while Anna works", "Nothing tells the holder"],
         "show": ALL, "set": OUT, "links": HIDE_D,
         "code": {"title": "Output on the test Mac", "lines": cut("box1 run_box1",
             "(integer) 0",
             "OK",
             "(nil)",
             "(integer) 9843",
             "(integer) -2",
             "OK")},
         "beats": [
             {"say": "Ben asks how long the loan has left. The manager says 9,843 milliseconds.",
              "voice": "Ben asks how long the loan has left. The manager says nine thousand eight hundred forty-three milliseconds.",
              "mark": ["ben"], "line": [3]},
             {"say": "Then a long phone call stops Anna, for more than 10 seconds. Anna does not know that time goes by.",
              "voice": "Then a long phone call stops Anna, for more than ten seconds. Anna does not know that time goes by.",
              "mark": ["anna"], "set": dict(OUT, anna={"hold": "phone"}), "notes": [["left", "a long call", "danger"]]},
             {"say": "In the code, the call is a process pause. `PTTL` now prints minus 2: the key is gone.",
              "voice": "In the code, the call is a process pause. P T T L now prints minus two: the key is gone.",
              "mark": ["pen"], "set": {"anna": {"hold": "phone"}, "pen": {"state": "in"}}, "line": [4],
              "notes": [["top", "PTTL -2: lease gone", "danger"]]},
             {"say": "So the manager lends the pen to Ben, and Ben starts the payout file.",
              "mark": ["ben"], "set": dict(OUT, anna={"hold": "phone"}), "line": [5],
              "move": [[BM, "req", 0], [BM, "mine", 900, "back"], [BT, "write", 2000]]},
             {"say": "The deadline protects the job from a dead holder. It does not protect the job from a slow holder.",
              "mark": ["anna"], "set": dict(OUT, anna={"hold": "phone"}), "notes": [["top", "a slow holder", "danger"]]},
         ]},
        {"part": 0, "title": "Anna's late return frees Ben's pen for Nina",
         "chips": ["`DEL lock:settle` returns `1`", "That 1 was the lock of Ben", "Nina gets `OK` too"],
         "show": ALL, "set": OUT, "links": HIDE_D,
         "code": {"title": "redis-cli, then its output", "lines": cut("box1 run_box1",
             "# prompt A: A wakes up and releases its lock",
             "DEL lock:settle",
             "SET lock:settle pod-c NX PX 30000",
             "GET lock:settle",
             "(integer) 1",
             "OK",
             "\"pod-c\"")},
         "beats": [
             {"say": "Anna hangs up. She thinks that she still has the pen, so she returns it.",
              "mark": ["anna"], "move": [[AM, "req", 0]]},
             {"say": "In the code, Anna sends `DEL lock:settle`, and Redis replies 1. That 1 was the lock of Ben.",
              "voice": "In the code, Anna sends del lock settle, and Redis replies one. That one was the lock of Ben.",
              "mark": ["mgr"], "line": [1, 4], "set": {"pen": {"state": "in"}}, "notes": [["top", "DEL returns 1", "danger"]]},
             {"say": "Now Nina asks, and the manager lends her the pen. `GET` shows `pod-c`.",
              "voice": "Now Nina asks, and the manager lends her the pen. Get shows pod C.",
              "mark": ["nina"], "line": [2, 5, 6], "move": [[NM, "req", 0], [NM, "mine", 900, "back"]],
              "notes": [["top", "Nina: OK", "danger"]]},
             {"say": "Ben and Nina both work on a job that must run one time. Make a guess: which command was wrong?",
              "mark": ["ben", "nina"], "notes": [["top", "two holders, no error", "danger"]]},
         ]},
        {"part": 0, "title": "Each command did what its server asked",
         "chips": ["SET, pause, SET, DEL, SET", "Redis enforces the deadline", "No part stops the holder"],
         "flat": {"svg": SEQ_NIGHT},
         "beats": [
             {"say": "Here is the night, from top to bottom. Anna takes the lock with a deadline of ten seconds.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Anna pauses. The key ends, and Ben gets OK.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "Anna wakes up and deletes the key. Redis deletes the lock of Ben.",
              "n": 6, "hi": ["m4", "m5"]},
             {"say": "Then Nina gets OK too. No command was wrong.",
              "n": 7, "hi": ["m6"]},
             {"say": "The lock service enforces the deadline, and no part of the system makes the holder stop. So first, who may return a pen?",
              "n": 7, "hi": ["m4"]},
         ]},
        # ================= part 2: release only your own lock
        {"part": 1, "title": "A random name goes on each pen",
         "chips": ["A new token for each attempt", "`UUID.randomUUID()` in the lab", "A server name is not sufficient"],
         "show": ALL, "set": OUT, "links": HIDE_D,
         "code": {"title": "RedisLock.java", "lines": cut("lock",
             "String token = UUID.randomUUID().toString();",
             "Object fence = redis.eval(ACQUIRE, ...",
             "public boolean release(Lease lease) {",
             "Object deleted = redis.eval(RELEASE, ...",
             "return Long.valueOf(1).equals(deleted);")},
         "beats": [
             {"say": "The first fix: the manager writes a random name on each pen. Ben's pen says `tok-b-6f1e`.",
              "voice": "The first fix: the manager writes a random name on each pen. Ben's pen says tok B, six F one E.",
              "mark": ["mgr"], "notes": [["right", "Ben: tok-b-6f1e", "plain"]]},
             {"say": "In the code, the name is a lock token. Each attempt makes a new random value, and the lab uses a random UUID.",
              "voice": "In the code, the name is a lock token. Each attempt makes a new random value, and the lab uses a random U U I D.",
              "mark": ["pen"], "line": [0], "notes": [["top", "the name: a lock token", "sand"]]},
             {"say": "The Redis docs assume twenty random bytes from the system.",
              "mark": ["mgr"], "line": [0]},
             {"say": "Why not the server name? One server can take the lock two times, and its old attempt then looks like its new one.",
              "mark": ["anna"], "notes": [["left", "pod-a is not sufficient", "danger"]]},
             {"say": "A cashier returns a pen only with its own name. How does the manager check the name?",
              "mark": ["mgr"], "line": [2, 3, 4]},
         ]},
        {"part": 1, "title": "Look, then take: the gap in the middle",
         "chips": ["GET, compare, DEL", "A check, then an act", "The DEL lands on Ben's lock"],
         "flat": {"svg": SEQ_GAP},
         "beats": [
             {"say": "Here is the plain way. Anna sends GET and sees her own token.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Then a garbage collector pause stops Anna, and her lease ends.",
              "n": 3, "hi": ["m2"]},
             {"say": "Ben takes the lock with his own token.",
              "n": 4, "hi": ["m3"]},
             {"say": "Anna wakes up and sends DEL, and Redis deletes the lock of Ben again.",
              "n": 6, "hi": ["m4", "m5"]},
             {"say": "That is a check, then an act, with a gap between them. The check and the delete must be one move.",
              "n": 6, "hi": ["m0", "m4"]},
         ]},
        {"part": 1, "title": "One script returns the pen in one move",
         "chips": ["`EVAL` of the release script", "`DELEX ... IFEQ` on Redis 8.4", "The late release returns `0`"],
         "show": ALL, "set": OUT, "links": HIDE_D,
         "code": {"title": "RedisLock.java", "lines": cut("lock",
             "public static final String RELEASE = \"\"\"",
             "  if redis.call('GET', KEYS[1])",
             "      == ARGV[1] then",
             "    return redis.call('DEL', KEYS[1])",
             "  end",
             "  return 0",
             "  \"\"\";")},
         "beats": [
             {"say": "So the manager checks the name and takes the pen in one move. Nobody can ask in the middle.",
              "mark": ["mgr"], "notes": [["top", "check and take: one move", "mint"]]},
             {"say": "In the code, that move is one Lua script. Redis runs a script as one command, and no other command runs in the middle.",
              "mark": ["mgr"], "line": [0, 6]},
             {"say": "The script deletes the key only if it still holds your token. Else it returns zero.",
              "mark": ["pen"], "line": [1, 2, 3, 5]},
             {"say": "Anna's late return now gets zero. The pen of Ben stays out, and Nina stays out of the job.",
              "mark": ["anna"], "line": [5], "move": [[AM, "req", 0], [AM, "back", 900, "back"]],
              "notes": [["left", "release returns 0", "mint"]]},
             {"say": "From Redis eight point four, one command does the same: `DELEX` with `IFEQ` and your token.",
              "voice": "From Redis eight point four, one command does the same: del ex, with if E Q and your token.",
              "mark": ["mgr"], "notes": [["top", "DELEX ... IFEQ", "plain"]]},
         ]},
        {"part": 1, "title": "The pen of Ben stays, but both still wrote",
         "chips": ["The script returns `0`", "`SET ... IFEQ ... PX` extends", "Anna and Ben both ran the job"],
         "show": ALL, "set": OUT, "links": HIDE_D,
         "code": {"title": "Output on the test Mac", "lines": cut("box2 run_box2_4",
             "(integer) 0",
             "\"tok-b-6f1e\"",
             "(integer) 0",
             "(integer) 1",
             "OK",
             "OK",
             "(integer) 29908",
             "(nil)")},
         "beats": [
             {"say": "On the test Mac, the late release with the token of Anna returned zero. `GET` still showed the token of Ben.",
              "voice": "On the test Mac, the late release with the token of Anna returned zero. Get still showed the token of Ben.",
              "mark": ["ben"], "line": [0, 1]},
             {"say": "`DELEX` with the token of Anna returned zero, and with the token of Ben it returned one.",
              "voice": "Del ex with the token of Anna returned zero, and with the token of Ben it returned one.",
              "mark": ["mgr"], "line": [2, 3]},
             {"say": "To extend a lease, send `SET` with `IFEQ` and your token. It made a lease of 2 seconds into 29,908 milliseconds.",
              "voice": "To extend a lease, send set with if E Q and your token. It made a lease of two seconds into twenty-nine thousand nine hundred eight milliseconds.",
              "mark": ["pen"], "line": [4, 5, 6]},
             {"say": "The extend with the token of Anna returned nil and changed nothing.",
              "mark": ["anna"], "line": [7]},
             {"say": "But look at the file. Anna and Ben both wrote it, because the lease of Anna ended while she worked.",
              "mark": ["file"], "move": [[AT, "write", 0], [BT, "write", 300]],
              "notes": [["top", "both ran the job", "danger"]]},
         ]},
        # ================= part 3: renew the lease, the watchdog
        {"part": 2, "title": "A short loan and an alarm that renews it",
         "chips": ["Redisson `RLock.lock()`", "`lockWatchdogTimeout`: 30 s by default", "A long lease blocks the payouts"],
         "show": ALL + ["alarm"], "set": OUT, "links": HIDE_D,
         "code": {"title": "WatchdogDemo.java", "lines": cut("demo",
             "config.setLockWatchdogTimeout(3_000);",
             "RLock lock = redisson.getLock(LOCK);",
             "lock.lock();",
             "  ttls.append(redis.pttl(LOCK))...",
             "lock.unlock();",
             "lock.lock(2, TimeUnit.SECONDS);")},
         "beats": [
             {"say": "Why not one long loan of ten minutes? If Anna faints one second in, the shop waits nine minutes and fifty-nine seconds.",
              "mark": ["anna"], "notes": [["top", "a long lease blocks", "danger"]]},
             {"say": "So Anna takes a short loan and sets an alarm. At each ring, she renews the loan.",
              "mark": ["alarm"], "set": dict(OUT, alarm={"ringing": True}),
              "move": [[AM, "ping", 0], [AM, "ping", 1400]], "notes": [["left", "renew at each ring", "plain"]]},
             {"say": "In the code, the alarm is the watchdog of Redisson, a Java library that builds locks on Redis.",
              "mark": ["alarm"], "notes": [["top", "the alarm: the watchdog", "sand"]]},
             {"say": "A lock taken with `lock()` and no lease time gets the watchdog timeout as its lease. The default is thirty seconds.",
              "voice": "A lock taken with lock, and no lease time, gets the watchdog timeout as its lease. The default is thirty seconds.",
              "mark": ["alarm"], "line": [1, 2]},
             {"say": "The demo sets the timeout to three seconds. Then it takes a second lock with a fixed lease of two seconds.",
              "mark": ["pen"], "line": [0, 5]},
         ]},
        {"part": 2, "title": "The watchdog keeps the lease near three seconds",
         "chips": ["`PTTL` each 500 ms", "Never below 1,981 ms", "The fixed lease: gone after 2 s"],
         "show": ALL + ["alarm"], "set": dict(OUT, alarm={"ringing": True}), "links": HIDE_D,
         "code": {"title": "Output of WatchdogDemo", "lines": cut("run_watchdog_java",
             "lock() with the watchdog.",
             "  PTTL every 500 ms for 4 s:",
             "  2491 1981 2491 1983 2497 1990 2497 1995",
             "lock(2, SECONDS), no watchdog.",
             "  PTTL every 500 ms for 3 s:",
             "  1494 991 482 -2 -2 -2",
             "  isHeldByCurrentThread() = false")},
         "beats": [
             {"say": "The demo reads the time that is left each half second. Make a guess: does the lease with the watchdog end?",
              "mark": ["alarm"]},
             {"say": "It does not. For four seconds, the time left stayed between one thousand nine hundred eighty-one and two thousand nine hundred ninety-eight milliseconds.",
              "mark": ["alarm"], "line": [1, 2], "move": [[AM, "ping", 0], [AM, "ping", 1200]],
              "notes": [["left", "1,981 to 2,998 ms", "mint"]]},
             {"say": "The watchdog renewed the lease about once a second.",
              "mark": ["alarm"], "line": [2], "move": [[AM, "ping", 0]]},
             {"say": "With the fixed lease, it read one thousand four hundred ninety-four, nine hundred ninety-one, four hundred eighty-two, then minus two.",
              "mark": ["pen"], "line": [4, 5], "set": {"alarm": {"ringing": False}, "pen": {"state": "in"}}},
             {"say": "After two seconds the key was gone, and the lock was no longer held.",
              "mark": ["pen"], "line": [6], "set": {"alarm": {"ringing": False}, "pen": {"state": "in"}},
              "notes": [["top", "fixed lease: gone", "danger"]]},
         ]},
        {"part": 2, "title": "The call stops the alarm too",
         "chips": ["The watchdog is a thread in the JVM", "A GC pause stops it", "Jepsen: etcd locks lost updates"],
         "show": ALL + ["alarm"], "set": dict(OUT, alarm={"ringing": True}), "links": HIDE_D,
         "beats": [
             {"say": "Now the long call comes again. Anna does not hear the alarm, so nobody renews the loan.",
              "mark": ["anna"], "set": {"anna": {"hold": "phone"}, "alarm": {"ringing": False}, "pen": {"state": "out"}},
              "notes": [["left", "no renewal", "danger"]]},
             {"say": "In the code, the watchdog is a thread in the same JVM. A stop-the-world garbage collector pause stops it too.",
              "voice": "In the code, the watchdog is a thread in the same J V M. A stop-the-world garbage collector pause stops it too.",
              "mark": ["alarm"], "set": {"anna": {"hold": "phone"}, "alarm": {"ringing": False}, "pen": {"state": "out"}},
              "notes": [["top", "a pause stops the watchdog", "danger"]]},
             {"say": "A check before each write does not help. The pause can start after the check.",
              "mark": ["anna"], "set": {"anna": {"hold": "phone"}, "alarm": {"ringing": False}, "pen": {"state": "out"}}},
             {"say": "A stronger manager does not help either. The locks of etcd and ZooKeeper are leases too, and a frozen client stops its renewal.",
              "voice": "A stronger manager does not help either. The locks of etcd and Zookeeper are leases too, and a frozen client stops its renewal.",
              "mark": ["mgr"], "set": {"anna": {"hold": "phone"}, "alarm": {"ringing": False}, "pen": {"state": "out"}}},
             {"say": "Jepsen tested etcd with leases of two seconds and a pause each five seconds. About 18% of the confirmed updates were lost.",
              "voice": "Jepsen tested etcd with leases of two seconds and a pause each five seconds. About eighteen percent of the confirmed updates were lost.",
              "mark": ["file"], "set": {"anna": {"hold": "phone"}, "alarm": {"ringing": False}, "pen": {"state": "out"}},
              "notes": [["top", "etcd: about 18% lost", "danger"]]},
         ]},
        # ================= part 4: fencing tokens
        {"part": 3, "title": "Only the file sees each line",
         "chips": ["`INCR fence:{settle}` in the acquire script", "Anna gets 33, Ben gets 34", "The counter has no deadline"],
         "show": ALL, "set": OUT, "links": HIDE_D,
         "code": {"title": "RedisLock.java", "lines": cut("lock",
             "public static final String ACQUIRE = \"\"\"",
             "  if redis.call('SET', KEYS[1], ARGV[1],",
             "      'NX', 'PX', ARGV[2]) then",
             "    return redis.call('INCR', KEYS[2])",
             "  end",
             "  return 0",
             "  \"\"\";")},
         "beats": [
             {"say": "Anna cannot know that her loan ended. But the file sees each line that she writes, so the file can refuse it.",
              "mark": ["file"], "notes": [["top", "the file decides", "mint"]]},
             {"say": "So the manager also puts a number on each pen, one higher each time. Anna gets pen 33, and Ben gets pen 34.",
              "voice": "So the manager also puts a number on each pen, one higher each time. Anna gets pen thirty-three, and Ben gets pen thirty-four.",
              "mark": ["mgr"], "move": [[AM, "mine", 0, "back"], [BM, "mine", 900, "back"]],
              "notes": [["left", "Anna: 33", "plain"], ["right", "Ben: 34", "plain"]]},
             {"say": "In the code, the acquire script takes the lock and runs `INCR fence:{settle}` in the same step.",
              "voice": "In the code, the acquire script takes the lock and runs increment on the fence key in the same step.",
              "mark": ["mgr"], "line": [1, 2, 3]},
             {"say": "A failed attempt returns zero and takes no number.",
              "mark": ["mgr"], "line": [5]},
         ]},
        {"part": 3, "title": "The file refuses pen 33 after pen 34",
         "chips": ["`PayoutLedger.write` with `compute`", "B returns 1, A returns 0", "The store keeps fence 34"],
         "callout": ["insight", "Rule", "The holder cannot know that its lease ended, so the store decides."],
         "show": ALL, "set": OUT, "links": HIDE_D,
         "code": {"title": "PayoutLedger.kt", "lines": cut("ledger",
             "files.compute(batch) { _, old ->",
             "  if (old != null && fence < old.fence) {",
             "    old",
             "  } else {",
             "    written = true",
             "    PayoutFile(fence, content)",
             "  }",
             "}")},
         "beats": [
             {"say": "Each line carries its pen number. The file keeps the highest number that it accepted.",
              "mark": ["file"], "line": [0, 5], "notes": [["top", "keep the highest number", "plain"]]},
             {"say": "Ben writes with pen 34, and the file accepts it.",
              "voice": "Ben writes with pen thirty-four, and the file accepts it.",
              "mark": ["ben"], "line": [3, 4, 5], "set": dict(OUT, file={"total": "34"}), "move": [[BT, "write", 0]],
              "notes": [["right", "34: accepted", "mint"]]},
             {"say": "Then Anna hangs up and writes with pen 33. The number is lower, so the file refuses her line.",
              "voice": "Then Anna hangs up and writes with pen thirty-three. The number is lower, so the file refuses her line.",
              "mark": ["anna"], "line": [1, 2], "set": dict(OUT, file={"total": "34"}), "move": [[AT, "write", 0]],
              "notes": [["left", "33: refused", "danger"]]},
             {"say": "In the code, the pen number is a fencing token. A write with a lower token than the last one fails.",
              "mark": ["file"], "line": [1, 2], "set": dict(OUT, file={"total": "34"}), "notes": [["top", "a fencing token", "sand"]]},
             {"say": "On the test Mac, the write of Ben returned one, and the write of Anna returned zero. The store kept fence 34 with the 4,210 payouts of Ben.",
              "voice": "On the test Mac, the write of Ben returned one, and the write of Anna returned zero. The store kept fence thirty-four with the four thousand two hundred ten payouts of Ben.",
              "mark": ["file"], "set": dict(OUT, file={"total": "34"}), "notes": [["top", "Ben: 4,210 payouts", "mint"]]},
         ]},
        {"part": 3, "title": "The order of the writes decides",
         "chips": ["Token 34 reaches the store first", "33 after 34: refused", "33 before 34: accepted"],
         "flat": {"svg": SEQ_FENCE},
         "beats": [
             {"say": "Here is the order. Anna takes the lock and gets token thirty-three, and then she pauses.",
              "n": 3, "hi": ["m0", "m1", "m2"]},
             {"say": "Ben takes the lock and gets token thirty-four.",
              "n": 5, "hi": ["m3", "m4"]},
             {"say": "Ben writes first. Now the store knows thirty-four.",
              "n": 6, "hi": ["m5"]},
             {"say": "Anna writes with thirty-three, and the store says zero: refused.",
              "n": 8, "hi": ["m6", "m7"]},
             {"say": "If Anna writes before Ben, the store accepts thirty-three. That is correct, because Anna is still the newest writer.",
              "n": 8, "hi": ["m6"]},
         ]},
        {"part": 3, "title": "The counter is only as safe as one Redis",
         "chips": ["A table: `WHERE fence <= :t`", "Efficiency or correctness", "A failover can repeat a number"],
         "show": ALL, "set": dict(OUT, file={"total": "34"}),
         "code": {"title": "The store in a database table", "lines": cut("text",
             "UPDATE payout_files",
             "SET content = :c, fence = :t",
             "WHERE batch = :b AND fence <= :t")},
         "beats": [
             {"say": "In a database table, the store side is one condition. Zero rows changed means that a newer holder wrote.",
              "mark": ["file"], "line": [2], "notes": [["top", "0 rows: a newer holder", "plain"]]},
             {"say": "The counter gets no deadline, so it never goes back to zero. It must stay on a Redis that does not evict it.",
              "mark": ["mgr"]},
             {"say": "And it is only as safe as that one server. If the primary dies before the replica gets the last numbers, a number can come again.",
              "mark": ["deputy"], "move": [[MD, "msg", 0]], "notes": [["right", "the deputy: a replica", "sand"]]},
             {"say": "So ask one question about each lock. If a double run is only extra work, one Redis key with a token is sufficient.",
              "mark": ["mgr"], "notes": [["top", "efficiency: one key", "plain"]]},
             {"say": "Does a double run pay the shops two times? Then the store must check a fencing token, or a unique constraint must stop the second run.",
              "mark": ["file"], "notes": [["top", "correctness: the store checks", "mint"]]},
         ]},
        # ================= part 5: Redlock and the argument about it
        {"part": 4, "title": "A failover gives one pen to two cashiers",
         "chips": ["The primary crashes before the copy", "The replica becomes the primary", "Ben takes the same lock"],
         "flat": {"svg": SEQ_FAIL},
         "beats": [
             {"say": "The manager has a deputy, and the deputy copies each loan. In the code, the deputy is a replica.",
              "n": 0},
             {"say": "Anna takes the lock on the primary. The copy goes out to the replica.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "The primary crashes before the copy arrives.",
              "n": 3, "hi": ["m2"]},
             {"say": "The replica becomes the primary, without the key. That change is a failover.",
              "n": 4, "hi": ["m3"]},
             {"say": "Ben asks for the same lock, and he gets it. The Redis docs give this order themselves.",
              "n": 6, "hi": ["m4", "m5"]},
         ]},
        {"part": 4, "title": "Five offices still give no pen number",
         "chips": ["Redlock: `SET NX PX` on 5 primaries", "A lock with 3 of 5 yes votes", "No fencing token, timing assumed"],
         "callout": ["warn", "Rule", "For efficiency, one Redis is sufficient. For correctness, let the resource decide."],
         "show": ALL, "set": dict(OUT, file={"total": "34"}),
         "beats": [
             {"say": "Against a failover, the Redis docs offer Redlock. It runs five separate primaries that copy nothing to each other.",
              "mark": ["mgr", "deputy"], "notes": [["top", "Redlock: five offices", "sand"]]},
             {"say": "A client sends `SET NX PX` to each one. It holds the lock only if at least three say yes, in less time than the lease.",
              "voice": "A client sends set, N X, P X to each one. It holds the lock only if at least three say yes, in less time than the lease.",
              "mark": ["anna"], "move": [[AM, "req", 0], [AM, "back", 900, "back"]], "notes": [["left", "3 of 5 say yes", "plain"]]},
             {"say": "Martin Kleppmann argued that Redlock depends on timing: bounded delays, bounded pauses and bounded clock error.",
              "mark": ["mgr"], "notes": [["top", "it depends on timing", "danger"]]},
             {"say": "And its tokens are random, so they have no order. Redlock gives no fencing token.",
              "mark": ["pen"], "notes": [["top", "no fencing token", "danger"]]},
             {"say": "Salvatore Sanfilippo, who made Redis, replied that the clocks must only count at about the same speed. Now the Redis docs ask for fencing tokens, and Redisson deprecates RedLock.",
              "voice": "Salvatore Sanfilippo, who made Redis, replied that the clocks must only count at about the same speed. Now the Redis docs ask for fencing tokens, and Redisson deprecates Redlock.",
              "mark": ["mgr"]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker, Gradle and redis-cli", "13 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("text box1 box3 run_stubTest run_solutionTest",
             "docker compose -f env/redis.yml up -d --wait",
             "docker compose -f env/redis.yml exec redis redis-cli",
             "./gradlew :redis:test --tests 'sfz.dist.l05.*'",
             "13 tests completed, 13 failed",
             "labs/redis/src/main/java/sfz/dist/l05/RedisLock.java",
             "labs/redis/src/main/kotlin/sfz/dist/l05/PayoutLedger.kt",
             "RedisLockTest > a late release does not delete the ...",
             "BUILD SUCCESSFUL in 17s",
             "./gradlew :redis:demo -Pmain=sfz.dist.l05.demo.WatchdogDemo")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start Redis with Docker, and open `redis-cli` for the boxes.",
              "voice": "Now do it on your own computer. From the labs folder, start Redis with Docker, and open redis C L I for the boxes.",
              "line": [0, 1]},
             {"say": "Then run the lab tests with Gradle. On the test Mac, all 13 tests failed at first.",
              "voice": "Then run the lab tests with Gradle. On the test Mac, all thirteen tests failed at first.",
              "line": [2, 3]},
             {"say": "In `RedisLock.java`, write the acquire script, the release script and the extend. In `PayoutLedger.kt`, write the fenced write.",
              "voice": "In redis lock dot java, write the acquire script, the release script and the extend. In payout ledger dot K T, write the fenced write.",
              "line": [4, 5]},
             {"say": "Run the tests again. With the reference answer, all 13 tests passed in 17 seconds.",
              "voice": "Run the tests again. With the reference answer, all thirteen tests passed in seventeen seconds.",
              "line": [6, 7]},
             {"say": "Last, run `WatchdogDemo` with the demo task, and find the lowest time left on its first line.",
              "voice": "Last, run the watchdog demo with the demo task, and find the lowest time left on its first line.",
              "line": [8]},
         ]},
        {"part": 4, "title": "Back at night, each shop is paid one time",
         "chips": ["A token that the store checks", "Or a unique key, or a row lock", "A lock that fences nothing"],
         "show": ALL, "set": dict(OUT, file={"total": "34"}), "links": HIDE_D,
         "beats": [
             {"say": "Back at the night of `batch-118`. Anna's call ends, and she writes late with pen 33.",
              "voice": "Back at the night of batch one one eight. Anna's call ends, and she writes late with pen thirty-three.",
              "mark": ["anna"], "move": [[AT, "write", 0]], "notes": [["left", "33: refused", "danger"]]},
             {"say": "The file refuses her line. It keeps only the 4,210 payouts of Ben, and each shop gets paid one time.",
              "voice": "The file refuses her line. It keeps only the four thousand two hundred ten payouts of Ben, and each shop gets paid one time.",
              "mark": ["file"], "notes": [["top", "paid one time", "mint"]]},
             {"say": "If the job writes to PostgreSQL, a row lock or a unique key is often simpler than a Redis lock.",
              "voice": "If the job writes to Postgres, a row lock or a unique key is often simpler than a Redis lock.",
              "mark": ["file"]},
             {"say": "In your code, look for each scheduled job on more than one pod, and each lock that guards a payment.",
              "mark": ["anna", "ben"]},
             {"say": "Then ask one question: does the store check a fencing token?",
              "mark": ["file"], "notes": [["top", "does the store check it?", "sand"]]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    ok_ing = {"morning", "nothing", "thing", "string", "pending", "setting", "blocking", "during", "ring", "fencing", "timing"}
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
    out = ROOT / "content/story/dist-05.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
