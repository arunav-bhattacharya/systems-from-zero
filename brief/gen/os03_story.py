#!/usr/bin/env python3
"""The story video of os-03, "Threads, and how the JVM maps them to the OS": writes content/story/os-03.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/os03_stage.py): the same coffee counter, the
same people and the same objects, and it plays alone.

The plan:
- The place: the coffee counter of your coffee shop at the morning rush. Each payment waits about 120 ms for the card issuer, as a barista waits for the milk to steam.
- The people: Leo, a barista who stays with one customer (a platform thread), and Mia, a barista who works the order rail (a carrier thread). They share one fridge and one till (the memory of the process). Each barista wears a badge (a kernel task with a TID).
- The stake: 50 payments wait one after the other; when you hire a barista for each waiting payment, the coffee shop stops at 34 new baristas, with an error that blames the fridge.
- Steps 1 and 2 (part 1): a thread shares the memory of its process; clone and its flags; a task, a TID, a thread group (Tgid 36, Threads 35).
- Steps 3 and 4 (part 2): count the badges in /proc/<pid>/task: 35 to 37 tasks for 3 threads of your code; the groups; 25 with 2 CPUs.
- Steps 5 to 7 (part 3): ps -L shows TID 267 at 99.7%; the jstack header with nid=267 (a large code step); the lab joins on the TID, never on the 15-character name.
- Steps 8 to 10 (part 4): one platform barista for each payment; --pids-limit 64 stops it at 34; a sequence diagram from Thread.start to EAGAIN and OutOfMemoryError; read pids.max and pids.events.
- Steps 11 to 13 (part 5): order slips: a virtual thread unmounts on a wait; 10,000 waits on 37 tasks; pinning, not faster, no pool, a Semaphore, jcmd for the dump.
- Step 14: how to do it: the lab ThreadDump and ThreadMap and its 8 tests.
- The first fix that fails: one more barista for each waiting payment (platform threads). The badge limit stops it at 34, and the error blames memory.
- The turn: order slips. Mia pins a slip back on the rail while the milk steams and takes the next one (a virtual thread unmounts): 10,000 payments wait on 37 tasks.
- The real thing: the clone flags, /proc/<pid>/task counts, ps -L and jstack, ThreadDump.kt, ThreadFlood.java and its output under --pids-limit 64, in code panels.
- The cost or the limit: each platform thread costs a task and about 2 MB of stack addresses; a pinned slip keeps its carrier; virtual threads do not make a busy thread faster; jstack does not list them.
- The return: the next morning the rail is long, and the staff stays at 37. In your code, look for the threads that only wait, and for the task limit of your pods.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from os03_stage import STAGE           # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/os"
RUN = Path("/private/tmp/claude-501/s/683815132202/scratchpad/w-os-01")
LESSON = json.loads((ROOT / "content/lessons/os-03.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return ((t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")).replace("`", "")


SRC = {
    "box1": _try_text(1), "box2": _try_text(2), "box3": _try_text(3), "box4": _try_text(4),
    "workers": (LAB / "src/demo/java/sfz/os/l03/demo/PaymentWorkers.java").read_text(),
    "flood": (LAB / "src/demo/java/sfz/os/l03/demo/ThreadFlood.java").read_text(),
    "dump": (LAB / "src/solution/kotlin/sfz/os/l03/ThreadDump.kt").read_text(),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))
             + "\n" + "\n".join(LESSON["lab"]["steps"] + LESSON["lab"]["files"] + [LESSON["lab"]["run"],
                                                                                   LESSON["lab"]["done_when"]])
             ).replace("`", ""),
}
if RUN.exists():   # the raw measured output, when this computer still has it
    for f in RUN.glob("os03*.out"):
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


LR, MR, CL, CM = "lr", "mr", "cl", "cm"
BASE = ["fridge", "rail", "leo", "mia", "crowd"]
NORAIL = {LR: "hide", MR: "hide"}

things = json.loads(json.dumps(STAGE["things"]))
links = json.loads(json.dumps(STAGE["links"]))
# the bottom of the video frame holds the captions: the badge gauge stands on the left wall, behind Leo, and the
# customers stand two steps nearer the counter
things["gauge"]["at"] = [-15, 3]
things["crowd"]["at"] = [4, -4]

SEQ_LIMIT = seq(["Your code", "JVM", "Kernel", "pids cgroup"], [
    {"from": "Your code", "to": "JVM", "label": "Thread.ofPlatform().start"},
    {"from": "JVM", "to": "Kernel", "label": "pthread_create: clone"},
    {"from": "Kernel", "to": "pids cgroup", "label": "one more task?"},
    {"from": "pids cgroup", "to": "Kernel", "label": "no: pids.max 64", "kind": "reply"},
    {"from": "Kernel", "to": "JVM", "label": "EAGAIN", "kind": "reply"},
    {"from": "JVM", "to": "Your code", "label": "OutOfMemoryError", "kind": "reply"},
], label="A full task limit: clone fails with EAGAIN, and the JVM throws OutOfMemoryError: unable to create native thread")

STORY = {
    "slug": "os-03", "lesson": "os-03", "section": 0,
    "title": "Baristas and order slips: threads in the JVM and the kernel",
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
        # ================= part 1: a thread shares the memory of its process
        {"part": 0, "title": "Each payment waits for the issuer, like steamed milk",
         "chips": ["A payment waits about 120 ms", "One barista: one line of work", "Too many baristas: a hard stop"],
         "show": BASE, "links": NORAIL,
         "beats": [
             {"say": "It is the morning rush at your coffee shop. Each payment waits about 120 ms for the card issuer.",
              "voice": "It is the morning rush at your coffee shop. Each payment waits about one hundred twenty milliseconds for the card issuer.",
              "mark": ["crowd"], "dim": ["mia"], "move": [[CL, "req", 0]],
              "notes": [["top", "120 ms for each payment", "plain"]]},
             {"say": "That wait is like a barista who waits for the milk to steam. With one barista, 50 payments wait one after the other.",
              "voice": "That wait is like a barista who waits for the milk to steam. With one barista, fifty payments wait one after the other.",
              "mark": ["leo"], "dim": ["mia"], "notes": [["left", "one line of work", "danger"]]},
             {"say": "A second coffee shop has its own fridge and its own till. So the two shops cannot share one cache or one counter.",
              "mark": ["fridge"], "dim": ["mia"], "notes": [["top", "fork: a copy of all", "danger"]]},
             {"say": "You want many baristas at one counter, with one fridge and one till. You hire one for each payment, but at 34 the shop stops.",
              "voice": "You want many baristas at one counter, with one fridge and one till. You hire one for each payment, but at thirty-four the shop stops.",
              "mark": ["leo", "mia"], "move": [[CL, "req", 0], [CM, "req", 300]],
              "notes": [["top", "it stops at 34", "danger"]]},
         ]},
        {"part": 0, "title": "Two baristas share one fridge: two threads",
         "chips": ["`clone` with `CLONE_VM`", "A task with a TID", "`fork` shares nothing"],
         "show": BASE, "links": NORAIL,
         "code": {"title": "the clone flags of a JVM thread", "lines": cut("text run_os03a",
             "CLONE_VM|CLONE_FS|CLONE_FILES|...",
             "  ...CLONE_SIGHAND|CLONE_THREAD|...",
             "Tgid:\t36",
             "Threads:\t35")},
         "beats": [
             {"say": "Leo and Mia work at one counter, with one fridge and one till. In the code, each barista is a thread, and the coffee shop is a process.",
              "mark": ["leo", "mia"], "notes": [["left", "Leo: a thread", "sand"], ["right", "Mia: a thread", "sand"]]},
             {"say": "Each thread has three things of its own: a program counter, its registers and a stack. The memory is shared.",
              "mark": ["fridge"], "notes": [["top", "shared: the fridge", "mint"]]},
             {"say": "The kernel schedules one kind of thing, a task, with an ID called the TID. Each badge on a barista is a task.",
              "voice": "The kernel schedules one kind of thing, a task, with an ID called the T I D. Each badge on a barista is a task.",
              "mark": ["leo"]},
             {"say": "The call `clone` makes a task, and its flags decide what the task shares. `CLONE_VM` shares the memory, and `CLONE_FILES` the open files.",
              "voice": "The call clone makes a task, and its flags decide what the task shares. One flag shares the memory, and one the open files.",
              "mark": ["fridge"], "line": [0, 1]},
             {"say": "`CLONE_THREAD` puts the task in the thread group of the caller. With none of these flags, `clone` is `fork`: a new process.",
              "voice": "The thread flag puts the task in the thread group of the caller. With none of these flags, clone is fork: a new process.",
              "mark": ["mia"], "line": [1]},
             {"say": "To the kernel, a process is a thread group. In the lab box, the JVM of the demo had `Tgid: 36` and `Threads: 35`.",
              "voice": "To the kernel, a process is a thread group. In the lab box, the JVM of the demo had thread group thirty-six, with thirty-five threads.",
              "mark": ["fridge"], "line": [2, 3], "notes": [["top", "Tgid 36, Threads 35", "plain"]]},
             {"say": "A signal from `kill` with a PID goes to the whole group, not to one thread.",
              "voice": "A signal from kill with a P I D goes to the whole group, not to one thread.",
              "mark": ["leo", "mia"]},
         ]},
        # ================= part 2: count the tasks
        {"part": 1, "title": "Your code hires 3, and the shop has 35",
         "chips": ["`/proc/<pid>/task/`", "35, 36 and 37 tasks", "Names cut at 15 characters"],
         "show": BASE, "links": NORAIL,
         "code": {"title": "in the lab box", "lines": cut("box1",
             "ls /proc/$pid/task | wc -l",
             "35",
             "cat /proc/$pid/task/*/comm | sort | ...",
             "     13 ForkJoinPool-1-",
             "      2 java",
             "      1 VM Thread",
             "      1 VM Periodic Tas")},
         "beats": [
             {"say": "Each task has a folder in `/proc/<pid>/task/`, named by its TID. Its name is in the file `comm`.",
              "voice": "Each task has a folder under the process, named by its T I D. Its name is in the file comm.",
              "mark": ["leo", "mia"], "line": [0]},
             {"say": "The demo `PaymentWorkers` starts 3 platform threads of its own, and 1,000 virtual threads that sleep. Make a guess: how many tasks?",
              "voice": "The demo, payment workers, starts three platform threads of its own, and one thousand virtual threads that sleep. Make a guess: how many tasks?",
              "mark": ["crowd"]},
             {"say": "Three runs gave 35, 36 and 37 tasks. Where do the others come from?",
              "voice": "Three runs gave thirty-five, thirty-six and thirty-seven tasks. Where do the others come from?",
              "mark": ["leo", "mia"], "line": [1], "notes": [["top", "35 to 37 tasks", "danger"]]},
             {"say": "13 work the slips: 12 carriers, one for each CPU of the box, and the timer of their pool. Mia is one of the carriers.",
              "voice": "Thirteen work the slips: twelve carriers, one for each CPU of the box, and the timer of their pool. Mia is one of the carriers.",
              "mark": ["mia"], "line": [2, 3], "notes": [["right", "13 ForkJoinPool tasks", "plain"]]},
             {"say": "10 tasks run the JVM itself, 5 clean for the garbage collector, and 2 compile code.",
              "voice": "Ten tasks run the J V M itself, five clean for the garbage collector, and two compile code.",
              "mark": ["fridge"], "line": [5, 6]},
             {"say": "Then 3 of your code, and 2 named `java`: the launcher thread and `main`. The kernel keeps only 15 characters of a name.",
              "voice": "Then three of your code, and two named java: the launcher thread and main. The kernel keeps only fifteen characters of a name.",
              "mark": ["leo"], "line": [4]},
         ]},
        {"part": 1, "title": "Before your code starts, a JVM is 30 tasks",
         "chips": ["`PaymentWorkers.java`", "2 CPUs: 25 tasks", "Each task counts against limits"],
         "show": BASE, "links": NORAIL,
         "code": {"title": "PaymentWorkers.java", "lines": cut("workers box1",
             "Thread.ofPlatform().name(\"fraud-scorer\")...",
             "var issuerCalls = Executors...",
             "  ...newVirtualThreadPerTaskExecutor();",
             "for (int i = 0; i < 1_000; i++) {",
             "    Thread.sleep(120_000);",
             "java -XX:ActiveProcessorCount=2 ...",
             "25")},
         "beats": [
             {"say": "In the code, the 3 platform threads have names: two ledger writers and `fraud-scorer`. The 1,000 sleepers are virtual threads.",
              "voice": "In the code, the three platform threads have names: two ledger writers, and fraud scorer. The one thousand sleepers are virtual threads.",
              "mark": ["leo"], "line": [0, 1, 2, 3, 4]},
             {"say": "Many counts follow the number of CPUs that the JVM sees. With `-XX:ActiveProcessorCount=2`, two runs gave 25 tasks each.",
              "voice": "Many counts follow the number of CPUs that the J V M sees. With an active processor count of two, two runs gave twenty-five tasks each.",
              "mark": ["mia"], "line": [5, 6], "notes": [["right", "2 CPUs: 25 tasks", "plain"]]},
             {"say": "So before your code starts one thread, a JVM is about 30 tasks. Each one counts against the limits of the kernel.",
              "voice": "So before your code starts one thread, a J V M is about thirty tasks. Each one counts against the limits of the kernel.",
              "mark": ["fridge"], "notes": [["top", "about 30 before your code", "danger"]]},
             {"say": "Then one barista, Leo, burns a full CPU. Which one is it?",
              "mark": ["leo"], "set": {"leo": {"sign": "busy"}}},
         ]},
        # ================= part 3: platform threads, ps -L and jstack
        {"part": 2, "title": "The kernel knows the badge number and the CPU",
         "chips": ["`ps -L`: TID and CPU", "One task for a whole life", "About 2 MB of stack"],
         "show": BASE, "links": NORAIL, "set": {"leo": {"sign": "busy"}},
         "code": {"title": "ps -L in the lab box", "lines": cut("box2",
             "ps -L -p $pid -o tid,pcpu,comm | ...",
             "  267 99.7 fraud-scorer",
             "  245  0.3 java",
             "  262  0.2 C1 CompilerThre")},
         "beats": [
             {"say": "Leo is a platform thread. It is one task for its whole life, from `Thread.ofPlatform().start`.",
              "voice": "Leo is a platform thread. It is one task for its whole life, from the start of a platform thread in Java.",
              "mark": ["leo"], "notes": [["left", "Leo: one task", "sand"]]},
             {"say": "The C library makes it with `pthread_create` and `clone`. So the kernel schedules it, and shows its CPU share.",
              "voice": "The C library makes it with P thread create and clone. So the kernel schedules it, and shows its CPU share.",
              "mark": ["leo"]},
             {"say": "The JVM reserves a stack for each platform thread: 2,040 KB of addresses. The kernel gives real memory one 4 KB page at a time.",
              "voice": "The J V M reserves a stack for each platform thread: two thousand forty kilobytes of addresses. The kernel gives real memory one four kilobyte page at a time.",
              "mark": ["fridge"], "notes": [["top", "stack: 2,040 KB of addresses", "plain"]]},
             {"say": "Now `ps -L` lists the tasks with their CPU share. Badge 267 uses almost all of one CPU: 99.7%.",
              "voice": "Now P S dash L lists the tasks with their CPU share. Badge two hundred sixty-seven uses almost all of one CPU.",
              "mark": ["leo"], "line": [0, 1], "notes": [["left", "TID 267: 99.7%", "danger"]]},
             {"say": "The kernel knows the badge number and the CPU time. It does not know the Java name or the stack.",
              "mark": ["leo"], "line": [1, 2, 3]},
         ]},
        {"part": 2, "title": "jstack names the same badge: nid 267",
         "chips": ["`nid=267`: the TID", "`cpu=5152.83ms` in 5.16 s", "Join on the TID"],
         "flat": {"code": {"title": "ps -L, then jstack, in the lab box", "lines": cut("box2",
             "  267 99.7 fraud-scorer",
             "jstack $pid | grep -A3 \"nid=$HOT \"",
             "\"fraud-scorer\" #27 [267] prio=5 os_prio=0 ...",
             "  ... cpu=5152.83ms elapsed=5.16s ...",
             "  ... tid=0x0000ffff7c14db90 nid=267 runnable ...",
             "   java.lang.Thread.State: RUNNABLE",
             "at sfz.os.l03.demo.PaymentWorkers.score(...",
             "  ...PaymentWorkers.java:45)")}},
         "beats": [
             {"say": "The JVM knows the Java names. Search its thread dump from `jstack` for the same number.",
              "voice": "The J V M knows the Java names. Search its thread dump from J stack for the same number.",
              "line": [0, 1]},
             {"say": "Read the header from left to right. `fraud-scorer` is the Java name, and `#27` is the Java thread ID.",
              "voice": "Read the header from left to right. Fraud scorer is the Java name, and twenty-seven is the Java thread ID.",
              "line": [2]},
             {"say": "`[267]` and `nid=267` are the TID, the badge number that the kernel gave.",
              "voice": "Two hundred sixty-seven, after N I D, is the T I D: the badge number from the kernel.",
              "line": [2, 4]},
             {"say": "It used `cpu=5152.83ms` in `elapsed=5.16s`: one full CPU.",
              "voice": "It used about five point one five seconds of CPU in five point one six seconds: one full CPU.",
              "line": [3]},
             {"say": "The `tid=0x...` value is an address inside the JVM. The kernel does not know it.",
              "voice": "The hex T I D value is an address inside the J V M. The kernel does not know it.",
              "line": [4]},
             {"say": "The top frame names the method: `PaymentWorkers.score`, line 45. That is the busy loop.",
              "voice": "The top frame names the method: score, in payment workers, line forty-five. That is the busy loop.",
              "line": [5, 6, 7]},
         ]},
        {"part": 2, "title": "The lab joins the two lists on the TID",
         "chips": ["`ThreadMap`, keyed by TID", "Names are cut, IDs differ", "One task is not in the dump"],
         "show": BASE, "links": NORAIL, "set": {"leo": {"sign": "busy"}},
         "code": {"title": "ThreadDump.kt", "lines": cut("dump",
             "private val byTid = threads.associateBy ...",
             "  ...{ it.osTid }",
             "fun hottest(): Pair<OsTask, DumpedThread?> {",
             "  val task = tasks.maxBy { it.cpuPercent }",
             "  return task to javaThreadFor(task.tid)",
             "fun tasksNotInDump(): List<OsTask> = ...",
             "  ... tasks.filter { it.tid !in byTid }")},
         "beats": [
             {"say": "Names are cut at 15 characters, and Java IDs mean nothing to the kernel. So join on the TID.",
              "voice": "Names are cut at fifteen characters, and Java IDs mean nothing to the kernel. So join on the T I D.",
              "mark": ["leo"], "line": [0, 1], "notes": [["left", "join on the badge", "mint"]]},
             {"say": "The lab builds that join. It reads a `ps -L` file and a `jstack` file, and keys the threads by TID.",
              "voice": "The lab builds that join. It reads a P S file and a J stack file, and keys the threads by T I D.",
              "mark": ["leo"], "line": [0, 1]},
             {"say": "Then `hottest` takes the task with the most CPU and finds its Java thread.",
              "mark": ["leo"], "line": [2, 3, 4]},
             {"say": "One task has no Java thread: the launcher, whose TID is the PID. It only waits for `main` to end.",
              "voice": "One task has no Java thread: the launcher, whose T I D is the P I D. It only waits for main to end.",
              "mark": ["mia"], "line": [5, 6]},
             {"say": "Is the hot task a garbage collector or a compiler thread? Then the CPU goes to the JVM, not to your code.",
              "voice": "Is the hot task a garbage collector or a compiler thread? Then the CPU goes to the J V M, not to your code.",
              "mark": ["fridge"]},
             {"say": "Now the rush grows, and you hire one barista for each payment that waits.",
              "mark": ["crowd"], "set": {"crowd": {"people": 8}}},
         ]},
        # ================= part 4: the task limit
        {"part": 3, "title": "One new barista for each waiting payment",
         "chips": ["`ThreadFlood platform 200`", "`--pids-limit 64`", "Each waiter holds a task"],
         "show": BASE + ["gauge"], "links": NORAIL, "set": {"crowd": {"people": 8}, "gauge": {"value": 0.45}},
         "code": {"title": "ThreadFlood.java", "lines": cut("flood box3",
             "Runnable waitForIssuer = () -> {",
             "    release.await();",
             "for (int i = 0; i < n; i++) {",
             "  started.add(virtual ? ...",
             "  ... : Thread.ofPlatform().start(...",
             "docker run --rm --pids-limit 64 ...")},
         "beats": [
             {"say": "Here is the first fix: one more platform barista for each payment. Each one only waits for the issuer.",
              "mark": ["crowd"], "line": [0, 1, 2, 3, 4], "move": [[CL, "req", 0], [CM, "req", 300]],
              "notes": [["top", "first fix: more baristas", "plain"]]},
             {"say": "But a coffee shop has a badge limit. A program that calls `fork` in a loop can fill the task table of the kernel.",
              "voice": "But a coffee shop has a badge limit. A program that calls fork in a loop can fill the task table of the kernel.",
              "mark": ["gauge"]},
             {"say": "Then nothing can start, also in other containers on the same host.",
              "mark": ["gauge"], "notes": [["top", "a cap on the badges", "plain"]]},
             {"say": "So the kernel can cap the tasks of a cgroup: processes that the kernel limits as one. Each container is a cgroup.",
              "voice": "So the kernel can cap the tasks of a C group: processes that the kernel limits as one. Each container is a C group.",
              "mark": ["gauge"]},
             {"say": "Docker sets the cap with `--pids-limit`. Make a guess: with a limit of 64, how many of 200 threads start?",
              "voice": "Docker sets the cap with the P I Ds limit flag. Make a guess: with a limit of sixty-four, how many of two hundred threads start?",
              "mark": ["gauge"], "line": [5]},
         ]},
        {"part": 3, "title": "At 34 baristas, the shop hires no one more",
         "chips": ["`EAGAIN` from `clone`", "63 of 64 tasks", "The error blames memory"],
         "show": BASE + ["gauge"], "links": NORAIL, "set": {"crowd": {"people": 8}, "gauge": {"value": 0.98}},
         "code": {"title": "Output, under --pids-limit 64", "lines": cut("box3",
             "64",
             "... pthread_create failed (EAGAIN) ...",
             "failed after 34 platform threads: ...",
             "  ... unable to create native thread: ...",
             "OS threads in this JVM: 63",
             "max 4")},
         "beats": [
             {"say": "Three runs stopped after 34, 35 and 34 threads. The JVM held 63 tasks, and the box allowed 64.",
              "voice": "Three runs stopped after thirty-four, thirty-five and thirty-four threads. The J V M held sixty-three tasks, and the box allowed sixty-four.",
              "mark": ["gauge"], "line": [0, 2, 4], "notes": [["top", "63 of 64 badges", "danger"]]},
             {"say": "The other 29 tasks belonged to the JVM itself. In `pids.events`, `max 4` says that four times, a `clone` hit the limit.",
              "voice": "The other twenty-nine tasks belonged to the J V M itself. In the P I Ds events file, max four says that four times, a clone hit the limit.",
              "mark": ["gauge"], "line": [5]},
             {"say": "The error says `OutOfMemoryError: unable to create native thread`. But the fridge is almost empty.",
              "voice": "The error says: out of memory, unable to create native thread. But the fridge is almost empty.",
              "mark": ["fridge"], "line": [2, 3], "set": {"fridge": {"food": 1}}, "notes": [["top", "the heap was almost empty", "danger"]]},
             {"say": "So the usual mistake is a bigger heap. The heap was not full: the kernel refused a task.",
              "mark": ["fridge"], "set": {"fridge": {"food": 1}}, "notes": [["top", "a bigger heap: no help", "danger"]]},
         ]},
        {"part": 3, "title": "clone fails with EAGAIN, and the JVM blames memory",
         "chips": ["`pthread_create`, then `clone`", "`pids.max` says no", "Read `pids.events` first"],
         "flat": {"svg": SEQ_LIMIT},
         "code": {"title": "in the container", "lines": cut("box3",
             "cat /sys/fs/cgroup/pids.max",
             "64",
             "cat /sys/fs/cgroup/pids.events",
             "max 4")},
         "beats": [
             {"say": "Here is the order. Your code starts a platform thread, and the JVM calls `pthread_create`, which calls `clone`.",
              "voice": "Here is the order. Your code starts a platform thread, and the J V M calls P thread create, which calls clone.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "The kernel asks the cgroup for one more task. The file `pids.max` says 64, and the group has 64.",
              "voice": "The kernel asks the C group for one more task. The file P I Ds max says sixty-four, and the group has sixty-four.",
              "n": 4, "hi": ["m2", "m3"], "line": [0, 1]},
             {"say": "So `clone` returns `EAGAIN`: try again later.",
              "voice": "So clone returns an error that says: try again later.",
              "n": 5, "hi": ["m4"]},
             {"say": "The JVM turns it into `OutOfMemoryError`. The name of the error points at memory, but the cause is the task limit.",
              "voice": "The J V M turns it into an out of memory error. The name of the error points at memory, but the cause is the task limit.",
              "n": 6, "hi": ["m5"]},
             {"say": "So after that error, read `pids.max` and `pids.events`, before you add memory.",
              "voice": "So after that error, read P I Ds max and P I Ds events, before you add memory.",
              "n": 6, "line": [0, 1, 2, 3]},
             {"say": "A higher limit helps for a time, but each platform barista still costs a badge while it only waits. Can a wait cost no badge?",
              "n": 6},
         ]},
        # ================= part 5: virtual threads
        {"part": 4, "title": "A slip goes back on the rail",
         "chips": ["A virtual thread: a Java object", "Unmount on a wait", "12 carriers, one for each CPU"],
         "show": BASE, "set": {"crowd": {"people": 8}, "rail": {"orders": ["21", "22", "23", "24"]}},
         "code": {"title": "ThreadFlood.java, virtual", "lines": cut("flood workers",
             "started.add(virtual ? ...",
             "  ...Thread.ofVirtual().start(waitForIssuer)",
             "    release.await();",
             "var issuerCalls = Executors...",
             "  ...newVirtualThreadPerTaskExecutor();")},
         "beats": [
             {"say": "So each payment becomes an order slip on the rail. In the code, a slip is a virtual thread: a Java object, not a task.",
              "mark": ["rail"], "line": [0, 1], "notes": [["top", "a slip: a virtual thread", "sand"]]},
             {"say": "To run, a slip goes to a barista on duty, a carrier. Mia is a carrier: a platform thread of a pool of the JVM.",
              "mark": ["mia"], "move": [[MR, "req", 0], [CM, "back", 900, "back"]], "notes": [["right", "Mia: a carrier", "sand"]]},
             {"say": "The pool has one carrier for each CPU that the JVM sees. In the lab box, that is 12 workers.",
              "voice": "The pool has one carrier for each CPU that the J V M sees. In the lab box, that is twelve workers.",
              "mark": ["mia"]},
             {"say": "Mia starts the milk. While it steams, she pins the slip back on the rail and takes the next one.",
              "mark": ["mia"], "move": [[MR, "msg", 0, "back"], [MR, "req", 900]]},
             {"say": "In the code, the virtual thread unmounts on a wait: `Thread.sleep`, a socket read or `CountDownLatch.await`.",
              "voice": "In the code, the virtual thread unmounts on a wait: a sleep, a socket read, or a latch.",
              "mark": ["rail"], "line": [2]},
             {"say": "The JVM saves the stack frames of the virtual thread on the heap, and frees the carrier.",
              "voice": "The J V M saves the stack frames of the virtual thread on the heap, and frees the carrier.",
              "mark": ["fridge"], "notes": [["top", "stack to the heap", "plain"]]},
             {"say": "When the wait ends, the slip goes to any free carrier. Your code still reads from the top to the bottom.",
              "mark": ["rail"], "line": [3, 4], "move": [[LR, "req", 0], [MR, "req", 300]]},
         ]},
        {"part": 4, "title": "10,000 waits fit on 37 tasks",
         "chips": ["`ThreadFlood virtual 10000`", "37 OS threads", "Same limit of 64"],
         "show": BASE + ["gauge"], "set": {"crowd": {"people": 8}, "rail": {"orders": ["25", "26", "27", "28", "29"]},
                                           "gauge": {"value": 0.98}},
         "code": {"title": "Output, under --pids-limit 64", "lines": cut("box4",
             "docker run --rm --pids-limit 64 ...",
             "  ...ThreadFlood.java virtual 10000",
             "started 10,000 virtual threads",
             "OS threads in this JVM: 37")},
         "beats": [
             {"say": "Now run the same waits on virtual threads, under the same limit of 64. Make a guess: how many OS threads?",
              "voice": "Now run the same waits on virtual threads, under the same limit of sixty-four. Make a guess: how many O S threads?",
              "mark": ["gauge"], "line": [0, 1]},
             {"say": "All 10,000 started, in three runs. The JVM had 37 OS threads each time.",
              "voice": "All ten thousand started, in three runs. The J V M had thirty-seven O S threads each time.",
              "mark": ["gauge"], "line": [2, 3], "set": {"gauge": {"value": 0.58}}, "notes": [["top", "37 badges", "mint"]]},
             {"say": "Each waiting slip holds no badge. The kernel sees 12 carriers and the tasks of the JVM, and nothing more.",
              "voice": "A slip on the rail holds no badge. The kernel sees twelve carriers and the tasks of the J V M, and nothing more.",
              "mark": ["rail"], "set": {"gauge": {"value": 0.58}}, "move": [[MR, "msg", 0, "back"], [MR, "req", 700]]},
         ]},
        {"part": 4, "title": "A pinned slip keeps its barista",
         "chips": ["Pinning keeps the carrier", "Not faster threads", "One virtual thread per task"],
         "show": BASE, "set": {"crowd": {"people": 8}, "rail": {"orders": ["25", "26", "27", "28", "29"]},
                                           "gauge": {"value": 0.58}, "leo": {"sign": "busy"}},
         "code": {"title": "a dump of the virtual threads", "lines": cut("text",
             "jcmd <pid> Thread.dump_to_file ...",
             "  ... -format=json <file>")},
         "beats": [
             {"say": "Some waits keep the carrier: the slip is pinned. In JDK 21, a wait inside `synchronized` pinned, and JDK 24 removed that.",
              "voice": "Some waits keep the carrier: the slip is pinned. In JDK twenty-one, a wait inside a synchronized block pinned, and JDK twenty-four removed that.",
              "mark": ["mia"], "notes": [["right", "a pinned slip", "danger"]]},
             {"say": "A wait inside a class initializer still pins, and so does native code that calls back into Java and waits.",
              "mark": ["mia"]},
             {"say": "With all 12 carriers pinned, no other virtual thread of the JVM can run.",
              "voice": "With all twelve carriers pinned, no other virtual thread of the J V M can run.",
              "mark": ["rail"], "notes": [["top", "12 pinned: all stop", "danger"]]},
             {"say": "Slips also do not make busy Leo faster. JEP 444 says that virtual threads are not faster threads.",
              "voice": "Slips also do not make busy Leo faster. J E P four hundred forty-four says that virtual threads are not faster threads.",
              "mark": ["leo"], "notes": [["left", "busy work: no gain", "plain"]]},
             {"say": "Do not keep virtual threads in a pool. Make one for each task, and cap the calls to a slow service with a `Semaphore`.",
              "voice": "Do not keep virtual threads in a pool. Make one for each task, and cap the calls to a slow service with a semaphore.",
              "mark": ["crowd"]},
             {"say": "And `jstack` lists only platform threads. For the slips, use `jcmd` with `Thread.dump_to_file`.",
              "voice": "And J stack lists only platform threads. For the slips, use J command, with thread dump to file.",
              "mark": ["rail"], "line": [0, 1]},
         ]},
        # ================= how to do it, and the return
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Two files of real output", "8 tests fail, then pass", "Join on the TID"],
         "flat": {"code": {"title": "Terminal, from the labs folder", "lines": cut("text",
             "./gradlew :os:test --tests 'sfz.os.l03.*'",
             "... all 8 failed.",
             "labs/os/src/test/resources/sfz/os/l03/payment-workers.ps.txt",
             "labs/os/src/main/kotlin/sfz/os/l03/ThreadDump.kt",
             "Write ThreadDump.nidToTid and ThreadDump.parse ...",
             "Write the three methods of ThreadMap.",
             "./gradlew :os:test --tests 'sfz.os.l03.*'",
             "All 8 tests in ThreadMapTest pass.")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the lab tests with Gradle: on the test Mac, all 8 failed.",
              "voice": "Now do it on your own computer. From the labs folder, run the lab tests with Gradle: on the test Mac, all eight failed.",
              "line": [0, 1]},
             {"say": "Open the two files of `ps -L` and `jstack` output. They are real output of the demo in the lab box.",
              "voice": "Open the two files of P S and J stack output. They are real output of the demo in the lab box.",
              "line": [2]},
             {"say": "Write the parser of the dump, and then the three methods of `ThreadMap`, with one map by TID.",
              "voice": "Write the parser of the dump, and then the three methods of thread map, one map by thread I D.",
              "line": [3, 4, 5]},
             {"say": "Run the tests until all 8 pass. Then say which task is not in the dump, and why.",
              "voice": "Run the tests until all eight pass. Then say which task is not in the dump, and why.",
              "line": [6, 7]},
         ]},
        {"part": 4, "title": "Next morning, the rail is long, the staff short",
         "chips": ["`pids.events` in the pod", "`ps -L`, then `jstack`", "A `Semaphore` before slow calls"],
         "show": BASE + ["gauge"], "set": {"crowd": {"people": 8}, "rail": {"orders": ["31", "32", "33", "34", "35"]},
                                           "gauge": {"value": 0.58}},
         "code": {"title": "in your pod", "lines": cut("text",
             "unable to create native thread",
             "ls /proc/<pid>/task | wc -l",
             "ps -L",
             "jstack")},
         "beats": [
             {"say": "The next morning, the rail is long, and the staff stays at 37 badges. Each payment waits on a slip.",
              "voice": "The next morning, the rail is long, and the staff stays at thirty-seven badges. Each payment waits on a slip.",
              "mark": ["rail"], "move": [[CM, "req", 0], [MR, "msg", 600, "back"]], "notes": [["top", "the staff stays at 37", "mint"]]},
             {"say": "In your code, look for the threads that only wait for another service. On JDK 21 or later, they can be virtual threads.",
              "voice": "In your code, look for the threads that only wait for another service. On JDK twenty-one or later, they can be virtual threads.",
              "mark": ["crowd"]},
             {"say": "If a pod logs `unable to create native thread`, read `pids.events`, and count the tasks.",
              "voice": "If a pod logs: unable to create native thread, read the P I Ds events file, and count the tasks.",
              "mark": ["gauge"], "line": [0, 1]},
             {"say": "Is one pod at 100% of a CPU? Run `ps -L` and `jstack`, and join them on the TID.",
              "voice": "Is one pod at one full CPU? Run P S dash L and J stack, and join them on the T I D.",
              "mark": ["leo"], "line": [2, 3], "notes": [["right", "join on the TID", "plain"]]},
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
        code = st.get("code") or (st.get("flat") or {}).get("code")
        if code:
            big = "flat" in st and "code" in st["flat"]
            mx, ml = (14, 60) if big else (8, 44)
            if len(code["lines"]) > mx:
                bad.append(f"step {s + 1}: {len(code['lines'])} code lines")
            for l in code["lines"]:
                if len(l.expandtabs(8)) > ml:
                    bad.append(f"step {s + 1}: code line of {len(l)}: {l}")
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\d", t):
                bad.append(f"step {s + 1} beat {b + 1}: a digit in the voice")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in {"morning", "nothing", "thing", "string", "pending", "setting", "blocking"}:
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
    out = ROOT / "content/story/os-03.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
