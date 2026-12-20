#!/usr/bin/env python3
"""The story video of cache-09, "Persistence and replication": writes content/story/cache-09.json (rules:
brief/STORY.md). It continues the stage of the lesson (brief/gen/cache09_stage.py): the same coffee shop, the same
people and the same objects, and it plays alone.

The plan:
- The place: your coffee shop. The payment notes of the day (the idempotency notes) are on a whiteboard: the memory of Redis.
- The people: Anna writes the board and says OK (the primary). Ben runs a second coffee shop with a copy (the replica). Three unnamed watchers come in the last part (the Sentinels).
- The stake: Anna says OK for payment 981, the lights go out, and the board is wiped. Each retry of the next 24 hours finds no note and charges again.
- Steps 1 to 3 (part 1): the wiped board; three copies that each trail memory (photo, notebook, second shop); the default save rules, aof_enabled:0, GET (nil) after a kill, "approved" after BGSAVE.
- Steps 4 to 6 (part 2): SAVE stops the counter (5 to 8 updates, the slowest as long as the save); BGSAVE with the trick of the recipe binder (fork, copy-on-write, atomic rename); the costs (a fork of 0.9 to 1.2 ms, 9.0 to 11.9 MB of copied pages) and the age of a photo.
- Steps 7 to 10 (part 3): the notebook by the door (appendonly yes); write() against fsync(); everysec after a kill of the process (last reply = counter); always (one write logged, no reply) and the dead machine (about 1 s, docs); the log grows and BGREWRITEAOF makes it small.
- Steps 11 to 13 (part 4): Ben's second shop (replicaof, a first photo, then the stream, asynchronous); the bookmark (ID and offset) and the backlog in a sequence diagram (4412 bytes, then lack of backlog); psync of the lab and the size of the backlog.
- Steps 14 to 16 (part 5): Anna faints before Ben has her last line; WAIT counts and undoes nothing; three watchers move the counter to Ben (+sdown, +odown, +switch-master, 4.6 to 5.1 s); ask a Sentinel, and keep the last defence outside Redis.
- Step 17: how to do it on your own computer. Step 18: the return.
- The first fix that fails: stop the counter and photograph the board (SAVE). Each customer waits almost half a second, and the photo is old at once.
- The turn: a photographer in the back with the trick of the recipe binder (BGSAVE), each change in the notebook too (the append-only file), and a second shop that copies each line from its bookmark (the replica).
- The real thing: CONFIG GET save, INFO persistence, the output of SnapshotDemo, the log box with its folder, INFO replication and the resync lines, ReplicationBacklog.psync, WAIT and the Sentinel log, in code panels.
- The cost or the limit: a fork stops the main thread and copied pages cost memory; everysec loses about a second on a dead machine; Anna can say OK and faint before Ben has the line, and WAIT undoes nothing.
- The return: the next time the lights go out, Anna rebuilds the board from the notebook, and Ben can take over. In your code, look for the note that must also live in the database, and read aof_enabled and connected_slaves.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from cache09_stage import STAGE        # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/redis/src"
LESSON = json.loads((ROOT / "content/lessons/cache-09.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try") or {}
    c = t.get("code", {}) or {}
    return c.get("src", "") + "\n" + (c.get("run") or "") + "\n" + t.get("expect", "") + "\n" + "\n".join(t.get("steps", []))


SRC = {
    "demo": (LAB / "demo/java/sfz/cache/l09/demo/SnapshotDemo.java").read_text(),
    "backlog": (LAB / "solution/kotlin/sfz/cache/l09/ReplicationBacklog.kt").read_text(),
    "probe": (LAB / "solution/java/sfz/cache/l09/CrashProbe.java").read_text(),
    "ptest": (LAB / "test/kotlin/sfz/cache/l09/CrashProbeTest.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "text": ("\n".join(s["body"] for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    # the measured runs of the lesson (brief/retrofit/cache-09.md, "Measured on the test Mac")
    # the command of the lab: the lesson says "from the labs folder"
    "task": "cd labs && ./gradlew :redis:test --tests 'sfz.cache.l09.*'",
    "retro": (ROOT / "brief/retrofit/cache-09.md").read_text().replace("`", ""),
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


A_B, A_N, B_C, A_R, W_A = "ab", "an", "bc", "ar", "wa"
BASE = ["anna", "board", "book", "camera"]
ALL = BASE + ["ben", "watch"]
BEN = {"sign": "copy", "skin": "deep", "hair": "#1f1a17", "shirt": "blue", "sleep": False}

things = json.loads(json.dumps(STAGE["things"]))
# the binder stands one cell further to the front than on the stage, so that it does not touch the name of Anna
things["binder"]["at"] = [7, -7]
COPY = BASE + ["ben"]


def S(board=("981: ok",), book=0, fresh=False, ben=None, flash=False):
    """The full state of the scene for one step, so nothing leaks from the step before."""
    d = {"board": {"rows": list(board), "torn": False}, "book": {"rows": book, "fresh": fresh},
         "camera": {"flash": flash}, "ben": dict(BEN, **(ben or {}))}
    return d


SEQ_PSYNC = seq(["Anna", "Ben"], [
    {"from": "Anna", "to": "Ben", "label": "the stream, offset 479", "kind": "async"},
    {"from": "Ben", "to": "Ben", "label": "a short break"},
    {"from": "Ben", "to": "Anna", "label": "PSYNC <ID> 479"},
    {"from": "Anna", "to": "Ben", "label": "accepted: 4412 bytes of backlog", "kind": "reply"},
    {"from": "Ben", "to": "Ben", "label": "a long break"},
    {"from": "Ben", "to": "Anna", "label": "PSYNC <ID> 6475"},
    {"from": "Anna", "to": "Ben", "label": "lack of backlog: full resync", "kind": "reply"},
    {"from": "Anna", "to": "Ben", "label": "a new photo, all the data", "kind": "async"},
], label="A replica asks to continue from its offset: a short break gets the missing bytes, a long one a full resync")

STORY = {
    "slug": "cache-09", "lesson": "cache-09", "section": 0,
    "title": "A wiped whiteboard, a notebook and a second shop: Redis persistence",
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
        # ================= part 1: what a restart forgets
        {"part": 0, "title": "Anna says OK, and the board is wiped",
         "chips": ["The notes live in memory", "`SET payment:981 approved`: OK", "A retry charges again"],
         "show": BASE, "set": S(board=()), "links": {A_N: "dashed"},
         "beats": [
             {"say": "Your coffee shop keeps the payment notes of the day on a whiteboard. Each note says that a payment is already done.",
              "mark": ["board"], "notes": [["top", "the payment notes", "sand"]]},
             {"say": "A customer pays, and Anna writes payment 981 as approved. Then she says OK.",
              "voice": "A customer pays, and Anna writes payment nine hundred eighty-one as approved. Then she says okay.",
              "mark": ["anna"], "set": {"board": {"rows": ["!981: ok"]}}, "move": [[A_B, "write", 0]]},
             {"say": "In the code, the board is the memory of Redis. Redis answers OK when a change is in memory.",
              "voice": "In the code, the board is the memory of Redis. Redis answers okay when a change is in memory.",
              "mark": ["board"], "notes": [["top", "board: the memory of Redis", "sand"]]},
             {"say": "Then the lights go out, and the board is wiped. An upgrade, a reboot or the out of memory killer does this.",
              "mark": ["board"], "set": {"board": {"rows": []}}, "notes": [["top", "the process dies", "danger"]]},
             {"say": "The customer app retries. Each retry of the next 24 hours finds no note, and charges the card again.",
              "voice": "The customer app retries. Each retry of the next twenty-four hours finds no note, and charges the card again.",
              "mark": ["board"], "notes": [["top", "no note: a second charge", "danger"]]},
         ]},
        {"part": 0, "title": "Three copies, and each one trails the board",
         "chips": ["Snapshot, log, replica", "`CONFIG GET save`, `INFO persistence`", "The default has no log"],
         "show": COPY, "set": S(board=()), "links": {A_N: "dashed"},
         "code": {"title": "at the redis-cli prompt", "lines": cut("box1",
             "CONFIG GET save",
             "1) \"save\"",
             "2) \"3600 1 300 100 60 10000\"",
             "INFO persistence",
             "rdb_changes_since_last_save:1",
             "aof_enabled:0")},
         "beats": [
             {"say": "A new process starts with only what a copy gives it. Redis has three copies.",
              "mark": ["anna"]},
             {"say": "A photo of the board is a snapshot, the file `dump.rdb`. The notebook by the door is a log of each change.",
              "voice": "A photo of the board is a snapshot, the file dump dot R D B. The notebook by the door is a log of each change.",
              "mark": ["camera"], "notes": [["top", "photo: snapshot, notebook: log", "sand"]]},
             {"say": "And Ben runs a second coffee shop that copies each change. That is a replica.",
              "mark": ["ben"], "notes": [["left", "second shop: a replica", "sand"]]},
             {"say": "Each copy trails the board. A crash loses each change that no copy holds yet.",
              "mark": ["board"], "notes": [["top", "the gap is the loss", "danger"]]},
             {"say": "The lab Redis printed three save rules of seconds and changed keys. For example, 10,000 changes in a minute start a photo.",
              "voice": "The lab Redis printed three save rules of seconds and changed keys. For example, ten thousand changes in a minute start a photo.",
              "mark": ["camera"], "line": [0, 1, 2]},
         ]},
        {"part": 0, "title": "A kill loses the write, a photo keeps it",
         "chips": ["`SIGKILL`, start, `GET`", "`(nil)`, then `\"approved\"`", "Fine for a cache, not for payments"],
         "show": BASE, "set": S(), "links": {A_N: "dashed"},
         "code": {"title": "at the redis-cli prompt", "lines": cut("box1",
             "SET payment:981 approved",
             "#   docker compose -f env/redis.yml kill ...",
             "GET payment:981",
             "(nil)",
             "BGSAVE",
             "Background saving started",
             "GET payment:981",
             "\"approved\"")},
         "beats": [
             {"say": "Also, `INFO persistence` printed `aof_enabled:0`. So the lab Redis keeps no log at all.",
              "voice": "Also, info persistence printed A O F enabled zero. So the lab Redis keeps no log at all.",
              "mark": ["book"], "notes": [["left", "aof_enabled:0", "danger"]]},
             {"say": "The box writes payment 981 and kills the process. Make a guess: what does the next `GET` print?",
              "voice": "The box writes payment nine hundred eighty-one and kills the process. Make a guess: what does the next get print?",
              "mark": ["board"], "line": [0, 1, 2], "set": {"board": {"rows": []}}},
             {"say": "It printed nil. Redis said OK and then lost the write, because no photo held it yet.",
              "voice": "It printed nil. Redis said okay and then lost the write, because no photo held it yet.",
              "mark": ["board"], "line": [3], "set": {"board": {"rows": []}}, "notes": [["top", "OK, then lost", "danger"]]},
             {"say": "Then the box writes the note, takes a photo with `BGSAVE`, and kills again. Now `GET` printed approved.",
              "voice": "Then the box writes the note, takes a photo with B G save, and kills again. Now get printed approved.",
              "mark": ["camera"], "line": [4, 5, 6, 7], "set": {"camera": {"flash": True}},
              "move": [[B_C, "heavy", 0]], "notes": [["right", "keys loaded: 1", "mint"]]},
             {"say": "For a cache, the loss is fine, because the cache fills again from the database. For payment notes, it is not.",
              "mark": ["anna"]},
         ]},
        # ================= part 2: SAVE, BGSAVE, fork and copy-on-write
        {"part": 1, "title": "A photo that stops the counter",
         "chips": ["`SAVE` on the one thread", "1,000,000 payments, 95 MB", "Each client waits"],
         "show": BASE, "set": S(), "links": {A_N: "dashed"},
         "code": {"title": "Output of SnapshotDemo", "lines": cut("box2",
             "loaded 1,000,000 payments, used_memory 95 MB",
             "SAVE:      422 ms; ...",
             "  ... updates done meanwhile:     6;",
             "  ... slowest update:   419 ms")},
         "beats": [
             {"say": "The first fix: Anna stops the counter and photographs the board herself. In the code, that is `SAVE`.",
              "voice": "The first fix: Anna stops the counter and photographs the board herself. In the code, that is the save command.",
              "mark": ["camera"], "set": {"camera": {"flash": True}}, "move": [[B_C, "heavy", 0]],
              "notes": [["top", "first fix: stop and photograph", "plain"]]},
             {"say": "Redis runs each command on one thread. So `SAVE` writes the file while each client waits.",
              "voice": "Redis runs each command on one thread. So the save command writes the file while each client waits.",
              "mark": ["anna"]},
             {"say": "The lab demo loaded 1,000,000 payments, 95 MB. A second thread changed payments while the main thread took the photo.",
              "voice": "The lab demo loaded one million payments, ninety-five megabytes. A second thread changed payments while the main thread took the photo.",
              "mark": ["board"], "line": [0]},
             {"say": "Make a guess: how many updates got through?",
              "mark": ["anna"]},
             {"say": "Only 5 to 8, in six runs. The save took 401 to 486 ms, and the slowest update waited as long.",
              "voice": "Only five to eight, in six runs. The save took four hundred one to four hundred eighty-six milliseconds, and the slowest update waited as long.",
              "mark": ["anna"], "line": [1, 2, 3], "set": {"camera": {"flash": False}},
              "notes": [["top", "the slowest waited 419 ms", "danger"]]},
         ]},
        {"part": 1, "title": "The recipe binder trick: copy a page first",
         "chips": ["`BGSAVE`: `fork()` and copy-on-write", "726 to 1,183 updates got through", "The slowest waited 2 to 20 ms"],
         "show": BASE + ["binder"], "set": S(), "links": {A_N: "dashed"},
         "code": {"title": "Output of SnapshotDemo", "lines": cut("box2",
             "BGSAVE:    498 ms; ...",
             "  ... updates done meanwhile:   866;",
             "  ... slowest update:     7 ms")},
         "beats": [
             {"say": "So Anna uses the trick of the recipe binder. Nobody copies the full binder.",
              "mark": ["binder"], "notes": [["right", "binder: copy-on-write", "sand"]]},
             {"say": "A cook who changes a page gets a copy of that one page. The photographer still sees the old page.",
              "mark": ["binder"]},
             {"say": "In the code, `BGSAVE` calls `fork()`. The fork copies the page table of the process, not its memory.",
              "voice": "In the code, B G save calls fork. The fork copies the page table of the process, not its memory.",
              "mark": ["camera"], "set": {"camera": {"flash": True}}, "move": [[B_C, "heavy", 0]]},
             {"say": "When Anna writes a page, the kernel first copies that one page for her. The child writes the old pages to a file.",
              "mark": ["board"], "set": {"board": {"rows": ["!981: ok"]}}, "move": [[A_B, "write", 0]]},
             {"say": "Now 726 to 1,183 updates got through. The slowest waited 2 to 20 ms.",
              "voice": "Now seven hundred twenty-six to one thousand one hundred eighty-three updates got through. The slowest waited two to twenty milliseconds.",
              "mark": ["anna"], "line": [0, 1, 2], "notes": [["top", "the counter stays open", "mint"]]},
         ]},
        {"part": 1, "title": "A fork costs a pause, pages and age",
         "chips": ["`latest_fork_usec`, `rdb_last_cow_size`", "Fork 0.9 to 1.2 ms; pages 9.0 to 11.9 MB",
                   "A photo is as old as its fork"],
         "show": BASE + ["binder"], "set": S(), "links": {A_N: "dashed"},
         "code": {"title": "SnapshotDemo.java", "lines": cut("demo box2",
             "stat(redis, \"stats\", \"latest_fork_usec\")",
             "stat(redis, \"persistence\",",
             "  \"rdb_last_cow_size\")",
             "fork took 1.1 ms, the child copied 9.5 MB",
             "of pages the parent changed meanwhile")},
         "beats": [
             {"say": "When the file is complete, it replaces `dump.rdb` with an atomic rename. A crash leaves the old file, never half of a new one.",
              "voice": "When the file is complete, it replaces dump dot R D B with an atomic rename. A crash leaves the old file, never half of a new one.",
              "mark": ["camera"], "notes": [["top", "an atomic rename", "mint"]]},
             {"say": "Two costs stay. The fork itself stops the main thread: 0.9 to 1.2 ms for 95 MB.",
              "voice": "Two costs stay. The fork itself stops the main thread: zero point nine to one point two milliseconds for ninety-five megabytes.",
              "mark": ["anna"], "line": [0, 3]},
             {"say": "The docs warn: with a very big dataset on a slow CPU, the stop can last a second.",
              "voice": "The docs warn: with a very big dataset on a slow C P U, the stop can last a second.",
              "mark": ["anna"], "notes": [["top", "up to a second", "danger"]]},
             {"say": "And each changed page is a copy: 9.0 to 11.9 MB in these runs. Leave memory for them above `maxmemory`.",
              "voice": "And each changed page is a copy: nine to almost twelve megabytes in these runs. Leave memory for them above max memory.",
              "mark": ["binder"], "line": [1, 2, 3, 4]},
             {"say": "A photo is only as new as its fork. With the default rules, a busy server loses up to a minute, and a quiet one up to an hour.",
              "mark": ["camera"], "notes": [["top", "a minute to an hour", "danger"]]},
         ]},
        # ================= part 3: the append-only file and fsync
        {"part": 2, "title": "Each change also goes in the notebook",
         "chips": ["`appendonly yes`", "`write()`, then `fsync()`", "A write is not yet on the disk"],
         "show": BASE, "set": S(book=3), "links": {},
         "code": {"title": "in a terminal", "lines": cut("box3",
             "docker run -d --name sfz-aof -m 128m ...",
             "  ... --appendonly yes ...",
             "  ... --appendfsync everysec")},
         "beats": [
             {"say": "So Anna also writes each change in the notebook by the door. A wiped board is rebuilt from it.",
              "mark": ["book"], "set": {"book": {"rows": 4, "fresh": True}},
              "move": [[A_B, "write", 0], [A_N, "write", 300]], "notes": [["top", "notebook: the append-only file", "sand"]]},
             {"say": "In the code, that is `appendonly yes`. Redis appends each command that changes data, and runs the log again at start.",
              "voice": "In the code, that is append only yes. Redis appends each command that changes data, and runs the log again at start.",
              "mark": ["book"], "line": [0, 1]},
             {"say": "But a write to a file is not yet on the disk. The call `write()` only puts the bytes in the page cache of the kernel.",
              "voice": "But a write to a file is not yet on the disk. The call write only puts the bytes in the page cache of the kernel.",
              "mark": ["book"], "notes": [["left", "write(): the page cache", "plain"]]},
             {"say": "The call `fsync()` waits until the disk holds them. The setting `appendfsync` decides when Redis calls it.",
              "voice": "The call F sync waits until the disk holds them. The setting append F sync decides when Redis calls it.",
              "mark": ["book"], "notes": [["left", "fsync(): the disk", "mint"]]},
             {"say": "Redis writes to the log before it sends the replies. The default, `everysec`, calls `fsync()` once a second, on a thread.",
              "voice": "Redis writes to the log before it sends the replies. The default, every sec, calls F sync once a second, on a thread.",
              "mark": ["book"], "line": [1]},
         ]},
        {"part": 2, "title": "A killed process loses nothing from the notebook",
         "chips": ["A loop of `INCR` for 3 seconds", "Last reply equals the counter", "No log: the counter is empty"],
         "show": BASE, "set": S(board=("84849",), book=6), "links": {},
         "code": {"title": "in a terminal", "lines": cut("box3",
             "docker exec -d sfz-aof sh -c 'redis-cli ...",
             "  ... -r 1000000 INCR payments:settled ...",
             "sleep 3; docker kill -s KILL sfz-aof; ...",
             "  ... docker start sfz-aof; sleep 1",
             "97554",
             "97554")},
         "beats": [
             {"say": "Now the box counts payments with `INCR` for 3 seconds, and then it kills the process.",
              "voice": "Now the box counts payments with an increment command for three seconds, and then it kills the process.",
              "mark": ["board"], "line": [0, 1, 2, 3], "move": [[A_B, "write", 0], [A_N, "write", 300]]},
             {"say": "Make a guess: is the counter after the restart lower than the last reply?",
              "mark": ["board"]},
             {"say": "No. In each of three runs, the two were equal: 84849 and 84849, for example.",
              "voice": "No. In each of three runs, the two were equal: eighty-four thousand eight hundred forty-nine, and the same number again.",
              "mark": ["board"], "line": [4, 5], "notes": [["right", "84849 and 84849", "mint"]]},
             {"say": "Only the process died. The kernel still held the page cache, and it wrote the bytes to disk later.",
              "mark": ["book"]},
             {"say": "With no log and no snapshot, the same kill left the counter empty.",
              "mark": ["board"], "set": {"board": {"rows": []}}, "notes": [["top", "no log: empty", "danger"]]},
         ]},
        {"part": 2, "title": "Choose the fsync by the crash you expect",
         "chips": ["`always`, `everysec`, `no`", "Machine dies: about 1 second, or 30", "`always`: far fewer replies"],
         "show": BASE, "set": S(board=("12163",), book=6), "links": {},
         "flat": {"code": {"title": "CrashProbeTest.kt, and the docs", "lines": cut("ptest text",
             "appendfsync always loses nothing that was acknowledged",
             "appendfsync everysec loses nothing when only the process...",
             "appendfsync no loses nothing when only the process dies...",
             "",
             "| always | before the replies | nothing lost |",
             "| everysec, the default |",
             "  ... once a second, on a thread | about 1 second |",
             "| no | when the kernel decides | Linux: about 30 seconds |")}},
         "beats": [
             {"say": "The three tests of the lab say it. If only the process dies, each setting loses nothing.",
              "line": [0, 1, 2]},
             {"say": "A dead machine is different, because the page cache dies with it. The docs give the loss for each setting.",
              "line": [4, 5, 6, 7]},
             {"say": "With `always`, Redis calls `fsync()` before the replies, and loses nothing. With `everysec`, it loses about one second.",
              "voice": "With always, Redis calls F sync before the replies, and loses nothing. With every sec, it loses about one second.",
              "line": [4, 5]},
             {"say": "With `no`, the kernel decides. On Linux, that is about 30 seconds.",
              "voice": "With no, the kernel decides. On Linux, that is about thirty seconds.",
              "line": [7]},
             {"say": "The price of `always`: the loop got only 12,162 to 13,126 replies. And the counter was one higher than the last reply.",
              "voice": "The price of always: the loop got only about twelve to thirteen thousand replies. And the counter was one higher than the last reply.",
              "line": [4]},
         ]},
        {"part": 2, "title": "The notebook grows, and a rewrite shrinks it",
         "chips": ["`BGREWRITEAOF`", "3,609,521 bytes, then 117", "Automatic past 64 MB, doubled"],
         "show": BASE, "set": S(board=("97554",), book=6, fresh=True), "links": {},
         "code": {"title": "ls -l /data/appendonlydir", "lines": cut("box3",
             "3609521 ... appendonly.aof.1.incr.aof",
             "redis-cli BGREWRITEAOF",
             "...append only file rewriting started",
             "117 ... appendonly.aof.2.base.rdb",
             "  0 ... appendonly.aof.2.incr.aof")},
         "beats": [
             {"say": "With always, one write was in the log, and its reply never arrived. A retry must expect that.",
              "voice": "With always, one write was in the log, and its reply never arrived. A retry must expect that.",
              "mark": ["book"], "notes": [["left", "logged, no reply", "danger"]]},
             {"say": "The notebook grows with each change. For one counter, the box made an increment file of 3,609,521 bytes.",
              "voice": "The notebook grows with each change. For one counter, the box made an increment file of about three point six million bytes.",
              "mark": ["book"], "line": [0], "set": {"book": {"rows": 8, "fresh": False}}},
             {"say": "`BGREWRITEAOF` forks a child that writes the current data as a new base file.",
              "voice": "B G rewrite A O F forks a child that writes the current data as a new base file.",
              "mark": ["book"], "line": [1, 2]},
             {"say": "After it, the base file had 117 bytes, and the increment file had 0.",
              "voice": "After it, the base file had one hundred seventeen bytes, and the increment file had zero.",
              "mark": ["book"], "line": [3, 4], "set": {"book": {"rows": 1, "fresh": True}},
              "notes": [["left", "base: 117 bytes", "mint"]]},
             {"say": "Redis does this by itself when the log doubles past 64 MB. But what if the machine never comes back?",
              "voice": "Redis does this by itself when the log doubles past sixty-four megabytes. But what if the machine never comes back?",
              "mark": ["anna"]},
         ]},
        # ================= part 4: the replica, its offset and the backlog
        {"part": 3, "title": "Ben's second shop follows each change",
         "chips": ["`replicaof primary 6379`", "A first photo, then a stream", "Asynchronous: always a little behind"],
         "show": COPY, "set": S(book=6), "links": {W_A: "hide"},
         "code": {"title": "from the labs folder", "lines": cut("box4",
             "ha exec primary redis-cli INFO replication",
             "role:master",
             "connected_slaves:1",
             "slave0:ip=replica,port=6379,state=online...",
             "repl_backlog_size:1048576",
             "ha exec replica redis-cli SET ...",
             "READONLY You can't write against a read...")},
         "beats": [
             {"say": "For the day the machine is gone, Ben runs a second coffee shop with a copy of the board.",
              "mark": ["ben"], "notes": [["left", "Ben's shop: the replica", "sand"]]},
             {"say": "In the code, `replicaof primary 6379` makes a Redis a replica. A replica is a read-only copy that follows the primary.",
              "voice": "In the code, replica of primary six three seven nine makes a Redis a replica. A replica is a read-only copy that follows the primary.",
              "mark": ["ben"], "line": [0, 1, 2, 3]},
             {"say": "The first copy is a full photo. A forked child sends it over the network.",
              "mark": ["ben"], "move": [[A_R, "heavy", 0]]},
             {"say": "After that, Anna sends each change as a stream. She does not wait for Ben, so Ben is always a little behind.",
              "mark": ["anna"], "move": [[A_R, "msg", 0], [A_R, "msg", 700], [A_R, "msg", 1400]],
              "notes": [["top", "asynchronous replication", "plain"]]},
             {"say": "A write on Ben fails with a read-only error. Redis still says master and slave in its output.",
              "mark": ["ben"], "line": [5, 6], "notes": [["left", "READONLY error", "danger"]]},
         ]},
        {"part": 3, "title": "Ben continues from his bookmark, or starts again",
         "chips": ["`PSYNC <ID> <offset>`", "4412 bytes, then a full resync", "The backlog is 1 MB"],
         "flat": {"svg": SEQ_PSYNC},
         "beats": [
             {"say": "Ben keeps a bookmark at the last line that he copied. In the code, the bookmark is an ID and an offset.",
              "n": 1, "hi": ["m0"]},
             {"say": "The ID is a random name of 40 characters for the history. The offset counts each byte of the stream.",
              "voice": "The ID is a random name of forty characters for the history. The offset counts each byte of the stream.",
              "n": 1, "hi": ["m0"]},
             {"say": "Anna keeps the newest bytes in memory, 1 MB by default. That is the backlog.",
              "voice": "Anna keeps the newest bytes in memory, one megabyte by default. That is the backlog.",
              "n": 1, "hi": ["p:Anna"]},
             {"say": "After a short break, Ben sends his ID and offset. Anna sent only 4412 bytes from the backlog.",
              "voice": "After a short break, Ben sends his ID and offset. Anna sent only four thousand four hundred twelve bytes from the backlog.",
              "n": 4, "hi": ["m1", "m2", "m3"]},
             {"say": "After a long break, the bytes after his offset were gone. Ben got a full resync: a new fork and all the data again.",
              "n": 8, "hi": ["m4", "m5", "m6", "m7"]},
         ]},
        {"part": 3, "title": "Size the backlog for the longest break",
         "chips": ["`ReplicationBacklog.psync`", "`sync_partial_ok:1`, `sync_full:2`", "Rate times break: 120 MB"],
         "show": COPY, "set": S(book=6), "links": {W_A: "hide"},
         "code": {"title": "ReplicationBacklog.kt", "lines": cut("backlog",
             "val inBacklog = replicaOffset in",
             "  (offset - backlog.length)..offset",
             "if (!sameHistory || !inBacklog)",
             "  return PsyncReply.FullResync(...",
             "    replId, offset)",
             "return PsyncReply.Continue(",
             "  backlog.substring(backlog.length -",
             "    missing))")},
         "beats": [
             {"say": "The lab models the backlog. Ben can continue when his offset is still inside the backlog.",
              "mark": ["anna"], "line": [0, 1]},
             {"say": "If the history or the offset does not match, Anna answers with a full resync.",
              "mark": ["anna"], "line": [2, 3, 4], "move": [[A_R, "heavy", 0]]},
             {"say": "Else Ben gets only the bytes that he missed, the last ones of the backlog.",
              "mark": ["ben"], "line": [5, 6, 7], "move": [[A_R, "msg", 0]]},
             {"say": "On the test Mac, the stats showed one partial resync and two full ones, with the first copy at start.",
              "mark": ["ben"], "notes": [["left", "sync_partial_ok:1", "plain"]]},
             {"say": "So size the backlog as the rate of the stream times the longest break. At 2 MB a second, 60 seconds needs 120 MB.",
              "voice": "So size the backlog as the rate of the stream times the longest break. At two megabytes a second, sixty seconds needs one hundred twenty megabytes.",
              "mark": ["anna"], "notes": [["top", "120 MB for 60 s", "mint"]]},
         ]},
        # ================= part 5: WAIT, Sentinel, the last defence
        {"part": 4, "title": "Anna faints before Ben has the line",
         "chips": ["`WAIT 1 1000`", "`(integer) 0` after 1.05 s", "`WAIT` undoes nothing"],
         "show": COPY, "set": S(book=6, ben={"sleep": True}), "links": {W_A: "hide"},
         "code": {"title": "at the primary prompt", "lines": cut("box5",
             "SET payment:984 approved",
             "WAIT 1 1000",
             "OK",
             "(integer) 0",
             "(1.05s)",
             "GET payment:984",
             "\"approved\"")},
         "beats": [
             {"say": "Here is the hole: Anna says OK and faints before the stream reaches Ben. Ben takes over without the write.",
              "voice": "Here is the hole: Anna says okay and faints before the stream reaches Ben. Ben takes over without the write.",
              "mark": ["ben"], "links": {A_R: "dashed"}, "notes": [["top", "OK, and no copy", "danger"]]},
             {"say": "`WAIT 1 500` blocks until 1 replica has the earlier writes of this connection. Or it stops after 500 ms.",
              "voice": "Wait one five hundred blocks until one replica has the earlier writes of this connection. Or it stops after five hundred milliseconds.",
              "mark": ["anna"], "line": [1]},
             {"say": "The box froze Ben and asked for one copy. Make a guess: what does the wait return?",
              "mark": ["ben"], "line": [0, 1]},
             {"say": "It returned 0 after 1.05 seconds. And `GET` still returned approved, because `WAIT` undoes nothing.",
              "voice": "It returned zero after one point zero five seconds. And get still returned approved, because the wait undoes nothing.",
              "mark": ["anna"], "line": [3, 4, 5, 6], "notes": [["left", "0 replicas, still OK", "danger"]]},
             {"say": "A wait from a new connection returned 1 at once, with Ben still frozen. It counts only the writes of its own connection.",
              "voice": "A wait from a new connection returned one at once, with Ben still frozen. It counts only the writes of its own connection.",
              "mark": ["ben"]},
         ]},
        {"part": 4, "title": "Three watchers move the counter to Ben",
         "chips": ["Three Sentinels, a quorum of 2", "`+switch-master` after 4.6 to 5.1 s", "A failover can lose a write"],
         "show": ALL, "set": S(book=6), "links": {},
         "code": {"title": "the log of sentinel-1", "lines": cut("box5",
             "+sdown master payments primary 6379",
             "+odown master payments primary 6379 ...",
             "  ... #quorum 3/2",
             "+switch-master payments primary 6379 ...",
             "  ... replica 6379")},
         "beats": [
             {"say": "Now three watchers stand by and ping Anna. In the code, each watcher is a Sentinel.",
              "mark": ["watch"], "move": [[W_A, "ping", 0], [W_A, "ping", 600], [W_A, "ping", 1200]],
              "notes": [["right", "watchers: three Sentinels", "sand"]]},
             {"say": "The box froze Anna. After 3,000 ms with no good reply, one watcher marked her down.",
              "voice": "The box froze Anna. After three thousand milliseconds with no good reply, one watcher marked her down.",
              "mark": ["watch"], "dim": ["anna"], "line": [0]},
             {"say": "When 2 of the 3 agree, she is down for the group. The failover itself needs the vote of a majority.",
              "voice": "When two of the three agree, she is down for the group. The failover itself needs the vote of a majority.",
              "mark": ["watch"], "dim": ["anna"], "line": [1, 2], "notes": [["right", "quorum: 2 of 3", "plain"]]},
             {"say": "Then they make Ben the primary. In three runs, that came 4.6 to 5.1 seconds after the pause.",
              "voice": "Then they make Ben the primary. In three runs, that came about five seconds after the pause.",
              "mark": ["ben"], "dim": ["anna"], "line": [3, 4], "set": {"ben": {"sign": "primary"}},
              "notes": [["left", "Ben: the new primary", "mint"]]},
             {"say": "When Anna came back, the watchers made her a copy of Ben. A side of a split with one watcher promotes nothing.",
              "mark": ["anna"], "set": {"ben": {"sign": "primary"}}, "links": {A_R: "hide"}},
         ]},
        {"part": 4, "title": "Ask a watcher, and keep a defence outside",
         "chips": ["`SENTINEL get-master-addr-by-name`", "The answer: `replica`, `6379`", "`appendonly yes` still loses writes"],
         "show": ALL, "set": S(book=6, ben={"sign": "primary"}), "links": {A_R: "hide"},
         "code": {"title": "in a second terminal", "lines": cut("box5",
             "docker compose -f env/redis-ha.yml exec ...",
             "  sentinel-1 redis-cli -p 26379 ...",
             "  SENTINEL get-master-addr-by-name payments")},
         "beats": [
             {"say": "So your program asks a watcher for the address of the primary. It asks again when its connections fail.",
              "mark": ["watch"], "line": [0, 1, 2], "notes": [["right", "answer: replica, 6379", "plain"]]},
             {"say": "The usual mistake is to think that the notebook means no loss. It means no loss when the process dies.",
              "mark": ["book"], "notes": [["top", "name the crash first", "danger"]]},
             {"say": "A dead machine can lose about a second, and a failover loses the writes that Ben did not get yet.",
              "mark": ["ben"]},
             {"say": "So the last defence for payments lives outside Redis: the key at the payment provider, or the database.",
              "mark": ["anna"], "notes": [["top", "the last defence: outside", "mint"]]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker and Gradle", "17 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box1 box2 box4 retro",
             "cd labs",
             "docker compose -f env/redis.yml up -d --wait",
             "alias ha='docker compose -f env/redis-ha.yml'",
             "ha up -d --wait",
             "./gradlew :redis:test --tests 'sfz.cache.l09.*'",
             "17 tests completed, 17 failed",
             "redis/src/main/kotlin/sfz/cache/l09/ReplicationBacklog.kt",
             "redis/src/main/java/sfz/cache/l09/CrashProbe.java",
             "CrashProbeTest 8/8, ReplicationBacklogTest 9/9",
             "./gradlew :redis:demo -Pmain=sfz.cache.l09.demo.SnapshotDemo")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start Redis with Docker, and the primary, the replica and the Sentinels too.",
              "voice": "Now do it on your own computer. From the labs folder, start Redis with Docker, and the primary, the replica and the Sentinels too.",
              "line": [0, 1, 2, 3]},
             {"say": "Run the lab tests with Gradle. On the test Mac, all 17 tests failed at first.",
              "voice": "Run the lab tests with Gradle. On the test Mac, all seventeen tests failed at first.",
              "line": [4, 5]},
             {"say": "Write `feed`, `psync` and `promote` of the backlog, then the crash probe with its snapshot.",
              "voice": "Write feed, P sync and promote of the backlog, then the crash probe with its snapshot.",
              "line": [6, 7]},
             {"say": "Run the tests again. With the reference answer, all 17 passed: 8 for the probe and 9 for the backlog.",
              "voice": "Run the tests again. With the reference answer, all seventeen passed: eight for the probe and nine for the backlog.",
              "line": [8]},
             {"say": "Last, run the snapshot demo, and compare the slowest update of the two kinds of photo.",
              "line": [9]},
         ]},
        {"part": 4, "title": "Back at the shop, the note survives",
         "chips": ["Log, replica, a check outside", "`INFO persistence`, `INFO replication`", "A cache needs no copy"],
         "show": ALL, "set": S(board=(), book=6, fresh=True), "links": {},
         "code": {"title": "on a Redis that you own", "lines": cut("text",
             "INFO persistence",
             "aof_enabled",
             "rdb_last_bgsave_status",
             "INFO replication",
             "connected_slaves")},
         "beats": [
             {"say": "The lights go out again, and the board is wiped. Anna reads the notebook, and payment 981 is back.",
              "voice": "The lights go out again, and the board is wiped. Anna reads the notebook, and payment nine hundred eighty-one is back.",
              "mark": ["board"], "set": {"board": {"rows": ["!981: ok"]}}, "move": [[A_N, "write", 0]],
              "notes": [["top", "the note survives", "mint"]]},
             {"say": "And if the shop is gone, Ben and the watchers take over in about five seconds.",
              "mark": ["ben"], "move": [[W_A, "ping", 0]]},
             {"say": "On a Redis that you own, read `aof_enabled` and `rdb_last_bgsave_status`. Then read the number of replicas.",
              "voice": "On a Redis that you own, read A O F enabled and R D B last B G save status. Then read the number of replicas.",
              "mark": ["book"], "line": [0, 1, 2, 3, 4]},
             {"say": "For each setting, name the crash that it survives. A Redis used only as a cache can keep no copy.",
              "mark": ["camera"]},
             {"say": "In your code, look for each note that must also live in the database, or at the payment provider.",
              "mark": ["board"], "notes": [["top", "which note must live elsewhere?", "sand"]]},
         ]},
    ],
}

OK_ING = {"morning", "nothing", "thing", "string", "pending", "setting", "blocking", "ping"}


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
                elif "show" in st and k not in st["show"] + bt.get("add", []):
                    bad.append(f"step {s + 1} beat {b + 1}: {k} is marked and not shown")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/cache-09.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
