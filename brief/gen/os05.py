"""Lesson os-05, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/os05.py

The running example: the café payments program, with one refund of 120 from the shop account ACC-1001 to the
customer account ACC-2002 and one payment of 80 the other way, the data of the demo Transfers.java and of the lab
(labs/os/src/main/kotlin/sfz/os/l05/Deadlock.kt). Each number and each output in the text comes from a run on the
test Mac (Apple M2 Max; Linux runs in the lab box, Linux 6.12 on this Mac) or from a source that the text names.
The runs are listed in brief/retrofit/os-05.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, compare, figure

lab = "labs/os/src"
read = lambda p: (ROOT / p).read_text()


def box(title, src, file=None):
    """Shell commands of a try box, typed in the lab box (`docker compose -f env/labbox.yml run --rm box`)."""
    c = {"lang": "bash", "title": title, "src": src.strip() + "\n"}
    if file:
        c["file"] = file
    return c


TRANSFERS = f"{lab}/demo/java/sfz/os/l05/demo/Transfers.java"
LOCK_COUNTER = f"{lab}/demo/java/sfz/os/l05/demo/LockCounter.java"
DUMP = f"{lab}/test/resources/sfz/os/l05/transfers-deadlock.jstack.txt"
OSTEP32 = "https://pages.cs.wisc.edu/~remzi/OSTEP/threads-bugs.pdf"
DREPPER = "https://www.akkadia.org/drepper/futex.pdf"

# ------------------------------------------------------------------ part 1
S0 = """Take a lock with one compare-and-swap (CAS) instruction. A CAS reads one word of memory and writes it in one step that no other core can split.

Why not a plain flag? The code `if (!locked) { locked = true }` has two steps: a read and a write. The scheduler can stop a thread between the two. Then two threads both read `false`, both write `true`, and both enter the code that the lock guards. That code is the critical section.

A CAS does the check and the write together: "if this word holds 0, put 1 in it, and tell me if you did". If two threads send a CAS to the same word at the same moment, exactly one wins. In the lab box, `objdump` of `pthread_mutex_lock` in glibc shows the arm64 instruction `casa`, with a slower `ldaxr` and `stxr` loop for old chips. Java gives you a CAS as `AtomicInteger.compareAndSet`.

A lock that loops on CAS until it wins is a spinlock. It goes wrong in a normal program when the holder does not run. The lesson on CPU scheduling showed that the scheduler can take the CPU from a thread in the middle of its work. Each waiter then burns its full turn on a lock that nobody can release.

So a waiter must sleep, and only the kernel can put a thread to sleep and wake it. But a system call for each lock and unlock is expensive. On the test Mac, in the lab box, one `getppid` system call took 156 to 162 ns (three runs). One million lock and unlock pairs with no other thread took 8 ms in total, about 8 ns for each pair.

The box shows the second number, and the price of a crowd. With four threads, the same work per thread took 143 to 160 ms. More of that CPU time was in the kernel (`sys`) than in the program (`user`).

Next action: run the box, and compare `sys` for 1 thread and for 4 threads."""

def fig0(wide):
    return sequence(
        "Sequence: thread T1 reads the flag and sees false. Thread T2 reads the flag and also sees false. T1 writes true, "
        "then T2 writes true, so both threads are in the critical section.",
        [(("Thread T1", "T1"), "sky"), (("Flag in memory", "Flag"), "butter"), (("Thread T2", "T2"), "sky")],
        [("call", 0, 1, "read"), ("reply", 1, 0, "false"), ("call", 2, 1, "read"), ("reply", 1, 2, "false"),
         ("call", 0, 1, ("write true", "write")), ("call", 2, 1, ("write true", "write")),
         ("note", 1, ("both threads inside", "both inside"), "acc")], wide=wide)

FIG0 = figure(
    "Two threads read a free flag, and both enter the critical section",
    "The steps of a lock made from a plain flag, from the top to the bottom.",
    fig0(True), fig0(False),
    "One possible order. A CAS joins the read and the write, so the second thread sees that the word changed.")

TRY0 = box("in the lab box", """
gcc -O2 -pthread -o /tmp/counter os/c/l05/counter.c
time /tmp/counter 1
time /tmp/counter 4
""", "labs/os/c/l05/counter.c")

# ------------------------------------------------------------------ part 2 (the video "futex-deadlock" sits here)
S1 = """A futex keeps the lock in your memory, and it calls the kernel only when a thread must wait. With one thread, one million locks made 1 `futex` call, and that call came from `pthread_join`.

The name means fast user-space mutex. The lock is a 32-bit word in the memory of the program. The kernel gives one system call, `futex`, with two operations that matter here:

- `FUTEX_WAIT(addr, expected)`: sleep, but only if the word at `addr` still holds `expected`. The kernel compares and blocks in one atomic step. If the word changed, the call fails at once with `EAGAIN`.
- `FUTEX_WAKE(addr, n)`: wake up to `n` threads that sleep on `addr`.

The man page says that the kernel keeps a futex only while an operation such as `FUTEX_WAIT` runs on its word. A free lock costs the kernel nothing.

