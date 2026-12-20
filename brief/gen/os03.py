"""Lesson os-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/os03.py

The running example: `PaymentWorkers.java`, a small payment service with two ledger writers that sleep, one fraud
scorer that burns a CPU and 1,000 virtual threads that wait for the card issuer; and `ThreadFlood.java` under a
limit of 64 tasks. The Linux runs are in the lab box (Linux 6.12 on arm64, 12 CPUs, Temurin 25.0.5.1, in Docker on
the test Mac, an Apple M2 Max). The runs are listed in brief/retrofit/os-03.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, compare, figure

MAN = "https://man7.org/linux/man-pages/"
JEP444 = "https://openjdk.org/jeps/444"
JEP491 = "https://openjdk.org/jeps/491"


def sh(title, src):
    return {"lang": "bash", "title": title, "src": src.strip() + "\n"}


DEMO = "labs/os/src/demo/java/sfz/os/l03/demo/"
BOX = "From the `labs` folder, start the lab box: `docker compose -f env/labbox.yml run --rm box`."

# ------------------------------------------------------------------ part 1
S0 = """A thread is a task that shares the memory of its process. On Linux, a process and a thread are made by the same call, `clone`, and its flags decide what the new task shares.

Why threads at all? A payment service waits about 120 ms for the card issuer on each payment. With one line of work, 50 payments wait one after the other. With one process for each payment, as `fork` gives, each copy has its own heap, and the copies cannot share one cache or one counter. You want many lines of work in one process, with one memory.

Each line of work needs three things of its own: a program counter, its registers, and a stack. One such line of work is a thread.

The kernel schedules one kind of thing, a task, with an ID called the TID. `clone` makes a task. In the lesson on system calls, the JVM started each thread with these flags:

```text
CLONE_VM|CLONE_FS|CLONE_FILES|CLONE_SIGHAND|CLONE_THREAD|...
```

- `CLONE_VM`: share the memory.
- `CLONE_FILES`: share the table of open files.
- `CLONE_SIGHAND`: share the signal handlers.
- `CLONE_THREAD`: join the thread group of the caller.

`fork`, through `clone` with none of these flags, gives a copy of each thing, so the new task is a new process. To the kernel, a process is a thread group: tasks that share one memory. The PID of the process is the TID of its first task, and `/proc/<pid>/status` shows it as `Tgid`. In the lab box, the JVM of the demo had `Tgid: 36` and `Threads: 35`.

A signal that `kill <pid>` sends goes to the thread group, not to one thread.

The JVM maps Java threads onto these tasks in two ways: one task for each platform thread, or many virtual threads on a few tasks. The parts below count the tasks, join them to Java names, hit a limit, and then remove most of the tasks.

Next action: read the four flags again, and say which one makes a thread and not a process."""


def anatomy(wide):
    parts = [("CLONE_VM", "acc", "memory", "one heap for all"),
             ("CLONE_FILES", "lilac", "open files", "one fd table"),
             ("CLONE_SIGHAND", "lilac", "signal handlers", "one set"),
             ("CLONE_THREAD", "sky", "thread group", "same Tgid")]
    label = ("Four clone flags of a JVM thread: CLONE_VM shares the memory, CLONE_FILES the open files, CLONE_SIGHAND "
             "the signal handlers, and CLONE_THREAD puts the task in the same thread group.")
    if wide:
        s = Svg(700, 136, label)
        widths, gap = [120, 140, 160, 150], 18
        x = (700 - sum(widths) - gap * 3) / 2
        for (t, hue, a, b), w in zip(parts, widths):
            s.card(x, 18, w, 44, t, hue, "code")
            s.text(x + w / 2, 90, a, "lbl")
            s.text(x + w / 2, 110, b, "cap sm mute")
            x += w + gap
        return s.svg()
    s = Svg(340, 4 * 56 + 16, label)
    for i, (t, hue, a, b) in enumerate(parts):
        y = 12 + i * 56
        s.card(22, y, 160, 44, t, hue, "code")
        s.text(196, y + 19, a, "lbl", "start")
        s.text(196, y + 36, b, "cap sm mute", "start")
    return s.svg()


FIG0 = figure(
    "Four clone flags make a new task share the process",
    "The flags of `clone` for a JVM thread, from the strace of the lesson on system calls. A card is one flag.",
    anatomy(True), anatomy(False),
    "With none of these flags, `clone` makes a new process, as `fork` does.")

# ------------------------------------------------------------------ part 2
S1 = """Count the tasks of a Java process under `/proc/<pid>/task/`. Each task has a folder there, named by its TID, with a file `comm` that holds its name.

