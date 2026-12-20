"""Lesson dist-04, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/dist04.py

The running example: two workers, A and B, take turns to update the ledger of shop M-0042 under a 2-second lease.
A stops for 3 seconds between its check and its write. The data of the lab: labs/sim/src/main/kotlin/sfz/dist/l04/.
Each number and each output in the text comes from a run on the test Mac (Apple M2 Max) or from a source that the
text names. See brief/retrofit/dist-04.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, flow, compare, figure

lab = "labs/sim/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main, args=None: f"./gradlew -q :sim:demo -Pmain={main}" + (f" -Pargs='{args}'" if args else "")


def kt(path, main=None, args=None):
    """A Kotlin file of the lab, read from disk. main: the class to run with the demo task."""
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main, args)
    return c


def block(path, first, upto=None):
    """Lines of a lab file, from the line that contains `first` to the closing brace at its indent, read from disk."""
    lines = read(path).splitlines()
    a = next(i for i, l in enumerate(lines) if first in l)
    ind = len(lines[a]) - len(lines[a].lstrip())
    b = next(i for i in range(a + 1, len(lines)) if lines[i] == " " * ind + "}")
    return {"lang": "kotlin", "title": path.rsplit("/", 1)[1] + " (excerpt)",
            "src": "\n".join(l[ind:] for l in lines[a:b + 1]) + "\n", "file": path}


D = f"{lab}/demo/kotlin/sfz/dist/l04/demo"
SOL = f"{lab}/solution/kotlin/sfz/dist/l04/Policy.kt"
LINKEDIN = "https://www.linkedin.com/blog/engineering/archive/eliminating-large-jvm-gc-pauses-caused-by-background-io-traffic"
G1 = "https://docs.oracle.com/en/java/javase/25/gctuning/garbage-first-g1-garbage-collector1.html"
ZGC = "https://docs.oracle.com/en/java/javase/25/gctuning/z-garbage-collector1.html"
GCE = "https://docs.cloud.google.com/compute/docs/instances/live-migration-process"
CFS = "https://docs.kernel.org/scheduler/sched-bwc.html"
PIDNS = "https://man7.org/linux/man-pages/man7/pid_namespaces.7.html"
TOP = "https://man7.org/linux/man-pages/man1/top.1.html"

TL = demo("sfz.dist.l04.demo.TimelineDemoKt")

# ------------------------------------------------------------------ part 1 (the video "process-pause" sits here)
S0 = """A check is true only at the moment that it runs. If the program stops between the check and the act, the act still runs later, and it can be wrong.

A company records card payments for shops. Each shop has a ledger, the list of each change to its balance. Only one worker may update a ledger at a time, or two updates can start from the same old balance.

Two workers, A and B, run the same code. They agree on who may write with a lease: a permission to act that runs out by itself. A lease service grants A the lease for 2 seconds. A renews it when less than 1 second is left. If A crashes, the lease runs out, and B gets it.

Each 100 ms, A checks that its lease is valid on a monotonic clock. Then it builds an update for 60 ms and writes it. The lab simulator plays one run on a virtual clock:

1. At 1,500 ms, A checks: 1.6 seconds left. It starts the update.
2. At 1,520 ms, A stops for 3 seconds.
3. Lease 1 runs out at 3,105 ms. B gets lease 2, and B's updates land from 3,320 ms.
4. At 4,520 ms, A runs again. It finishes the update and sends it.
5. The ledger applies A's update at 4,530 ms, 1.4 seconds after A's lease ran out, after 13 updates from B.

A sees that its lease is gone at its next check, 100 ms too late. This is check-then-act: a check and an act in two steps. Each lease and each lock has one. Seen from inside, a program runs with no break. Seen from outside, it can stop between any two steps, for any length of time.

Next action: run the box, and find the line where A's update lands."""

def fig0(wide):
    return sequence(
        "Sequence: A checks its lease with 1.6 seconds left, then stops for 3 seconds. Lease 1 runs out at 3,105 ms. "
        "B asks the lease service and gets lease 2, and its updates land on the ledger. At 4,530 ms A's update under "
        "lease 1 lands too.",
        [("A", "sky"), (("Lease service", "Leases"), "butter"), ("Ledger", "lilac"), ("B", "sky")],
        [("note", 0, ("check: 1.6 s left", "1.6 s left"), ""),
         ("note", 0, ("stops 3 s", "stops 3 s"), "", ("1,520 to 4,520 ms", "to 4,520")),
         ("note", 1, ("lease 1 ends 3,105", "ends 3,105"), ""),
         ("call", 3, 1, ("acquire", "acquire")), ("reply", 1, 3, ("lease 2", "lease 2")),
         ("call", 3, 2, ("13 updates, lease 2", "13 updates")),
         ("call*", 0, 2, ("update, lease 1, at 4,530", "lease 1, 4,530"))], wide=wide)