The paper "Futexes Are Tricky" by Ulrich Drepper gives a mutex with three values: 0 is free, 1 is locked, 2 is locked with waiters.

1. To lock, CAS the word from 0 to 1. If that works, you are done.
2. If not, set the word to 2, and call `FUTEX_WAIT(addr, 2)`.
3. To unlock, set the word to 0. Only if it was 2, call `FUTEX_WAKE(addr, 1)`.

The trace of the box shows the glibc mutex of the lab box in this form: `FUTEX_WAIT_PRIVATE, 2` and `FUTEX_WAKE_PRIVATE, 1`.

Why the check in `FUTEX_WAIT`? Without it, T2 can decide to sleep, and T1 can unlock and wake nobody before T2 sleeps. Then T2 sleeps forever on a free lock. That is a lost wake-up. With the check, the kernel sees 0 in place of 2 and returns `EAGAIN`, and T2 tries again.

The box gives the counts. In three runs in the lab box, 1 thread made 1 `futex` call each time. With 4 threads, the program made 3,495 to 4,146 calls. Of them, 1,319 to 1,554 failed with `EAGAIN`. The Java `LockCounter` made 835 to 1,088 calls with 1 thread, because the JVM threads also sleep and wake. With 4 threads it made 2,125 to 2,225.

Next action: run the box, and find the error column of the `futex` line."""

def fig1(wide):
    return sequence(
        "Sequence with four parties: T1 changes the lock word from 0 to 1 with one CAS, and the kernel hears nothing. T2 "
        "finds 1, sets the word to 2 and calls FUTEX_WAIT, and the kernel puts T2 to sleep. T1 unlocks, sees the old "
        "value 2, and calls FUTEX_WAKE. The kernel wakes T2.",
        [(("Thread T1", "T1"), "sky"), (("Lock word", "Word"), "butter"), ("Kernel", "stone"), (("Thread T2", "T2"), "sky")],
        [("call", 0, 1, ("CAS 0 to 1", "CAS 0→1")), ("call", 3, 1, ("CAS fails, set 2", "set 2")),
         ("call*", 3, 2, ("FUTEX_WAIT(word, 2)", "WAIT")), ("note", 2, "T2 sleeps", "stone"),
         ("call", 0, 1, ("unlock: old value 2", "old 2")), ("call", 0, 2, ("FUTEX_WAKE(word, 1)", "WAKE")),
         ("reply", 2, 3, ("wake up", "wake"))], wide=wide)

FIG1 = figure(
    "The kernel hears of the lock only when T2 must wait",
    "One round of a futex lock with two threads, from the top to the bottom.",
    fig1(True), fig1(False),
    "From the mutex of Drepper's paper, and the `FUTEX_WAIT_PRIVATE, 2` calls that strace showed in the lab box. With no waiter, the round has no system call.")

TRY1 = box("in the lab box", """
strace -f -c -e trace=futex /tmp/counter 1 2>&1 | grep -E "threads|futex"
strace -f -c -e trace=futex /tmp/counter 4 2>&1 | grep -E "threads|futex"
strace -f -e trace=futex /tmp/counter 4 2>&1 | grep -c EAGAIN
javac -d /tmp/out os/src/demo/java/sfz/os/l05/demo/LockCounter.java
for n in 1 4; do strace -f -c -e trace=futex java -cp /tmp/out sfz.os.l05.demo.LockCounter $n 2>&1 | grep -E "threads|futex"; done
""", LOCK_COUNTER)

# ------------------------------------------------------------------ part 3
S2 = """Two transfers that lock the same two accounts in opposite order can stop forever. That is a deadlock.

A customer sends back a cold coffee. At the same moment, the payments program starts two jobs:

1. The refund moves 120 from the shop account `ACC-1001` to the customer account `ACC-2002`.
2. The payment moves 80 from `ACC-2002` to `ACC-1001`.

Each transfer locks its source, then its target, with `synchronized`. The refund holds `ACC-1001` and waits for `ACC-2002`. The payment holds `ACC-2002` and waits for `ACC-1001`. Neither can go on, and neither lets go.

The demo `Transfers` waits 50 ms between the two locks, so the deadlock occurs in each run. On the test Mac, it printed `still waiting after 3 s: deadlock`.

Look at it from two sides.

- The kernel sees two sleeping threads. `ps` showed both with 0.0% CPU, state `S`, in the kernel function `futex_wait_queue`. An idle thread that waits for work looks the same.
- The JVM sees the loop. `jstack` printed `Found one Java-level deadlock`, with refund waiting for payment and payment waiting for refund.

Nothing times out. The JVM does not break the loop, and the kernel does not know what the futex words mean. The two threads stay stuck, and each later payment that needs one of these accounts also waits. Only a restart frees them. That is the card reader at the café that never answers, on a server with idle CPUs.

The cheap wait of a futex makes this quiet. A thread that waits forever uses no CPU, so no CPU alarm fires.