`PaymentWorkers` starts 3 platform threads of its own: `ledger-writer-1`, `ledger-writer-2` and `fraud-scorer`. It also starts 1,000 virtual threads that sleep. In the lab box on the test Mac, three runs gave 35, 36 and 37 tasks.

So where do the other tasks come from? `sort | uniq -c` on the names of one run of 35 gave these groups:

- 13 `ForkJoinPool-1-`: the 12 carriers of the virtual threads, one for each CPU of the box, and `ForkJoinPool-1-delayScheduler`, the timer of that pool.
- 10 service threads of the JVM, such as `VM Thread`, `Signal Dispatcher`, `Finalizer` and `Reference Handler`.
- 5 for the G1 garbage collector, such as `GC Thread#0` and `G1 Conc#0`.
- 3 of your code, 2 JIT compilers (`C1` and `C2`), and 2 named `java`: the launcher thread, whose TID is the PID, and `main`.

The kernel keeps only the first 15 characters of a name, so `ForkJoinPool-1-worker-11` shows as `ForkJoinPool-1-`. The count of JIT threads changes between runs: one, two or three `C2 CompilerThre` lines.

Many counts follow the number of CPUs that the JVM sees. With `-XX:ActiveProcessorCount=2`, two runs gave 25 tasks each.

Each of these tasks counts against the limits of the kernel, as the next parts show. Before your code starts one thread, a JVM is already about 30 tasks.

Next action: run the box, and guess the most common name before the `uniq` line."""

ROWS1 = [("Virtual-thread pool", 13, "13", "mint"), ("JVM service", 10, "10", "stone"), ("G1 collector", 5, "5", "butter"),
         ("Your code", 3, "3", "sky"), ("JIT compilers", 2, "2", "stone"), ("Launcher, main", 2, "2", "sky")]
FIG1 = figure(
    "Your code started 3 of the 35 tasks of the JVM",
    "Tasks of one run of `PaymentWorkers`, grouped by their names in `/proc/<pid>/task/*/comm`.",
    bars(ROWS1, 14, "Bars: the virtual-thread pool 13 tasks, JVM service threads 10, the G1 collector 5, your code 3, "
         "JIT compilers 2, the launcher and main 2.", 3),
    bars(ROWS1, 14, "Bars: pool 13, JVM service 10, G1 5, your code 3, JIT 2, launcher and main 2.", 3, wide=False),
    "One run in the lab box on the test Mac, with 12 CPUs. Two more runs had 36 and 37 tasks.")

TRY1 = sh("in the lab box", """
javac -d /tmp/out os/src/demo/java/sfz/os/l03/demo/*.java
java -cp /tmp/out sfz.os.l03.demo.PaymentWorkers 120 & pid=$!
sleep 3
ls /proc/$pid/task | wc -l
cat /proc/$pid/task/*/comm | sort | uniq -c | sort -rn | head -5
kill $pid
java -XX:ActiveProcessorCount=2 -cp /tmp/out sfz.os.l03.demo.PaymentWorkers 120 & pid=$!
sleep 3; ls /proc/$pid/task | wc -l; kill $pid
""")

# ------------------------------------------------------------------ part 3
S2 = """To find the thread that burns a CPU, take its TID from `ps -L`, and find the same number in `jstack`. The kernel knows the TID and the CPU time. The JVM knows the Java name and the stack. The TID joins the two.

A platform thread, from `Thread.ofPlatform().start(...)` or `new Thread(...).start()`, is one task for its full life. `pthread_create` in the C library makes it with `clone`. So the kernel schedules it, `ps` shows its CPU share, and a `Thread.sleep` puts the task to sleep.

The JVM also reserves a stack for each platform thread. In the lab box, `java -XX:+PrintFlagsFinal` printed `ThreadStackSize = 2040` (KB), so about 2 MB of addresses for each thread. The kernel gives real memory one 4 KB page at a time, when the thread first touches it.

In the box on the test Mac, the demo showed this after 5 seconds:

```text
  267 99.7 fraud-scorer
  245  0.3 java
  262  0.2 C1 CompilerThre
```

and `jstack` printed this header for TID 267:

```text
"fraud-scorer" #27 [267] prio=5 os_prio=0 cpu=5152.83ms elapsed=5.16s tid=0x0000ffff7c14db90 nid=267 runnable
   java.lang.Thread.State: RUNNABLE
	at sfz.os.l03.demo.PaymentWorkers.score(PaymentWorkers.java:45)
```

