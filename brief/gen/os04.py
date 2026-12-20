"""Lesson os-04, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/os04.py

The running example: `spin.c`, a loop that never waits, pinned to CPU 0 in pairs at different nice values; and
`CpuQuota.java`, four busy threads under a CPU limit. The Linux runs are in the lab box (Linux 6.12 on arm64, 12 CPUs,
Temurin 25.0.5.1, in Docker on the test Mac, an Apple M2 Max). The runs are listed in brief/retrofit/os-04.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, flow, compare, figure

MAN = "https://man7.org/linux/man-pages/"
CORE = "https://github.com/torvalds/linux/blob/v6.12/kernel/sched/core.c"
FAIR = "https://github.com/torvalds/linux/blob/v6.12/kernel/sched/fair.c"
EEVDF = "https://docs.kernel.org/scheduler/sched-eevdf.html"
CG2 = "https://docs.kernel.org/admin-guide/cgroup-v2.html"
K8S = "https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/"


def sh(title, src):
    return {"lang": "bash", "title": title, "src": src.strip() + "\n"}


BOX = "From the `labs` folder, start the lab box: `docker compose -f env/labbox.yml run --rm box`."

# ------------------------------------------------------------------ part 1
S0 = """Pin two loops that never wait to one CPU, and the kernel gives each one turns of about 3 ms. Each loop gets half the CPU.

`spin.c` is such a loop. It runs for a given number of seconds, then prints the CPU time it got and how many times the kernel switched it out. `taskset -c 0` keeps it on CPU 0, so two copies must share that CPU.

On the test Mac, one loop alone for 5 seconds got 5.00 s of CPU in three runs. The kernel switched it out 53 to 83 times. Two loops for 10 seconds gave this, three times over:

```text
pid 17 nice  0: 5.00 s of CPU in 10.00 s (50%), switched out 1733 times
pid 18 nice  0: 5.00 s of CPU in 10.00 s (50%), switched out 1716 times
```

5.00 s in about 1,720 turns is about 2.9 ms for each turn.

Why does the kernel take the CPU back? A loop that never waits never calls the kernel. If the kernel let the loop keep the CPU, the other task must wait for 10 seconds. So a timer interrupts each CPU, and the kernel then decides if the task that runs must stop. In the lab box, the kernel is built with `CONFIG_HZ=1000`: 1,000 timer interrupts each second.

The part of the kernel that decides is the scheduler. Each CPU has a run queue: the tasks that are ready and want that CPU. A task that waits for the network or a lock is not on it. For each CPU, the scheduler answers two questions: which task runs next, and for how long.

Equal halves are right for two equal loops. The next part makes one loop matter less.

Next action: run the box, and guess the number of switches for two loops before you read the output."""

ROWS0 = [("One loop alone, 5 s", 74, "74", "stone"), ("Two loops, each, 10 s", 1716, "1,716", "sky")]
FIG0 = figure(
    "A shared CPU switches each loop out about 1,700 times in 10 s",
    "Times the kernel switched one `spin` loop out, pinned to CPU 0. The second bar is one of the two loops that share the CPU.",
    bars(ROWS0, 1800, "Bars: one loop alone was switched out 74 times in 5 seconds; with two loops on one CPU, each was "
         "switched out 1,716 times in 10 seconds.", 1),
    bars(ROWS0, 1800, "Bars: one loop alone 74 switches; each of two loops 1,716 switches.", 1, wide=False),
    "One run of each in the lab box on the test Mac. Other runs: 53 and 83 alone; 1,711 to 1,733 shared.")

TRY0 = sh("in the lab box", """
gcc -O2 -o /tmp/spin os/c/l04/spin.c
taskset -c 0 /tmp/spin 5
taskset -c 0 /tmp/spin 10 & taskset -c 0 /tmp/spin 10 & wait
""")

# ------------------------------------------------------------------ part 2 (the video "cpu-scheduling" sits here)
S1 = """Give a task a higher nice value, and it gets a smaller share of the CPU, never none. The kernel turns each nice value into a weight, and tasks that compete for one CPU share it by weight.

The nice value goes from -20 to 19, and each process starts at 0. `nice -n 10 cmd` starts a command at 10, and `renice` changes a running process. Any user can make a process nicer. A higher priority needs the `CAP_SYS_NICE` permission: in the lab box, `nice -n -5` as user 65534 printed `nice: cannot set niceness: Permission denied`.

Why weights, and not strict priority? With strict priority, a nightly totals job at nice 10 gets no CPU while a nice 0 task has work, and that can be forever. The weight table in `kernel/sched/core.c` of Linux 6.12 has 40 numbers. Some of them:

| nice | -5 | 0 | 1 | 5 | 10 | 19 |
|---|---|---|---|---|---|---|
| weight | 3121 | 1024 | 820 | 335 | 110 | 15 |

Each task gets its weight divided by the sum of the weights. Nice 0 against nice 10 is 1024 / 1134, or 90.3%. The comment above the table says that one nice level gives about 10% less CPU, with a factor of 1.25 between levels. So the steps multiply: nice 0 against nice 5 is 1024 / 1359, or 75.4%.

The lab box agrees. Two loops on CPU 0 for 10 seconds, three runs of each pair:

- nice 0 against nice 10: 9.02, 9.03 and 9.03 s against 0.98, 0.97 and 0.97 s;
- nice 0 against nice 5: 7.53 s against 2.47 s, all three runs.

Only the ratio of two weights counts, so nice 10 against nice 15 splits a CPU as nice 0 against nice 5. And weights divide only the time that tasks compete for: a nice 19 loop alone on a free CPU gets all of it.

How does the kernel give out time by weight, turn after turn? It keeps a virtual runtime for each task: the CPU time that the task got, times 1024 divided by its weight. For nice 10, that clock runs 9.3 times faster. The next part picks the task by that clock.

Next action: from the table, work out the split of nice 0 against nice 5, and then run the box."""

ROWS1 = [("nice 0 (vs 10)", 9.02, "9.02 s", "sky"), ("nice 10", 0.98, "0.98 s", "stone"),
         ("nice 0 (vs 5)", 7.53, "7.53 s", "sky"), ("nice 5", 2.47, "2.47 s", "stone"),
         ("nice 0 (vs 0)", 5.00, "5.00 s", "sky"), ("nice 0", 5.00, "5.00 s", "sky")]
FIG1 = figure(
    "A nice 10 loop got 0.98 s of 10 s: less CPU, never none",
    "CPU seconds of two loops that share CPU 0 for 10 seconds, in three pairs.",
    bars(ROWS1, 10, "Bars in three pairs: nice 0 got 9.02 seconds against 0.98 for nice 10; nice 0 got 7.53 against "
         "2.47 for nice 5; two nice 0 loops got 5.00 each.", 1),
    bars(ROWS1, 10, "Bars: 9.02 against 0.98 at nice 10; 7.53 against 2.47 at nice 5; 5.00 each at nice 0.", 1,
         wide=False),
    "One run of each pair in the lab box on the test Mac. The weight table predicts 90.3%, 75.4% and 50%.")

TRY1 = sh("in the lab box", """
taskset -c 0 /tmp/spin 10 & taskset -c 0 nice -n 10 /tmp/spin 10 & wait
taskset -c 0 /tmp/spin 10 & taskset -c 0 nice -n 5 /tmp/spin 10 & wait
""")

# ------------------------------------------------------------------ part 3
S2 = """The scheduler of Linux 6.12 is EEVDF: Earliest Eligible Virtual Deadline First. Of the tasks that are owed CPU time, the task with the earliest virtual deadline runs next.

The kernel documentation for EEVDF says that the move from the old scheduler, CFS, began in version 6.6. CFS ran the task with the smallest virtual runtime. That gave the right shares, but a task had no way to ask for short, frequent turns. EEVDF keeps the virtual runtime and adds two ideas.

The first idea is lag. V is the average virtual runtime of the ready tasks, weighted by their weights. A task at or behind V has lag zero or more: it is owed time, and it is eligible. A task ahead of V waits, also when its deadline is first.

The second idea is the virtual deadline. When a task starts a slice, its deadline is its virtual runtime plus the slice, in virtual time: slice × 1024 / weight. Of the eligible tasks, the earliest deadline runs.

How long is a slice? In `kernel/sched/fair.c` of 6.12, the base slice is 0.75 ms × (1 + log2 of the CPUs, at most 8). With 8 or more CPUs, that is 0.75 × 4 = 3 ms. The 2.9 ms turns of the first part agree. The documentation says that a task can ask for its own slice with `sched_setattr()`.

A nice 10 task does not get shorter turns. It gets a full slice each time, but its deadline is far ahead in virtual time, so its turns come rarely. In the lab box, the nice 10 loop got 0.98 s in about 336 turns: 2.9 ms each.

`/proc/<pid>/schedstat` shows the same numbers from the kernel: CPU time in nanoseconds, time spent waiting on the run queue, and turns. After 5 seconds, the nice 0 loop showed `4512473982 489698749 247` and the nice 10 loop `487560039 4507375358 170`.