FIG0 = figure(
    "A checks, stops 3 s, and writes on B's lease",
    "One run of the naive worker, from the top to the bottom. Each network message takes 5 ms.",
    fig0(True), fig0(False),
    "Run of `TimelineDemo` on the test Mac. The simulator is in virtual time, so each run prints the same lines.")

# ------------------------------------------------------------------ part 2
S1 = """Check again right before you send, after the work. That catches a pause during the work. A pause after the last check still gets through.

The careful worker of the lab does three things:

1. It counts its lease from the moment that it sent the request, not from the moment that it read the reply.
2. It checks again after the work, right before it sends the write.
3. It keeps a margin: it does not start or send when less than the margin is left.

Why count from the send? The service starts the lease when the request arrives, after A sent it. So the count from the send can only end early. A reply that waited in the socket during a pause looks fresh to a worker that counts from the reply. The lab test for that case passed: the naive worker made 10 or more stale writes, and the careful worker none.

Now the same 3-second pause at 1,520 ms, with the careful worker and a 200 ms margin. A runs again at 4,520 ms, and the check before the send fails. A drops the update, and the run has no stale write.

Then start the pause 42 ms later, at 1,562 ms. A passed its second check at 1,560 ms, and the write is in the 5 ms of the send. At 4,567 ms, the ledger applies A's update under lease 1 again.

The second check did not close the gap. It made the gap smaller: from the 65 ms of work and send to the 5 ms of the send. The lab test `a pause after the last check gets through whatever the margin` tries margins of 0, 200, 500 and 1,000 ms. Each one lets the write through.

Next action: run the box two times, and compare the last lines."""

def tl(late):
    def draw(s, x, y):
        s.line(x + 4, y + 18, x + 316, y + 18, "axis")
        s.card(x + 0, y + 2, 62, 32, "check", "sky")
        s.card(x + 72, y + 2, 80, 32, "work", "")
        s.card(x + 162, y + 2, 78, 32, "check 2", "sky")
        s.card(x + 250, y + 2, 70, 32, "send", "")
        if late:
            s.card(x + 230, y + 46, 90, 32, "stop 3 s", "acc")
            s.text(x + 160, y + 106, "lands at 4,567 ms: stale", "lbl")
        else:
            s.card(x + 67, y + 46, 90, 32, "stop 3 s", "")
            s.text(x + 160, y + 106, "check 2 fails: dropped", "lbl")
    return draw


L1 = ("Two runs of the careful worker. In the first, A stops during the work, so the second check fails and A drops "
      "the update. In the second, A stops during the send, after the second check, and the update lands at 4,567 ms, "
      "after the lease ran out.")
V1 = [("Stop at 1,520 ms", tl(False)), ("Stop at 1,562 ms", tl(True))]
FIG1 = figure(
    "A second check catches a stop in the work only",
    "Two runs of the careful worker with a 200 ms margin. The only change is the moment of the 3-second stop.",
    compare(L1, 118, *V1), compare(L1, 118, *V1, wide=False),
    "Runs of `TimelineDemo careful` and `TimelineDemo careful 1562` on the test Mac.")

# ------------------------------------------------------------------ part 3
S2 = """The garbage collector of the JVM can stop each thread of your program, so measure the stall from inside your own thread. The log of the collector does not show all of it.

A Kotlin program makes objects and never frees them. The garbage collector finds the objects that the program cannot reach, and frees their memory. To do that safely, many collectors stop each thread for a part of the work: a stop-the-world pause. During it, no code of yours runs, and that includes the thread that renews the lease.

The Oracle docs for JDK 25 say:

- G1 is the default collector. It does marking while the program runs, and it copies objects in stop-the-world pauses. Its pause goal is 200 ms, a goal and not a promise.
- ZGC does all expensive work while the program runs, and does not stop threads for more than a millisecond. Its pauses do not grow with the heap, up to 16 TB.

`GcPauseDemo` starts three JVMs, each with a 1 GB heap and about 300 MB of objects that it replaces at random. One thread sleeps 1 ms in a loop, and records how late it wakes. Three runs on the test Mac, JDK 25.0.5:

- Serial: the log and the thread both showed 331 to 437 ms.
- G1: longest pauses of 78 to 114 ms, thread stalls of 89 to 137 ms.
- ZGC: pauses of 0.016 to 0.030 ms, thread stalls of 6.8 to 58.5 ms.

So with ZGC, the thread still lost up to 58 ms. Other threads and programs need the same cores, and the kernel decides who runs. Six Cassandra containers of other lessons ran on the Mac during these runs.

Next action: run the box, and compare the ZGC row with its log column."""