Read the header from left to right. `fraud-scorer` is the Java name. `#27` is the Java thread ID that `Thread.threadId()` returns. `[267]` and `nid=267` are the TID, in decimal. `cpu=5152.83ms` in `elapsed=5.16s` says that the thread used one full CPU. `tid=0x...` is the address of the record of the JVM for the thread, and the kernel does not know it.

Names are cut at 15 characters, and Java IDs mean nothing to the kernel. So join on the TID, never on a name.

The lab builds this join as a small tool that reads a `ps -L` file and a `jstack` file.

Next action: run the box, and find the method on the top of the stack of the hot thread."""


def header(wide):
    parts = [('"fraud-scorer"', "sky", "Java name", "cut to 15 in comm"),
             ("#27", "stone", "Java thread ID", "threadId()"),
             ("[267]", "acc", "the TID", "same as ps -L"),
             ("cpu=5152.83ms", "butter", "CPU time", "in 5.16 s alive")]
    label = ("The header of one jstack entry in four parts: the Java name fraud-scorer, the Java thread ID 27, the TID "
             "267 that ps -L shows, and the CPU time 5152.83 ms.")
    if wide:
        s = Svg(700, 136, label)
        widths, gap = [160, 120, 120, 170], 18
        x = (700 - sum(widths) - gap * 3) / 2
        for (t, hue, a, b), w in zip(parts, widths):
            s.card(x, 18, w, 44, t, hue, "code")
            s.text(x + w / 2, 90, a, "lbl")
            s.text(x + w / 2, 110, b, "cap sm mute")
            x += w + gap
        return s.svg()
    s = Svg(340, 4 * 56 + 16, label)
    for i, (t, hue, a, b) in enumerate(parts):
        y = 12 + i * 56
        s.card(30, y, 160, 44, t, hue, "code")
        s.text(204, y + 19, a, "lbl", "start")
        s.text(204, y + 36, b, "cap sm mute", "start")
    return s.svg()


FIG2 = figure(
    "The TID in a jstack header joins the JVM to the kernel",
    "The first line of the `jstack` entry of the hot thread, cut into its parts.",
    header(True), header(False),
    "One run in the lab box on the test Mac, JDK 25. `nid=267` at the end of the line is the same TID.")

TRY2 = sh("in the lab box", """
java -cp /tmp/out sfz.os.l03.demo.PaymentWorkers 120 & pid=$!
sleep 5
ps -L -p $pid -o tid,pcpu,comm | sort -k2 -nr | head -3
HOT=$(ps -L -p $pid -o tid,pcpu --no-headers | sort -k2 -nr | head -1 | awk '{print $1}')
jstack $pid | grep -A3 "nid=$HOT "
kill $pid
""")

# ------------------------------------------------------------------ part 4
S3 = """A container can have a limit on its tasks, and each platform thread counts as one. When the limit is full, `clone` fails with `EAGAIN`, and the JVM throws `OutOfMemoryError: unable to create native thread`.

Why a limit? A program that calls `fork` in a loop fills the task table of the kernel. Then nothing can start, also on other containers of the same host. So the kernel can cap the tasks of a cgroup, a group of processes that the kernel limits as one. Each container is a cgroup.

Docker sets the cap with `--pids-limit`, and the container reads it in `/sys/fs/cgroup/pids.max`. The lesson on containers opens cgroups.

`ThreadFlood` starts platform threads that each wait, as payments wait for a slow issuer. Under `--pids-limit 64`, three runs on the test Mac stopped after 34, 35 and 34 threads:

```text
[0.426s][warning][os,thread] Failed to start thread "Unknown thread" - pthread_create failed (EAGAIN) for attributes: stacksize: 2040k, guardsize: 4k, detached.
failed after 34 platform threads: unable to create native thread: possibly out of memory or process/resource limits reached
OS threads in this JVM: 63
```

The JVM held 63 tasks, and the box had 64. The other 29 tasks belonged to the JVM itself. `pids.events` printed `max 4`: four times, a `clone` hit the limit.

The error says memory, and the heap was almost empty. The kernel refused a task. So when you see "unable to create native thread", check the task limit before you add memory. Read `pids.max` and `pids.events` in the container.

A higher limit helps for a time. But each platform thread still costs a task and a stack while it only waits. The next part removes that cost.