A shorter slice gives a task earlier turns, not more CPU. The lab builds EEVDF and shows it.

Next action: read the two `schedstat` lines again, and say which loop waited longer."""

FIG2 = figure(
    "EEVDF runs the earliest deadline among the tasks that are owed time",
    "One pick of the scheduler, from the left to the right.",
    flow("Flow of one pick: of the ready tasks, keep the eligible ones, at or behind the weighted average V; "
         "of those, take the earliest virtual deadline; run it for one slice; add the slice times 1024 over weight to "
         "its virtual runtime.",
         [(("Eligible", "Eligible tasks on the run queue"), ("lag ≥ 0", "at or behind V: owed time"), "sky"),
          (("First deadline", "Earliest virtual deadline"), ("runs next", "vruntime + slice × 1024 / weight"), "acc"),
          ("Run one slice", ("3 ms here", "3 ms in the lab box"), "sky"),
          ("Charge", ("× 1024 / weight", "vruntime += ms × 1024 / weight"), "stone")]),
    flow("Flow of one pick: eligible tasks; earliest virtual deadline; run one slice; charge virtual runtime.",
         [(("Eligible", "Eligible tasks on the run queue"), ("lag ≥ 0", "at or behind V: owed time"), "sky"),
          (("First deadline", "Earliest virtual deadline"), ("runs next", "vruntime + slice × 1024 / weight"), "acc"),
          ("Run one slice", ("3 ms here", "3 ms in the lab box"), "sky"),
          ("Charge", ("× 1024 / weight", "vruntime += ms × 1024 / weight"), "stone")], wide=False),
    "From the kernel documentation for EEVDF and `kernel/sched/fair.c` of Linux 6.12.")

TRY2 = sh("in the lab box", """
taskset -c 0 /tmp/spin 6 & a=$!
taskset -c 0 nice -n 10 /tmp/spin 6 & b=$!
sleep 5; cat /proc/$a/schedstat /proc/$b/schedstat; wait
""")

# ------------------------------------------------------------------ part 4
S3 = """A CPU limit is a budget of CPU time for each 100 ms. When busy threads spend it early, the kernel stops every thread of the container until the next period.

Weights cannot make a ceiling: a task alone on a CPU gets all of it. So the kernel has a second tool in the cgroup of each container, the file `cpu.max`. It holds a quota and a period, in microseconds. `docker run --cpus=0.5` wrote `50000 100000`: 50 ms of CPU time in each 100 ms. When the group spends its quota, the kernel throttles it: no thread of the group runs until the period ends.

The budget is CPU time, not CPUs. Four busy threads on four CPUs spend 50 ms in 12.5 ms of real time, and then they all wait.

`CpuQuota.java` runs busy threads, and counts each gap of more than 10 ms between two small units of work. Each gap is a stall: the thread was ready and did not run. Under `--cpus=0.5`, three runs gave 108, 111 and 92 stalls, the longest 99 to 104 ms:

```text
50000 100000
availableProcessors() = 1
4 busy threads for 2.0 s used 1.0 s of CPU
stalls over 10 ms: 108, longest 99 ms
nr_periods 46
nr_throttled 46
```

In `cpu.stat`, `nr_periods` counts the periods in which the group had work, and `nr_throttled` the periods in which it spent its quota: 46 of 46.

A larger limit keeps the shape. `--cpus=2` gives 200 ms in each period, which four threads spend in 50 ms. Three runs gave 80 to 84 stalls, the longest 59 to 63 ms, and 22 or 23 of 25 periods throttled.

`--cpuset-cpus=0,1` gives two CPUs a different way: the group can run only on CPUs 0 and 1, with no budget. The same threads got the same 4.0 s of CPU, with 1 to 6 stalls, the longest 11 to 15 ms, and `cpu.max` was `max 100000`.

The Kubernetes documentation says it plainly: "cpu limits are enforced by CPU throttling".

