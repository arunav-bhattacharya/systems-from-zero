#!/usr/bin/env python3
"""The story video of os-05, "Locks at the OS level: futexes and deadlock": writes content/story/os-05.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/os05_stage.py): the same cafe till, the same
cashiers, the same pens and the same manager, and it plays alone.

The plan:
- The place: the till of your cafe at the morning rush. Anna and Ben add each sale to one shop tally (ACC-1001), and one pen in a holder is its lock. The manager in the back office is the kernel.
- The people: Anna and Ben, the two cashiers (two threads). The manager has no name.
- The stake: first both cashiers write the tally at once; later the whole till stops in silence, with no error and no CPU alarm.
- Steps 1 to 6 (part 1): one tally and one pen; a look and a grab in two moves let both in (the critical section); one CAS does both (casa, compareAndSet); a loop on CAS burns the turn (a spinlock); one system call costs 156 to 162 ns, one lock pair 8 ns; four threads take 18 to 20 times as long, with sys over user.
- Steps 7 to 10 (part 2): a free pen costs the manager nothing (the futex word, 1 futex call); the sticky note with 2, FUTEX_WAIT and FUTEX_WAKE; a sequence diagram of the lost wake-up and EAGAIN; the counts of a crowd (3,495 to 4,146 calls, LockCounter).
- Steps 11 to 13 (part 3): a refund of 120 and a payment of 80 need two pens; each holds one and waits (still waiting after 3 s: deadlock); the kernel sees two sleepers at 0.0% CPU in futex_wait_queue, the JVM sees the loop.
- Steps 14 to 17 (part 4): the four conditions; one lock order (2 of 6 orders deadlock, ordered 0 of 2); tryLock with a random wait and the livelock; all locks at once, no lock, and why a fair lock does not help.
- Steps 18 and 19 (part 5): the wait-for graph from the jstack dump (d30 and d78); the lab search (edges, findCycle), Object.wait is not a lock wait, the deadlock_timeout of PostgreSQL.
- Steps 20 and 21 (all parts): how to do it on your computer; the return.
- The first fix that fails: Ben grabs the pen again and again (a spinlock). If the scheduler stops Anna, Ben burns his full turn on a pen that nobody can bring back.
- The turn: call the manager only when the holder is empty, with a sticky note (the futex). For two pens, one lock order for all code: the smaller account id first.
- The real thing: counter.c, the strace counts, the futex calls of the trace, the Transfers demo, ps and jstack output, the Fix enum and WaitForGraph of the lab, in code panels, a sequence diagram and a terminal step.
- The cost or the limit: a system call costs about 20 lock pairs of time; a crowd puts more time in the kernel than in the program; a lock order holds only if each piece of code follows it; a timeout needs a random wait; one big lock lets one transfer run at a time; the JVM only reports a deadlock.
- The return: at the next rush both transfers start at the shop pen, and no till stops. In your code, look for each place that takes two locks: which lock does it take first?
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from os05_stage import STAGE           # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/os"
RUNS = [Path("/private/tmp/claude-501/s/683815132202/scratchpad/w-os-05"),
        Path("/private/tmp/claude-501/s/683815132202/scratchpad/sv-os05/run")]
LESSON = json.loads((ROOT / "content/lessons/os-05.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


# ---- the sources of the code panels: each line of a panel is cut from one of them, never typed again
SRC = {
    "c": (LAB / "c/l05/counter.c").read_text(),
    "tr": (LAB / "src/demo/java/sfz/os/l05/demo/Transfers.java").read_text(),
    "lab": (LAB / "src/solution/kotlin/sfz/os/l05/Deadlock.kt").read_text(),
    "test": (LAB / "src/test/kotlin/sfz/os/l05/DeadlockTest.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "cmp": LESSON["compare"]["a"]["src"] + "\n" + LESSON["compare"]["b"]["src"],
    "note": (ROOT / "brief/retrofit/os-05.md").read_text(),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    "task": "cd labs && " + LESSON["lab"]["run"],
}
for d in RUNS:   # the raw measured output, when this computer still has it
    if d.exists():
        for f in list(d.glob("*.out")) + list(d.glob("*.txt")):
            SRC["run_" + f.stem] = f.read_text()
RUN_ALL = " ".join(k for k in SRC if k.startswith("run_"))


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


A1, B1, A2, B2, AM, MB = "a1", "b1", "a2", "b2", "am", "mb"
ONE = ["t1", "p1", "anna", "ben", "mgr"]
TWO = ["t1", "t2", "p1", "p2", "anna", "ben", "mgr"]
OFF2 = {A2: "hide", B2: "hide"}
OFFM = {AM: "hide", MB: "hide"}
OFF_ALL = dict(OFF2, **OFFM)
FREE = {"p1": {"state": "in"}, "p2": {"state": "in"}}
STUCK = {"p1": {"state": "out"}, "p2": {"state": "out"}}
LOOP = dict(OFFM, **{A2: "dashed", B1: "dashed"})

things = json.loads(json.dumps(STAGE["things"]))

COUNTER = cut("c",
    "static void *deposit(void *arg) {",
    "  for (int i = 0; i < ADDS; i++) {",
    "    pthread_mutex_lock(&lock);",
    "    balance += 1;",
    "    pthread_mutex_unlock(&lock);",
    "  }")

FIX = cut("lab",
    "fun breaks(): Coffman = when (this) {",
    "  LOCK_ORDERING -> Coffman.CIRCULAR_WAIT",
    "  ALL_LOCKS_AT_ONCE -> Coffman.HOLD_AND_WAIT",
    "  ...BACK_OFF -> Coffman.NO_PREEMPTION",
    "  LOCK_FREE -> Coffman.MUTUAL_EXCLUSION",
    "}")

SEQ_WAKE = seq(["Anna", "Holder", "Manager", "Ben"], [
    {"from": "Ben", "to": "Holder", "label": "CAS 0 to 1: fails"},
    {"from": "Ben", "to": "Holder", "label": "set 2"},
    {"from": "Anna", "to": "Holder", "label": "unlock: set 0"},
    {"from": "Anna", "to": "Manager", "label": "FUTEX_WAKE(addr, 1)"},
    {"from": "Ben", "to": "Manager", "label": "FUTEX_WAIT(addr, 2)"},
    {"from": "Manager", "to": "Ben", "label": "EAGAIN", "kind": "reply"},
    {"from": "Ben", "to": "Holder", "label": "CAS 0 to 1: wins"},
], label="A lost wake-up that the check in FUTEX_WAIT prevents: the word is 0, so the kernel returns EAGAIN")

STORY = {
    "slug": "os-05", "lesson": "os-05", "section": 0,
    "title": "Two cashiers, two pens, one manager: futexes and deadlock",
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
        # ================= part 1: a lock needs one move that cannot be split
        {"part": 0, "title": "Two cashiers share one tally and one pen",
         "chips": ["One shared balance, one lock", "Anna and Ben add to `ACC-1001`", "Two writers at once"],
         "show": ONE, "set": FREE, "links": OFF_ALL,
         "beats": [
             {"say": "It is the morning rush at your cafe. Anna and Ben, the two cashiers, add each sale to one shop tally.",
              "mark": ["t1"], "notes": [["top", "one shop tally: ACC-1001", "sand"]]},
             {"say": "One pen sits in a holder. A cashier must hold the pen to write on the tally.",
              "mark": ["p1"], "notes": [["top", "one pen in a holder", "sand"]]},
             {"say": "The manager sits in the back office. A cashier can call him, and he can make a cashier wait.",
              "mark": ["mgr"]},
             {"say": "In the code, each cashier is a thread, the tally is a balance, and the pen is a lock. The manager is the kernel.",
              "mark": ["anna", "ben"], "notes": [["top", "cashier: thread, pen: lock", "sand"]]},
             {"say": "Today two things go wrong. First, both cashiers write at once, and later the whole till stops with no error.",
              "mark": ["t1"]},
         ]},
        {"part": 0, "title": "A look, then a grab, lets both cashiers in",
         "chips": ["`if (!locked) { locked = true }`", "Both threads read `false`", "Both enter the critical section"],
         "show": ONE, "set": FREE, "links": OFF_ALL,
         "code": {"title": "a plain flag as a lock", "lines": cut("text", "if (!locked) { locked = true }")},
         "beats": [
             {"say": "First, the plain way. A cashier looks at the holder, and if the pen is there, she takes it.",
              "mark": ["p1"], "line": [0]},
             {"say": "But a look and a grab are two moves. Anna looks, and before she takes the pen, Ben looks too.",
              "mark": ["anna", "ben"], "notes": [["top", "both see the pen", "danger"]]},
             {"say": "Both take the pen, and both write the tally at once.",
              "mark": ["t1"], "set": {"p1": {"state": "out"}},
              "move": [[A1, "mine", 0, "back"], [B1, "mine", 200, "back"]],
              "notes": [["top", "both write true", "danger"]]},
             {"say": "In the code, the check of the flag is a read, then a write. The scheduler can stop a thread between the two.",
              "mark": ["anna"], "line": [0], "set": {"p1": {"state": "out"}}},
             {"say": "The code that a lock guards is the critical section. Here, two threads are inside it.",
              "mark": ["t1"], "set": {"p1": {"state": "out"}}, "notes": [["top", "two threads inside it", "danger"]]},
         ]},
        {"part": 0, "title": "One compare-and-swap does the look and the grab",
         "chips": ["`casa` on arm64, `compareAndSet` in Java", "Check and write in one step", "The loser must still wait"],
         "show": ONE, "set": FREE, "links": OFF_ALL,
         "code": {"title": "counter.c", "lines": COUNTER},
         "beats": [
             {"say": "So the grab must be one move. A compare-and-swap, or CAS, reads one word and writes it in one step.",
              "voice": "So the grab must be one move. A compare and swap, or C A S, reads one word and writes it in one step.",
              "mark": ["p1"], "notes": [["top", "CAS: one-step check and write", "mint"]]},
             {"say": "It says: if this word holds 0, put 1 in it, and tell me if you did. No other core can split it.",
              "voice": "It says: if this word holds zero, put one in it, and tell me if you did. No other core can split it.",
              "mark": ["p1"]},
             {"say": "If Anna and Ben both send a CAS at the same moment, exactly one wins.",
              "voice": "If Anna and Ben both send a C A S at the same moment, exactly one wins.",
              "mark": ["anna"], "set": {"p1": {"state": "out"}}, "move": [[A1, "mine", 0, "back"]]},
             {"say": "The C counter of the lab locks with `pthread_mutex_lock`. In glibc, that call uses the arm64 instruction `casa`.",
              "voice": "The C counter of the lab locks with P thread mutex lock. In G lib C, that call uses the arm sixty-four instruction C A S A.",
              "mark": ["anna"], "line": [2], "set": {"p1": {"state": "out"}}},
             {"say": "Java gives you the same instruction as `AtomicInteger.compareAndSet`.",
              "voice": "Java gives you the same instruction as atomic integer compare and set.",
              "mark": ["p1"], "set": {"p1": {"state": "out"}}},
         ]},
        {"part": 0, "title": "A loop on the grab burns the turn",
         "chips": ["A loop on CAS: a spinlock", "The holder can lose its CPU", "The waiter burns its full turn"],
         "show": ONE, "set": {"p1": {"state": "out"}}, "links": OFF_ALL,
         "code": {"title": "counter.c", "lines": COUNTER},
         "beats": [
             {"say": "Anna holds the pen, so what does Ben do now? The first fix: he tries the grab again and again.",
              "mark": ["ben"], "move": [[B1, "req", 0], [B1, "req", 900], [B1, "req", 1800]],
              "notes": [["right", "first fix: try again", "plain"]]},
             {"say": "A lock that loops on CAS until it wins is a spinlock.",
              "voice": "A lock that loops on C A S until it wins is a spinlock.",
              "mark": ["ben"], "notes": [["right", "a spinlock", "sand"]]},
             {"say": "But the scheduler can take the CPU from Anna in the middle of her work.",
              "voice": "But the scheduler can take the C P U from Anna in the middle of her work.",
              "mark": ["anna"], "dim": ["anna"], "line": [3]},
             {"say": "Then Ben burns his full turn on a pen that nobody can bring back.",
              "mark": ["ben"], "dim": ["anna"], "move": [[B1, "req", 0], [B1, "req", 900]],
              "notes": [["right", "a full turn, burned", "danger"]]},
             {"say": "So a waiter must sleep. Only the kernel can put a thread to sleep and wake it again.",
              "mark": ["mgr"], "notes": [["top", "a waiter must sleep", "mint"]]},
         ]},
        {"part": 0, "title": "One manager call costs 156 to 162 ns",
         "chips": ["One `getppid` system call", "1,000,000 lock pairs in 8 ms", "A call for each lock is expensive"],
         "show": ONE, "set": FREE, "links": dict(OFF2, **{MB: "hide"}),
         "code": {"title": "Output in the lab box", "lines": cut(RUN_ALL + " box1",
             "162 ns per getppid",
             "156 ns per getppid",
             "162 ns per getppid",
             "1 threads: balance = 1000000",
             "real\t0m0.008s",
             "user\t0m0.008s",
             "sys\t0m0.000s")},
         "beats": [
             {"say": "But each call to the manager is a system call, and a system call takes time. Make a guess: how long?",
              "mark": ["mgr"], "move": [[AM, "req", 0]]},
             {"say": "In the lab box on the test Mac, one `getppid` system call took 156 to 162 ns, in three runs.",
              "voice": "In the lab box on the test Mac, one system call took one hundred fifty-six to one hundred sixty-two nanoseconds.",
              "mark": ["mgr"], "line": [0, 1, 2], "notes": [["left", "system call: 156-162 ns", "plain"]]},
             {"say": "Now one cashier alone. One million lock and unlock pairs took 8 ms in total.",
              "voice": "Now one cashier alone. One million lock and unlock pairs took eight milliseconds in total.",
              "mark": ["anna"], "line": [3, 4], "move": [[A1, "mine", 0, "back"], [A1, "mine", 900]]},
             {"say": "That is about 8 ns for each pair, and `sys`, the time in the kernel, stayed at 0.",
              "voice": "That is about eight nanoseconds for each pair, and sys, the time in the kernel, stayed at zero.",
              "mark": ["anna"], "line": [5, 6], "notes": [["left", "lock pair: about 8 ns", "mint"]]},
             {"say": "So a free pen must not cost a call to the manager. But what happens in a crowd?",
              "mark": ["p1"]},
         ]},
        {"part": 0, "title": "Four threads need 18 to 20 times as long",
         "chips": ["`time /tmp/counter 4`", "143 to 160 ms for 4 threads", "`sys` is larger than `user`"],
         "show": ONE, "set": FREE, "links": OFF2,
         "code": {"title": "Output in the lab box", "lines": cut(RUN_ALL + " box1",
             "4 threads: balance = 4000000",
             "real\t0m0.143s",
             "user\t0m0.189s",
             "sys\t0m0.217s")},
         "beats": [
             {"say": "Now four threads share the pen, and each adds one million. Make a guess: four times the time of one, or more?",
              "mark": ["p1"], "move": [[A1, "mine", 0, "back"], [B1, "req", 300]]},
             {"say": "Four threads took 143 to 160 ms. Four times the work took about 18 to 20 times as long.",
              "voice": "Four threads took one hundred forty-three to one hundred sixty milliseconds. Four times the work took about eighteen to twenty times as long.",
              "mark": ["p1"], "line": [0, 1], "notes": [["top", "4x work, 18-20x time", "danger"]]},
             {"say": "The line `sys` is the time in the kernel, and `user` is the time in the program. Here `sys` was larger.",
              "voice": "The line sys is the time in the kernel, and user is the time in the program. Here sys was larger.",
              "mark": ["mgr"], "line": [2, 3], "move": [[AM, "req", 0], [MB, "req", 400, "back"]],
              "notes": [["left", "more time in the kernel", "danger"]]},
             {"say": "The balance was correct in each run, so the lock works. So why does the kernel get so much work?",
              "mark": ["t1"], "line": [0]},
         ]},
        # ================= part 2: the futex
        {"part": 1, "title": "A free pen costs the manager nothing",
         "chips": ["A futex: one word in your memory", "1 thread: 1 `futex` call", "A crowd still calls the kernel"],
         "show": ONE, "set": FREE, "links": OFF2,
         "code": {"title": "strace in the lab box", "lines": cut(RUN_ALL + " box2",
             "strace -f -c -e trace=futex /tmp/counter 1",
             "1 threads: balance = 1000000",
             "...934         1           futex")},
         "beats": [
             {"say": "Here is the trick. Anna finds the pen in the holder and takes it with one CAS, and she asks nobody.",
              "voice": "Here is the trick. Anna finds the pen in the holder and takes it with one C A S, and she asks nobody.",
              "mark": ["anna"], "set": {"p1": {"state": "out"}}, "move": [[A1, "mine", 0, "back"]],
              "notes": [["top", "CAS only, no call", "mint"]]},
             {"say": "In the code, the holder is a futex, a fast user-space mutex. The lock is one word in the memory of the program.",
              "voice": "In the code, the holder is a futex, a fast user space mutex. The lock is one word in the memory of the program.",
              "mark": ["p1"], "set": {"p1": {"state": "out"}}, "notes": [["top", "the holder: the futex word", "sand"]]},
             {"say": "The kernel gives one system call, also named `futex`. A thread calls it only when it must wait, or wake a waiter.",
              "voice": "The kernel gives one system call, also named futex. A thread calls it only when it must wait, or wake a waiter.",
              "mark": ["mgr"], "set": {"p1": {"state": "out"}}},
             {"say": "With one thread, one million locks made 1 `futex` call. That call came from `pthread_join`, at the end.",
              "voice": "With one thread, one million locks made one futex call. That call came from P thread join, at the end.",
              "mark": ["mgr"], "line": [0, 1, 2], "set": {"p1": {"state": "in"}}, "notes": [["left", "1 thread: 1 futex call", "plain"]]},
             {"say": "The man page says that the kernel keeps a futex only while an operation runs on its word. A free lock costs the kernel nothing.",
              "mark": ["p1"], "notes": [["top", "a free lock costs nothing", "mint"]]},
         ]},
        {"part": 1, "title": "Ben leaves a sticky note with 2, then sleeps",
         "chips": ["`FUTEX_WAIT(addr, 2)`, `FUTEX_WAKE(addr, 1)`", "0 free, 1 locked, 2 with waiters", "Wake only if the word was 2"],
         "show": ONE, "set": {"p1": {"state": "out"}}, "links": OFF2,
         "code": {"title": "The futex mutex of Drepper", "lines": cut("text box2",
             "0 is free, 1 is locked,",
             "2 is locked with waiters",
             "FUTEX_WAIT(addr, expected)",
             "FUTEX_WAKE(addr, n)",
             "FUTEX_WAIT_PRIVATE, 2",
             "FUTEX_WAKE_PRIVATE, 1")},
         "beats": [
             {"say": "Now Ben comes, and the holder is empty. His CAS from 0 to 1 fails.",
              "voice": "Now Ben comes, and the holder is empty. His C A S from zero to one fails.",
              "mark": ["ben"], "move": [[B1, "req", 0]], "notes": [["right", "CAS fails: pen is out", "danger"]]},
             {"say": "He puts a sticky note with 2 on the holder. In the paper of Ulrich Drepper, 2 means locked, with waiters.",
              "voice": "He puts a sticky note with two on the holder. In the paper of Ulrich Drepper, two means locked, with waiters.",
              "mark": ["note"], "add": ["note"], "line": [0, 1], "notes": [["top", "2: locked, with waiters", "sand"]]},
             {"say": "Then he calls the manager: `FUTEX_WAIT`, with the address and the value 2. The manager puts Ben to sleep.",
              "voice": "Then he calls the manager: futex wait, with the address and the value two. The manager puts Ben to sleep.",
              "mark": ["mgr"], "line": [2, 4], "move": [[MB, "req", 0, "back"]],
              "notes": [["right", "FUTEX_WAIT: sleep if 2", "plain"]]},
             {"say": "Anna brings the pen back and sets the word to 0. It was 2, so she calls `FUTEX_WAKE` for one thread.",
              "voice": "Anna brings the pen back and sets the word to zero. It was two, so she calls futex wake for one thread.",
              "mark": ["anna"], "line": [3, 5], "set": {"p1": {"state": "in"}},
              "move": [[A1, "mine", 0], [AM, "ping", 900]], "notes": [["left", "FUTEX_WAKE: wake 1", "plain"]]},
             {"say": "The manager wakes Ben, and Ben tries his CAS again. The trace of the lab box shows these two calls.",
              "voice": "The manager wakes Ben, and Ben tries his C A S again. The trace of the lab box shows these two calls.",
              "mark": ["ben"], "line": [4, 5], "remove": ["note"], "set": {"p1": {"state": "in"}},
              "move": [[MB, "ping", 0], [B1, "mine", 1200, "back"]]},
         ]},
        {"part": 1, "title": "The manager checks the note before Ben sleeps",
         "chips": ["`FUTEX_WAIT` compares, then blocks", "The word changed: `EAGAIN`", "No check: a lost wake-up"],
         "flat": {"svg": SEQ_WAKE},
         "beats": [
             {"say": "Why does the wait call take the value 2? Look at a bad order: Ben fails his CAS and sets the word to 2.",
              "voice": "Why does the wait call take the value two? Look at a bad order: Ben fails his C A S and sets the word to two.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Before Ben sleeps, Anna unlocks, and the word is 0 again.",
              "voice": "Before Ben sleeps, Anna unlocks, and the word is zero again.",
              "n": 3, "hi": ["m2"]},
             {"say": "She calls the manager to wake one waiter. But nobody sleeps yet, so the wake goes nowhere.",
              "n": 4, "hi": ["m3"]},
             {"say": "With no check, Ben now sleeps forever on a free pen. That is a lost wake-up.",
              "n": 4, "hi": ["p:Ben"]},
             {"say": "But the kernel compares and blocks in one atomic step. It sees 0 in place of 2, and returns `EAGAIN` at once.",
              "voice": "But the kernel compares and blocks in one atomic step. It sees zero in place of two, and returns a try-again error at once.",
              "n": 6, "hi": ["m4", "m5"]},
             {"say": "Ben tries his CAS again, and this time he wins.",
              "voice": "Ben tries his C A S again, and this time he wins.",
              "n": 7, "hi": ["m6"]},
         ]},
        {"part": 1, "title": "A crowd makes thousands of calls to the manager",
         "chips": ["`strace -f -c -e trace=futex`", "4 threads: 3,495 to 4,146 calls", "1,319 to 1,554 calls fail"],
         "show": ONE, "set": FREE, "links": OFF2,
         "code": {"title": "strace in the lab box", "lines": cut(RUN_ALL + " box2",
             "4 threads: balance = 4000000",
             "...46      3495      1319 futex",
             "1 threads: balance = 1,000,000 in 27 ms",
             "...320      1028       181 futex",
             "4 threads: balance = 4,000,000 in 66 ms",
             "...251      2202       287 futex")},
         "beats": [
             {"say": "Make a guess: how many `futex` calls do four threads make?",
              "voice": "Make a guess: how many futex calls do four threads make?",
              "mark": ["mgr"], "move": [[AM, "req", 0], [MB, "req", 300, "back"]]},
             {"say": "In three runs, four threads made 3,495 to 4,146 `futex` calls.",
              "voice": "In three runs, four threads made three thousand four hundred ninety-five to four thousand one hundred forty-six futex calls.",
              "mark": ["mgr"], "line": [0, 1], "notes": [["left", "3,495 to 4,146 calls", "danger"]]},
             {"say": "Of them, 1,319 to 1,554 failed with `EAGAIN`. The word changed before the wait.",
              "voice": "Of them, one thousand three hundred nineteen to one thousand five hundred fifty-four failed with a try-again error. The word changed before the wait.",
              "mark": ["p1"], "line": [1], "notes": [["left", "1,319 to 1,554: EAGAIN", "plain"]]},
             {"say": "The Java `LockCounter` uses a `ReentrantLock`, and its JVM threads also sleep and wake. With one thread, it made 835 to 1,088 calls.",
              "voice": "The Java lock counter uses a reentrant lock, and its J V M threads also sleep and wake. With one thread, it made eight hundred thirty-five to one thousand eighty-eight calls.",
              "mark": ["anna"], "line": [2, 3]},
             {"say": "With four threads, it made 2,125 to 2,225 calls. But what if one job needs two pens?",
              "voice": "With four threads, it made two thousand one hundred twenty-five to two thousand two hundred twenty-five calls. But what if one job needs two pens?",
              "mark": ["ben"], "line": [4, 5]},
         ]},
        # ================= part 3: a deadlock
        {"part": 2, "title": "A refund and a payment each need two pens",
         "chips": ["Refund 120: `ACC-1001` to `ACC-2002`", "Payment 80 the other way", "Each locks its source first"],
         "show": TWO, "set": FREE, "links": OFFM,
         "code": {"title": "Transfers.java", "lines": cut("tr",
             "new Account(\"ACC-1001\", 10_000);",
             "new Account(\"ACC-2002\", 500);",
             "run(merchant, customer, 120, mode)",
             "run(customer, merchant, 80, mode)",
             "synchronized (first) {",
             "    Thread.sleep(50);",
             "    synchronized (second) {")},
         "beats": [
             {"say": "Later that morning, a customer sends back a cold coffee. Anna starts a refund of 120 from the shop to the customer.",
              "voice": "Later that morning, a customer sends back a cold coffee. Anna starts a refund of one hundred twenty from the shop to the customer.",
              "mark": ["t2"], "line": [0, 1, 2], "notes": [["top", "refund 120: ACC-1001 to ACC-2002", "sand"]]},
             {"say": "At the same moment, Ben starts a payment of 80 back. Each job changes two tallies, so it needs two pens.",
              "voice": "At the same moment, Ben starts a payment of eighty back. Each job changes two tallies, so it needs two pens.",
              "mark": ["p1", "p2"], "line": [3]},
             {"say": "In the code, each transfer locks its source with `synchronized`, then its target.",
              "voice": "In the code, each transfer locks its source with synchronized, then its target.",
              "mark": ["anna", "ben"], "line": [4, 6]},
             {"say": "The demo waits 50 ms between the two locks, so the problem occurs in each run. What do you expect?",
              "voice": "The demo waits fifty milliseconds between the two locks, so the problem occurs in each run. What do you expect?",
              "mark": ["anna", "ben"], "line": [5]},
         ]},
        {"part": 2, "title": "Each cashier holds one pen and waits forever",
         "chips": ["Each holds the lock of its source", "`still waiting after 3 s: deadlock`", "Only a restart frees them"],
         "show": TWO, "set": FREE, "links": OFFM,
         "code": {"title": "Output in the lab box", "lines": cut(RUN_ALL + " box3",
             "pid 43: naive locks",
             "still waiting after 3 s: deadlock")},
         "beats": [
             {"say": "Anna takes the shop pen. Ben takes the customer pen.",
              "mark": ["anna", "ben"], "set": STUCK, "move": [[A1, "mine", 0, "back"], [B2, "mine", 200, "back"]],
              "notes": [["top", "each holds its source pen", "plain"]]},
             {"say": "Now Anna waits for the customer pen, and Ben waits for the shop pen.",
              "mark": ["p1", "p2"], "set": STUCK, "links": {A2: "dashed", B1: "dashed"}},
             {"say": "Neither one can go on, and neither one lets go. That is a deadlock.",
              "mark": ["anna", "ben"], "set": STUCK, "links": {A2: "dashed", B1: "dashed"},
              "notes": [["top", "a deadlock", "danger"]]},
             {"say": "On the test Mac, the demo reported a deadlock after 3 s.",
              "voice": "On the test Mac, the demo reported a deadlock after three seconds.",
              "mark": ["anna", "ben"], "line": [1], "set": STUCK, "links": {A2: "dashed", B1: "dashed"}},
             {"say": "Each later payment that needs one of these accounts also waits. Only a restart frees them.",
              "mark": ["t1", "t2"], "set": STUCK, "links": {A2: "dashed", B1: "dashed"},
              "notes": [["top", "only a restart frees them", "danger"]]},
         ]},
        {"part": 2, "title": "The manager sees two quiet sleepers at 0% CPU",
         "chips": ["`ps -L` and `jstack`", "State `S` in `futex_wait_queue`", "Nothing times out, no CPU alarm"],
         "show": TWO, "set": STUCK, "links": dict(OFF2, **{A2: "dashed", B1: "dashed"}),
         "code": {"title": "ps and jstack in the lab box", "lines": cut(RUN_ALL + " box3",
             "  TID %CPU STAT WCHAN                COMMAND",
             "   65  0.0 Sl   futex_wait_queue     refund",
             "   66  0.0 Sl   futex_wait_queue     payment",
             "Found one Java-level deadlock:",
             "\"refund\":",
             "  which is held by \"payment\"")},
         "beats": [
             {"say": "Look from the side of the manager. The tool `ps` showed both threads at 0.0% CPU, in state `S`, asleep.",
              "voice": "Look from the side of the manager. The tool P S showed both threads at zero percent C P U, in state S, asleep.",
              "mark": ["mgr"], "line": [0, 1, 2], "dim": ["anna", "ben"], "notes": [["left", "0.0% CPU, state S", "plain"]]},
             {"say": "Both wait in the kernel function `futex_wait_queue`. An idle thread that waits for work looks the same.",
              "voice": "Both wait in the kernel function futex wait queue. An idle thread that waits for work looks the same.",
              "mark": ["mgr"], "line": [1, 2], "dim": ["anna", "ben"]},
             {"say": "The JVM sees more. `jstack` printed \"Found one Java-level deadlock\", with each thread held by the other.",
              "voice": "The J V M sees more. J stack printed: found one Java level deadlock, with each thread held by the other.",
              "mark": ["anna", "ben"], "line": [3, 4, 5], "notes": [["top", "the JVM sees the loop", "plain"]]},
             {"say": "Nothing times out. The JVM does not break the loop, and the kernel does not know what the futex words mean.",
              "voice": "Nothing times out. The J V M does not break the loop, and the kernel does not know what the futex words mean.",
              "mark": ["p1", "p2"]},
             {"say": "A thread that waits forever uses no CPU, so no CPU alarm fires. So how do you stop a loop before it forms?",
              "voice": "A thread that waits forever uses no C P U, so no C P U alarm fires. So how do you stop a loop before it forms?",
              "mark": ["anna", "ben"], "notes": [["top", "no CPU alarm fires", "danger"]]},
         ]},
        # ================= part 4: remove one of the four conditions
        {"part": 3, "title": "A deadlock needs four conditions at the same time",
         "chips": ["Coffman and others, 1971", "All four must be true together", "All four hold in the naive code"],
         "show": TWO, "set": STUCK, "links": LOOP,
         "code": {"title": "Deadlock.kt", "lines": cut("lab",
             "enum class Coffman { MUTUAL_EXCLUSION,",
             "  HOLD_AND_WAIT,",
             "  NO_PREEMPTION,",
             "  CIRCULAR_WAIT }")},
         "beats": [
             {"say": "The book OSTEP lists four conditions of a deadlock, after Coffman and others, in 1971. All four must be true together.",
              "voice": "The book O S T E P lists four conditions of a deadlock, after Coffman and others, in nineteen seventy-one. All four must be true together.",
              "mark": ["p1", "p2"], "line": [0, 1, 2, 3]},
             {"say": "One: mutual exclusion. A pen has one owner at a time.",
              "mark": ["p1"], "line": [0], "notes": [["top", "1: mutual exclusion", "plain"]]},
             {"say": "Two: hold and wait. Anna keeps her pen while she waits for the other one.",
              "mark": ["anna"], "line": [1], "notes": [["top", "2: hold and wait", "plain"]]},
             {"say": "Three: no preemption. Nobody takes a pen away from its holder.",
              "mark": ["p2"], "line": [2], "notes": [["top", "3: no preemption", "plain"]]},
             {"say": "Four: circular wait. Anna waits for Ben, and Ben waits for Anna.",
              "mark": ["anna", "ben"], "line": [3], "notes": [["top", "4: circular wait", "danger"]]},
             {"say": "Remove one condition, and the deadlock cannot occur. So which condition do you remove first?",
              "mark": ["p1", "p2"], "notes": [["top", "remove one condition", "mint"]]},
         ]},
        {"part": 3, "title": "Both cashiers take the shop pen first",
         "chips": ["Lock the smaller account id first", "Naive: 2 of 6 orders deadlock", "Each piece of code must obey"],
         "callout": ["tip", "Rule", "Take two locks in one order: the smaller account id first."],
         "show": TWO, "set": FREE, "links": OFFM,
         "code": {"title": "Deadlock.kt and its test", "lines": cut("lab test " + RUN_ALL + " box4",
             "val (first, second) = if (from < to)",
             "  from to to else to to from",
             "...deadlock in 2 of their 6 schedules...",
             "...the ordered ones never",
             "pid 114: ordered locks",
             "merchant 9960, customer 540")},
         "beats": [
             {"say": "The first fix to try removes circular wait, with one order for all code. Always lock the smaller account id first.",
              "mark": ["p1"], "line": [0, 1], "notes": [["top", "ACC-1001 first, then ACC-2002", "mint"]]},
             {"say": "That holds whichever way the money goes. Now both transfers start at the shop pen.",
              "mark": ["p1"], "line": [0, 1]},
             {"say": "Anna gets it first. Ben waits for it, and he holds nothing, so no loop can form.",
              "mark": ["ben"], "set": {"p1": {"state": "out"}}, "move": [[A1, "mine", 0, "back"]], "links": {B1: "dashed"},
              "notes": [["right", "Ben waits, holds no pen", "mint"]]},
             {"say": "The lab tries each order of the steps. The naive transfers have 6 orders, and 2 of them deadlock.",
              "voice": "The lab tries each order of the steps. The naive transfers have six orders, and two of them deadlock.",
              "mark": ["anna", "ben"], "line": [2], "notes": [["top", "naive: 2 of 6 deadlock", "danger"]]},
             {"say": "The ordered transfers have 2 orders, and neither deadlocks. The demo ends with 9960 and 540.",
              "voice": "The ordered transfers have two orders, and neither deadlocks. The demo ends with nine thousand nine hundred sixty, and five hundred forty.",
              "mark": ["t1", "t2"], "line": [3, 4, 5], "move": [[A1, "mine", 0], [B1, "mine", 600, "back"]],
              "notes": [["top", "ordered: 0 of 2 deadlock", "mint"]]},
             {"say": "The price is discipline: each piece of code that takes two of these locks must follow the order.",
              "mark": ["anna", "ben"], "notes": [["top", "each lock site must obey", "danger"]]},
         ]},
        {"part": 3, "title": "A timeout gives the pen back, then waits",
         "chips": ["`tryLock(10, MILLISECONDS)`", "Release, wait 1 to 99 ms, retry", "No random wait: a livelock"],
         "show": TWO, "set": FREE, "links": OFFM,
         "code": {"title": "Transfers.java, and two runs", "lines": cut("tr " + RUN_ALL + " box4",
             "from.lock.lock();",
             "to.lock.tryLock(10, TimeUnit.MILLISECONDS)",
             "from.lock.unlock();",
             "ThreadLocalRandom.current().nextInt(1, 100)",
             "refund done after 1 attempt(s)",
             "payment done after 2 attempt(s)",
             "refund done after 2 attempt(s)",
             "payment done after 3 attempt(s)")},
         "beats": [
             {"say": "A second fix removes no preemption. Anna takes the first pen, then tries the second one for 10 ms.",
              "voice": "A second fix removes no preemption. Anna takes the first pen, then tries the second one for ten milliseconds.",
              "mark": ["anna"], "line": [0, 1], "set": {"p1": {"state": "out"}}, "move": [[A1, "mine", 0, "back"], [A2, "req", 900]]},
             {"say": "If that fails, she gives her pen back, waits a random time, and starts again.",
              "mark": ["anna"], "line": [2, 3], "set": {"p1": {"state": "in"}}, "move": [[A1, "mine", 0]],
              "notes": [["left", "give back, wait, retry", "mint"]]},
             {"say": "Without the random wait, both cashiers can retry in step forever. That is a livelock: busy, and stuck.",
              "mark": ["anna", "ben"], "notes": [["top", "a livelock: busy, and stuck", "danger"]]},
             {"say": "In one run, the refund finished after 1 attempt and the payment after 2. Another run needed 2 and 3.",
              "voice": "In one run, the refund finished after one attempt, and the payment after two. Another run needed two and three.",
              "mark": ["t1", "t2"], "line": [4, 5, 6, 7]},
         ]},
        {"part": 3, "title": "Two more fixes cost a lot, and fairness fails",
         "chips": ["Each fix breaks one condition", "One big lock: one transfer at a time", "A fair lock does not help"],
         "show": TWO, "set": FREE, "links": OFFM,
         "code": {"title": "Deadlock.kt", "lines": FIX},
         "beats": [
             {"say": "In the lab, each fix breaks exactly one condition.",
              "mark": ["p1", "p2"], "line": [0]},
             {"say": "Take all locks at once, under one extra lock, and hold and wait is gone. But only one transfer at a time can take its locks.",
              "mark": ["p1", "p2"], "line": [2], "notes": [["top", "one transfer at a time", "danger"]]},
             {"say": "Or use no lock: an `AtomicLong` changes one balance with CAS. But a transfer changes two balances together.",
              "voice": "Or use no lock: an atomic long changes one balance with C A S. But a transfer changes two balances together.",
              "mark": ["t1", "t2"], "line": [4], "notes": [["top", "CAS covers one word", "danger"]]},
             {"say": "A fair lock gives a freed pen to the cashier who waited longest. In a deadlock, no pen is ever freed.",
              "mark": ["p1", "p2"], "set": STUCK, "links": {A2: "dashed", B1: "dashed"}},
             {"say": "And the old code still runs on one till, and it hangs. Where do you look first?",
              "mark": ["anna", "ben"], "set": STUCK, "links": {A2: "dashed", B1: "dashed"}},
         ]},
        # ================= part 5: the wait-for graph
        {"part": 4, "title": "Arrows from waiter to holder show the loop",
         "chips": ["`jstack -l` before the restart", "`waiting to lock` and `locked`", "Two arrows, one loop"],
         "show": TWO, "set": STUCK, "links": LOOP,
         "code": {"title": "transfers-deadlock.jstack.txt", "lines": cut("box5",
             "\"refund\" #25 [62] prio=5...",
             "- waiting to lock <0x000000008bb18d78>",
             "- locked <0x000000008bb18d30>",
             "\"payment\" #26 [63] prio=5...",
             "- waiting to lock <0x000000008bb18d30>",
             "- locked <0x000000008bb18d78>")},
         "beats": [
             {"say": "Before the restart, take a `jstack -l` dump of the stuck service. Each thread has a section, with its name in quotes.",
              "voice": "Before the restart, take a J stack dump of the stuck service. Each thread has a section, with its name in quotes.",
              "mark": ["anna", "ben"], "line": [0, 3]},
             {"say": "The line \"waiting to lock\" gives the pen that a thread waits for. The line \"locked\" gives a pen that it holds.",
              "mark": ["anna"], "line": [1, 2]},
             {"say": "Draw an arrow from each waiter to the holder of its pen. The arrows make a wait-for graph.",
              "mark": ["anna", "ben"], "notes": [["top", "an arrow: waiter to holder", "plain"]]},
             {"say": "The refund holds `d30` and waits for `d78`. The payment does the opposite: two arrows, one loop.",
              "voice": "The refund holds D thirty, and waits for D seventy-eight. The payment does the opposite: two arrows, one loop.",
              "mark": ["p1", "p2"], "line": [1, 2, 4, 5], "notes": [["top", "two arrows, one loop", "danger"]]},
             {"say": "A deadlock is a loop in this graph. `jstack` builds the same graph from the records of the JVM.",
              "voice": "A deadlock is a loop in this graph. J stack builds the same graph from the records of the J V M.",
              "mark": ["anna", "ben"]},
         ]},
        {"part": 4, "title": "The lab follows the arrows until one repeats",
         "chips": ["`WaitForGraph.edges` and `findCycle`", "`waiting on` is not a lock wait", "The JVM only reports"],
         "show": TWO, "set": STUCK, "links": LOOP,
         "code": {"title": "Deadlock.kt", "lines": cut("lab",
             "val owner = threads.flatMap { t ->",
             "  t.holds.map { it to t.thread } }.toMap()",
             "val holder = t.waitingFor?.let { owner[it] }",
             "while (cur != null && cur !in path) {",
             "  path += cur",
             "  cur = next[cur]",
             "}",
             "val cycle = path.drop(path.indexOf(cur))")},
         "beats": [
             {"say": "In the lab, you write this search. First, map each held address to the thread that holds it.",
              "mark": ["p1", "p2"], "line": [0, 1]},
             {"say": "Then give each waiter an arrow to the holder of its lock.",
              "mark": ["anna"], "line": [2]},
             {"say": "Then `findCycle` follows the arrows until the chain ends, or comes back to a thread on the path.",
              "voice": "Then find cycle follows the arrows until the chain ends, or comes back to a thread on the path.",
              "mark": ["anna", "ben"], "line": [3, 4, 5, 6, 7]},
             {"say": "One line looks like a wait and is not. In `Object.wait()`, `main` shows \"waiting on\", but it gave its monitor back.",
              "voice": "One line looks like a wait and is not. In object dot wait, the main thread shows waiting on, but it gave its monitor back.",
              "mark": ["mgr"], "notes": [["top", "main thread: not in graph", "plain"]]},
             {"say": "A database does more than report. The PostgreSQL docs say that a waiter checks for a deadlock after 1 s by default.",
              "voice": "A database does more than report. The Postgres docs say that a waiter checks for a deadlock after one second by default.",
              "mark": ["t1", "t2"]},
             {"say": "The JVM only reports. So you fix the lock order in the code, and restart.",
              "voice": "The J V M only reports. So you fix the lock order in the code, and restart.",
              "mark": ["p1"], "notes": [["top", "fix the order, then restart", "mint"]]},
         ]},
        # ================= all parts: how to do it, and the return
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker, strace, jstack and Gradle", "9 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box1 box2 box3 " + RUN_ALL,
             "cd labs",
             "docker compose -f env/labbox.yml run --rm box",
             "time /tmp/counter 4",
             "strace -f -c -e trace=futex /tmp/counter 4",
             "100.00    0.163842          46      3495      1319 futex",
             "java -cp /tmp/out sfz.os.l05.demo.Transfers naive 30",
             "still waiting after 3 s: deadlock",
             "jstack $pid | sed -n...",
             "./gradlew :os:test --tests 'sfz.os.l05.*'",
             "9 tests completed, 9 failed",
             "labs/os/src/main/kotlin/sfz/os/l05/Deadlock.kt")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start the lab box with Docker.",
              "voice": "Now do it on your own computer. From the labs folder, start the lab box with Docker.",
              "line": [0, 1]},
             {"say": "Time the C counter with four threads. Then count its `futex` calls with `strace`.",
              "voice": "Time the C counter with four threads. Then count its futex calls with S trace.",
              "line": [2, 3, 4]},
             {"say": "Start the naive transfers, and take a `jstack` dump while they wait.",
              "voice": "Start the naive transfers, and take a J stack dump while they wait.",
              "line": [5, 6, 7]},
             {"say": "Then run the lab tests with Gradle. On the test Mac, all 9 tests failed at first.",
              "voice": "Then run the lab tests with Gradle. On the test Mac, all nine tests failed at first.",
              "line": [8, 9]},
             {"say": "Write the parser, the graph and the search in `Deadlock.kt`. Run the tests again, and all 9 pass.",
              "voice": "Write the parser, the graph and the search in deadlock dot K T. Run the tests again, and all nine pass.",
              "line": [10, 8]},
         ]},
        {"part": 4, "title": "At the next rush, no till stops",
         "chips": ["One lock order by a unique key", "`jstack -l` before the restart", "A restart only resets the timer"],
         "show": TWO, "set": FREE, "links": OFFM,
         "code": {"title": "The transfer, ordered", "lines": cut("cmp",
             "val (first, second) = if (from.id < to.id)",
             "  from to to else to to from",
             "synchronized(first) {",
             "  synchronized(second) {",
             "    from.balance -= amount",
             "    to.balance += amount")},
         "beats": [
             {"say": "At the next rush, the refund and the payment both start at the shop pen. One waits a moment, and no till stops.",
              "mark": ["p1"], "move": [[A1, "mine", 0, "back"], [A1, "mine", 1200], [B1, "mine", 1500, "back"]],
              "notes": [["top", "no till stops", "mint"]]},
             {"say": "In your code, look for each place that takes two locks. Which lock does it take first?",
              "mark": ["anna", "ben"], "line": [0, 1, 2, 3], "notes": [["top", "which lock comes first?", "sand"]]},
             {"say": "Order the locks by a unique key, such as the account id. The same rule holds for two rows in a database.",
              "mark": ["t1", "t2"], "line": [0, 1]},
             {"say": "And when a service hangs at 0% CPU, take a `jstack -l` dump before the restart. A restart only resets the timer of the next deadlock.",
              "voice": "And when a service hangs at zero percent C P U, take a J stack dump before the restart. A restart only resets the timer of the next deadlock.",
              "mark": ["mgr"], "notes": [["top", "dump first, then restart", "mint"]]},
         ]},
    ],
}


OK_ING = {"morning", "nothing", "thing", "string", "pending", "setting", "blocking", "bring", "waiting"}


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
                bad.append(f"step {s + 1} beat {b + 1}: a letter that is not ASCII")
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
    out = ROOT / "content/story/os-05.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