Next action: run the box from the `labs` folder on your Mac, and read the three parts of the output."""


def fig3(wide):
    return sequence(
        "Sequence with three parties: your code calls Thread start, the JVM calls pthread_create, which calls clone. "
        "The kernel finds the pids limit of 64 full and returns EAGAIN. The JVM throws OutOfMemoryError: unable to "
        "create native thread.",
        [(("Your code", "Code"), "sky"), ("JVM", "mint"), (("Kernel (cgroup)", "Kernel"), "stone")],
        [("call", 0, 1, ("Thread.start()", "start()")),
         ("call", 1, 2, ("pthread_create: clone", "clone")),
         ("note", 2, ("pids.max = 64: full", "64: full"), "acc"),
         ("reply", 2, 1, "EAGAIN"),
         ("reply", 1, 0, ("OutOfMemoryError", "OOM error"))], wide=wide)


FIG3 = figure(
    "A full task limit comes back as an error that blames memory",
    "The path of the thread start that failed, from the top to the bottom.",
    fig3(True), fig3(False),
    "From `ThreadFlood platform 200` under `--pids-limit 64` on the test Mac: 34, 35 and 34 threads in three runs.")

TRY3 = sh("on your Mac, in labs/", """
docker run --rm --pids-limit 64 -v "$PWD":/labs -w /labs sfz-labbox:1 \\
  bash -c 'cat /sys/fs/cgroup/pids.max; java os/src/demo/java/sfz/os/l03/demo/ThreadFlood.java platform 200; cat /sys/fs/cgroup/pids.events'
""")
TRY3["file"] = DEMO + "ThreadFlood.java"

# ------------------------------------------------------------------ part 5 (the video "threads-context-switch" sits here)
S4 = """Run each wait on a virtual thread, and 10,000 payments can wait on about 37 tasks. Under the same `--pids-limit 64`, `ThreadFlood virtual 10000` started all 10,000 in three runs on the test Mac, and the JVM had 37 OS threads each time.

A virtual thread is a Java object, not a task. To run, it mounts on a carrier: a platform thread of a `ForkJoinPool` that the JVM keeps for this job. JEP 444 says that the pool has one carrier for each available processor by default. That is the 12 `ForkJoinPool-1-worker` threads of the lab box.

When a virtual thread waits, for example in `Thread.sleep`, a socket read, `ReentrantLock.lock()` or `CountDownLatch.await()`, the JVM unmounts it. It saves the stack frames of the thread on the heap and frees the carrier for another virtual thread. When the wait ends, the virtual thread mounts again on any free carrier. The kernel sees 12 busy tasks, and your code still reads from the top to the bottom.

Some waits keep the carrier. That is called pinning. In JDK 21, a wait inside `synchronized` pinned. JEP 491 removed that in JDK 24. The JEP lists the cases that still pin:

- a wait inside a class initializer;
- a wait for another thread that initializes a class;
- native code that calls back into Java and waits.

With 12 pinned carriers, no other virtual thread of the JVM can run.

JEP 444 is clear on speed: "Virtual threads are not faster threads." They let many more tasks wait at once. They help a service that waits for an issuer or a database. They do nothing for the busy `fraud-scorer`. JEP 444 also says: do not pool virtual threads. Make one for each task, and cap the calls to a slow service with a `Semaphore`.

`jstack` lists platform threads only, so the 1,000 virtual threads of `PaymentWorkers` are not in it. JEP 444 gives `jcmd <pid> Thread.dump_to_file -format=json <file>` for them.

Next action: guess the number of OS threads, and then run the box."""


def vt_panel(virtual):
    def draw(s, x, y):
        if not virtual:
            for i in range(4):
                tx = x + 13 + i * 76
                s.card(tx, y + 4, 70, 30, "thread", "sky", "lbl sm")
                s.line(tx + 35, y + 38, tx + 35, y + 64, "ln-b")
                s.card(tx, y + 68, 70, 30, "task", "stone", "lbl sm")
            s.text(x + 160, y + 128, "34 started, then EAGAIN", "cap mute")
        else:
            for i in range(4):
                tx = x + 13 + i * 76
                s.card(tx, y + 4, 70, 30, "virtual", "sky", "lbl sm")
            s.line(x + 86, y + 38, x + 124, y + 64, "ln-b")
            s.line(x + 234, y + 38, x + 196, y + 64, "ln-b")
            s.card(x + 92, y + 68, 136, 30, "carrier task", "acc", "lbl sm")
            s.text(x + 160, y + 128, "10,000 started, 37 OS threads", "cap mute")
    return draw


def fig4(wide):
    return compare("Two panels. With platform threads, each thread is one task, and the start stops at 34 under a limit of "
                   "64. With virtual threads, many virtual threads share one carrier task, and 10,000 start on 37 OS "
                   "threads.", 140, ("Platform threads", vt_panel(False)), ("Virtual threads", vt_panel(True)), wide=wide)


FIG4 = figure(
    "Virtual threads share a few carrier tasks, so the limit stops mattering",
    "The same waiting code under `--pids-limit 64`. A card is one thread or one kernel task; a dotted line is \"runs on\".",
    fig4(True), fig4(False),
    "From `ThreadFlood` on the test Mac, three runs of each. The panels show 4 threads of each kind, not all of them.")

TRY4 = sh("on your Mac, in labs/", """
docker run --rm --pids-limit 64 -v "$PWD":/labs -w /labs sfz-labbox:1 \\
  java os/src/demo/java/sfz/os/l03/demo/ThreadFlood.java virtual 10000
