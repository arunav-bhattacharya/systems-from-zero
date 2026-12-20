#!/usr/bin/env python3
"""The story video of dist-04, "Process pauses: when your own program stops the world": writes
content/story/dist-04.json (rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/dist04_stage.py):
the same video call, the same Ivy, Ben and Omar, the same shop ledger, collector and host machine, and it plays alone.

The plan:
- The place: your company records card payments, and each shop has a ledger. Only one worker may write it at a time. The workers meet on a video call.
- The people: Ivy (worker A) and Ben (worker B) run the same code; Omar lends the turn to write, a lease of 2 s (the lease service).
- The stake: Ivy checks her lease with 1.6 s left, her picture freezes for 3 s, and her old update lands at 4,530 ms, 1.4 s after her lease ran out, on top of 13 updates from Ben. Nobody gets an error.
- Steps 1 to 4 (part 1): the ledger, the lease and the stake; the check at 1,500 ms and the freeze at 1,520 ms; the late write at 4,530 ms, named check-then-act; a sequence diagram of the run.
- Steps 5 to 7 (part 2): the careful Ivy counts from the send, checks again before the send and keeps a margin; the same freeze, and she drops her update; a freeze at 1,562 ms, after her last check, still lands at 4,567 ms; the gap goes from 65 ms to 5 ms.
- Steps 8 and 9 (part 3): her own collector (the dish washer) stops each thread, also the renewer; G1 and its goal of 200 ms; ZGC under a millisecond in its log, and the thread still lost up to 58.5 ms.
- Steps 10 and 11 (part 4): the host machine stops her too: steal time, live migration, a CPU quota of 100 ms periods, SIGSTOP, a disk write (1.47 s of a 1.59 s pause at LinkedIn); kill -STOP in the lab box, and the stale write comes first.
- Steps 12 and 13 (part 5): DamageDemo: 3 s freezes give 1,282 stale writes, careful Ivy 88, about 14 times fewer; the margin adds nothing; a 10 s lease is safe up to 5 s freezes, gives 24 at 8 s, and makes Ben wait longer after a real crash.
- Steps 14 to 17 (part 6): each fix moves the line, 64 of 88 land on Ben's work; normal tests and the property tests; only the ledger can refuse; how to do it on your computer; the return.
- The first fix that fails: a careful Ivy who checks again before she sends. A freeze after her last check still gets through, and she still made 88 stale writes.
- The turn: nothing inside Ivy can stop her own late write. The ledger does not freeze with her and sees each write, so the ledger must refuse it (a number on each lease, the fencing token).
- The real thing: the output of TimelineDemo, GcPauseDemo and DamageDemo, the freeze script of the lab box, Careful in Policy.kt and clobbers in Damage.kt, in code panels; one sequence diagram; the lab commands.
- The cost or the limit: a margin adds nothing; a long lease makes each real crash cost more; the ledger of this lab still accepts each write.
- The return: the next week, Ivy freezes on the call again. In your code, look for a check and an act in two steps, and ask who refuses the late write.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from dist04_stage import STAGE          # noqa: E402
from flat import seq                    # noqa: E402

LAB = ROOT / "labs/sim/src"
RUN = ROOT / "brief/gen/runs/dist-04"   # the measured output of this computer
LESSON = json.loads((ROOT / "content/lessons/dist-04.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    c = t.get("code", {}) or {}
    return c.get("src", "") + "\n" + c.get("run", "") + "\n" + t.get("expect", "")


SRC = {
    "pol": (LAB / "solution/kotlin/sfz/dist/l04/Policy.kt").read_text(),
    "dmg": (LAB / "solution/kotlin/sfz/dist/l04/Damage.kt").read_text(),
    "world": (LAB / "solution/kotlin/sfz/dist/l04/World.kt").read_text(),
    "gc": (LAB / "demo/kotlin/sfz/dist/l04/demo/GcPauseDemo.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    "task": "cd labs\n" + LESSON["lab"]["run"],
}
for f in RUN.glob("*.txt"):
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


O_I, O_B, I_L, B_L = "oi", "ob", "il", "bl"
BASE = ["omar", "ivy", "ben", "ledger"]
START = {"ledger": {"rows": 5, "fresh": False}}

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: the freeze of Ivy (an hourglass next to her) and the clock of her lease (a stopwatch)
things["glass"] = {"kind": "Hourglass", "at": [-10, -10], "phone": None, "name": "Ivy's freeze"}
things["watch"] = {"kind": "Stopwatch", "at": [-10, -10], "phone": None, "name": "Ivy's lease clock",
                   "opts": {"value": 0.2}}

SEQ_RUN = seq(["Ivy", "Omar", "Ben", "Ledger"], [
    {"from": "Omar", "to": "Ivy", "label": "lease 1: 2 s", "kind": "async"},
    {"from": "Ivy", "to": "Ivy", "label": "1,500: 1.6 s left"},
    {"from": "Ivy", "to": "Ivy", "label": "1,520: frozen 3 s"},
    {"from": "Omar", "to": "Omar", "label": "3,105: lease 1 ends"},
    {"from": "Omar", "to": "Ben", "label": "lease 2", "kind": "async"},
    {"from": "Ben", "to": "Ledger", "label": "12 updates"},
    {"from": "Ivy", "to": "Ivy", "label": "4,520: runs again"},
    {"from": "Ivy", "to": "Ledger", "label": "update lands at 4,530"},
], label="One run: a check, a freeze of 3 s, a new lease for Ben, then the late write of Ivy")

STORY = {
    "slug": "dist-04", "lesson": "dist-04", "section": 0,
    "title": "Ivy freezes on the call, and her old update lands late",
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
        # ================= part 1: a check, a pause, then a late write
        {"part": 0, "title": "One shop ledger, one writer at a time",
         "chips": ["A lease of 2 s", "Renew below 1 s", "Two updates from one old balance"],
         "show": BASE, "set": START,
         "code": {"title": "World.kt", "lines": cut("world",
             "val ttlMs: Long = 2_000,",
             "val renewBelowMs: Long = 1_000,",
             "val tickMs: Long = 100,",
             "val workMs: Long = 60,",
             "val sendMs: Long = 5,")},
         "beats": [
             {"say": "Your company records card payments for shops. Each shop has a ledger, the list of each change to its balance.",
              "mark": ["ledger"], "notes": [["top", "one ledger per shop", "plain"]]},
             {"say": "Only one worker may write a ledger at a time. Else two updates can start from the same old balance.",
              "mark": ["ledger"], "notes": [["top", "one writer at a time", "plain"]]},
             {"say": "Ivy and Ben run the same code, and they meet on a video call. Omar lends the turn to write.",
              "mark": ["omar"], "move": [[O_I, "msg", 0]], "notes": [["top", "Omar lends the turn", "sand"]]},
             {"say": "In the code, the turn is a lease: a permission to act that runs out by itself. It lasts 2 s.",
              "voice": "In the code, the turn is a lease: a permission to act that runs out by itself. It lasts two seconds.",
              "mark": ["omar"], "line": [0], "notes": [["top", "a lease: 2 s", "sand"]]},
             {"say": "Ivy renews it below 1 s. Each 100 ms, she checks it, works 60 ms, and writes.",
              "voice": "Ivy renews it below one second. Each one hundred milliseconds, she checks it, works sixty milliseconds, and writes.",
              "mark": ["ivy"], "line": [1, 2, 3, 4], "move": [[I_L, "write", 0]]},
         ]},
        {"part": 0, "title": "Ivy checks, then her picture freezes",
         "chips": ["A check on a monotonic clock", "1.6 s left at 1,500 ms", "Frozen at 1,520 ms for 3 s"],
         "show": BASE + ["glass"], "set": START,
         "code": {"title": "Output of TimelineDemo", "lines": cut("run_timeline box1",
             "holder: naive; A stops at 1,520 ms...",
             "1,470 ms  ledger applies A's update...",
             "1,520 ms  A stops: a 3,000 ms pause begins",
             "3,160 ms  B holds lease 2...",
             "3,320 ms  ledger applies B's updates...")},
         "beats": [
             {"say": "At 1,500 ms, Ivy checks her lease: 1.6 s left. She starts her next update.",
              "voice": "At one thousand five hundred milliseconds, Ivy checks her lease: one point six seconds left. She starts her next update.",
              "mark": ["ivy"], "notes": [["top", "1,500 ms: 1.6 s left", "plain"]]},
             {"say": "At 1,520 ms, her picture freezes for 3 s. Make a guess: what does Ivy see?",
              "voice": "At one thousand five hundred twenty milliseconds, her picture freezes for three seconds. Make a guess: what does Ivy see?",
              "mark": ["glass"], "dim": ["ivy"], "line": [2], "notes": [["top", "frozen for 3 s", "danger"]]},
             {"say": "She sees nothing. From inside, a program runs with no break.",
              "mark": ["ivy"], "dim": ["ivy"]},
             {"say": "Omar does not wait. Lease 1 runs out at 3,105 ms, and Ben gets lease 2 at 3,160 ms.",
              "voice": "Omar does not wait. Lease one runs out at three thousand one hundred five milliseconds, and Ben gets lease two soon after.",
              "mark": ["omar"], "dim": ["ivy"], "line": [3], "move": [[O_B, "msg", 0]],
              "notes": [["top", "lease 2 goes to Ben", "plain"]]},
             {"say": "From 3,320 ms, Ben writes his updates, one each 100 ms.",
              "voice": "Then Ben writes his updates, one each one hundred milliseconds.",
              "mark": ["ben"], "dim": ["ivy"], "line": [4], "set": {"ledger": {"rows": 8, "fresh": True}},
              "move": [[B_L, "write", 0], [B_L, "write", 900]]},
         ]},
        {"part": 0, "title": "Her old update lands 1.4 s late",
         "chips": ["Check-then-act", "Applied at 4,530 ms", "On top of 13 updates from Ben"],
         "show": BASE + ["glass"], "set": dict(START, ledger={"rows": 8, "fresh": True}),
         "code": {"title": "Output of TimelineDemo", "lines": cut("run_timeline box1",
             "4,520 ms  A runs again...",
             "4,520 ms  A sees that lease 1 has run out",
             "4,530 ms  ledger applies A's update...",
             "...AFTER its lease ran out at 3,105 ms",
             "stale writes: 1; landed after a newer...")},
         "beats": [
             {"say": "At 4,520 ms, Ivy moves again. Her code goes on from the line where it stopped.",
              "voice": "At four thousand five hundred twenty milliseconds, Ivy moves again. Her code goes on from the line where it stopped.",
              "mark": ["ivy"], "line": [0], "remove": ["glass"]},
             {"say": "She finishes the old update and sends it. The ledger applies it at 4,530 ms.",
              "voice": "She finishes the old update and sends it. The ledger applies it at four thousand five hundred thirty milliseconds.",
              "mark": ["ledger"], "line": [2, 3], "set": {"ledger": {"rows": 9, "fresh": True}},
              "move": [[I_L, "write", 0]], "notes": [["top", "1.4 s after lease 1", "danger"]]},
             {"say": "That is 1.4 s after her lease ran out, on top of 13 updates from Ben. Nobody gets an error.",
              "voice": "That is one point four seconds after her lease ran out, on top of thirteen updates from Ben. Nobody gets an error.",
              "mark": ["ledger"], "line": [4], "notes": [["top", "a stale write, no error", "danger"]]},
             {"say": "Ivy sees that her lease is gone only at her next check, too late.",
              "mark": ["ivy"], "line": [1]},
             {"say": "This is check-then-act: a check and an act in two steps. Each lease and each lock has one.",
              "mark": ["ivy"], "notes": [["top", "check-then-act", "sand"]]},
         ]},
        {"part": 0, "title": "The order: check, freeze, new lease, late write",
         "chips": ["A check is true when it runs", "Omar gives the turn to Ben", "The ledger takes each write"],
         "flat": {"svg": SEQ_RUN},
         "beats": [
             {"say": "Here is the run from top to bottom. Omar gives Ivy lease 1, and she checks it with 1.6 s left.",
              "voice": "Here is the run from top to bottom. Omar gives Ivy lease one, and she checks it with one point six seconds left.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Then she freezes for 3 s. Her check was true when it ran, and it is old now.",
              "voice": "Then she freezes for three seconds. Her check was true when it ran, and it is old now.",
              "n": 3, "hi": ["m2"]},
             {"say": "Lease 1 runs out, and Omar gives lease 2 to Ben. Ben writes 12 updates.",
              "voice": "Lease one runs out, and Omar gives lease two to Ben. Ben writes twelve updates.",
              "n": 6, "hi": ["m3", "m4", "m5"]},
             {"say": "Then Ivy runs again, and her old update lands in the ledger.",
              "n": 8, "hi": ["m6", "m7"]},
             {"say": "Seen from outside, a program can stop between any two steps. So can one more check stop the late write?",
              "n": 8, "hi": ["m2", "m7"]},
         ]},
        # ================= part 2: a second check moves the gap
        {"part": 1, "title": "Careful Ivy counts from the send and checks twice",
         "chips": ["Count from the request", "Check again before the send", "Keep a margin"],
         "show": BASE + ["watch"], "set": START,
         "code": {"title": "Policy.kt", "lines": cut("pol",
             "class Careful(val marginMs: Long) :...",
             "override fun believedExpiry(...",
             "  ...= sentAt + ttlMs",
             "override fun mayStartWork(now: Long, ...",
             "  ...= believedExpiry - now >= marginMs",
             "override fun maySendWrite(now: Long, ...",
             "  ...= believedExpiry - now >= marginMs")},
         "beats": [
             {"say": "Ivy tries a first fix, and she becomes careful in three ways.",
              "mark": ["ivy"], "line": [0], "notes": [["top", "the careful worker", "sand"]]},
             {"say": "First, she counts her lease from the moment that she sent the request, not from the reply.",
              "mark": ["watch"], "line": [1, 2], "move": [[O_I, "msg", 0]], "notes": [["top", "count from the send", "plain"]]},
             {"say": "Omar starts the lease when the request arrives. So a count from the send can only end early.",
              "mark": ["omar"], "line": [1, 2]},
             {"say": "A reply that waited in the socket during a freeze looks fresh to a count from the reply. The lab test proved it.",
              "mark": ["watch"], "line": [1, 2]},
             {"say": "Second, she checks again after the work, right before she sends. Third, she keeps a margin of 200 ms.",
              "voice": "Second, she checks again after the work, right before she sends. Third, she keeps a margin of two hundred milliseconds.",
              "mark": ["ivy"], "line": [3, 4, 5, 6], "notes": [["top", "check twice, 200 ms margin", "plain"]]},
         ]},
        {"part": 1, "title": "The same freeze, and Ivy drops her update",
         "chips": ["A freeze during the work", "The check before the send fails", "0 stale writes"],
         "show": BASE + ["glass"], "set": START,
         "code": {"title": "TimelineDemo, careful", "lines": cut("box2",
             "holder: careful, 200 ms margin; ...",
             "4,520 ms  A runs again...",
             "4,520 ms  A drops its update...",
             "  ...the check before sending failed",
             "4,520 ms  A sees that lease 1 has run out",
             "stale writes: 0; landed after a newer...")},
         "beats": [
             {"say": "Now the same freeze of 3 s at 1,520 ms, with careful Ivy.",
              "voice": "Now the same freeze of three seconds, at the same moment, with careful Ivy.",
              "mark": ["glass"], "dim": ["ivy"], "line": [0]},
             {"say": "At 4,520 ms she moves again, and her check before the send fails.",
              "voice": "At four thousand five hundred twenty milliseconds she moves again, and her check before the send fails.",
              "mark": ["ivy"], "line": [1, 2, 3], "remove": ["glass"]},
             {"say": "Ivy drops the old update. The run has no stale write.",
              "mark": ["ledger"], "line": [5], "notes": [["top", "update dropped: 0 stale", "mint"]]},
             {"say": "So does the second check close the gap? Move the freeze by 42 ms.",
              "voice": "So does the second check close the gap? Move the freeze by forty-two milliseconds.",
              "mark": ["ivy"]},
         ]},
        {"part": 1, "title": "A freeze after the last check still lands",
         "chips": ["Frozen at 1,562 ms", "Applied at 4,567 ms", "The gap: 65 ms to 5 ms"],
         "show": BASE + ["glass"], "set": START,
         "code": {"title": "TimelineDemo, careful 1562", "lines": cut("run_timeline_careful1562 box2",
             "holder: careful, 200 ms margin; ...",
             "...A stops at 1,562 ms for 3,000 ms",
             "4,562 ms  A runs again...",
             "4,562 ms  A sees that lease 1 has run out",
             "4,567 ms  ledger applies A's update...",
             "...AFTER its lease ran out at 3,105 ms",
             "stale writes: 1; landed after a newer...")},
         "beats": [
             {"say": "Ivy passes her second check at 1,560 ms. Her write is now in the 5 ms of the send.",
              "voice": "Ivy passes her second check at one thousand five hundred sixty milliseconds. Her write is now in the five milliseconds of the send.",
              "mark": ["ivy"], "line": [0]},
             {"say": "At 1,562 ms, her picture freezes for 3 s.",
              "voice": "Two milliseconds later, her picture freezes for three seconds.",
              "mark": ["glass"], "dim": ["ivy"], "line": [1], "notes": [["top", "frozen after the check", "danger"]]},
             {"say": "At 4,567 ms, the ledger applies her update under lease 1 again.",
              "voice": "At four thousand five hundred sixty-seven milliseconds, the ledger applies her update under lease one again.",
              "mark": ["ledger"], "line": [4, 5, 6], "remove": ["glass"], "set": {"ledger": {"rows": 9, "fresh": True}},
              "move": [[I_L, "write", 0]], "notes": [["top", "stale write at 4,567 ms", "danger"]]},
             {"say": "The second check made the gap smaller, from 65 ms of work and send to 5 ms of send. It did not close it.",
              "voice": "The second check made the gap smaller, from sixty-five milliseconds of work and send to five of send. It did not close it.",
              "mark": ["ivy"], "notes": [["top", "gap: 65 to 5 ms", "plain"]]},
             {"say": "A lab test tries margins of 0, 200, 500 and 1,000 ms, and each one lets the write through. So what freezes Ivy?",
              "voice": "A lab test tries margins up to one thousand milliseconds, and each one lets the write through. So what freezes Ivy?",
              "mark": ["ivy"]},
         ]},
        # ================= part 3: the collector stops each thread
        {"part": 2, "title": "Her own collector stops each thread",
         "chips": ["Stop-the-world pause", "G1: a goal of 200 ms", "The renewer stops too"],
         "show": BASE + ["gc"], "set": START,
         "beats": [
             {"say": "Ivy's program makes objects and never frees them. A dish washer at the back cleans the plates.",
              "mark": ["gc"], "notes": [["top", "the dish washer", "sand"]]},
             {"say": "In the code, the dish washer is the garbage collector of the J V M. It frees the memory of objects that nobody can reach.",
              "mark": ["gc"]},
             {"say": "To do that safely, it stops each thread for a part of the work. That is a stop-the-world pause.",
              "mark": ["gc"], "set": {"gc": {"stop": True}}, "dim": ["ivy"],
              "notes": [["top", "stop the world", "danger"]]},
             {"say": "During the pause, no code of Ivy runs. That includes the thread that renews her lease.",
              "mark": ["ivy"], "set": {"gc": {"stop": True}}, "dim": ["ivy"],
              "notes": [["top", "the renewer stops too", "danger"]]},
             {"say": "G1 is the default collector. Its pause goal is 200 ms, a goal and not a promise.",
              "voice": "G one is the default collector. Its pause goal is two hundred milliseconds, a goal and not a promise.",
              "mark": ["gc"], "notes": [["top", "G1 goal: 200 ms", "plain"]]},
             {"say": "ZGC does its expensive work while the program runs, and stops threads for less than a millisecond. Is that the full story?",
              "voice": "Z G C does its expensive work while the program runs, and stops threads for less than a millisecond. Is that the full story?",
              "mark": ["gc"]},
         ]},
        {"part": 2, "title": "ZGC logs 0.016 ms; the thread loses more",
         "chips": ["`GcPauseDemo`, three JVMs", "ZGC log 0.016 ms, thread 6.8 ms", "Thread stalls up to 58.5 ms"],
         "show": BASE + ["gc"], "set": START,
         "code": {"title": "GcPauseDemo.kt and its output", "lines": cut("gc box3",
             "val t0 = System.nanoTime()",
             "Thread.sleep(1)",
             "lateness += (System.nanoTime() - t0)...",
             "collector   GC log: longest pause...",
             "Serial               382.173 ms...",
             "G1                    78.215 ms...",
             "ZGC                    0.016 ms...",
             "...0.016 ms                      6.8 ms")},
         "beats": [
             {"say": "The demo starts three J V Ms. Each has a heap of one gigabyte, with about three hundred megabytes of objects.",
              "mark": ["gc"]},
             {"say": "One thread sleeps 1 ms in a loop, and records how late it wakes. A late wake is time that it cannot run.",
              "voice": "One thread sleeps one millisecond in a loop, and records how late it wakes. A late wake is time that it cannot run.",
              "mark": ["ivy"], "line": [0, 1, 2], "notes": [["top", "measure from the thread", "plain"]]},
             {"say": "Serial stopped the thread for 331 to 437 ms in three runs. G1 stalled it for 89 to 137 ms.",
              "voice": "Serial stopped the thread for three hundred thirty-one to four hundred thirty-seven milliseconds in three runs. G one stalled it for eighty-nine to one hundred thirty-seven.",
              "mark": ["gc"], "line": [3, 4, 5], "set": {"gc": {"stop": True}}, "notes": [["top", "G1: up to 137 ms", "plain"]]},
             {"say": "The ZGC log showed 0.016 to 0.030 ms. The thread still stalled for 6.8 to 58.5 ms.",
              "voice": "The Z G C log showed less than a tenth of a millisecond. The thread still stalled for six point eight to fifty-eight point five milliseconds.",
              "mark": ["ivy"], "line": [6, 7], "notes": [["top", "ZGC thread: 58.5 ms", "danger"]]},
             {"say": "Other programs need the same cores, and the kernel decides who runs. So the log of the collector does not show all of it.",
              "mark": ["gc"]},
             {"say": "Measure the stall from inside your own thread. And the collector is not the only thing that freezes Ivy.",
              "mark": ["ivy"], "notes": [["top", "measure inside the thread", "mint"]]},
         ]},
        # ================= part 4: the machine can stop a program too
        {"part": 3, "title": "The host machine can freeze her too",
         "chips": ["Steal time, a CPU quota, `SIGSTOP`", "Quota period: 100 ms", "1.47 s of a 1.59 s pause"],
         "show": BASE + ["host"], "set": START,
         "beats": [
             {"say": "Ivy's laptop runs on a host machine, and the host can stop her too. None of it shows as a garbage collection.",
              "mark": ["host"], "dim": ["ivy"], "notes": [["top", "causes outside the JVM", "plain"]]},
             {"say": "On a shared machine, the S T column of top shows time that the hypervisor stole from the virtual machine.",
              "mark": ["host"], "dim": ["ivy"]},
             {"say": "Live migration usually stops a V M for much less than one second. The clock can also jump forward by up to about five seconds.",
              "mark": ["host"], "dim": ["ivy"]},
             {"say": "A CPU quota stops her threads until the next period of 100 ms. `SIGSTOP` stops her until `SIGCONT`.",
              "voice": "A C P U quota stops her threads until the next period of one hundred milliseconds. Sig stop stops her until sig cont.",
              "mark": ["host"], "dim": ["ivy"], "notes": [["top", "quota period: 100 ms", "plain"]]},
             {"say": "The disk can hide inside a pause. At LinkedIn, a log write took 1.47 s of a pause of 1.59 s.",
              "voice": "The disk can hide inside a pause. At LinkedIn, a log write took one point four seven seconds of a pause of one point five nine.",
              "mark": ["host"], "notes": [["top", "1.47 s: one log write", "danger"]]},
             {"say": "Background disk traffic blocked that write, so they moved the log to a faster disk. What does a frozen worker do?",
              "mark": ["host"]},
         ]},
        {"part": 3, "title": "Frozen by kill -STOP, the stale write comes first",
         "chips": ["`kill -STOP` for 4 s", "The stale write comes first", "PID 1 ignored `SIGSTOP`"],
         "show": BASE + ["host", "glass"], "set": START,
         "code": {"title": "Output in the lab box", "lines": cut("box4",
             "holding a 2 s lease",
             "stopped for 4 s",
             "STALE WRITE: checked with 1,161 ms left,...",
             "...wrote 2,859 ms late",
             "loop gap: 4,042 ms since the last turn",
             "lease lost: it ran out 2,880 ms ago",
             "PID 1 ignored SIGSTOP")},
         "beats": [
             {"say": "In the lab box, a small lease holder checks each 100 ms, works 80 ms, then writes. A kill command stops it for 4 s.",
              "voice": "In the lab box, a small lease holder checks each one hundred milliseconds, works eighty milliseconds, then writes. A kill command stops it for four seconds.",
              "mark": ["glass"], "dim": ["ivy"], "line": [0, 1], "notes": [["top", "kill -STOP for 4 s", "plain"]]},
             {"say": "Make a guess: which line comes first after the stop?",
              "mark": ["ivy"], "dim": ["ivy"]},
             {"say": "The stale write comes first. It checked with 1,161 ms left, and it wrote 2,859 ms late.",
              "voice": "The stale write comes first. It checked with one thousand one hundred sixty-one milliseconds left, and it wrote two thousand eight hundred fifty-nine milliseconds late.",
              "mark": ["ledger"], "line": [2, 3], "remove": ["glass"], "set": {"ledger": {"rows": 9, "fresh": True}},
              "move": [[I_L, "write", 0]], "notes": [["top", "the stale write: first", "danger"]]},
             {"say": "Only then does it see a gap of 4,042 ms, and then the lost lease.",
              "voice": "Only then does it see a gap of four thousand forty-two milliseconds, and then the lost lease.",
              "mark": ["ivy"], "line": [4, 5]},
             {"say": "The work that was under way finished before the program read its clock again. How often does this occur?",
              "mark": ["ivy"]},
         ]},
        # ================= part 5: careful workers, 14 times fewer
        {"part": 4, "title": "Careful Ivy writes late 14 times less",
         "chips": ["`DamageDemo`: freezes at random", "3 s freezes: 1,282, then 88", "Below 1 s: almost no harm"],
         "show": BASE, "set": START,
         "code": {"title": "Output of DamageDemo", "lines": cut("run_damage box5",
             "pause ms          naive     careful 0...",
             "500              2             0...",
             "1,000            141            10...",
             "3,000          1,282            88...",
             "8,000            951            74...")},
         "beats": [
             {"say": "The demo freezes both workers at random, about each 5 s. Each cell is 20 runs of ten virtual minutes.",
              "voice": "The demo freezes both workers at random, about each five seconds. Each cell is twenty runs of ten virtual minutes.",
              "mark": ["ivy", "ben"], "line": [0]},
             {"say": "Make a guess: with freezes of 3 s, how many stale writes does the careful Ivy make?",
              "voice": "Make a guess: with freezes of three seconds, how many stale writes does the careful Ivy make?",
              "mark": ["ivy"]},
             {"say": "The naive Ivy wrote late 1,282 times. The careful Ivy wrote late 88 times, about 14 times fewer.",
              "voice": "The naive Ivy wrote late one thousand two hundred eighty-two times. The careful Ivy wrote late eighty-eight times, about fourteen times fewer.",
              "mark": ["ledger"], "line": [3], "move": [[I_L, "write", 0], [I_L, "write", 700]],
              "notes": [["top", "naive 1,282, careful 88", "plain"]]},
             {"say": "Below 1 s, almost nothing goes wrong. Ivy renews below 1 s, so a shorter freeze ends in time.",
              "voice": "Below one second, almost nothing goes wrong. Ivy renews below one second, so a shorter freeze ends in time.",
              "mark": ["ivy"], "line": [1]},
             {"say": "The naive Ivy made 2 stale writes at 500 ms, from late replies. The count from the send removes them.",
              "voice": "The naive Ivy made two stale writes at five hundred milliseconds, from late replies. The count from the send removes them.",
              "mark": ["ivy"], "line": [1], "notes": [["top", "500 ms: careful 0", "mint"]]},
         ]},
        {"part": 4, "title": "A margin adds nothing; a long lease costs",
         "chips": ["Margins of 0, 200, 500 ms: 88", "10 s lease, 8 s freezes: 24", "Ben waits longer after a crash"],
         "show": BASE, "set": START,
         "code": {"title": "DamageDemo.kt", "lines": cut("box5",
             "\"careful 0\" to sweep(Careful(0),...",
             "\"careful 200\" to sweep(Careful(200),...",
             "\"careful 500\" to sweep(Careful(500),...",
             "val tenSeconds = Scenario(ttlMs = 10_000,",
             "  ...renewBelowMs = 5_000)",
             "\"careful, 10 s\" to sweep(Careful(200),...")},
         "beats": [
             {"say": "Margins of 0, 200 and 500 ms each gave 88 stale writes. So the margin adds nothing.",
              "voice": "Margins of zero, two hundred and five hundred milliseconds each gave eighty-eight stale writes. So the margin adds nothing.",
              "mark": ["ivy"], "line": [0, 1, 2], "notes": [["top", "every margin: 88", "danger"]]},
             {"say": "A freeze that hurts is longer than the rest of the lease, at least 1 s. A margin of 1 s leaves no time to work.",
              "voice": "A freeze that hurts is longer than the rest of the lease, at least one second. A margin of one second leaves no time to work.",
              "mark": ["ivy"]},
             {"say": "Then Omar lends a lease of 10 s, renewed below 5 s. Freezes of 3 and 5 s did no harm.",
              "voice": "Then Omar lends a lease of ten seconds, renewed below five seconds. Freezes of three and five seconds did no harm.",
              "mark": ["omar"], "line": [3, 4, 5], "move": [[O_I, "msg", 0]], "notes": [["top", "10 s lease: 0 stale", "mint"]]},
             {"say": "With freezes of 8 s, the long lease still gave 24 stale writes.",
              "voice": "With freezes of eight seconds, the long lease still gave twenty-four stale writes.",
              "mark": ["ledger"], "line": [5], "notes": [["top", "8 s freezes: 24 stale", "danger"]]},
             {"say": "And a long lease makes each real crash cost more. Ben waits up to 10 s to take over.",
              "voice": "And a long lease makes each real crash cost more. Ben waits up to ten seconds to take over.",
              "mark": ["ben"], "notes": [["top", "Ben waits 10 s", "danger"]]},
         ]},
        # ================= part 6: only the ledger can refuse it
        {"part": 5, "title": "Each fix moves the line, and 64 land",
         "chips": ["64 of 88 on Ben's work", "Normal tests do not freeze", "Property tests try random freezes"],
         "show": BASE, "set": START,
         "code": {"title": "Damage.kt", "lines": cut("dmg",
             "fun clobbers(run: RunResult): List<Write> {",
             "  var newest = 0",
             "  for (w in run.writes) {",
             "    if (w.leaseId < newest) out += w",
             "    newest = maxOf(newest, w.leaseId)",
             "  }")},
         "beats": [
             {"say": "Each fix moves the line. A freeze after the last check, longer than the rest of the lease, always gets its write through.",
              "mark": ["ivy"]},
             {"say": "Of the 88 stale writes of careful Ivy, 64 landed on top of Ben's newer work.",
              "voice": "Of the eighty-eight stale writes of careful Ivy, sixty-four landed on top of Ben's newer work.",
              "mark": ["ledger"], "set": {"ledger": {"rows": 9, "fresh": True}},
              "move": [[B_L, "write", 0], [I_L, "write", 700]], "notes": [["top", "64 on Ben's work", "danger"]]},
             {"say": "In the code, `clobbers` finds them. Lease ids grow, so a write with a smaller id than the newest is harm.",
              "voice": "In the code, the clobbers function finds them. Lease ids grow, so a write with a smaller id than the newest is harm.",
              "mark": ["ledger"], "line": [0, 1, 2, 3, 4]},
             {"say": "These fixes pass each normal test, because a normal test does not freeze for 3 s at the worst moment.",
              "voice": "These fixes pass each normal test, because a normal test does not freeze for three seconds at the worst moment.",
              "mark": ["ivy"]},
             {"say": "The property tests of the lab try random freezes. A freeze shorter than the margin, less the send and network time, gives no stale write.",
              "mark": ["ivy"], "notes": [["top", "random freezes in tests", "plain"]]},
         ]},
        {"part": 5, "title": "Only the ledger can refuse the late write",
         "chips": ["A check outside the worker", "This ledger accepts each write", "Next: a number on each lease"],
         "callout": ["warn", "Rule", "Only something that does not stop with the worker can refuse its write."],
         "show": BASE + ["glass"], "set": START,
         "code": {"title": "World.kt", "lines": cut("world",
             "...a ledger stores every write it receives.",
             "...The ledger checks nothing, which is...",
             "fun land(w: Write) {",
             "  writes += w")},
         "beats": [
             {"say": "Ivy cannot refuse her own late write. When she freezes, each check inside her freezes too.",
              "mark": ["glass"], "dim": ["ivy"]},
             {"say": "The ledger does not freeze with her, and it sees each write. So the ledger must check each write.",
              "mark": ["ledger"], "remove": ["glass"], "notes": [["top", "the ledger must say no", "mint"]]},
             {"say": "In this lab, the ledger checks nothing and accepts all of them. The lab measures the damage.",
              "mark": ["ledger"], "line": [1, 2, 3]},
             {"say": "The fix is a fencing token: Omar gives each lease a number that grows.",
              "mark": ["omar"], "move": [[O_B, "msg", 0]], "notes": [["top", "a number on each lease", "sand"]]},
             {"say": "The ledger refuses a write with a number below the highest one that it saw. How do you try all of this?",
              "mark": ["ledger"]},
         ]},
        {"part": 5, "title": "How to do it on your own computer",
         "chips": ["Gradle and the JDK", "15 tests fail, then pass", "Docker for the lab box"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box1 box4 run_stubtest run_solutiontest",
             "cd labs",
             "./gradlew -q :sim:demo -Pmain=sfz.dist.l04.demo.Timeline...",
             "docker compose -f env/labbox.yml run --rm box",
             "./gradlew :sim:test --tests 'sfz.dist.l04.*'",
             "15 tests completed, 15 failed",
             "labs/sim/src/main/kotlin/sfz/dist/l04/Damage.kt",
             "labs/sim/src/main/kotlin/sfz/dist/l04/Policy.kt",
             "...a pause after the last check gets through whatever...",
             "...the margin() PASSED",
             "BUILD SUCCESSFUL in 46s")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the timeline demo with Gradle.",
              "voice": "Now do it on your own computer. From the labs folder, run the timeline demo with Gradle.",
              "line": [0, 1]},
             {"say": "For the freeze, start the lab box with Docker, and paste the script of the lesson.",
              "line": [2]},
             {"say": "Then run the lab tests. On the test Mac, all 15 tests failed at first.",
              "voice": "Then run the lab tests. On the test Mac, all fifteen tests failed at first.",
              "line": [3, 4]},
             {"say": "Write `staleWrites`, `clobbers` and `sweep` in `Damage.kt`. Then write the three functions of `Careful` in `Policy.kt`.",
              "voice": "Write stale writes, clobbers and sweep in damage dot K T. Then write the three functions of careful in policy dot K T.",
              "line": [5, 6]},
             {"say": "With the reference answer, all 15 tests passed in 46 seconds. The test of a freeze after the last check passes too, because that write always gets through.",
              "voice": "With the reference answer, all fifteen tests passed in forty-six seconds. The test of a freeze after the last check passes too, because that write always gets through.",
              "line": [7, 8, 9]},
         ]},
        {"part": 5, "title": "Next week, Ivy freezes again",
         "chips": ["Check, then act", "Measure inside the thread", "Who refuses the late write?"],
         "show": BASE + ["glass"], "set": START,
         "beats": [
             {"say": "The next week, Ivy freezes on the call again. Her checks cut the damage, and her old update still leaves.",
              "mark": ["glass"], "dim": ["ivy"], "move": [[I_L, "write", 600]]},
             {"say": "Keep the checks of the careful worker. They made stale writes about 14 times rarer.",
              "voice": "Keep the checks of the careful worker. They made stale writes about fourteen times rarer.",
              "mark": ["ivy"], "remove": ["glass"], "notes": [["top", "keep the checks", "mint"]]},
             {"say": "In your code, look for check-then-act: a check of a lock or a lease, and then a write.",
              "mark": ["ivy"], "notes": [["top", "find check-then-act", "sand"]]},
             {"say": "Measure stalls from inside a thread. On cloud machines, read the S T column of top, and the quota counters of each container.",
              "mark": ["host"], "add": ["host"]},
             {"say": "Then ask one question of each write: who refuses it when it comes late?",
              "mark": ["ledger"], "remove": ["host"], "notes": [["top", "who refuses the late write?", "mint"]]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    ok_ing = {"fencing", "morning", "nothing", "thing", "something", "during", "string"}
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
    out = ROOT / "content/story/dist-04.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