Next action: run the box, and find the thread state in the `STAT` column."""

def fig2(wide):
    return sequence(
        "Sequence: the refund locks ACC-1001, the payment locks ACC-2002. Then the refund asks for ACC-2002 and waits, and "
        "the payment asks for ACC-1001 and waits. Each holds the lock that the other needs.",
        [("Refund", "sky"), ("ACC-1001", "lilac"), ("ACC-2002", "lilac"), ("Payment", "sky")],
        [("call", 0, 1, "lock"), ("call", 3, 2, "lock"), ("call", 0, 2, ("lock: waits", "waits")),
         ("call", 3, 1, ("lock: waits", "waits")),
         ("note", 1, ("each holds what the other needs", "a loop"), "acc")], wide=wide)

FIG2 = figure(
    "Each transfer holds one account and waits for the other, forever",
    "The lock steps of the refund and the payment, from the top to the bottom.",
    fig2(True), fig2(False),
    "The order of the demo `Transfers naive`. Its 50 ms pause between the two locks makes this order occur in each run.")

TRY2 = box("in the lab box", """
javac -d /tmp/out os/src/demo/java/sfz/os/l05/demo/Transfers.java
java -cp /tmp/out sfz.os.l05.demo.Transfers naive 30 & pid=$!
sleep 4
ps -L -p $pid -o tid,pcpu,stat,wchan:20,comm | grep -E "TID|refund|payment"
jstack $pid | sed -n '/Found one Java-level deadlock/,/^Java stack/p'
kill $pid
""", TRANSFERS)

# ------------------------------------------------------------------ part 4
S3 = """Remove one of the four conditions of a deadlock, and the deadlock cannot occur. The first fix to try is one lock order for all code.

OSTEP lists the four conditions, after Coffman and others (1971). All four must be true together:

1. Mutual exclusion: a lock has one owner at a time.
2. Hold and wait: a thread keeps its locks while it waits for another.
3. No preemption: nothing takes a lock away from its holder.
4. Circular wait: a loop of threads, each waiting for a lock that the next one holds.

Remove circular wait with a lock order.

Always lock the smaller account id first, whichever way the money goes. Both transfers now start with `ACC-1001`. The loser waits for its first lock while it holds nothing, so no loop can form. 

The lab explorer tries each order of the steps. The naive transfers have 6 orders, and 2 of them deadlock. The ordered transfers have 2 orders, and neither deadlocks. The price is discipline: each piece of code that takes two of these locks must follow the order.

Remove no preemption with a timeout. Lock the first account, then try the second with `tryLock(10, MILLISECONDS)`. If that fails, release the first lock, wait a random time, and start again. Without the random wait, both threads can retry in step forever. That is a livelock: busy, and stuck. OSTEP gives the same cure, a random delay.

Remove hold and wait: take all locks at once, under one extra lock. It is correct, and only one transfer at a time can take its locks.

Remove mutual exclusion: use no lock. An `AtomicLong` changes one balance with CAS. A transfer changes two balances together, so CAS on one word is not enough.

A fair lock does not help. It gives a freed lock to the thread that waited longest, and in a deadlock no lock is freed.

Next action: run the box, and count the attempts of each `trylock` run."""

def locks(order):
    def draw(s, x, y):
        s.card(x + 10, y + 6, 130, 40, "ACC-1001", "acc" if order else "lilac")
        s.card(x + 180, y + 6, 130, 40, "ACC-2002", "lilac")
        s.card(x + 10, y + 116, 130, 40, "Refund", "sky")
        s.card(x + 180, y + 116, 130, 40, "Payment", "sky")
        s.line(x + 75, y + 112, x + 75, y + 54, "ln", True)
        if order:
            s.line(x + 225, y + 112, x + 120, y + 54, "ln", True)
            s.text(x + 160, y + 182, "both start at ACC-1001", "cap mute")
        else:
            s.line(x + 245, y + 112, x + 245, y + 54, "ln", True)
            s.text(x + 160, y + 182, "each starts at its source", "cap mute")
        s.text(x + 40, y + 88, "1st", "cap")
        s.text(x + 280, y + 88, "1st", "cap") if not order else s.text(x + 205, y + 88, "1st", "cap")
    return draw

L3 = ("Two versions of the same two transfers. Naive: the refund locks ACC-1001 first and the payment locks ACC-2002 "
      "first, so a loop can form. Ordered: both transfers lock ACC-1001 first, so the second transfer waits while it "
      "holds nothing.")
V3 = [("Naive: source first", locks(False)), ("Ordered: smaller id first", locks(True))]
FIG3 = figure(
    "With one lock order, both transfers start at ACC-1001, and no loop can form",
    "The first lock that each transfer takes, in two versions of the code.",
    compare(L3, 192, *V3), compare(L3, 192, *V3, wide=False),
    "The lab explorer counts the orders: naive, 2 of 6 deadlock; ordered, 0 of 2.")

TRY3 = box("in the lab box", """
javac -d /tmp/out os/src/demo/java/sfz/os/l05/demo/Transfers.java
java -cp /tmp/out sfz.os.l05.demo.Transfers ordered
java -cp /tmp/out sfz.os.l05.demo.Transfers trylock
java -cp /tmp/out sfz.os.l05.demo.Transfers trylock
""", TRANSFERS)

# ------------------------------------------------------------------ part 5
S4 = """Find a deadlock in a `jstack -l` dump: draw an arrow from each waiting thread to the holder of its lock, and look for a loop. The lab builds this search.