""")
TRY4["file"] = DEMO + "ThreadFlood.java"

# ------------------------------------------------------------------ the record
L = {
 "id": "os-03",
 "format": 2,
 "title": "Threads, and how the JVM maps them to the OS",
 "minutes": 55,
 "goal": "By the end, you can count the kernel tasks of a JVM and find the Java stack of a hot thread from its TID. You can also say why virtual threads fit under a task limit.",
 "before": [
  {"id": "os-01", "idea": "The JVM starts each thread with `clone` and the flag `CLONE_THREAD`, and strace shows each one with `-f`."},
  {"id": "os-02", "idea": "`fork` makes a new process with a copy of the memory, and the kernel keeps a record with a PID for it."}
 ],
 "warmup": {
  "q": "A Java program runs in a container with `--pids-limit 64`. It starts platform threads in a loop, and each thread waits. About how many does it start before `OutOfMemoryError: unable to create native thread`?",
  "options": ["64", "About 35", "As many as the heap has room for", "Thousands: the limit counts processes, not threads"],
  "answer": 1,
  "why": "On the test Mac, three runs stopped at 34, 35 and 34. The limit counts tasks, and each thread is a task. The JVM uses about 29 tasks of its own before your code starts one. The heap does not matter, despite the name of the error."
 },
 "sections": [
  {"h": "A thread is a task that shares the memory of its process", "body": S0, "figure": FIG0,
   "refs": [{"title": "clone(2) manual page", "url": MAN + "man2/clone.2.html", "kind": "docs"}]},
  {"h": "Count the threads inside one Java program", "body": S1, "figure": FIG1,
   "refs": [{"title": "proc_pid_task(5) manual page", "url": MAN + "man5/proc_pid_task.5.html", "kind": "docs"}],
   "try": {"title": "Count the tasks of a JVM from outside", "minutes": 4,
    "steps": [BOX, "Run the first block, and guess the most common name before the `uniq` line.",
              "Run the last two lines. Guess if the count goes up or down with 2 CPUs."],
    "code": TRY1,
    "expect": "On the test Mac:\n\n```text\npid 36 running\n35\n     13 ForkJoinPool-1-\n      2 java\n      1 VM Thread\n      1 VM Periodic Tas\n      1 VirtualThread-u\npid 183 running\n25\n```\n\n13 tasks belong to the pool of the virtual threads. With 2 CPUs, the pool has 2 carriers, and the total falls to 25. Your counts depend on the CPUs of your Docker setup (`nproc`)."}},
  {"h": "Find the busy thread from both sides: ps and jstack", "body": S2, "figure": FIG2,
   "refs": [{"title": "jstack: the JDK tool reference", "url": "https://docs.oracle.com/en/java/javase/25/docs/specs/man/jstack.html", "kind": "docs"}],
   "try": {"title": "From a hot TID to a Java stack", "minutes": 4,
    "steps": ["In the lab box, start the demo, and give the fraud scorer 5 seconds.",
              "Run the rest of the box. The `HOT=` line takes the top TID for you.",
              "Read the method on the first `at` line."],
    "code": TRY2,
    "expect": "On the test Mac (the TIDs change in each run):\n\n```text\npid 243 running\n  267 99.7 fraud-scorer\n  245  0.3 java\n  262  0.2 C1 CompilerThre\n\"fraud-scorer\" #27 [267] prio=5 os_prio=0 cpu=5152.83ms elapsed=5.16s tid=0x0000ffff7c14db90 nid=267 runnable  [0x0000ffff50f8e000]\n   java.lang.Thread.State: RUNNABLE\n\tat sfz.os.l03.demo.PaymentWorkers.score(PaymentWorkers.java:45)\n\tat sfz.os.l03.demo.PaymentWorkers$$Lambda/0x0000003e01040438.run(Unknown Source)\n```\n\nOne thread uses a full CPU, and the dump names the method: `PaymentWorkers.score`, line 45."}},
  {"h": "A limit on tasks, and an error that blames memory", "body": S3, "figure": FIG3,
   "refs": [{"title": "Linux kernel docs: Control Group v2, the pids controller", "url": "https://docs.kernel.org/admin-guide/cgroup-v2.html", "kind": "docs"}],
   "try": {"title": "Hit the pids limit with platform threads", "minutes": 4,
    "steps": ["This box runs from the `labs` folder on your Mac. It starts a new container with a limit of 64 tasks.",
              "Guess how many of the 200 platform threads start.",
              "Run it, and read the limit, the warning of the JVM and the `pids.events` counter."],
    "code": TRY3,
    "expect": "One run on the test Mac:\n\n```text\n64\n[0.426s][warning][os,thread] Failed to start thread \"Unknown thread\" - pthread_create failed (EAGAIN) for attributes: stacksize: 2040k, guardsize: 4k, detached.\n[0.426s][warning][os,thread] Failed to start the native thread for java.lang.Thread \"Thread-34\"\nfailed after 34 platform threads: unable to create native thread: possibly out of memory or process/resource limits reached\nOS threads in this JVM: 63\nmax 4\n```\n\nTwo more runs stopped at 35 and 34. The container is removed when the command ends."}},
  {"h": "Virtual threads: many waits on a few OS threads", "body": S4, "figure": FIG4,
   "refs": [{"title": "JEP 444: Virtual Threads", "url": JEP444, "kind": "read"},
            {"title": "JEP 491: Synchronize Virtual Threads without Pinning", "url": JEP491, "kind": "read"}],
   "try": {"title": "Run 10,000 virtual threads under the same limit", "minutes": 3,
    "steps": ["Guess the number of OS threads for 10,000 virtual threads under the limit of 64.",
              "Run the box from the `labs` folder on your Mac.",
              "Compare the count with the 63 of the platform threads."],
    "code": TRY4,
    "expect": "On the test Mac, three runs:\n\n```text\nstarted 10,000 virtual threads\nOS threads in this JVM: 37\n```\n\nEach virtual thread waits on a `CountDownLatch`, and the wait unmounts it, so the carriers stay free."}}
 ],
 "analogy": "Picture the coffee counter with order slips on a rail. A platform thread is a barista who stays with one customer and watches the milk steam. A virtual thread is an order slip: the barista starts the milk, pins the slip back on the rail, and takes the next one. The baristas are the carrier threads, and the counter that they share, with one fridge and one till, is the process. The picture breaks on size: a slip is a few words, and a virtual thread saves its full stack to the heap.",
 "in_your_world": "You meet this when a Java service on Kubernetes logs `unable to create native thread` with a half-empty heap. Read `pids.events` in the pod, and count the tasks with `ls /proc/<pid>/task | wc -l`. You meet it again when one pod sits at 100% of a CPU: `ps -L`, then `jstack`, joined on the TID. On JDK 21 or later, a service that waits for other services can run each request on a virtual thread. Put a `Semaphore` in front of the slow call.",
 "mistake": "The usual mistake is to raise the heap after `OutOfMemoryError: unable to create native thread`. The heap was not full: the kernel refused a task. Check `pids.max` and `pids.events` first, then count the threads. A second mistake is to keep virtual threads in a fixed pool, as with platform threads. JEP 444 says to make one for each task.",
 "compare": {
  "title": "Waiting on platform threads and on virtual threads, under --pids-limit 64",
  "a": {"label": "platform threads (200 asked for)", "lang": "text", "title": "ThreadFlood.java platform 200",
        "src": "64\n[0.426s][warning][os,thread] Failed to start thread \"Unknown thread\" - pthread_create failed (EAGAIN) for attributes: stacksize: 2040k, guardsize: 4k, detached.\nfailed after 34 platform threads: unable to create native thread: possibly out of memory or process/resource limits reached\nOS threads in this JVM: 63\nmax 4"},
  "b": {"label": "virtual threads (10,000 asked for)", "lang": "text", "title": "ThreadFlood.java virtual 10000",
        "src": "started 10,000 virtual threads\nOS threads in this JVM: 37"},
  "note": "Same container, same JDK, same waiting code. Each platform thread is a kernel task, so the limit of 64 stops the program at 34 threads of its own. A waiting virtual thread holds no task, so 10,000 fit on the 37 OS threads of the JVM."
 },
 "worked": {
  "title": "Find the thread that burns a CPU",
  "steps": [
   {"say": "The service sits at 100% of one CPU. Find the task from the side of the kernel: `ps -L` lists the threads with their CPU share.", "lang": "bash",
    "code": "ps -L -p $pid -o tid,pcpu,comm | sort -k2 -nr | head -3\n#   267 99.7 fraud-scorer\n#   245  0.3 java\n#   262  0.2 C1 CompilerThre"},
   {"say": "Ask the JVM what that task does. Search the dump for the TID as it is. `jcmd <pid> Thread.print` prints the same dump if `jstack` is not there.", "lang": "bash",
    "code": "jstack $pid | grep -A3 \"nid=267 \"\n# \"fraud-scorer\" #27 [267] prio=5 os_prio=0 cpu=5152.83ms elapsed=5.16s ... nid=267 runnable\n#    java.lang.Thread.State: RUNNABLE\n# \tat sfz.os.l03.demo.PaymentWorkers.score(PaymentWorkers.java:45)"},
   {"say": "Take two or three dumps 5 seconds apart. The same method on the top each time is the loop to read. If the hot task is `GC Thread#0` or a `C2 CompilerThread`, the CPU goes to the JVM itself, not to your code.", "lang": "bash",
    "code": "for i in 1 2 3; do jstack $pid | grep -A3 \"nid=267 \" | tail -1; sleep 5; done"}
  ]
 },
 "lab": {
  "title": "Join the threads of the kernel to the threads of the JVM",
  "minutes": 15,
  "needs": [],
  "files": ["labs/os/src/main/kotlin/sfz/os/l03/ThreadDump.kt",
            "labs/os/src/test/resources/sfz/os/l03/payment-workers.jstack.txt",
            "labs/os/src/test/resources/sfz/os/l03/payment-workers.ps.txt"],
  "run": "./gradlew :os:test --tests 'sfz.os.l03.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 8 failed.",
   "Open the two files of `ps -L` and `jstack` output. They are real output of the demo in the lab box.",
   "Write `ThreadDump.nidToTid` and `ThreadDump.parse` from their KDoc. `HEADER` matches the first line of each thread.",
   "Write the three methods of `ThreadMap`. Build one `Map<Int, DumpedThread>` by `osTid`, and use it in all three.",
   "Run the tests until all 8 pass. Then say which thread `tasksNotInDump` returns, and why."
  ],
  "hints": [
   "`lines.drop(i + 1).takeWhile { it.isNotBlank() }` gives the lines of the thread at index `i`.",
   "`\"TIMED_WAITING (sleeping)\".substringBefore(\" \")` gives the first word of a state.",
   "The dump has a thread that the ps file does not: `Attach Listener`. `jstack` made the JVM start it, after `ps` ran."
  ],
  "done_when": "All 8 tests in `ThreadMapTest` pass."
 },
 "drill": {
  "title": "Hot TID to Java stack, from memory",
  "minutes": 4,
  "prompt": "Close the lesson. A Java service on JDK 25 uses a full CPU. Write the commands that give you the Java stack of the hot thread. Then compare with the answer.",
  "answer": {"lang": "bash", "src": "pid=$(pgrep -f ledger-service)                            # or: jcmd -l\nps -L -p $pid -o tid,pcpu,comm | sort -k2 -nr | head -3    # or: top -H -p $pid\njstack $pid | grep -A10 \"nid=267 \"                        # nid is the TID, in decimal"}
 },
 "recap": [
  "A thread is a task made by `clone` with flags that share the memory, the files and the signal handlers of the process.",
  "A JVM with 3 threads of its own had 35 to 37 tasks in the lab box, and most of them belong to the JVM.",
  "Join `ps -L` and `jstack` on the TID to find the Java stack of the thread that burns a CPU.",
  "A pids limit counts each platform thread, and a full limit comes back as `OutOfMemoryError: unable to create native thread`.",
  "Virtual threads unmount when they wait, so 10,000 of them ran on 37 OS threads under the same limit."
 ],
 "quiz": [
  {"q": "A service in a container with `pids.max` 512 starts a platform thread for each payment. In a busy hour it logs `OutOfMemoryError: unable to create native thread`, and the heap is 30% used. What occurred?",
   "options": ["The heap filled up with `Thread` objects", "The container reached its pids limit",
               "The JVM had no room for its classes", "The host had no CPU time left"],
   "answer": 1,
   "why": "`clone` failed with `EAGAIN` because the task count of the cgroup reached `pids.max`, and the JVM reports that as an `OutOfMemoryError`. In the lab box, the same error came with 34 threads under a limit of 64. `pids.events` shows its `max` counter go up."},
  {"q": "`top -H` shows TID 3071 at 100% of a CPU in a service on JDK 25. What do you search for in the `jstack` output?",
   "options": ["`#3071`", "`tid=3071`", "`nid=3071`", "`prio=3071`"],
   "answer": 2,
   "why": "`nid` is the TID, and JDK 25 prints it in decimal, as `[3071]` and `nid=3071`. `#` is the Java thread ID, and `tid=` is the address of the record of the JVM for the thread."},
  {"q": "A virtual thread asks a database for rows and waits for the network. What occurs to its carrier on JDK 25?",
   "options": ["The virtual thread unmounts, and the carrier runs other virtual threads", "The carrier waits until the answer comes",
               "The JVM makes a new OS thread for the wait", "The request fails: virtual threads cannot wait on a socket"],
   "answer": 0,
   "why": "A wait on the network is the case that virtual threads are for. The JVM saves the frames on the heap and frees the carrier. Since JEP 491 in JDK 24, a `synchronized` block in the driver does not pin either."},
  {"q": "Which of these still pins a virtual thread to its carrier on JDK 25?",
   "options": ["A socket read inside a `synchronized` block", "A wait in `ReentrantLock.lock()`",
               "`Thread.sleep(100)`", "A wait inside the `static {}` initializer of a class"],
   "answer": 3,
   "why": "JEP 491 lists a wait inside a class initializer as a case that still pins. It removed the pinning of `synchronized` in JDK 24, which is the trap for a reader who learned virtual threads on JDK 21. `ReentrantLock` and `sleep` never pinned."},
  {"q": "A Java service with 35 threads runs `new ProcessBuilder(\"pdftotext\", \"invoice.pdf\").start()`. How many threads does the new process have when `pdftotext` starts?",
   "options": ["35: a new process copies each thread", "35, all paused",
               "One: the new process has one thread, and `execve` loads `pdftotext`", "None, until `pdftotext` makes one"],
   "answer": 2,
   "why": "The child of `fork` or `vfork` has only the thread that called it. Then `execve` replaces the program, so `pdftotext` starts with its main thread. In the lesson on processes, the JDK started the child with `clone(CLONE_VM|CLONE_VFORK|SIGCHLD)` and then `execve`.",
   "from": "os-02"}
 ],
 "terms": [
  {"term": "Thread", "plain": "A line of work in a process, with its own program counter, registers and stack."},
  {"term": "Task and TID", "plain": "The thing that the Linux kernel schedules, and its ID. Each thread is a task."},
  {"term": "Thread group (Tgid)", "plain": "The tasks that share one memory: a process. The Tgid is the PID."},
  {"term": "Platform thread", "plain": "A Java thread that is one kernel task for its full life."},
  {"term": "Virtual thread", "plain": "A Java thread that is an object on the heap and runs on a carrier only when it has work."},
  {"term": "Carrier", "plain": "A platform thread of the `ForkJoinPool` that runs virtual threads, one for each CPU by default."},
  {"term": "Pinning", "plain": "A wait that keeps the carrier of a virtual thread, such as a wait in a class initializer."},
  {"term": "pids limit", "plain": "The cap on the tasks of a cgroup, in `pids.max`. Each process and each thread counts."}
 ],
 "explain_back": {
  "prompt": "A teammate wants to raise `-Xmx` because a service logs `unable to create native thread` under load. Explain what occurred, what you check, and one fix.",
  "answer": "The kernel refused a new task. Each platform thread is a task, and the container has a pids limit, so `clone` failed with `EAGAIN`, and the JVM reported it as an `OutOfMemoryError`. A larger heap does not change the limit. I read `pids.max` and `pids.events`, and I count the threads in `/proc/<pid>/task`. If the threads only wait for other services, I move that work to virtual threads with a `Semaphore`, because waiting virtual threads hold no task."
 },
 "deeper": {
  "minutes": 10,
  "body": "The pool of carriers can grow. JEP 491 says that the scheduler adds a spare platform thread while a virtual thread waits in `Object.wait()`. JEP 444 gives the system property `jdk.virtualThreadScheduler.parallelism` for the size of the pool.\n\nA platform thread costs more than a task. Each one has its own stack of about 2 MB of addresses in the lab box, and the kernel switches between tasks on each CPU. The lesson on CPU scheduling shows how the kernel picks the next task.\n\nThe lesson on locks at the OS level shows `futex`, the call that a waiting platform thread makes. It was the second most frequent call of the JVM start in the lesson on system calls."
 },
 "sources": [
  {"title": "JEP 444: Virtual Threads", "url": JEP444},
  {"title": "JEP 491: Synchronize Virtual Threads without Pinning", "url": JEP491},
  {"title": "clone(2), Linux manual page", "url": MAN + "man2/clone.2.html"},
  {"title": "Linux kernel docs: Control Group v2", "url": "https://docs.kernel.org/admin-guide/cgroup-v2.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/os03_stage.py)
from os03_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/os-03.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