GC = [("Serial", 437, "331 to 437 ms"), ("G1", 137, "89 to 137 ms"), ("ZGC", 58.5, "6.8 to 58.5 ms")]
L2 = ("Bars: the longest stall that a thread measured, over three runs, for each collector. Serial: 331 to 437 ms. "
      "G1: 89 to 137 ms. ZGC: 6.8 to 58.5 ms, while the ZGC log reported pauses under 0.1 ms.")
FIG2 = figure(
    "ZGC paused under 0.1 ms; a thread stalled 58 ms",
    "The longest stall of a thread that sleeps 1 ms in a loop, over three runs, for three collectors with a 1 GB heap.",
    bars([(a, v, t, "sky") for a, v, t in GC], 437, L2, 2),
    bars([(a, v, t, "sky") for a, v, t in GC], 437, L2, 2, wide=False),
    "Three runs of `GcPauseDemo` on the test Mac, JDK 25.0.5. The ZGC log gave 0.016 to 0.030 ms. Your numbers depend on the processor and the load.")

# ------------------------------------------------------------------ part 4
S3 = """Causes outside the JVM can stop a program too, and they do not show as a garbage collection. Read each one with a source, and then freeze a program yourself.

- A shared machine. The `st` column of `top` is the time "stolen from this vm by the hypervisor". Google Compute Engine says that live migration usually stops a VM for much less than 1 second. It also says that the clock can jump forward by up to about 5 seconds.
- A CPU quota. The kernel docs give a default period of 100 ms. A group that used its quota is throttled, and its threads cannot run until the next period. The lesson on CPU scheduling showed it.
- A signal. `SIGSTOP` stops a process until `SIGCONT`. The lesson on processes showed signals.
- The disk. A thread that waits for a write waits as long as the disk takes.

The disk can hide inside a pause of the collector. LinkedIn engineers saw a G1 pause of 4.17 seconds on an 8 GB heap, where a young collection usually took less than a second. In one test, the pause was 1.59 seconds: 0.12 seconds of collection, and 1.47 seconds for one `write()` of the GC log. Background disk traffic blocked it. They moved the log to a faster disk or to tmpfs.

The box freezes a lease holder with `kill -STOP` for 4 seconds. Three runs on the test Mac gave the same lines, a few milliseconds apart. The stale write came first: the work that was under way finished before the program read its clock again. A container does not obey `kill -STOP 1` from inside: the Linux docs say that its process 1 gets only signals that it has a handler for.

Next action: run the box in the lab box, and put the three lines in order."""

LI = [("GC log write(), blocked", "Log write, blocked", 1.47, "1.47 s"), ("Collection work", "Collection", 0.12, "0.12 s")]
L3 = ("Bars: one GC pause of 1.59 seconds in a LinkedIn test. 1.47 seconds was a write of the GC log, blocked by "
      "background disk traffic. 0.12 seconds was collection work.")
FIG3 = figure(
    "1.47 s of a 1.59 s GC pause was a log write",
    "The parts of one stop-the-world pause of G1, in seconds, in a test with background disk traffic.",
    bars([(a, v, t, "lilac") for a, _, v, t in LI], 1.47, L3, 0),
    bars([(b, v, t, "lilac") for _, b, v, t in LI], 1.47, L3, 0, wide=False),
    "From the LinkedIn post, not measured here. The JVM writes one line to its GC log in each pause.")

FREEZE = r"""
# a lease holder: a 2 s lease, renewed below 1 s; each 100 ms it checks, works 80 ms, then writes
python3 -u -c '
import time
ms = lambda: time.monotonic() * 1000
end = ms() + 2000; last = ms(); stop = ms() + 10000
print("holding a 2 s lease")
while ms() < stop:
    t = ms()
    if t - last > 150: print(f"loop gap: {t - last:,.0f} ms since the last turn")
    last = t
    if t >= end: print(f"lease lost: it ran out {t - end:,.0f} ms ago"); end = t + 2000
    elif end - t < 1000: end = t + 2000
    left = end - t
    time.sleep(0.08)                                   # the work, after the check
    if ms() > end: print(f"STALE WRITE: checked with {left:,.0f} ms left, wrote {ms() - end:,.0f} ms late")
    time.sleep(0.02)
' &
sleep 3; kill -STOP $!; echo "stopped for 4 s"; sleep 4; kill -CONT $!
wait
kill -STOP 1; echo "PID 1 ignored SIGSTOP"
"""