The arrows make a wait-for graph. A deadlock is a loop in it. `jstack` builds the same graph from the records of the JVM, and prints the loop as "Found one Java-level deadlock".

Each thread has a section in the dump. Three kinds of line matter:

- The header starts with the thread name in quotes and has `nid=`.
- `- waiting to lock <0x...>` gives the lock that the thread waits for. A `ReentrantLock` shows `- parking to wait for <0x...>` instead.
- `- locked <0x...>` gives a lock that the thread holds. A `ReentrantLock` holder lists it under "Locked ownable synchronizers".

One line looks like a wait and is not. The `main` thread of the dump shows `- waiting on <0x...>` in `Object.wait()`. That thread gave its monitor back while it waits for a signal, so it is not in the graph.

In the dump of the lab, from the demo on the test Mac, the refund holds `0x000000008bb18d30` and waits for `0x000000008bb18d78`. The payment holds `d78` and waits for `d30`. Two arrows, one loop.

A database meets the same problem when two transactions lock the same rows, and it does more than report. Not measured here. The PostgreSQL 18 docs say that a waiter checks for a deadlock after `deadlock_timeout`, 1 s by default. The lesson "Lost updates: row locks, SKIP LOCKED and job queues" shows that error. The JVM only reports, so you fix the lock order and restart.