Next action: run the box from the `labs` folder, and compare the stalls of the two ways to get two CPUs."""


def quota_panel(cpuset):
    def draw(s, x, y):
        if not cpuset:
            s.card(x + 20, y + 6, 100, 34, "run 50 ms", "sky", "lbl sm")
            s.card(x + 128, y + 6, 172, 34, "throttled 50 ms", "acc", "lbl sm")
            s.text(x + 160, y + 66, "--cpus=2: 4 threads, 2 CPUs of time", "cap mute")
            s.text(x + 160, y + 90, "80 to 84 stalls, longest 63 ms", "cap mute")
        else:
            s.card(x + 20, y + 6, 280, 34, "run 2 CPUs, all the time", "sky", "lbl sm")
            s.text(x + 160, y + 66, "--cpuset-cpus=0,1: 4 threads, CPUs 0, 1", "cap mute")
            s.text(x + 160, y + 90, "1 to 6 stalls, longest 15 ms", "cap mute")
    return draw


def fig3(wide):
    return compare("Two panels, each one period of 100 ms. With --cpus=2, four threads run 50 ms, then the group is "
                   "throttled for 50 ms: 80 to 84 stalls. With --cpuset-cpus=0,1, the threads share two CPUs all the "
                   "time: 1 to 6 stalls.", 110, ("A budget: --cpus=2", quota_panel(False)),
                   ("Two CPUs: --cpuset-cpus=0,1", quota_panel(True)), wide=wide)


FIG3 = figure(
    "A budget of two CPUs stops four threads for half of each period",
    "One period of 100 ms for four busy threads, with the two ways to give a container two CPUs.",
    fig3(True), fig3(False),
    "From `CpuQuota.java 4 2`, three runs of each on the test Mac. Both ways gave 4.0 s of CPU in 2 s.")

TRY3 = sh("on your Mac, in labs/", """
for opt in --cpus=2 --cpuset-cpus=0,1; do
  docker run --rm $opt -v "$PWD":/labs -w /labs sfz-labbox:1 bash -c '
    cat /sys/fs/cgroup/cpu.max
    java os/src/demo/java/sfz/os/l04/demo/CpuQuota.java 4 2
    grep -E "nr_(periods|throttled)" /sys/fs/cgroup/cpu.stat'
done
""")
TRY3["file"] = "labs/os/src/demo/java/sfz/os/l04/demo/CpuQuota.java"

# ------------------------------------------------------------------ part 5
S4 = """The JVM reads `cpu.max` when it starts, and it sizes itself from it. Under `--cpus=0.5`, `availableProcessors()` returned 1, and the JVM chose another garbage collector.

`java -XshowSettings:system -version` prints what the JVM found. Under `--cpus=0.5`, it printed:

```text
Operating System Metrics:
    Provider: cgroupv2
    Effective CPU Count: 1
    CPU Period: 100000us
    CPU Quota: 50000us
```

The JVM rounds the quota up to whole CPUs, so 0.5 gave 1, and `--cpus=2` gave 2. The box has 12 CPUs, and the JVM saw neither 12 nor 0.5.

Many sizes follow that count. `java -Xlog:gc -version` printed `Using Serial` under `--cpus=0.5` and `Using G1` under `--cpus=2`. In the lesson on threads, the carriers of virtual threads also followed the count of CPUs: 12 in the box, 2 with `-XX:ActiveProcessorCount=2`.

The count does not limit the threads that you start. A pool of 16 busy threads in a container with `--cpus=2` spends the 200 ms budget in 12.5 ms, and then waits. Each extra busy thread makes the stall longer, and the CPU time stays the same.

So read three things when a Java service in a container has pauses:

1. `cat /sys/fs/cgroup/cpu.max`: the budget.
2. `grep throttled /sys/fs/cgroup/cpu.stat`, two times, 10 seconds apart: the share of throttled periods.
3. `java -XshowSettings:system -version`: the count that the JVM uses.

Then size the busy pools to the budget, or use `--cpuset-cpus` when the host lets you.

Next action: run the box, and guess the collector for each limit before you read the output."""


def fig4(wide):
    return flow("Flow: docker run --cpus=0.5 writes cpu.max 50000 100000; the JVM reads it and rounds up to an "
                "effective CPU count of 1; with one CPU, the JVM chooses the Serial garbage collector, not G1.",
                [("--cpus=0.5", ("docker run", "docker run flag"), "stone"),
                 ("cpu.max", ("50000 100000", "50000 100000: 50 ms of 100"), "stone"),
                 (("CPU count: 1", "Effective CPU count: 1"), ("rounded up", "availableProcessors() = 1"), "acc"),
                 (("Serial GC", "Serial collector"), ("not G1", "not G1, as with 2 CPUs"), "sky")], wide=wide)


FIG4 = figure(
    "Half a CPU becomes one CPU for the JVM, and a smaller collector",
    "How the JVM sized itself under `--cpus=0.5`, from the left to the right.",
    fig4(True), fig4(False),
    "From `-XshowSettings:system` and `-Xlog:gc` in the lab box image on the test Mac, JDK 25.")

TRY4 = sh("on your Mac", """
for opt in --cpus=0.5 --cpus=2; do
  docker run --rm $opt sfz-labbox:1 bash -c 'java -XshowSettings:system -version 2>&1 | grep -E "Count|Quota"; java -Xlog:gc -version 2>&1 | head -1'