# ------------------------------------------------------------------ part 5
S4 = """Use all three fixes of the careful worker: in the lab, they made stale writes about 14 times rarer. A margin added nothing.

`DamageDemo` sweeps pause lengths. Pauses of one length come at random, about each 5 seconds, on both workers. Each cell is 20 runs of ten virtual minutes. On the test Mac, three runs gave the same table. With 3-second pauses:

- the naive worker: 1,282 stale writes;
- the careful worker with a margin of 0, 200 or 500 ms: 88 each;
- the careful worker with a 10-second lease: 0.

Below 1 second, almost nothing goes wrong. A worker that renews below 1 second always has 1 to 2 seconds left, so a shorter pause ends in time. The naive worker made 2 stale writes at 500 ms, from late renewal replies. The count from the send removes them.

Why does the margin not help? A pause that hurts is longer than what is left of the lease, at least 1 second. A margin of 500 ms is too small for that, and a margin of 1 second leaves no time to work.

A 10-second lease, renewed below 5 seconds, made pauses of 3 and 5 seconds harmless. With 8-second pauses it made 24 stale writes.

Next action: run the box, and find the row where the 10-second lease fails."""

SW = [("Naive", 1282, "1,282"), ("Careful, 0 ms margin", 88, "88"), ("Careful, 200 ms margin", 88, "88"),
      ("Careful, 500 ms margin", 88, "88"), ("Careful, 10 s lease", 0, "0")]
L4 = ("Bars: stale writes with 3-second pauses, in 20 runs of ten minutes. Naive: 1,282. Careful with a margin of 0, "
      "200 or 500 ms: 88 each. Careful with a 10-second lease: 0.")
FIG4 = figure(
    "3 s pauses: 1,282 stale writes, then 88",
    "Stale writes with 3-second pauses at random, summed over 20 runs of ten virtual minutes, for five workers.",
    bars([(a, v, t, "butter") for a, v, t in SW], 1282, L4, 2),
    bars([(a, v, t, "butter") for a, v, t in SW], 1282, L4, 2, wide=False),
    "Run of `DamageDemo` on the test Mac. Each lease is 2 seconds unless the row says 10 s.")

# ------------------------------------------------------------------ part 6
S5 = """No fix inside the worker removes the late write. Something that does not stop with the worker must refuse it, and the ledger sees each write.

Each fix moves the line. A pause that starts after the last check, and lasts longer than what is left of the lease, always gets its write through:

- With 3-second pauses, the careful worker made 88 stale writes. Of these, 64 landed after a write under a newer lease, on top of B's work.
- With 8-second pauses, the 2-second lease made 74 stale writes, and the 10-second lease 24.
- A longer lease also makes each real crash cost more: B waits up to 10 seconds to take over.

These fixes pass each normal test, because a normal test does not stop for 3 seconds at the worst moment. The lab has a test that does: `a pause after the last check gets through whatever the margin`. It passes with each margin, because the write gets through each time.

The property tests of the lab try random pauses. One checks that pauses shorter than the margin, minus the send and the network time, never cause a stale write. The other checks that each stale write of the careful worker comes from a pause longer than its margin.

So the ledger must check each write. In this lab it accepts all of them. The lesson on leases and fencing tokens gives each lease a number that grows. The ledger refuses a write with a number below the highest one that it saw.

Next action: trace the box on paper, then do the lab."""

LL = [("2 s lease, 3 s pauses", 88, "88"), ("2 s lease, 8 s pauses", 74, "74"),
      ("10 s lease, 5 s pauses", 0, "0"), ("10 s lease, 8 s pauses", 24, "24")]
L5 = ("Bars: stale writes of the careful worker with a 200 ms margin. 2-second lease: 88 with 3-second pauses, 74 with "
      "8-second pauses. 10-second lease: 0 with 5-second pauses, 24 with 8-second pauses.")
FIG5 = figure(
    "A 10 s lease is safe only until pauses pass 5 s",
    "Stale writes of the careful worker with a 200 ms margin, summed over 20 runs of ten minutes, for two leases.",
    bars([(a, v, t, "butter") for a, v, t in LL], 88, L5, 3),
    bars([(a, v, t, "butter") for a, v, t in LL], 88, L5, 3, wide=False),
    "Run of `DamageDemo` on the test Mac. The 10-second lease is renewed below 5 seconds.")