Next action: run the box, and find the two addresses of the refund."""

def dump_wide():
    s = Svg(700, 166, "One thread section of a jstack dump, in three lines. The header gives the thread name, refund. "
                      "The line waiting to lock gives the lock that it waits for, ending d78. The line locked gives the lock "
                      "that it holds, ending d30.")
    rows = [('"refund" #25 ... nid=62', "stone", "the thread name"),
            ("- waiting to lock <0x…8d78>", "acc", "the lock it waits for"),
            ("- locked <0x…8d30>", "lilac", "a lock it holds")]
    for i, (code, hue, what) in enumerate(rows):
        y = 10 + i * 52
        s.card(96, y, 300, 40, code, hue, "code")
        s.line(408, y + 20, 468, y + 20, "ln-b")
        s.text(480, y + 25, what, "lbl", "start")
    return s.svg()


def dump_phone():
    s = Svg(340, 262, "One thread section of a jstack dump: the header with the name refund, the line waiting to lock with "
                      "the lock it waits for, and the line locked with the lock it holds.")
    rows = [('"refund" … nid=62', "stone", "the thread name"),
            ("- waiting to lock <…8d78>", "acc", "the lock it waits for"),
            ("- locked <…8d30>", "lilac", "a lock it holds")]
    for i, (code, hue, what) in enumerate(rows):
        y = 6 + i * 86
        s.card(30, y, 280, 40, code, hue, "code")
        s.text(170, y + 64, what, "lbl")
    return s.svg()

FIG4 = figure(
    "Two lines of a thread section give one arrow of the wait-for graph",
    "The section of the thread refund in the dump of the lab, cut to its three useful lines.",
    dump_wide(), dump_phone(),
    "From `transfers-deadlock.jstack.txt`, a `jstack -l` dump of `Transfers naive` in the lab box. The payment has the two addresses the other way.")

TRY4 = box("on your Mac, in the labs folder", """
grep -n -A4 -E '^"(refund|payment)" #' os/src/test/resources/sfz/os/l05/transfers-deadlock.jstack.txt
grep -c 'nid=' os/src/test/resources/sfz/os/l05/transfers-deadlock.jstack.txt
""", DUMP)

# ------------------------------------------------------------------ the record
L = {
 "id": "os-05",
 "format": 2,
 "title": "Locks at the OS level: futexes and deadlock",
 "minutes": 60,
 "goal": "By the end, you can explain how a futex keeps the kernel out of a lock until a thread must wait. You can also read a deadlock in ps and jstack output, and fix it by one lock order.",
 "before": [
  {"id": "os-01", "idea": "A system call moves the thread from your code into the kernel and back, so it costs far more than one instruction."},
  {"id": "os-03", "idea": "Each JVM platform thread is one Linux thread, which the kernel schedules and can put to sleep."},
  {"id": "os-04", "idea": "The scheduler can take the CPU from a thread at any instruction, also in the middle of a critical section."}
 ],
 "warmup": {
  "q": "A C program takes and releases a pthread mutex one million times on one thread, and no other thread wants it. How many `futex` system calls does strace count?",
  "options": ["About 1,000,000: one for each lock", "About 2,000,000: one to lock and one to unlock",
              "1, and it is not from the lock", "About 1,000: the kernel batches them"],
  "answer": 2,
  "why": "On the test Mac, in the lab box, `strace -f -c -e trace=futex` counted 1 `futex` call in each of three runs. That call is `pthread_join`, where the main thread waits for the worker. A free lock is one CAS in user space, with no system call."
 },
 "sections": [
  {"h": "Two threads, one balance: a lock needs an instruction that cannot be split", "body": S0, "figure": FIG0,
   "refs": [{"title": "OSTEP chapter 28: Locks", "url": "https://pages.cs.wisc.edu/~remzi/OSTEP/threads-locks.pdf", "kind": "read"}],
   "try": {"title": "Time a lock with and without a crowd", "minutes": 3,
    "steps": ["From the `labs` folder, start the lab box: `docker compose -f env/labbox.yml run --rm box`.",
              "Read `os/c/l05/counter.c`: N threads each add 1 to one balance a million times, under one pthread mutex.",
              "Run the box. Write your guess for 4 threads first: 4 times the time of 1 thread, or more?"],
    "code": TRY0,
    "expect": "One run on the test Mac:\n\n```text\n1 threads: balance = 1000000 (expected 1000000)\n\nreal\t0m0.008s\nuser\t0m0.008s\nsys\t0m0.000s\n4 threads: balance = 4000000 (expected 4000000)\n\nreal\t0m0.143s\nuser\t0m0.189s\nsys\t0m0.217s\n```\n\nThree runs gave 8 ms for 1 thread and 143 to 160 ms for 4 threads. Four times the work took about 18 to 20 times as long, and `sys` was larger than `user`. The balance is correct in each run, so the lock works. Your times change with your computer and its load."}},
  {"h": "A futex keeps the kernel out until someone has to wait", "body": S1, "figure": FIG1,
   "refs": [{"title": "futex(2), Linux manual page", "url": "https://man7.org/linux/man-pages/man2/futex.2.html", "kind": "docs"},
            {"title": "Ulrich Drepper: Futexes Are Tricky", "url": DREPPER, "kind": "read"}],
   "try": {"title": "Count the futex calls", "minutes": 4,
    "steps": ["In the lab box, keep `/tmp/counter` from the box above.",
              "Write your guess for the number of `futex` calls with 1 thread, then with 4 threads.",
              "Run the box. `-f` follows each thread, `-c` counts the calls, and `-e trace=futex` keeps only `futex`.",
              "Compare the C counter with the Java `LockCounter`, which uses a `ReentrantLock`."],
    "code": TRY1,
    "expect": "The columns are: share of the time, seconds, microseconds per call, calls and errors. One run on the test Mac:\n\n```text\n1 threads: balance = 1000000 (expected 1000000)\n100.00    0.000934         934         1           futex\n4 threads: balance = 4000000 (expected 4000000)\n100.00    0.163842          46      3495      1319 futex\n1443\n1 threads: balance = 1,000,000 in 27 ms\n100.00    0.329613         320      1028       181 futex\n4 threads: balance = 4,000,000 in 66 ms\n100.00    0.553588         251      2202       287 futex\n```\n\nThe errors are `FUTEX_WAIT` calls that returned `EAGAIN`, because the word changed first. The `grep -c` line counts them in a second run. Each count changes from run to run."}},
  {"h": "A deadlock: two transfers, each holding the lock the other needs", "body": S2, "figure": FIG2,
   "try": {"title": "Make a deadlock, and look from two sides", "minutes": 4,
    "steps": ["In the lab box, run the box. `Transfers naive` starts the refund and the payment together.",
              "Read the `ps` lines. `-L` gives one line for each thread, and `WCHAN` names the kernel function of a sleeping thread.",
              "Read the `jstack` summary: who waits for whom."],
    "code": TRY2,
    "expect": "One run on the test Mac:\n\n```text\npid 43: naive locks\nstill waiting after 3 s: deadlock\n  TID %CPU STAT WCHAN                COMMAND\n   65  0.0 Sl   futex_wait_queue     refund\n   66  0.0 Sl   futex_wait_queue     payment\nFound one Java-level deadlock:\n=============================\n\"refund\":\n  waiting to lock monitor 0x0000ffff440021a0 (object 0x000000008bb19370, a sfz.os.l05.demo.Transfers$Account),\n  which is held by \"payment\"\n\n\"payment\":\n  waiting to lock monitor 0x0000ffff48000ed0 (object 0x000000008bb191f8, a sfz.os.l05.demo.Transfers$Account),\n  which is held by \"refund\"\n\nJava stack information for the threads listed above:\n```\n\nThe pid, the thread ids and the addresses change from run to run."}},
  {"h": "Remove one of the four conditions, and the deadlock cannot happen", "body": S3, "figure": FIG3,
   "refs": [{"title": "OSTEP chapter 32: Common Concurrency Problems", "url": OSTEP32, "kind": "read"}],
   "try": {"title": "Run the two fixes", "minutes": 3,
    "steps": ["Read the two modes in `Transfers.java`. `ordered` locks the smaller id first. `trylock` gives up after 10 ms, then waits 1 to 99 ms.",
              "Write which mode can print more than 1 attempt.",
              "Run the box, and compare the two `trylock` runs."],
    "code": TRY3,
    "expect": "Three runs on the test Mac gave the same balances each time:\n\n```text\npid 114: ordered locks\nmerchant 9960, customer 540\npid 138: trylock locks\nrefund done after 1 attempt(s)\npayment done after 2 attempt(s)\nmerchant 9960, customer 540\n```\n\nThe ordered mode never retries. In the `trylock` mode, the attempts changed: another run printed `refund done after 2 attempt(s)` and `payment done after 3 attempt(s)`, and a third run had the payment first."}},
  {"h": "Find the loop: the wait-for graph in a jstack dump", "body": S4, "figure": FIG4,
   "refs": [{"title": "PostgreSQL 18: deadlock_timeout", "url": "https://www.postgresql.org/docs/18/runtime-config-locks.html", "kind": "docs"}],
   "try": {"title": "Read the two thread sections of the dump", "minutes": 3,
    "steps": ["On your Mac, open a terminal in the `labs` folder. This box needs no lab box.",
              "Run the first command, and write the two addresses of each thread.",
              "Run the second command. It counts the thread headers."],
    "code": TRY4,
    "expect": "```text\n102:\"refund\" #25 [62] prio=5 os_prio=0 cpu=0.19ms elapsed=4.18s tid=0x0000ffff8814b990 nid=62 waiting for monitor entry  [0x0000ffff56887000]\n103-   java.lang.Thread.State: BLOCKED (on object monitor)\n104-\tat sfz.os.l05.demo.Transfers.transfer(Transfers.java:21)\n105-\t- waiting to lock <0x000000008bb18d78> (a sfz.os.l05.demo.Transfers$Account)\n106-\t- locked <0x000000008bb18d30> (a sfz.os.l05.demo.Transfers$Account)\n--\n115:\"payment\" #26 [63] prio=5 os_prio=0 cpu=0.11ms elapsed=4.18s tid=0x0000ffff8814ccb0 nid=63 waiting for monitor entry  [0x0000ffff56679000]\n116-   java.lang.Thread.State: BLOCKED (on object monitor)\n117-\tat sfz.os.l05.demo.Transfers.transfer(Transfers.java:21)\n118-\t- waiting to lock <0x000000008bb18d30> (a sfz.os.l05.demo.Transfers$Account)\n119-\t- locked <0x000000008bb18d78> (a sfz.os.l05.demo.Transfers$Account)\n20\n```\n\nThe refund holds `d30` and waits for `d78`. The payment holds `d78` and waits for `d30`. The dump has 20 thread headers, and the lab test expects 20 threads."}}
 ],
 "analogy": "Anna and Ben, the two cashiers, share one paper tally, and one pen in a holder is its lock. A cashier who finds the pen in the holder takes it, and asks nobody. A cashier who finds the holder empty puts a sticky note on it and asks the manager for a call. The manager is the kernel, and the note is the value 2.\n\nThe cashier who brings the pen back sees the note and tells the manager. The deadlock is two tallies with two pens: Anna holds the shop pen and waits for the customer pen, and Ben holds the customer pen. The picture breaks at fairness: the manager does not keep your place, and a woken thread races any newcomer for the CAS.",
 "in_your_world": "You meet a futex each time a JVM service waits on `synchronized` or a `ReentrantLock` on Linux. A service that hangs at 0% CPU, with threads in `futex_wait_queue`, waits and does not work. Take a `jstack -l` dump before the restart, and search for \"Found one Java-level deadlock\". A transfer service that locks two accounts needs one lock order, for example by account id. The same rule holds for row locks in a database: update the two rows in id order.",
 "mistake": "The usual mistake is to look for a busy loop when a service hangs, and to restart it without a dump. A deadlocked JVM uses no CPU, so no CPU alarm fires and a profiler shows nothing. Take `jstack -l` first, and read the loop. Then fix the order of the locks in the code, because a restart only resets the timer of the next deadlock.",
 "compare": {
  "title": "The transfer before and after lock ordering",
  "a": {"label": "Naive: source, then target", "lang": "kotlin", "title": "deadlocks when two transfers cross",
        "src": "fun transfer(from: Account, to: Account, amount: Long) {\n    synchronized(from) {\n        synchronized(to) {\n            from.balance -= amount\n            to.balance += amount\n        }\n    }\n}"},
  "b": {"label": "Ordered: smaller id first", "lang": "kotlin", "title": "cannot deadlock",
        "src": "fun transfer(from: Account, to: Account, amount: Long) {\n    val (first, second) = if (from.id < to.id) from to to else to to from\n    synchronized(first) {\n        synchronized(second) {\n            from.balance -= amount\n            to.balance += amount\n        }\n    }\n}"},
  "note": "The body and the locks are the same. Only the order changes: it comes from the account id, not from the role of the account in this call. The key must be unique for each account. `System.identityHashCode` is not a good key, because two objects can get the same value."
 },
 "worked": {
  "title": "Find and fix a deadlock in a running JVM",
  "steps": [
   {"say": "Start from the kernel side. Threads at 0% CPU in `futex_wait_queue` wait for a lock or a signal. That alone is no proof: idle pool threads look the same.", "lang": "bash",
    "code": "ps -L -p $pid -o tid,pcpu,stat,wchan:20,comm | grep -E \"TID|refund|payment\"\n#   TID %CPU STAT WCHAN                COMMAND\n#    65  0.0 Sl   futex_wait_queue     refund\n#    66  0.0 Sl   futex_wait_queue     payment"},
   {"say": "Ask the JVM for the loop with `jstack -l`. The `-l` adds the holders of each `ReentrantLock`.", "lang": "bash",
    "code": "jstack -l $pid | sed -n '/Found one Java-level deadlock/,/^Java stack/p'\n# \"refund\":  waiting to lock ... which is held by \"payment\"\n# \"payment\": waiting to lock ... which is held by \"refund\""},
   {"say": "Read the two stacks under the summary. Both threads are on the same line of the same method, with the arguments in opposite order. So the lock order comes from the call, not from the data.", "lang": "text",
    "code": "\"refund\":\n\tat sfz.os.l05.demo.Transfers.transfer(Transfers.java:21)\n\t- waiting to lock <0x000000008bb18d78>\n\t- locked <0x000000008bb18d30>"},
   {"say": "Fix the order by account id, which removes circular wait. Restart, because nothing frees the stuck threads. Then run the fixed mode under the same 50 ms pause.", "lang": "text",
    "code": "java -cp /tmp/out sfz.os.l05.demo.Transfers ordered\nmerchant 9960, customer 540"}
  ]
 },
 "lab": {
  "title": "Find the loop in a real deadlock dump",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/os/l05/Deadlock.kt", DUMP, f"{lab}/test/resources/sfz/os/l05/lock-transfers-deadlock.jstack.txt"],
  "run": "./gradlew :os:test --tests 'sfz.os.l05.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 9 failed.",
   "Write `LockDump.parse`: for each `HEADER` line, read the indented lines after it. Holds come from `LOCKED` and `OWNABLE`, the wait from the first `WAITING`.",
   "Write `WaitForGraph.edges`: map each held address to its holder, then each waiter to the holder of its lock.",
   "Write `findCycle`: follow the arrows until the chain ends or comes back to a thread on the path.",
   "Write `Fix.breaks` and `Schedules.orderedTransfer`. Run the tests again: all 9 pass."
  ],
  "hints": [
   "The `main` thread shows `- waiting on <0x...>` in `Object.wait()`. It gave its monitor back, so `WAITING` does not match that line on purpose.",
   "The summary at the end of a dump repeats `\"refund\":` with no `nid=`, so `HEADER` skips it. Stop a section at the first line that does not start with a space or a tab.",
   "In `findCycle`, the loop is the path from the first place of the repeated thread to the end. Rotate it so the smallest name comes first: `cycle.drop(i) + cycle.take(i)`."
  ],
  "done_when": "All 9 tests in `DeadlockTest` pass with `./gradlew :os:test --tests 'sfz.os.l05.*'`."
 },
 "drill": {
  "title": "Order the locks, name the conditions",
  "minutes": 4,
  "prompt": "Close the lesson. Write a Kotlin `transfer(from, to, amount)` with `synchronized` that cannot deadlock. Then write the four conditions of a deadlock, and one fix that removes each.",
  "answer": {"lang": "kotlin",
             "src": "fun transfer(from: Account, to: Account, amount: Long) {\n    val (first, second) = if (from.id < to.id) from to to else to to from   // one order: by id\n    synchronized(first) {\n        synchronized(second) {\n            from.balance -= amount\n            to.balance += amount\n        }\n    }\n}\n\n// mutual exclusion -> no lock: CAS on one word (AtomicLong), for a change of one value only\n// hold and wait    -> take all locks at once, under one extra lock\n// no preemption    -> tryLock(timeout) on the second, release the first, random wait, retry\n// circular wait    -> lock in one order (above)"}
 },
 "recap": [
  "A lock needs an atomic compare-and-swap, because a plain flag lets two threads read it free and both enter.",
  "A futex takes a free lock with one CAS in user space, and it calls the kernel only to sleep or to wake.",
  "Two transfers that lock the same accounts in opposite order deadlock, and the kernel sees only two sleeping threads at 0% CPU.",
  "A deadlock needs four conditions together, so one lock order for all code removes circular wait and the deadlock.",
  "A wait-for graph from a `jstack -l` dump shows the loop: each waiter points to the holder of its lock."
 ],
 "quiz": [
  {"q": "In a C program with the standard pthread mutex, which event makes a `futex` system call?",
   "options": ["Locking a mutex that nobody holds", "Unlocking a mutex that nobody waits for",
               "A thread that finds the mutex held and goes to sleep", "Each thousandth lock, to update the kernel records"],
   "answer": 2,
   "why": "A free mutex is one CAS, and an unlock with the word at 1 is one atomic write: no kernel. Only a thread that must wait calls `FUTEX_WAIT`, and then the unlock calls `FUTEX_WAKE`, because the word says 2. The kernel keeps no record of a futex with no waiter."},
  {"q": "Eight threads take and release one pthread mutex in a loop. `strace -f -c -e trace=futex` shows 9,000 `futex` calls with 3,500 errors. What are the errors?",
   "options": ["`FUTEX_WAIT` calls that found a changed word and returned `EAGAIN`", "The kernel ran out of memory for wait queues",
               "Deadlocks that the kernel found and broke", "Threads that a `SIGKILL` stopped"],
   "answer": 0,
   "why": "`FUTEX_WAIT` sleeps only if the word still holds the expected value. If the lock was freed in between, the call fails at once with `EAGAIN`, and the thread tries again. In the lab box, 4 threads gave 1,319 to 1,554 such errors. The kernel never finds deadlocks in the locks of a program: it does not know what a futex word means."},
  {"q": "The payments service hangs at 0% CPU, and `jstack` prints \"Found one Java-level deadlock\" between two `transfer` calls. Which change makes this deadlock impossible for each pair of accounts?",
   "options": ["Use `ReentrantLock(true)`, so the lock is fair", "Add `Thread.sleep(10)` between the two locks",
               "Give the service more worker threads", "Always lock the account with the smaller id first"],
   "answer": 3,
   "why": "One order for all locks removes circular wait. Two transfers between the same accounts ask for the locks in the same order, so one waits before it holds anything. A fair lock changes who gets a freed lock, and in a deadlock no lock is freed. A sleep makes the deadlock more likely, as the 50 ms pause of the demo shows."},
  {"q": "You change the second lock to `tryLock(10, MILLISECONDS)`. On failure, the thread releases the first lock and tries again at once. Which condition did you remove, and what can still go wrong?",
   "options": ["Circular wait, and nothing else can go wrong", "No preemption, and the two can retry in step forever",
               "Mutual exclusion, and the balances can be wrong", "Hold and wait, and the transfers run one at a time"],
   "answer": 1,
   "why": "A thread that releases what it holds takes the lock away from itself, so the no-preemption condition is gone. With the same timing, both threads take their first lock and fail on the second again and again. That is a livelock. OSTEP gives the cure: a random delay before the retry, as the `trylock` mode of the demo does."},
  {"q": "Two threads share a spinlock, a loop on CAS, and both run on one CPU. The scheduler stops the holder inside its critical section. What does the waiter do?",
   "options": ["It sleeps in the kernel until the holder unlocks", "It takes the lock, because the holder does not run",
               "It burns its CPU turn, and the holder cannot run", "It makes the kernel move the holder to another CPU"],
   "answer": 2,
   "why": "A spinlock never asks the kernel to sleep. The waiter loops on its CAS for its full turn, while the only thread that can release the lock waits for the CPU. That is the reason a normal program sleeps through a futex, and the kernel keeps spinlocks for very short sections.",
   "from": "os-04"}
 ],
 "terms": [
  {"term": "Critical section", "plain": "The code between lock and unlock, which one thread at a time runs."},
  {"term": "Compare-and-swap (CAS)", "plain": "One instruction that writes a new value only if the word holds the expected value, and reports if it did."},
  {"term": "Spinlock", "plain": "A lock that loops on CAS until it wins, with no sleep."},
  {"term": "Futex", "plain": "A lock word in user memory, with a system call that sleeps or wakes threads only when a thread must wait."},
  {"term": "Lost wake-up", "plain": "A wake that comes before the sleep, so the sleeper never wakes. The check in `FUTEX_WAIT` prevents it."},
  {"term": "Deadlock", "plain": "A loop of threads, each waiting for a lock that the next one holds."},
  {"term": "Wait-for graph", "plain": "An arrow from each waiting thread to the holder of its lock; a loop is a deadlock."},
  {"term": "Livelock", "plain": "Threads that retry in step forever: busy, and no progress."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"Our service hangs, but the CPU is at 0%, so it cannot be a lock problem.\" Explain why a lock problem gives 0% CPU, how you prove it, and what you change.",
  "answer": "A Linux lock is a futex: a waiting thread sleeps in the kernel and uses no CPU. Two threads that each hold a lock the other wants sleep forever, so a deadlock looks like an idle service. A `jstack -l` dump proves it: it prints \"Found one Java-level deadlock\" with the loop. I change the code to take the two locks in one order, for example by account id, and I restart the service."
 },
 "deeper": {
  "minutes": 10,
  "body": "Read \"Futexes Are Tricky\" by Ulrich Drepper. It shows two wrong mutexes before the correct one with three values, and it counts the system calls of each.\n\nOSTEP chapter 32 has more ways to prevent deadlocks. It also shows that a lock-free change can still livelock."
 },
 "sources": [
  {"title": "futex(2), Linux manual page", "url": "https://man7.org/linux/man-pages/man2/futex.2.html"},
  {"title": "Ulrich Drepper: Futexes Are Tricky", "url": DREPPER},
  {"title": "OSTEP chapter 32: Common Concurrency Problems", "url": OSTEP32},
  {"title": "PostgreSQL 18: Lock management (deadlock_timeout)", "url": "https://www.postgresql.org/docs/18/runtime-config-locks.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/os05_stage.py)
from os05_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/os-05.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