done
""")

# ------------------------------------------------------------------ the record
L = {
 "id": "os-04",
 "format": 2,
 "title": "CPU scheduling: EEVDF, nice and CPU quotas",
 "minutes": 55,
 "goal": "By the end, you can predict the share of a CPU that a nice value gives, and say how EEVDF picks the next task. You can also find the stalls that a CPU limit causes in a Java service.",
 "before": [
  {"id": "os-03", "idea": "Each platform thread is a kernel task, and the carriers of virtual threads follow the count of CPUs."},
  {"id": "os-01", "idea": "The kernel runs in kernel mode, and a timer interrupt brings the CPU back to it."}
 ],
 "warmup": {
  "q": "Two loops that never wait share one CPU for 10 seconds. One is at nice 0 and one at nice 10. About how much CPU does the nice 10 loop get?",
  "options": ["0 s: the nice 0 loop always goes first", "About 1 s", "About 5 s: both want the CPU", "About 4 s: ten levels at 10% each"],
  "answer": 1,
  "why": "Nice 10 has a weight of 110 against 1024, so it gets 110 / 1134, or 9.7%. In the lab box, it got 0.97 or 0.98 s in three runs. Linux gives a less important task less CPU, never none."
 },
 "sections": [
  {"h": "Two loops on one CPU: the kernel takes turns", "body": S0, "figure": FIG0,
   "refs": [{"title": "sched(7) manual page", "url": MAN + "man7/sched.7.html", "kind": "docs"}],
   "try": {"title": "Share one CPU between two loops", "minutes": 3,
    "steps": [BOX, "Run the first two lines: one loop alone on CPU 0.",
              "Guess the number of switches for each of two loops. Then run the last line."],
    "code": TRY0,
    "expect": "On the test Mac:\n\n```text\npid 14 nice  0: 5.00 s of CPU in 5.00 s (100%), switched out 74 times\npid 17 nice  0: 5.00 s of CPU in 10.00 s (50%), switched out 1733 times\npid 18 nice  0: 5.00 s of CPU in 10.00 s (50%), switched out 1716 times\n```\n\nThe numbers of switches change between runs. The halves stay at 5.00 s."}},
  {"h": "Nice values become weights, and a CPU is shared by weight", "body": S1, "figure": FIG1,
   "refs": [{"title": "kernel/sched/core.c, Linux 6.12: sched_prio_to_weight", "url": CORE, "kind": "read"}],
   "try": {"title": "Split one CPU by weight", "minutes": 3,
    "steps": ["In the lab box, after the first box, work out 1024 / 1134 and 1024 / 1359.",
              "Run the two lines, 10 seconds each.",
              "Compare the CPU seconds with your two shares."],
    "code": TRY1,
    "expect": "On the test Mac:\n\n```text\npid 23 nice  0: 9.02 s of CPU in 10.00 s (90%), switched out 507 times\npid 24 nice 10: 0.98 s of CPU in 10.00 s (10%), switched out 336 times\npid 35 nice  0: 7.53 s of CPU in 10.00 s (75%), switched out 972 times\npid 36 nice  5: 2.47 s of CPU in 10.00 s (25%), switched out 842 times\n```"}},
  {"h": "EEVDF: of the tasks that are owed time, the earliest deadline runs", "body": S2, "figure": FIG2,
   "refs": [{"title": "Linux kernel docs: EEVDF Scheduler", "url": EEVDF, "kind": "read"},
            {"title": "kernel/sched/fair.c, Linux 6.12", "url": FAIR, "kind": "read"}],
   "try": {"title": "Read the scheduler's own counters", "minutes": 2,
    "steps": ["In the lab box, run the two loops for 6 seconds, at nice 0 and nice 10.",
              "After 5 seconds, the box prints `/proc/<pid>/schedstat` of each loop.",
              "Read the second number of each line: the time that the loop waited, in nanoseconds."],
    "code": TRY2,
    "expect": "One run on the test Mac:\n\n```text\n4512473982 489698749 247\n487560039 4507375358 170\n```\n\nThe nice 0 loop ran 4.51 s and waited 0.49 s. The nice 10 loop ran 0.49 s and waited 4.51 s."}},
  {"h": "A CPU limit is a budget for each 100 ms, and an early spend means a stall", "body": S3, "figure": FIG3,
   "refs": [{"title": "Linux kernel docs: Control Group v2, cpu.max and cpu.stat", "url": CG2, "kind": "docs"},
            {"title": "Kubernetes: Resource Management for Pods and Containers", "url": K8S, "kind": "read"}],
   "try": {"title": "Two ways to give a container two CPUs", "minutes": 3,
    "steps": ["This box runs from the `labs` folder on your Mac. It starts two new containers.",
              "Guess which way gives more stalls.",
              "Run it, and compare `stalls` and `nr_throttled` of the two runs."],
    "code": TRY3,
    "expect": "One run on the test Mac:\n\n```text\n200000 100000\navailableProcessors() = 2\n4 busy threads for 2.0 s used 4.0 s of CPU\nstalls over 10 ms: 80, longest 59 ms\nnr_periods 25\nnr_throttled 23\nmax 100000\navailableProcessors() = 2\n4 busy threads for 2.0 s used 4.0 s of CPU\nstalls over 10 ms: 1, longest 11 ms\nnr_periods 0\nnr_throttled 0\n```"}},
  {"h": "The JVM sizes itself from the CPU limit", "body": S4, "figure": FIG4,
   "refs": [{"title": "java: the JDK tool reference (-XshowSettings)", "url": "https://docs.oracle.com/en/java/javase/25/docs/specs/man/java.html", "kind": "docs"}],
   "try": {"title": "See what the JVM reads", "minutes": 2,
    "steps": ["Guess the CPU count and the collector for `--cpus=0.5` and for `--cpus=2`.",
              "Run the box on your Mac.",
              "Compare with your guess."],
    "code": TRY4,
    "expect": "On the test Mac:\n\n```text\n    Effective CPU Count: 1\n    CPU Quota: 50000us\n[0.002s][info][gc] Using Serial\n    Effective CPU Count: 2\n    CPU Quota: 200000us\n[0.002s][info][gc] Using G1\n```"}}
 ],
 "analogy": "Picture a load balancer with weights in front of two servers, as in an `upstream` block of nginx. A server with weight 10 gets ten requests for each one that a server with weight 1 gets, and the light server still gets some. Nice weights share a CPU the same way. A CPU limit is a rate limit with a window of 100 ms. A client that spends its quota early waits for the next window, even when the servers are free. The picture breaks on order: a load balancer sends each request once, and the scheduler gives each task turns again and again.",
 "in_your_world": "You meet this when a Java service on Kubernetes has p99 spikes of about 50 to 100 ms while the node is half free. Read `nr_throttled` in `cpu.stat` of the pod: a CPU limit throttles it. You meet nice when a batch job on a shared host must not slow the API. `nice -n 10` gives the job about a tenth of a busy CPU, and all of a free one.",
 "mistake": "The usual mistake is to read `--cpus=2` or a Kubernetes limit of 2 as two CPUs. It is 200 ms of CPU time in each 100 ms, and 16 busy threads spend it in 12.5 ms. A second mistake is to expect `nice 10` to stop a job. It gets less CPU only while other tasks compete for the same CPU.",
 "compare": {
  "title": "Two CPUs as a budget and as a set, four busy threads",
  "a": {"label": "--cpus=2", "lang": "text", "title": "CpuQuota.java 4 2",
        "src": "200000 100000\navailableProcessors() = 2\n4 busy threads for 2.0 s used 4.0 s of CPU\nstalls over 10 ms: 80, longest 59 ms\nnr_periods 25\nnr_throttled 23"},
  "b": {"label": "--cpuset-cpus=0,1", "lang": "text", "title": "CpuQuota.java 4 2",
        "src": "max 100000\navailableProcessors() = 2\n4 busy threads for 2.0 s used 4.0 s of CPU\nstalls over 10 ms: 1, longest 11 ms\nnr_periods 0\nnr_throttled 0"},
  "note": "Same image, same threads, same 4.0 s of CPU. The budget stops all four threads for about 50 ms of each period. The set shares two CPUs all the time, so a thread waits only for one slice of another thread."
 },
 "worked": {
  "title": "Find out if the stalls of a service come from its CPU limit",
  "steps": [
   {"say": "Read the budget in the container. `max` in place of the quota means no limit.", "lang": "bash",
    "code": "cat /sys/fs/cgroup/cpu.max\n# 200000 100000     -> 200 ms of CPU time in each 100 ms"},
   {"say": "Read the counters two times, 10 seconds apart, under real load. Subtract to get the periods and the throttled periods.", "lang": "bash",
    "code": "grep -E 'nr_(periods|throttled)' /sys/fs/cgroup/cpu.stat; sleep 10\ngrep -E 'nr_(periods|throttled)' /sys/fs/cgroup/cpu.stat\n# in the --cpus=2 demo: 23 of 25 periods throttled"},
   {"say": "Check the count of CPUs that the JVM uses, because it sizes its pools from it.", "lang": "bash",
    "code": "java -XshowSettings:system -version 2>&1 | grep -E 'Count|Quota'\n#     Effective CPU Count: 2\n#     CPU Quota: 200000us"},
   {"say": "Count the busy threads with `ps -L`. More busy threads than the budget in CPUs means a stall in each period. Make the pool smaller, raise the limit, or use a CPU set.", "lang": "bash",
    "code": "ps -L -p $pid -o tid,pcpu,comm --no-headers | awk '$2 > 50' | wc -l"}
  ]
 },
 "lab": {
  "title": "Build a small scheduler: round robin, weighted fair and EEVDF",
  "minutes": 15,
  "needs": [],
  "files": ["labs/os/src/main/kotlin/sfz/os/l04/Scheduler.kt", "labs/os/src/test/resources/sfz/os/l04/spin-nice.txt"],
  "run": "./gradlew :os:test --tests 'sfz.os.l04.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 8 failed.",
   "Open `spin-nice.txt`: real output of `spin.c` in the lab box. Read `Scheduler.kt`; `Cpu.run` is written for you.",
   "Write `Nice.expectedShares` and `RoundRobin.pick`. Two tests pass.",
   "Write `WeightedFair.pick` and `charge`. The test against the lab box passes: 90/10, 75/25, 50/50.",
   "Write `Eevdf.eligible`, `pick` and `charge`. Run the tests until all 8 pass."
  ],
  "hints": [
   "`minBy` returns the first of equal values, which is the tie-break that the tests expect.",
   "The `pick` of EEVDF is `filter`, then `minBy`. The task with the smallest virtual runtime is always eligible.",
   "In `Eevdf.charge`, compare with slack: `task.vruntime >= task.deadline - 1e-9`."
  ],
  "done_when": "All 8 tests in `SchedulerTest` pass."
 },
 "drill": {
  "title": "Weights, virtual time and the EEVDF pick, from memory",
  "minutes": 4,
  "prompt": "Close the lesson. Write how the virtual runtime of a task grows, which tasks are eligible, and which eligible task runs. Then write what `cpu.max` holds after `--cpus=0.5`.",
  "answer": {"lang": "kotlin", "src": "// after a task runs ms of real time\ntask.vruntime += ms * 1024 / task.weight             // nice 0 = 1024, nice 10 = 110\n\n// eligible: at or behind the weighted average V\nval v = tasks.sumOf { it.weight * it.vruntime } / tasks.sumOf { it.weight }\nval eligible = tasks.filter { it.vruntime <= v }\n\n// earliest virtual deadline wins; deadline = vruntime + slice * 1024 / weight\nval next = eligible.minBy { it.deadline }\n\n// --cpus=0.5  ->  cpu.max = \"50000 100000\": 50 ms of CPU time in each 100 ms"}
 },
 "recap": [
  "Two loops on one CPU got 5.00 s each in 10 s, in turns of about 3 ms.",
  "A nice value becomes a weight, and tasks that compete share a CPU by weight: 9.02 s against 0.98 s at nice 0 and 10.",
  "EEVDF runs the earliest virtual deadline of the tasks at or behind the weighted average.",
  "A CPU limit is a budget of CPU time in each 100 ms, and busy threads that spend it early all stall.",
  "The JVM rounds the limit up to whole CPUs and sizes its collector and pools from that count."
 ],
 "quiz": [
  {"q": "Two loops that never wait share one CPU, one at nice 0 and one at nice 5. About how do they split it?",
   "options": ["About 50% each", "About 60% and 40%: five levels at 10%", "About 75% and 25%", "100% and 0%"],
   "answer": 2,
   "why": "The weights are 1024 and 335, so the nice 0 loop gets 1024 / 1359, about 75%. The lab box gave 7.53 s against 2.47 s. The 10% for each level multiplies, with a factor of 1.25, so the 60% and 40% split is the trap."},
  {"q": "The `cpu.max` of a container is `100000 100000`, and it runs 8 busy threads on a host with 16 CPUs. What occurs in each period of 100 ms?",
   "options": ["All 8 threads run for about 12.5 ms, then none runs to the end of the period",
               "The 8 threads take turns on one CPU in 3 ms slices", "The kernel moves all 8 threads to one CPU",
               "One thread runs, and the other seven never start"],
   "answer": 0,
   "why": "The quota is 100 ms of CPU time, not one CPU. Eight threads on eight CPUs spend it in 12.5 ms, and the group is throttled for the rest of the period. Turns on one CPU are what `--cpuset-cpus` with one CPU does."},
  {"q": "On Linux 6.12, a task asks for a 1 ms slice, and the tasks next to it keep 3 ms. All are at nice 0 and never wait. What changes for it?",
   "options": ["It gets three times more CPU", "It gets a third of the CPU that it had",
               "It runs sooner, in shorter turns, with the same share", "Nothing: one slice is set for the full host"],
   "answer": 2,
   "why": "A shorter slice gives an earlier virtual deadline, so EEVDF picks the task sooner. Its virtual runtime grows at the same rate, so its share stays the same. In the simulator of the lab, its longest wait falls from 6 ms to 3 ms."},
  {"q": "In the container of a service, `nr_periods` goes up by 1,000 and `nr_throttled` by 950 in two minutes. What does that tell you?",
   "options": ["The host has no free CPUs", "There were 950 context switches",
               "The group spent its quota in 95% of its periods, so its threads stalled in nearly each period",
               "The garbage collector paused 950 times"],
   "answer": 2,
   "why": "`nr_throttled` counts the periods in which the group spent its quota and was stopped. The host can be half free: throttling is about the budget of the group. Use fewer busy threads, or a larger limit."},
  {"q": "In the lesson on threads, the carriers of virtual threads followed the count of CPUs that the JVM sees. A JVM on JDK 25 starts with `--cpus=0.5` on a host with 12 CPUs. How many carriers does it use by default?",
   "options": ["12, one for each CPU of the host", "1, because the JVM sees one CPU",
               "None: virtual threads run on the main thread", "256"],
   "answer": 1,
   "why": "The JVM rounds the quota up, and `availableProcessors()` returned 1 under `--cpus=0.5` in the lab box. JEP 444 says that the pool has one carrier for each available processor by default. The count of 12 is the trap: the JVM sizes itself from `cpu.max`, not from the host.",
   "from": "os-03"}
 ],
 "terms": [
  {"term": "Scheduler", "plain": "The part of the kernel that picks the next task for each CPU, and for how long."},
  {"term": "Run queue", "plain": "The tasks that are ready to run on one CPU."},
  {"term": "Nice value", "plain": "A number from -20 to 19. A higher number gives a task a smaller weight."},
  {"term": "Weight", "plain": "The number from the table of the kernel that sets the share of a task: 1024 at nice 0."},
  {"term": "Virtual runtime", "plain": "The CPU time of a task, times 1024 divided by its weight."},
  {"term": "EEVDF", "plain": "Earliest Eligible Virtual Deadline First: the scheduler of Linux 6.12."},
  {"term": "Throttling", "plain": "The stop of a cgroup that spent its CPU quota, to the end of the period."},
  {"term": "cpu.max", "plain": "The file of a cgroup with its quota and period, in microseconds."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"The pod has a limit of 2 CPUs, and the node is half free, so CPU cannot cause our 60 ms spikes.\" Explain what can occur, and how you check.",
  "answer": "A limit of 2 is a budget of 200 ms of CPU time in each 100 ms period, not two CPUs. If 4 or more threads are busy at once, they spend the budget before the period ends, and the kernel stops all of them to the end of the period. The node being free does not matter. I read `cpu.max`, then `nr_throttled` in `cpu.stat` two times, 10 seconds apart. In the lab box, four busy threads under `--cpus=2` had stalls of up to 63 ms, and 23 of 25 periods throttled."
 },
 "deeper": {
  "minutes": 10,
  "body": "Groups come before tasks. Each cgroup has a `cpu.weight`, 100 by default, and the kernel divides CPU time between sibling groups by those weights first. Then it divides the time of each group between its tasks by nice. So a nice value does not cross from one container to another. The cgroup v2 documentation describes `cpu.weight`.\n\nThe lab builds EEVDF in Kotlin. It also shows a case that the lab box cannot show: a task with a 1 ms slice next to two tasks with 3 ms. Its longest wait falls from 6 ms to 3 ms, and its share stays at one third.\n\nThe lesson on locks at the OS level shows what occurs when the scheduler stops a thread that holds a lock."
 },
 "sources": [
  {"title": "Linux kernel docs: EEVDF Scheduler", "url": EEVDF},
  {"title": "kernel/sched/core.c and fair.c, Linux 6.12", "url": FAIR},
  {"title": "Linux kernel docs: Control Group v2", "url": CG2},
  {"title": "Kubernetes: Resource Management for Pods and Containers", "url": K8S}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/os04_stage.py)
from os04_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/os-04.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