# ------------------------------------------------------------------ the record
L = {
 "id": "dist-04",
 "format": 2,
 "title": "Process pauses: when your own program stops the world",
 "minutes": 60,
 "goal": "By the end, you can show how a pause between a check and an act makes a late write. You can measure a pause from inside a thread, name the causes of pauses, and say what a worker can and cannot fix.",
 "before": [
  {"id": "dist-02", "idea": "A failure detector measures silence, and a pause looks the same as a crash."},
  {"id": "dist-03", "idea": "Measure a duration with the monotonic clock, which no correction can step."}
 ],
 "warmup": {
  "q": "A worker holds a 2-second lease and renews it when less than 1 second is left. Before each update, it checks the lease on a monotonic clock. Can one of its updates land after the lease ran out?",
  "options": ["No, because the monotonic clock cannot step", "No, because a renewal with 1 second to spare covers each delay",
              "Yes, if the worker stops right after the check, for longer than what is left", "Only if the clocks of the worker and the lease service disagree"],
  "answer": 2,
  "why": "The check was true when it ran. A stop right after it is invisible to the worker, which then finishes the update. In the lab, a 3-second stop at 1,520 ms put an update on the ledger 1.4 seconds after the lease ran out, with perfect clocks."
 },
 "sections": [
  {"h": "A check, a pause, then a late write", "body": S0, "figure": FIG0,
   "try": {"title": "Watch a pause become a late write", "minutes": 3,
    "steps": ["Predict when A's update lands, and if B's lease is valid then.",
              "From the `labs` folder, run the demo.",
              "Find the line with `AFTER`, and the time that lease 1 ran out."],
    "code": kt(f"{D}/TimelineDemo.kt", "sfz.dist.l04.demo.TimelineDemoKt"),
    "expect": "```text\nholder: naive; A stops at 1,520 ms for 3,000 ms\n  1,470 ms  ledger applies A's update under lease 1, inside its lease\n  1,520 ms  A stops: a 3,000 ms pause begins\n  3,160 ms  B holds lease 2 and believes it lasts until 5,160 ms\n  3,320 ms  ledger applies B's updates under lease 2, every 100 ms until 4,420 ms (12 of them)\n  4,520 ms  A runs again, and has no idea it stopped\n  4,520 ms  A sees that lease 1 has run out\n  4,520 ms  ledger applies B's update under lease 2, inside its lease\n  4,530 ms  ledger applies A's update under lease 1, AFTER its lease ran out at 3,105 ms\nstale writes: 1; landed after a newer holder's write: 1\n```\n\nA sees at 4,520 ms that lease 1 is gone, and its write still lands at 4,530 ms. The step that was due when the pause began runs first. Each run prints the same lines."}},
  {"h": "A second check moves the gap", "body": S1, "figure": FIG1,
   "try": {"title": "Check again before the send", "minutes": 3,
    "steps": ["Predict what happens to A's update when the careful worker stops at 1,520 ms.",
              "From the `labs` folder, run the demo with `careful`.",
              "Run it with `careful 1562`, and compare the last line of the two runs."],
    "code": kt(f"{D}/TimelineDemo.kt", "sfz.dist.l04.demo.TimelineDemoKt", "careful"),
    "expect": "```text\nholder: careful, 200 ms margin; A stops at 1,520 ms for 3,000 ms\n  ...\n  4,520 ms  A runs again, and has no idea it stopped\n  4,520 ms  A drops its update: the check before sending failed\n  4,520 ms  A sees that lease 1 has run out\n  4,520 ms  ledger applies B's update under lease 2, inside its lease\nstale writes: 0; landed after a newer holder's write: 0\n```\n\nWith `-Pargs='careful 1562'`:\n\n```text\nholder: careful, 200 ms margin; A stops at 1,562 ms for 3,000 ms\n  ...\n  4,562 ms  A runs again, and has no idea it stopped\n  4,562 ms  A sees that lease 1 has run out\n  4,567 ms  ledger applies A's update under lease 1, AFTER its lease ran out at 3,105 ms\nstale writes: 1; landed after a newer holder's write: 1\n```\n\nThe lines before the pause are the same as in the first box, and are cut here."}},
  {"h": "The collector stops each thread", "body": S2, "figure": FIG2,
   "refs": [{"title": "JDK 25: The Garbage-First (G1) collector", "url": G1, "kind": "docs"},
            {"title": "JDK 25: The Z garbage collector", "url": ZGC, "kind": "docs"}],
   "try": {"title": "What each collector costs a thread", "minutes": 3,
    "steps": ["Predict if the longest stall of the thread matches the longest pause in the ZGC log.",
              "From the `labs` folder, run the demo. It takes about 10 seconds.",
              "Run it two more times, and find the numbers that move."],
    "code": kt(f"{D}/GcPauseDemo.kt", "sfz.dist.l04.demo.GcPauseDemoKt"),
    "expect": "One run on the test Mac:\n\n```text\ncollector   GC log: longest pause   your thread: longest stall   99.9th pct   stalls over 10 ms\nSerial               382.173 ms                    381.5 ms      381.5 ms               7\nG1                    78.215 ms                     89.3 ms       37.7 ms              25\nZGC                    0.016 ms                      6.8 ms        6.7 ms               0\n```\n\nIn three runs, the ZGC log stayed between 0.016 and 0.030 ms, and the stall of the thread went from 6.8 to 58.5 ms. The `99.9th pct` column is the stall that 999 of 1,000 wake-ups did not pass. Your numbers are different: they depend on the processor and on what else runs."}},
  {"h": "The machine can stop a program too", "body": S3, "figure": FIG3,
   "refs": [{"title": "LinkedIn: Eliminating large JVM GC pauses caused by background IO traffic", "url": LINKEDIN, "kind": "read"},
            {"title": "Google Compute Engine: Live migration process", "url": GCE, "kind": "docs"},
            {"title": "Linux kernel: CFS bandwidth control", "url": CFS, "kind": "docs"},
            {"title": "Linux man page: top(1)", "url": TOP, "kind": "docs"},
            {"title": "Linux man page: pid_namespaces(7)", "url": PIDNS, "kind": "docs"}],
   "try": {"title": "Freeze a lease holder", "minutes": 4,
    "steps": ["From the `labs` folder, start the lab box: `docker compose -f env/labbox.yml run --rm box`.",
              "Predict the order of the three lines that come after `stopped for 4 s`.",
              "Paste the script of the box into the shell of the lab box.",
              "Find the gap of the loop, then type `exit`."],
    "code": {"lang": "bash", "title": "in the lab box", "src": FREEZE.strip() + "\n"},
    "expect": "```text\nholding a 2 s lease\nstopped for 4 s\nSTALE WRITE: checked with 1,161 ms left, wrote 2,859 ms late\nloop gap: 4,042 ms since the last turn\nlease lost: it ran out 2,880 ms ago\nPID 1 ignored SIGSTOP\n```\n\nThe stop landed in the 80 ms of work, so the write came first, and the program saw the gap only after it. If the stop lands in the other 20 ms of the turn, you see no `STALE WRITE` line. Your numbers are a little different on each run."}},
  {"h": "Careful workers: 14 times fewer", "body": S4, "figure": FIG4,
   "try": {"title": "Sweep the pause lengths", "minutes": 3,
    "steps": ["Predict if either worker writes late with 500 ms pauses.",
              "From the `labs` folder, run the demo. It takes about 2 seconds.",
              "Find the row where the 10-second lease stops protecting the ledger."],
    "code": kt(f"{D}/DamageDemo.kt", "sfz.dist.l04.demo.DamageDemoKt"),
    "expect": "```text\nstale writes in 20 runs of 10 minutes; lease 2 s unless marked, work 60 ms, send 5 ms\npause ms          naive     careful 0   careful 200   careful 500 careful, 10 s\n     250              0             0             0             0             0\n     500              2             0             0             0             0\n   1,000            141            10             8             7             0\n   1,500            816            63            62            65             0\n   2,000          1,407            94            94            94             0\n   3,000          1,282            88            88            88             0\n   5,000          1,222            89            89            89             0\n   8,000            951            74            74            74            24\n\nnaive        with 3 s pauses: 85,884 writes, 1,282 stale, 942 of those landed after a newer holder's write\ncareful 200  with 3 s pauses: 84,729 writes, 88 stale, 64 of those landed after a newer holder's write\n```\n\nThe simulator uses fixed seeds, so you get these numbers."}},
  {"h": "Only the ledger can refuse it", "body": S5, "figure": FIG5,
   "try": {"title": "A shorter pause, by hand", "minutes": 2,
    "steps": ["Take the run of the first box, with a pause of 1 second at 1,520 ms.",
              "Write when A runs again, and when lease 1 runs out.",
              "Write if the update of A is stale."],
    "expect": "A runs again at 2,520 ms. Lease 1 runs out at 3,105 ms, so the update lands inside the lease, and it is not stale. A pause hurts only when it is longer than what is left of the lease. No output: this box is on paper."}}
 ],
 "analogy": "Picture a video call with a friend, and her picture freezes in the middle of a sentence. Ten seconds later it moves again, and she answers a question that everyone already left behind. From her side, nothing happened. Worker A is the friend, the frozen picture is the pause, and the lease that ran out is the old question. The picture breaks here: on a call, everyone waits for her. Here the lease service gives the lease to B, and the ledger takes A's late write.",
 "in_your_world": "Search your code for a check and an act in two steps: a lock or a lease that is checked, then a write. Measure stalls from inside a thread, not only from the GC log. Check the `st` column of `top` on cloud machines, and the throttling counters of each container with a CPU quota.",
 "mistake": "The usual mistake is to trust a lease check because the clock is monotonic and the renewal is early. A pause after the check makes the write late, and the worker learns it only afterwards. Keep the checks, because they cut the damage, and make the store refuse late writes.",
 "compare": {
  "title": "The worker loop",
  "a": {"label": "One check, before the work", "lang": "kotlin", "title": "Worker.kt (a sketch)",
        "src": "if (leaseEnd.hasNotPassedNow()) {\n    val update = buildUpdate()                    // 60 ms: a pause here is not caught\n    ledger.write(update)\n}"},
  "b": {"label": "A second check, before the send", "lang": "kotlin", "title": "Worker.kt (a sketch)",
        "src": "if (leaseEnd - clock.markNow() >= margin) {     // leaseEnd counted from the send of the renewal\n    val update = buildUpdate()\n    if (leaseEnd - clock.markNow() >= margin) ledger.write(update)   // a pause after this line still gets through\n}"},
  "note": "The right version catches a pause during `buildUpdate()`, and it counts the lease from the send of the request. In the lab, these changes cut stale writes from 1,282 to 88 with 3-second pauses. A pause after the second check still gets through."
 },
 "worked": {
  "title": "When is a pause harmful?",
  "steps": [
   {"say": "A worker renews below 1 second, so after each renewal it has between 1 and 2 seconds left.", "lang": "text",
    "code": "lease:       2,000 ms\nrenew below: 1,000 ms\nleft:        1,000 to 2,000 ms"},
   {"say": "A pause after the last check makes a stale write only when it is longer than what is left.", "lang": "text",
    "code": "pause   500 ms: never longer than 1,000 ms left  -> 0 stale writes (careful)\npause 3,000 ms: always longer than 2,000 ms left -> 88 stale writes (careful)"},
   {"say": "A 10-second lease renewed below 5 seconds moves the line to 5 seconds. The sweep shows it.", "lang": "text",
    "code": "pause 5,000 ms -> 0 stale writes\npause 8,000 ms -> 24 stale writes"}
  ]
 },
 "lab": {
  "title": "Measure what pauses do to a lease holder",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/dist/l04/Damage.kt", f"{lab}/main/kotlin/sfz/dist/l04/Policy.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.dist.l04.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, 15 tests ran and 15 failed with `NotImplementedError`.",
   "Read `World.kt` and `Naive` in `Policy.kt`. They are given: the lease service, the ledger, and the worker of the first part.",
   "In `Damage.kt`, write `staleWrites` and `clobbers`. Run the tests: 6 of the 7 tests of `DamageTest` pass.",
   "Write `sweep`. Run the tests: all 7 tests of `DamageTest` pass.",
   "In `Policy.kt`, write the three functions of `Careful`. Run the tests until all 15 pass."
  ],
  "hints": [
   "`staleWrites`: ask `run.leases.getValue(w.leaseId).validAt(w.landedAt)`: the view of the service, at landing.",
   "`clobbers`: walk `run.writes` in order with `var newest = 0`. A write with `leaseId < newest` is a clobber.",
   "`Careful.believedExpiry` is `sentAt + ttlMs`. Both checks are `believedExpiry - now >= marginMs`."
  ],
  "done_when": "All 15 tests in `sfz.dist.l04` pass."
 },
 "drill": {
  "title": "The careful worker from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write the three functions of `Careful(marginMs)`: `believedExpiry(sentAt, handledAt, ttlMs)`, `mayStartWork(now, believedExpiry)` and `maySendWrite(now, believedExpiry)`. Then compare your code with the answer.",
  "answer": block(SOL, "class Careful(")
 },
 "recap": [
  "A check is true only when it runs, and a 3-second stop after it put A's write on the ledger 1.4 seconds late.",
  "A second check before the send catches a stop in the work, and a stop in the 5 ms send still gets through.",
  "With ZGC, the log showed pauses under 0.1 ms, and a thread still stalled up to 58.5 ms.",
  "A VM, a CPU quota, a signal or a disk can stop a program, and a blocked GC log write made a 1.47-second pause.",
  "The careful worker cut stale writes from 1,282 to 88 with 3-second pauses, and a margin added nothing.",
  "No fix inside the worker removes the late write, so the ledger must refuse it."
 ],
 "quiz": [
  {"q": "A worker measures its pauses with `System.currentTimeMillis()`. NTP steps the clock back by 2 seconds during a 3-second GC pause. What does the worker measure?",
   "options": ["3 seconds, because the pause is real", "About 1 second, because the step hides 2 seconds of the pause",
               "0 seconds, because the clock stops during a pause", "5 seconds, because the steps add"],
   "answer": 1,
   "why": "The wall clock moved 3 seconds forward and 2 seconds back, so the difference reads about 1 second. Measure a pause with `nanoTime()`, which no correction can step.",
   "from": "dist-03"},
  {"q": "A GC log shows `Pause Young ... 4170ms`, with `User=0.09s Sys=0.01s Real=4.17s`. Its collections usually take 30 ms. What is the most likely cause?",
   "options": ["The heap is too small, so the collector copied too much", "Too many collector threads blocked each other",
               "The threads were stopped while the JVM waited for something else, such as a blocked GC log write", "The collector is ZGC, which has long pauses"],
   "answer": 2,
   "why": "The collector used almost no processor time in 4.17 seconds, so it waited. The LinkedIn engineers found GC log writes blocked by background disk traffic in such pauses."},
  {"q": "Which pause does a change from G1 to ZGC remove?",
   "options": ["A stop of the VM for live migration", "A copy of objects in a stop-the-world pause of the collector",
               "A throttled container that used its CPU quota", "A wait for a blocked disk write"],
   "answer": 1,
   "why": "ZGC copies objects while the program runs. The other three stop the program from outside the collector, and ZGC cannot change them."},
  {"q": "The careful worker counts from the send, checks again before the send, and keeps a 500 ms margin. Which 3-second pause can still make a stale write?",
   "options": ["A pause during the 60 ms of work", "A pause while a renewal reply waits in the socket",
               "A pause in the 5 ms of the send, after the last check", "None: the margin covers it"],
   "answer": 2,
   "why": "The second check catches a pause during the work, and the count from the send catches a late reply. A pause after the last check cannot be caught: the lab test passed with margins up to 1,000 ms."},
  {"q": "You run `kill -STOP 1` inside a container to freeze it for a test, and nothing happens. Why?",
   "options": ["Containers block all signals", "Process 1 of a PID namespace gets only signals that it has a handler for, from inside",
               "`SIGSTOP` works only on Java programs", "You need `sudo` inside the container"],
   "answer": 1,
   "why": "The Linux docs say that other processes in the namespace can send process 1 only signals that it handles, and nobody can handle `SIGSTOP`. Stop another process, or use `docker pause` from outside."}
 ],
 "terms": [
  {"term": "Lease", "plain": "A permission to act that runs out by itself unless the holder renews it."},
  {"term": "Check-then-act", "plain": "A check and an act in two steps, with a gap between them."},
  {"term": "Stop-the-world pause", "plain": "A time when the garbage collector stops each thread of the program."},
  {"term": "Stale write", "plain": "A write that lands after the lease of its writer ran out."},
  {"term": "Steal time", "plain": "Time that the hypervisor gave to another VM while yours waited."},
  {"term": "CPU throttling", "plain": "A group that used its CPU quota waits until the next period."}
 ],
 "explain_back": {
  "prompt": "A colleague says: \"Our worker checks its lease on a monotonic clock before each write, and renews with a full second to spare. Late writes cannot occur.\" Explain what can go wrong, and what you suggest.",
  "answer": "The check is true only at the moment that it runs. The program can stop right after it, for a garbage collection, a VM migration, a CPU quota or a blocked disk write. It then finishes the write without a new look at the clock. If the stop is longer than what is left of the lease, the write lands late, and another worker can hold the lease by then. A second check before the send and a count from the send cut the damage. Only the store can stop it, so I suggest that the store refuses writes from an old lease."
 },
 "deeper": {
  "minutes": 10,
  "body": "Make `Careful.believedExpiry` count from `handledAt`, the moment that the reply was read, and run the tests. The test for a renewal reply that waited out a pause fails.\n\nRead the LinkedIn post for the two kernel causes of the blocked write that it names. The lesson on the page cache, writeback and fsync explains the background traffic."
 },
 "sources": [
  {"title": "LinkedIn: Eliminating large JVM GC pauses caused by background IO traffic", "url": LINKEDIN},
  {"title": "JDK 25: The Z garbage collector", "url": ZGC},
  {"title": "JDK 25: The Garbage-First (G1) collector", "url": G1},
  {"title": "Google Compute Engine: Live migration process", "url": GCE},
  {"title": "Linux man page: pid_namespaces(7)", "url": PIDNS}
 ]
}
# the stage: the lesson in six steps, at the top of the page (brief/gen/dist04_stage.py), added by another agent
from dist04_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/dist-04.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
